#!/usr/bin/env python3
"""Who lends on Chicago flips: the private lenders, funds and banks behind the buy and the rehab.

For every renovated 2 to 4 unit flip in data/comps.json, the first mortgage recorded while the flipper owned it was read
from the Cook County Clerk's recordings (borrower, lender, amount). Counted by lender, that is who funds flips in
Chicago now, how big their loans run against the price paid, and where: a list for raising money, or for comparing terms.
A loan made by the seller to the buyer (seller financing) is marked.

    python3 scripts/lenders.py                       # private lenders and funds, most loans first
    python3 scripts/lenders.py --kind all            # banks and credit unions too
    python3 scripts/lenders.py --zip 60624,60644     # only flips in these ZIP codes
    python3 scripts/lenders.py --name "kiavi"        # one lender, loan by loan
    python3 scripts/lenders.py --json out.json       # everything, for a page or a spreadsheet
    python3 scripts/lenders.py --import-clerk RAW.json [RAW2.json ...]   # rebuild data/lenders-clerk.json

The Clerk's site is read once, outside this script, and saved in data/lenders-clerk.json (how: references/deal-sources.md
section 7). Only organization names are kept: a person who lends, or borrows, is kept as a kind, never a name. No owners of
companies or phone numbers are looked up. Reads only datacatalog.cookcountyil.gov (for --import-clerk). Python standard library only.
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

FILE = HERE.parent / 'data' / 'lenders-clerk.json'
MERS = 'MORTGAGE ELECTRONIC'
IRA = re.compile(r'\bF\s?/?\s?B\s?/?\s?O\b|\bIRA\b|CUSTODIAN|\bCUST\b|FOR THE BENEFIT|\bROTH\b|EQUITY TRUST|NUVIEW|ENTRUST|MAINSTAR|'
                 r'MILLENNIUM TRUST|PROVIDENT TRUST|STRATA TRUST|KINGDOM TRUST|DIRECTED TRUST|ADVANTA|MIDLAND TRUST|SELF.?DIRECTED')
BANK = re.compile(r'\bBANK\b|\bBK\b|CREDIT UNION|\bCR UN|SAVINGS|\bSVGS\b|NATIONAL ASS|NATL ASS|\bN\s?A$|\bFSB\b|BANCORP|TRUST CO\b|TRUST COMPANY')


def lender_kind(name):
    return 'bank' if BANK.search(' '.join((name or '').upper().split())) else 'private'


def import_clerk(raws, out=FILE):
    """Raw rows read from the Clerk's site ({pin: {buy, loan: {no, rec, amount, grantors, grantees}}}) -> names of organizations only."""
    R = {}
    for p in raws:
        R.update(json.loads(Path(p).read_text()))
    pins = sorted(R)
    sales = defaultdict(list)
    for r in deal.by_pins(taxdeeds.SALES, pins, 'pin,sale_date,seller_name,buyer_name'):
        sales[r['pin']].append(r)
    rows, read = [], 0
    for pin, r in sorted(R.items()):
        read += 1
        l = r.get('loan')
        if not l:
            continue
        seller = next((s.get('seller_name') for s in sales.get(pin, []) if (s.get('sale_date') or '')[:10] == r['buy']), None)
        lends = []
        if any(IRA.search(' '.join(g.upper().split())) for g in l.get('grantees') or []):
            lends.append(dict(name=None, kind='retirement', seller=False))   # a person's retirement account: a person, never named
        for g in ([] if lends else l.get('grantees') or []):
            if MERS in g.upper():
                continue
            k = taxdeeds.kind(g)
            lends.append(dict(name=taxdeeds.shown(g) if k == 'organization' else None, kind=k,
                              seller=bool(seller) and taxdeeds.key(g) == taxdeeds.key(seller)))
        if not lends:
            continue
        rows.append(dict(pin=pin, doc=l['no'], rec=l['rec'], amount=l.get('amount'),
                         borrower=taxdeeds.kind((l.get('grantors') or [''])[0]),
                         mers=any(MERS in g.upper() for g in l.get('grantees') or []), lenders=lends))
    D = dict(source='crs.cookcountyclerkil.gov: each flip\'s parcel page, then the first MORTGAGE recorded from the purchase '
                    'to the resale (or a year after the purchase)', parcels=read, loans=rows)
    out.write_text(json.dumps(D, indent=1))
    leak = [x['name'] for r in rows for x in r['lenders'] if x['name'] and (taxdeeds.kind(x['name']) != 'organization' or IRA.search(x['name']))]
    assert not leak, leak
    return D


