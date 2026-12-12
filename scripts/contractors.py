#!/usr/bin/env python3
"""Contractors who just finished renovations that sold: a list to call for bids, and to ask what the work cost.

Every renovated 2 to 4 unit flip in data/comps.json (bought, renovated, resold in Chicago) is matched to the City's
building permits issued while the flipper owned it. Each permit names its contractors: the general contractor and the
electrical, plumbing, heating and masonry companies. Counted by company, that is who is finishing flips now, where,
and for how much the owner declared the work on the permit (owners declare it themselves; it runs low, so treat it as
a floor, and ask the contractor the real number).

    python3 scripts/contractors.py                      # general contractors, most flips first
    python3 scripts/contractors.py --trade all          # every trade
    python3 scripts/contractors.py --zip 60624,60612    # only flips in these ZIP codes
    python3 scripts/contractors.py --name "builders"    # one company, flip by flip
    python3 scripts/contractors.py --json out.json      # everything, for a page or a spreadsheet

Only organization names are shown. A contractor registered under a person's own name is counted, never named. No
owners of companies or phone numbers are looked up. Reads only data.cityofchicago.org. Python standard library only.
"""
import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import deal       # noqa: E402
import taxdeeds   # noqa: E402

CITY = 'https://data.cityofchicago.org/resource/'
PERMITS = 'ydr8-5enu'     # City of Chicago - Building Permits
SINCE = '2022-10-01'
TRADES = [('general', r'GENERAL CONTRACTOR'), ('electrical', r'ELECTRIC'), ('plumbing', r'PLUMB'),
          ('heating and cooling', r'VENTILATION|REFRIGERATION|HVAC|HEATING'), ('masonry', r'MASON'),
          ('other contractor', r'CONTRACTOR')]
COLS = (['permit_', 'permit_type', 'issue_date', 'street_number', 'street_direction', 'street_name', 'work_description',
         'reported_cost', 'pin_list'] + [f'contact_{i}_{k}' for i in range(1, 16) for k in ('type', 'name')])


def trade(t):
    t = (t or '').upper()
    if not t or 'OWNER' in t:
        return None
    for name, rx in TRADES:
        if re.search(rx, t):
            return name
    return None


def norm(name):
    """One key per company: upper case, punctuation and the legal ending dropped."""
    n = re.sub(r'[^A-Z0-9& ]', ' ', (name or '').upper().replace('&AMP;', '&'))
    n = re.sub(r'\b(INC|INCORPORATED|LLC|L L C|CORP|CORPORATION|CO|COMPANY|LTD|THE)\b', ' ', n)
    return ' '.join(n.split())


def _get(where):
    return deal.soda(CITY, PERMITS, where, select=','.join(COLS), limit=5000)


def permits_for(flips, addr):
    """Permits issued since SINCE on the flips' parcels, by parcel number and, where none, by street address."""
    out, pins = [], sorted({f['pin'][:10] for f in flips})
    for i in range(0, len(pins), 40):
        out += _get(f"issue_date>='{SINCE}' AND (" + ' OR '.join(f"pin_list like '%{p}%'" for p in pins[i:i + 40]) + ')')
    have = {p.get('pin_list', '')[:10] for p in out}
    miss = [f for f in flips if f['pin'][:10] not in have and addr.get(f['pin'])]
    for i in range(0, len(miss), 30):
        cl = []
        for f in miss[i:i + 30]:
            a = addr[f['pin']].split()
            if len(a) >= 3 and a[0].isdigit():
                cl.append(f"(street_number='{a[0]}' AND street_direction='{a[1]}' AND "
                          f"starts_with(street_name,'{' '.join(a[2:]).rsplit(' ', 1)[0].replace(chr(39), chr(39) * 2)}'))")
        if cl:
            out += _get(f"issue_date>='{SINCE}' AND (" + ' OR '.join(cl) + ')')
    return out


