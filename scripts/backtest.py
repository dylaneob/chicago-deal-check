#!/usr/bin/env python3
"""How good is the worth-after-rehab number? Python 3.9+, standard library only.

For every renovated flip in data/comps.json, hide that building, predict its resale price from the
other sales with the same rule deal.py uses, and compare with what it really sold for.

  python3 scripts/backtest.py            print the table
  python3 scripts/backtest.py --write    also store the results in data/comps.json (meta.backtest)
"""
import json, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deal


def bands(method='blend'):
    """The lean by resale-price quarter: does the method run low on expensive buildings?"""
    C = deal.load('comps.json')
    rows = []
    for f in C['flips']:
        if not f.get('reno', True):
            continue
        e = deal.estimate_arv(f['units'], f['lat'], f['lon'], f['ca'], excl_pin=f['pin'], method=method)
        if e['arv']:
            rows.append((f['price'], (e['arv'] - f['price']) / f['price']))
    rows.sort()
    q = len(rows) // 4
    out = []
    for i, name in enumerate(('cheapest quarter', 'second quarter', 'third quarter', 'most expensive quarter')):
        part = rows[i * q:(i + 1) * q] if i < 3 else rows[3 * q:]
        out.append(dict(band=name, lo=part[0][0], hi=part[-1][0], n=len(part),
                        med_abs=round(st.median(abs(x) for _, x in part) * 100, 1), bias=round(st.median(x for _, x in part) * 100, 1)))
    return out


def run(method):
    C = deal.load('comps.json')
    E = []
    for f in C['flips']:
        if not f.get('reno', True):   # wholesale flips are not a test of renovated value
            continue
        e = deal.estimate_arv(f['units'], f['lat'], f['lon'], f['ca'], excl_pin=f['pin'], method=method)
        if e['arv']:
            E.append((e['arv'] - f['price']) / f['price'])
    ae = [abs(x) for x in E]
    return dict(method=method, n=len(E), n_flips=len(C['flips']), n_reno=sum(f.get('reno', True) for f in C['flips']), med_abs=round(st.median(ae) * 100, 1),
                in15=round(sum(a <= .15 for a in ae) / len(ae) * 100), in25=round(sum(a <= .25 for a in ae) / len(ae) * 100),
                bias=round(st.median(E) * 100, 1))


if __name__ == '__main__':
    res = {m: run(m) for m in ('blend', 'mile', 'area')}
    print(f"{'method':8s} {'tested':>7s} {'typical miss':>13s} {'within 15%':>11s} {'within 25%':>11s} {'lean':>7s}")
    for m, r in res.items():
        print(f"{m:8s} {r['n']:7d} {r['med_abs']:12.1f}% {r['in15']:10d}% {r['in25']:10d}% {r['bias']:+6.1f}%")
    print('lean: + means the method guessed high, - means low (middle flip)')
    by_band = {m: bands(m) for m in ('blend', 'area')}
    for m, rows in by_band.items():
        print(f'\n{m}, by what the building really resold for:')
        for b in rows:
            print(f"  {b['band']:24s} ${b['lo']:>9,.0f} to ${b['hi']:>9,.0f}  {b['n']:4d} flips  typical miss {b['med_abs']:5.1f}%  lean {b['bias']:+6.1f}%")
    if '--write' in sys.argv:
        p = deal.DATA / 'comps.json'
        C = json.loads(p.read_text())
        C['meta']['backtest'] = res
        C['meta']['backtest_bands'] = by_band
        p.write_text(json.dumps(C, separators=(',', ':')))
        print('stored in data/comps.json')