def build(zips=None, kinds=('private',)):
    D = json.loads(FILE.read_text())
    C = deal.load('comps.json')
    F = {f['pin']: f for f in C['flips']}
    co, counts = {}, Counter()
    for r in D['loans']:
        f = F.get(r['pin'])
        if not f or (zips and f.get('zip') not in zips):
            continue
        if r['borrower'] == 'person' and r['mers']:
            counts['home loan to a person'] += 1      # a home buyer's mortgage, not an investor loan
            continue
        x = r['lenders'][0]
        if x['seller']:
            counts['seller financed'] += 1
        if x['kind'] != 'organization':
            counts[{'person': 'a person', 'retirement': 'a retirement account', 'land trust': 'a land trust',
                    'government': 'a public body'}.get(x['kind'], 'not recorded')] += 1
            continue
        k = lender_kind(x['name'])
        counts[k] += 1
        if 'all' not in kinds and k not in kinds:
            continue
        key = taxdeeds.key(x['name'])
        c = co.setdefault(key, dict(names=Counter(), kind=k, loans=[]))
        c['names'][x['name']] += 1
        c['loans'].append(dict(pin=r['pin'], address=C['addr'].get(r['pin'], ''), area=(f.get('ca') or '').title(), zip=f.get('zip'),
                               units=f.get('units'), bought=f['buy_date'], buy_price=f['buy_price'], sold=f['date'], price=f['price'],
                               rec=r['rec'], amount=r['amount'], seller=x['seller'], borrower=r['borrower']))
    to = taxdeeds.merge_keys(list(co))
    merged = {}
    for k, c in co.items():
        m = merged.setdefault(to.get(k, k), dict(names=Counter(), kind=c['kind'], loans=[]))
        m['names'].update(c['names']); m['loans'] += c['loans']
    out = []
    for c in merged.values():
        ls = sorted(c['loans'], key=lambda l: l['rec'], reverse=True)
        ratio = [l['amount'] / l['buy_price'] for l in ls if l['amount'] and l['buy_price']]
        nm = re.sub(r'\s*-?\s*\bSERIES\b\s*[\w-]*', '', c['names'].most_common(1)[0][0]).strip(' -')   # one series LLC is one lender
        out.append(dict(name=nm, kind=c['kind'], loans=len(ls), last=ls[0]['rec'],
                        amount_med=statistics.median([l['amount'] for l in ls if l['amount']]) if any(l['amount'] for l in ls) else None,
                        ratio_med=round(statistics.median(ratio), 2) if ratio else None,
                        areas=[a for a, _ in Counter(l['area'] for l in ls).most_common()], properties=ls))
    out.sort(key=lambda c: (-c['loans'], ''.join(chr(255 - ord(ch)) for ch in c['last'])))
    read = dict(flips=sum(1 for f in C['flips'] if f.get('reno') and (not zips or f.get('zip') in zips)), parcels=D['parcels'],
                with_loan=len(D['loans']), counts=dict(counts), lenders=len(out))
    return dict(read=read, lenders=out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--kind', default='private', help="private (default), bank, or all")
    ap.add_argument('--zip', help='only flips in these ZIP codes, comma separated')
    ap.add_argument('--name', help='one lender, loan by loan (part of its name)')
    ap.add_argument('--json', metavar='FILE', help='write everything to FILE (inside this folder)')
    ap.add_argument('--import-clerk', nargs='+', metavar='RAW.json', help='rebuild data/lenders-clerk.json from rows read from the Clerk\'s site')
    a = ap.parse_args()
    if a.import_clerk:
        D = import_clerk(a.import_clerk)
        print(f"{FILE.name}: {len(D['loans'])} loans on {D['parcels']} flips")
        return
    R = build({z.strip() for z in a.zip.split(',')} if a.zip else None, ('all',) if a.kind == 'all' else (a.kind,))
    r = R['read']
    if a.json:
        p = Path(a.json).resolve()
        if HERE.parent not in p.parents:
            sys.exit('--json must write inside this folder')
        p.write_text(json.dumps(R, indent=1))
    c = r['counts']
    print('# Lenders on Chicago flips')
    print(f"{r['parcels']} renovated 2 to 4 unit flips read at the County Clerk; {r['with_loan']} had a mortgage recorded while the flipper "
          f"owned them. Of those: {c.get('private', 0)} from private lenders, funds and mortgage companies, {c.get('bank', 0)} from banks and "
          f"credit unions, {c.get('a person', 0)} from a person and {c.get('a retirement account', 0)} from a person's retirement account "
          f"(counted, not named), {c.get('home loan to a person', 0)} were a home buyer's "
          f"mortgage (left out), and {c.get('seller financed', 0)} were made by the seller (seller financing).")
    print('')
    rows = R['lenders']
    if a.name:
        for x in [x for x in rows if a.name.upper() in x['name']]:
            print(f"## {x['name']} ({x['kind']}): {x['loans']} loans")
            for l in x['properties']:
                print(f"- {l['address']} ({l['area']}): bought {l['bought']} ${l['buy_price']:,}; loan recorded {l['rec']}"
                      f"{' $' + format(round(l['amount']), ',') if l['amount'] else ''}{' (the seller)' if l['seller'] else ''}; resold {l['sold']} ${l['price']:,}")
        return
    print('| Lender | Kind | Loans | Last loan | Loan (middle) | Loan / price paid (middle) | Where |')
    print('|---|---|---:|---|---:|---:|---|')
    for x in rows[:60]:
        print(f"| {x['name']} | {x['kind']} | {x['loans']} | {x['last']} | {'$' + format(round(x['amount_med']), ',') if x['amount_med'] else ''} | "
              f"{str(round(x['ratio_med'] * 100)) + '%' if x['ratio_med'] else ''} | {', '.join(x['areas'][:3])} |")
    print('')
    print('Who runs a company: https://apps.ilsos.gov/businessentitysearch/ . Source: Cook County Clerk recordings (data/lenders-clerk.json) '
          'and the renovated flips in data/comps.json.')


if __name__ == '__main__':
    main()
