#!/usr/bin/env python3
"""How good is the worth-after-rehab number? Python 3.9+, standard library only.

Two tests on the renovated flips in data/comps.json, both comparing a prediction with the real resale price.

1. Held-out test (the honest one). Flips resold on or after HOLDOUT_CUT are the test set. Each one is
   predicted from sales recorded BEFORE its own resale date only, so no prediction sees the future, and the
   price trend is measured on sales before the cut only. The size step was tuned on flips resold before
   the cut and never on these. It scores the old rule ("before": unit count only) and the current rule
   ("after": plus the price trend and the partial size step) on the same flips.
2. Leave-one-out (kept so old and new reports can be compared). Hide each flip, predict it from all the
   other sales, earlier or later.

  python3 scripts/backtest.py            print the tables
  python3 scripts/backtest.py --write    also store the results in data/comps.json (meta.backtest)
  python3 scripts/backtest.py --experiments   also score the rules that were tried and not kept
"""
import json, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deal

HOLDOUT_CUT = '2026-03-01'   # the size step was tuned only on flips resold before this date. Do not move it back.
NAMES = ('cheapest quarter', 'second quarter', 'third quarter', 'most expensive quarter')


def _flips():
    return [f for f in deal.load('comps.json')['flips'] if f.get('reno', True)]   # wholesale flips are not a test of renovated value


def _score(pairs):
    """pairs = [(real price, predicted)]. Typical miss, share within 15% and 25%, lean, and the same by price quarter."""
    E = sorted((p, (v - p) / p) for p, v in pairs)
    ae = [abs(x) for _, x in E]
    q = len(E) // 4
    bands = []
    for i, name in enumerate(NAMES):
        part = E[i * q:(i + 1) * q] if i < 3 else E[3 * q:]
        bands.append(dict(band=name, lo=part[0][0], hi=part[-1][0], n=len(part),
                          med_abs=round(st.median(abs(x) for _, x in part) * 100, 1), bias=round(st.median(x for _, x in part) * 100, 1)))
    return dict(n=len(E), med_abs=round(st.median(ae) * 100, 1), mean_abs=round(st.mean(ae) * 100, 1),
                in15=round(sum(a <= .15 for a in ae) / len(ae) * 100), in25=round(sum(a <= .25 for a in ae) / len(ae) * 100),
                bias=round(st.median(x for _, x in E) * 100, 1)), bands


def run(method, plain=False):
    """Leave-one-out over every renovated flip. plain=True scores the old rule (unit count only)."""
    C = deal.load('comps.json')
    pairs = []
    for f in _flips():
        e = deal.estimate_arv(f['units'], f['lat'], f['lon'], f['ca'], excl_pin=f['pin'], method=method, sf=f.get('sf'), asof=f['date'])
        v = e['arv_plain'] if plain else e['arv']
        if v:
            pairs.append((f['price'], v))
    r, bands = _score(pairs)
    r.update(method=method, n_flips=len(C['flips']), n_reno=sum(f.get('reno', True) for f in C['flips']), bands=bands)
    return r


def bands(method='blend'):
    return run(method)['bands']


def holdout(cut=HOLDOUT_CUT, method='blend'):
    """Flips resold on or after `cut`, each predicted from sales recorded before its own resale."""
    from refresh_data import growth
    C = deal.load('comps.json')
    g = growth(C['market'], before=cut)
    deal.TUNE['growth'] = g
    try:
        before, after = [], []
        test = [f for f in _flips() if f['date'] >= cut]
        for f in test:
            e = deal.estimate_arv(f['units'], f['lat'], f['lon'], f['ca'], excl_pin=f['pin'], method=method, sf=f.get('sf'),
                                  asof=f['date'], before=f['date'])
            if e['arv'] and e['arv_plain']:
                before.append((f['price'], e['arv_plain']))
                after.append((f['price'], e['arv']))
    finally:
        deal.TUNE.pop('growth', None)
    b, bb = _score(before)
    a, ab = _score(after)
    return dict(cut=cut, n_test=len(test), growth_before_cut=g, size_beta=deal.load('facts.json')['DEF'].get('size_beta', 0),
                before=b, after=a, bands_before=bb, bands=ab)


def experiments(cut=HOLDOUT_CUT, train_from='2025-06-01'):
    """Rules that were tried, scored the same way on the tuning flips (resold before the cut) and the held-out
    flips (resold after), so the 'tested and not kept' claims in references/method.md can be re-run."""
    from refresh_data import growth
    g = growth(deal.load('comps.json')['market'], before=cut)
    flips = _flips()
    sets = (('tuning', [f for f in flips if train_from <= f['date'] < cut]), ('held-out', [f for f in flips if f['date'] >= cut]))
    orig, cur = deal.nearby, {}

    def era_nearby(*a, **k):       # only comps from the subject's era (built before or after 2005), when enough exist
        s, f = orig(*a, **k)
        new = (cur.get('yb') or 0) >= 2005
        s2 = [x for x in s if ((x.get('yb') or 0) >= 2005) == new]
        f2 = [x for x in f if ((x.get('yb') or 0) >= 2005) == new]
        return (s2 if len(s2) >= 5 else s), (f2 if len(f2) >= 3 else f)
    rules = (('unit count only (old rule)', 0, 0, False), ('+ price trend', 0, g, False), ('+ size step 0.25', .25, 0, False),
             ('+ trend + size step 0.25 (kept)', .25, g, False), ('+ trend + full price per sq ft (size step 1.0)', 1, g, False),
             ('+ trend + size step 0.25 + same-era comps only', .25, g, True),
             ('+ trend + size 0.25 + --drop-comps newer (all)', .25, g, 'drop'))
    out = []
    try:
        for name, beta, gg, era in rules:
            deal.TUNE.update(size_beta=beta, growth=gg)
            deal.nearby = era_nearby if era is True else orig
            row = dict(rule=name)
            for label, fl in sets:
                pairs = []
                for f in fl:
                    cur['yb'] = f.get('yb')
                    e = deal.estimate_arv(f['units'], f['lat'], f['lon'], f['ca'], excl_pin=f['pin'], sf=f.get('sf'), asof=f['date'], before=f['date'],
                                          drop=deal.make_drop('newer', f.get('yb')) if era == 'drop' else None)
                    if e['arv']:
                        pairs.append((f['price'], e['arv']))
                row[label] = _score(pairs)[0]
            out.append(row)
    finally:
        deal.TUNE.clear()
        deal.nearby = orig
    return out


