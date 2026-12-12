#!/usr/bin/env python3
"""Wholesalers: the companies that buy a Chicago 2 to 6 flat and sell it again within 90 days.

A wholesaler who closes twice (buys, then sells days later) leaves two recorded sales on the same building, the
company as buyer of the first and seller of the second. The Assessor's sales file has every one. Counted by
company, that is who wholesales small apartment buildings in Chicago, how often, how fast, how much they add, and
where: the people to call and ask "what do you have?". (A wholesaler who assigns a contract instead of closing never
appears on title, so this list holds the ones who close. It is a floor, not everyone.)

    python3 scripts/wholesalers.py                      # since Jan 2024, companies with 2 or more, most first
    python3 scripts/wholesalers.py --since 2023-01-01
    python3 scripts/wholesalers.py --zip 60624,60644    # only buildings in these ZIP codes
    python3 scripts/wholesalers.py --name "homes"       # one company, building by building
    python3 scripts/wholesalers.py --json out.json      # everything, for a page or a spreadsheet

Only organization names are shown; a person who does this is counted, never named. No owners of companies or phone
numbers are looked up. Reads only datacatalog.cookcountyil.gov. Python standard library only.
"""
import argparse
import datetime as dt
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deal       # noqa: E402
import taxdeeds   # noqa: E402

DAYS = 90
CHICAGO = "('70','71','72','73','74','75','76','77')"