def build(zips=None, trades=('general',)):
    C = deal.load('comps.json')
    addr = C['addr']
    flips = [f for f in C['flips'] if f.get('reno') and (not zips or f.get('zip') in zips)]
    P = permits_for(flips, addr)
    bypin, byaddr = defaultdict(list), defaultdict(list)
    for p in P:
        bypin[(p.get('pin_list') or '')[:10]].append(p)
        byaddr[(p.get('street_number'), p.get('street_direction'), (p.get('street_name') or '').rsplit(' ', 1)[0])].append(p)
    co, people, done = {}, Counter(), []
    for f in flips:
        a = (addr.get(f['pin']) or '').split()
        key = (a[0], a[1], ' '.join(a[2:]).rsplit(' ', 1)[0]) if len(a) >= 3 else None
        seen, ps = set(), []
        for p in bypin.get(f['pin'][:10], []) + (byaddr.get(key, []) if key else []):
            if p['permit_'] not in seen and f['buy_date'] <= p['issue_date'][:10] <= f['date']:
                seen.add(p['permit_']); ps.append(p)
        if not ps:
            continue
        declared = sum(float(p.get('reported_cost') or 0) for p in ps)
        row = dict(pin=f['pin'], address=addr.get(f['pin'], ''), area=(f.get('ca') or '').title(), zip=f.get('zip'), units=f.get('units'),
                   sf=f.get('sf'), bought=f['buy_date'], buy_price=f['buy_price'], sold=f['date'], price=f['price'],
                   declared=round(declared), work='; '.join(sorted({(p.get('work_description') or '')[:140] for p in ps}))[:400],
                   permits=[p['permit_'] for p in ps], contractors=[])
        names = set()
        for p in ps:
            for i in range(1, 16):
                t, n = trade(p.get(f'contact_{i}_type')), p.get(f'contact_{i}_name')
                if not t or not n or (t not in trades and 'all' not in trades):
                    continue
                k = norm(n)
                if (k, t) in names:
                    continue
                names.add((k, t))
                if taxdeeds.kind(n) != 'organization':
                    people[t] += 1
                    row['contractors'].append(dict(name='a person', trade=t))
                    continue
                c = co.setdefault((k, t), dict(names=Counter(), trade=t, flips=[]))
                c['names'][taxdeeds.clean(n)] += 1
                c['flips'].append(row)
                row['contractors'].append(dict(name=k, trade=t))
        done.append(row)
    rows = []
    for (k, t), c in co.items():
        fl = sorted(c['flips'], key=lambda r: r['sold'], reverse=True)
        rows.append(dict(name=c['names'].most_common(1)[0][0], trade=t, flips=len(fl), last=max(r['sold'] for r in fl),
                         areas=[a for a, _ in Counter(r['area'] for r in fl).most_common()],
                         declared_med=round(statistics.median([r['declared'] for r in fl])) if fl else 0,
                         properties=[dict(address=r['address'], area=r['area'], zip=r['zip'], units=r['units'], bought=r['bought'],
                                          buy_price=r['buy_price'], sold=r['sold'], price=r['price'], declared=r['declared'],
                                          work=r['work'], pin=r['pin']) for r in fl]))
    rows.sort(key=lambda r: (-r['flips'], ''.join(chr(255 - ord(ch)) for ch in r['last'])))
    dec = [r['declared'] / r['sf'] for r in done if r['declared'] > 0 and r.get('sf')]
    read = dict(flips=len(flips), with_permit=len(done), people=dict(people), companies=len({r['name'] for r in rows}), listings=len(rows),
                declared_psf=dict(n=len(dec), p25=round(statistics.quantiles(dec, n=4)[0]), med=round(statistics.median(dec)),
                                  p75=round(statistics.quantiles(dec, n=4)[2])) if len(dec) >= 8 else None,
                resales=dict(first=min(f['date'] for f in flips), last=max(f['date'] for f in flips)) if flips else None)
    return dict(read=read, contractors=rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--zip', help='only flips in these ZIP codes, comma separated')
    ap.add_argument('--trade', default='general', help="general (default), electrical, plumbing, 'heating and cooling', masonry, or all")
    ap.add_argument('--name', help='one company, flip by flip (part of its name)')
    ap.add_argument('--min', type=int, default=1, help='only companies with at least this many flips (default 1)')
    ap.add_argument('--json', metavar='FILE', help='write everything to FILE (inside this folder)')
    a = ap.parse_args()
    zips = {z.strip() for z in a.zip.split(',')} if a.zip else None
    trades = ('all',) if a.trade == 'all' else tuple(t.strip() for t in a.trade.split(','))
    R = build(zips, trades)
    r = R['read']
    if a.json:
        p = Path(a.json).resolve()
        if HERE.parent not in p.parents:
            sys.exit('--json must write inside this folder')
        p.write_text(json.dumps(R, indent=1))
    print(f"# Contractors on Chicago flips that resold ({r['resales']['first']} to {r['resales']['last']})" if r['resales'] else '# Contractors')
    print(f"{r['flips']} renovated 2 to 4 unit flips; {r['with_permit']} had a City permit issued while the flipper owned them "
          f"(the rest show none: work without a permit, or permits filed before Oct 2022). {r['companies']} companies named; "
          f"contractors registered under a person's own name, counted and not named: {sum(r['people'].values())}.")
    d = r.get('declared_psf')
    if d:
        print(f"Declared on those permits: a middle ${d['med']}/sq ft (middle half ${d['p25']} to ${d['p75']}), on {d['n']} flips. "
              f"Owners declare these themselves and they run low: a floor, not the price. Ask the contractor what it really cost.")
    print('')
    rows = [x for x in R['contractors'] if x['flips'] >= a.min]
    if a.name:
        rows = [x for x in rows if a.name.upper() in x['name']]
        for x in rows:
            print(f"## {x['name']} ({x['trade']}): {x['flips']} flips")
            for p in x['properties']:
                print(f"- {p['address']} ({p['area']}, {p['units']} units): bought {p['bought']} ${p['buy_price']:,}, sold {p['sold']} "
                      f"${p['price']:,}; declared on permits ${p['declared']:,}. {p['work'][:160]}")
            print(f"  Who runs it: search the name at https://apps.ilsos.gov/businessentitysearch/")
        return
    print('| Company | Trade | Flips | Last resale | Where | Declared on permits (middle) |')
    print('|---|---|---:|---|---|---:|')
    for x in rows[:60]:
        print(f"| {x['name']} | {x['trade']} | {x['flips']} | {x['last']} | {', '.join(x['areas'][:3])} | ${x['declared_med']:,} |")
    print('')
    print('Who runs a company: search its name at https://apps.ilsos.gov/businessentitysearch/ . Source: City of Chicago building '
          'permits (data.cityofchicago.org, ' + PERMITS + ') matched to the renovated flips in data/comps.json.')


if __name__ == '__main__':
    main()