SPLIT = 0.20   # the 1-mile and community-area numbers differ by this share of their average, or more


def split(gap=SPLIT):
    """Leave-one-out over every renovated flip: how the worth number does when the 1-mile number and the community-area
    number disagree by `gap` or more, against when they agree. Added Dec 12, 2026 after 4452 S Shields Ave (Fuller Park):
    1 mile said about $490,000, the community area (11 sales) about $316,000, the appraisal $480,000."""
    agree, apart, mile, area = [], [], [], []
    for f in _flips():
        e = deal.estimate_arv(f['units'], f['lat'], f['lon'], f['ca'], excl_pin=f['pin'], method='blend', sf=f.get('sf'), asof=f['date'])
        m, a = (e.get('mile') or {}).get('value'), (e.get('area') or {}).get('value')
        if not (e['arv'] and m and a):
            continue
        if abs(m - a) / ((m + a) / 2) >= gap:
            apart.append((f['price'], e['arv']))
            mile.append((f['price'], m))
            area.append((f['price'], a))
        else:
            agree.append((f['price'], e['arv']))
    if len(apart) < 8:
        return None
    return dict(gap=gap, agree=_score(agree)[0], apart=_score(apart)[0], apart_mile=_score(mile)[0], apart_area=_score(area)[0])


def store():
    res = {m: run(m) for m in ('blend', 'mile', 'area')}
    res['split'] = split()
    res['plain'] = run('blend', plain=True)
    res['holdout'] = holdout()
    res['holdout_area'] = holdout(method='area')
    res['experiments'] = experiments()
    p = deal.DATA / 'comps.json'
    C = json.loads(p.read_text())
    C['meta']['backtest'] = res
    C['meta']['backtest_bands'] = {m: res[m]['bands'] for m in ('blend', 'area')}
    p.write_text(json.dumps(C, separators=(',', ':')))
    deal._cache.pop('comps.json', None)
    return res


def _row(name, r):
    return f"{name:38s} {r['n']:5d} {r['med_abs']:12.1f}% {r['in15']:10d}% {r['in25']:10d}% {r['bias']:+6.1f}%"


if __name__ == '__main__':
    head = f"{'':38s} {'flips':>5s} {'typical miss':>13s} {'within 15%':>11s} {'within 25%':>11s} {'lean':>7s}"
    h = holdout()
    print(f"HELD-OUT TEST: flips resold on or after {h['cut']}, predicted from earlier sales only")
    print(f"(price trend measured before the cut: {h['growth_before_cut']}% a year; size step: {h['size_beta']})")
    print(head)
    print(_row('before: unit count only', h['before']))
    print(_row('after: + price trend + size step', h['after']))
    for label, rows in (('before', h['bands_before']), ('after', h['bands'])):
        print(f'  {label}, by what the building really resold for:')
        for b in rows:
            print(f"    {b['band']:24s} ${b['lo']:>9,.0f} to ${b['hi']:>9,.0f}  {b['n']:4d} flips  typical miss {b['med_abs']:5.1f}%  lean {b['bias']:+6.1f}%")
    print('\nLEAVE-ONE-OUT: every renovated flip, predicted from all the other sales')
    print(head)
    print(_row('old rule (unit count only), blend', run('blend', plain=True)))
    res = {m: run(m) for m in ('blend', 'mile', 'area')}
    for m, r in res.items():
        print(_row('current rule, ' + m, r))
    print('lean: + means the method guessed high, - means low (middle flip)')
    for m in ('blend', 'area'):
        print(f'\ncurrent rule, {m}, by what the building really resold for:')
        for b in res[m]['bands']:
            print(f"  {b['band']:24s} ${b['lo']:>9,.0f} to ${b['hi']:>9,.0f}  {b['n']:4d} flips  typical miss {b['med_abs']:5.1f}%  lean {b['bias']:+6.1f}%")
    if '--experiments' in sys.argv:
        print(f'\nRULES TRIED (each flip predicted from earlier sales only; trend measured before {HOLDOUT_CUT})')
        print(f"{'':50s} {'tuning flips':>22s} {'held-out flips':>34s}")
        for r in experiments():
            a, b = r['tuning'], r['held-out']
            print(f"{r['rule']:50s} {a['n']:4d} miss {a['med_abs']:5.1f}%   {b['n']:4d} miss {b['med_abs']:5.1f}%  in15 {b['in15']}%  in25 {b['in25']}%  lean {b['bias']:+.1f}%")
    if '--write' in sys.argv:
        store()
        print('stored in data/comps.json')