def middle(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def same_company(buyer, seller):
    """The buyer of one sale is the seller of the next: the same name, or one a short form of the other (the records cut long names)."""
    ka, kb = taxdeeds.key(buyer), taxdeeds.key(seller)
    return bool(ka and kb and (ka == kb or (min(len(ka), len(kb)) >= 10 and (ka.startswith(kb) or kb.startswith(ka)))))


def build(since='2024-01-01', zips=None, days=DAYS):
    today = dt.date.today()
    rows = []
    y = int(since[:4])
    while y <= today.year:
        lo = max(since, f'{y}-01-01')
        rows += deal.soda(deal.COOK, taxdeeds.SALES, f"township_code in{CHICAGO} AND class in('211','212') AND sale_date>='{lo}' "
                          f"AND sale_date<'{y + 1}-01-01'", taxdeeds.COLS, 'sale_date', 50000)
        y += 1
    by = defaultdict(list)
    for r in rows:
        by[r['pin']].append(r)
    ev, people = [], 0
    for pin, ss in by.items():
        ss.sort(key=lambda r: (r.get('sale_date') or '', r.get('doc_no') or ''))
        for a, b in zip(ss, ss[1:]):
            if a.get('doc_no') == b.get('doc_no'):
                continue
            d = (dt.date.fromisoformat(b['sale_date'][:10]) - dt.date.fromisoformat(a['sale_date'][:10])).days
            if not 0 <= d <= days:
                continue
            mid, sel = a.get('buyer_name') or '', b.get('seller_name') or ''
            if not same_company(mid, sel):
                continue
            ka = taxdeeds.key(mid)
            if taxdeeds.kind(mid) != 'organization' or deal.owner_kind(mid) in ('lender', 'government'):
                people += taxdeeds.kind(mid) == 'person'
                continue
            one = all(str(x.get('num_parcels_sale') or '1').split('.')[0] in ('1', '') for x in (a, b))
            p1, p2 = float(a.get('sale_price') or 0), float(b.get('sale_price') or 0)
            ok = one and p1 >= 1000 and p2 >= 1000
            ev.append(dict(pin=pin, name=' '.join(mid.upper().replace('&AMP;', '&').split()), key=ka, bought=a['sale_date'][:10],
                           sold=b['sale_date'][:10], days=d, buy_price=round(p1) if ok else None, price=round(p2) if ok else None,
                           cls=a.get('class')))
    pins = sorted({e['pin'] for e in ev})
    A = {r['pin']: r for r in deal.by_pins(taxdeeds.ADDR, pins, 'pin,prop_address_full,prop_address_zipcode_1,year', " AND year >= '2024'")}
    for e in ev:
        a = A.get(e['pin']) or {}
        e['address'] = deal.title(a.get('prop_address_full') or '') or None
        e['zip'] = (a.get('prop_address_zipcode_1') or '')[:5] or None
        e['type'] = taxdeeds.class_word(e['cls'])
    if zips:
        ev = [e for e in ev if e['zip'] in zips]
    to = taxdeeds.merge_keys([e['key'] for e in ev])
    co = defaultdict(list)
    for e in ev:
        co[to.get(e['key'], e['key'])].append(e)
    out = []
    for k, es in co.items():
        es.sort(key=lambda e: e['sold'], reverse=True)
        up = [e['price'] - e['buy_price'] for e in es if e['price'] and e['buy_price']]
        out.append(dict(name=Counter(e['name'] for e in es).most_common(1)[0][0], deals=len(es), last=es[0]['sold'],
                        days_med=round(middle([e['days'] for e in es])), buy_med=middle([e['buy_price'] for e in es]),
                        up_med=middle(up), zips=[z for z, _ in Counter(e['zip'] for e in es if e['zip']).most_common()],
                        properties=[{x: e[x] for x in ('address', 'zip', 'type', 'bought', 'buy_price', 'sold', 'price', 'days', 'pin')} for e in es]))
    out.sort(key=lambda c: (-c['deals'], ''.join(chr(255 - ord(ch)) for ch in c['last'])))
    read = dict(since=since, sales=len(rows), quick=len(ev), companies=len(out), repeat=sum(1 for c in out if c['deals'] >= 2),
                people=people, newest=max((r['sale_date'][:10] for r in rows), default=None), days=days)
    return dict(read=read, wholesalers=out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--since', default='2024-01-01', help='first sale date to read (default 2024-01-01)')
    ap.add_argument('--days', type=int, default=DAYS, help=f'most days between buying and selling (default {DAYS})')
    ap.add_argument('--zip', help='only buildings in these ZIP codes, comma separated')
    ap.add_argument('--name', help='one company, building by building (part of its name)')
    ap.add_argument('--min', type=int, default=2, help='only companies with at least this many (default 2)')
    ap.add_argument('--json', metavar='FILE', help='write everything to FILE (inside this folder)')
    a = ap.parse_args()
    R = build(a.since, {z.strip() for z in a.zip.split(',')} if a.zip else None, a.days)
    r = R['read']
    if a.json:
        p = Path(a.json).resolve()
        if HERE.parent not in p.parents:
            sys.exit('--json must write inside this folder')
        p.write_text(json.dumps(R, indent=1))
    print(f"# Wholesalers of Chicago 2 to 6 flats, {r['since']} to {r['newest']}")
    print(f"{r['sales']:,} recorded sales of 2 to 6 unit buildings; {r['quick']:,} were sold again within {r['days']} days by the company "
          f"that had just bought them, {r['companies']:,} companies in all, {r['repeat']} of them 2 or more times. People who did this: "
          f"{r['people']} (counted, not named).")
    print('')
    rows = [c for c in R['wholesalers'] if c['deals'] >= a.min or a.name]
    if a.name:
        for c in [c for c in rows if a.name.upper() in c['name']]:
            print(f"## {c['name']}: {c['deals']} bought and resold within {r['days']} days")
            for p in c['properties']:
                pr = f"${p['buy_price']:,} to ${p['price']:,}" if p['buy_price'] and p['price'] else 'prices not usable (several parcels or under $1,000)'
                print(f"- {p['address']} {p['zip'] or ''} ({p['type']}): bought {p['bought']}, sold {p['sold']} ({p['days']} days), {pr}")
            print('  Who runs it: search the name at https://apps.ilsos.gov/businessentitysearch/')
        return
    print('| Company | Times | Last resale | Days (middle) | Bought at (middle) | Added (middle) | ZIP codes |')
    print('|---|---:|---|---:|---:|---:|---|')
    for c in rows[:80]:
        m = lambda v: f"${v:,.0f}" if v is not None else ''
        print(f"| {c['name']} | {c['deals']} | {c['last']} | {c['days_med']} | {m(c['buy_med'])} | {m(c['up_med'])} | {', '.join(c['zips'][:4])} |")
    print('')
    print('Who runs a company: search its name at https://apps.ilsos.gov/businessentitysearch/ . Source: Cook County Assessor, '
          'parcel sales (datacatalog.cookcountyil.gov, ' + taxdeeds.SALES + ').')


if __name__ == '__main__':
    main()
