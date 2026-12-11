#!/usr/bin/env python3
"""Measurements behind three defaults in data/facts.json. Python 3.9+, standard library only.
Reads the Cook County and City of Chicago open-data portals, writes data/studies.json and copies the three
results into data/facts.json (DEF.assess_ratio, DEF.flip_ratio, DEF.fp_ratio).

  python3 scripts/studies.py tax            assessment level after a citywide reassessment, and how slowly a
                                            renovated flip's assessment catches up with its resale price
  python3 scripts/studies.py footprints N   share of (roof outline x stories) the county counts as living area,
                                            on N renovated flips (default 120; the city portal is slow, ~5 s each)
  python3 scripts/studies.py rehab          what owners reported for interior renovation permits on 2 and 3 unit buildings
                                            (one city query): a public yardstick for a whole-building rehab total
  python3 scripts/studies.py stories        does the worth number lean by the county's story count? Every renovated flip
                                            is estimated from the sales recorded before it and compared with its real resale
"""
import json, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deal

OUT = deal.DATA / 'studies.json'
CITY_TOWNSHIPS = "('70','71','72','73','74','75','76','77')"   # the eight townships inside the City of Chicago


def _save(key, val):
    S = json.loads(OUT.read_text()) if OUT.exists() else {}
    S[key] = val
    OUT.write_text(json.dumps(S, indent=1))
    p = deal.DATA / 'facts.json'
    F = json.loads(p.read_text())
    if key == 'tax':
        F['DEF']['assess_ratio'] = val['sold_2023_assessed_2024']['board_tot']['med']
        F['DEF']['flip_ratio'] = round(val['flips_assessed_vs_resale']['2026']['med'], 2)
    if key == 'footprints':
        F['DEF']['fp_ratio'] = {k: val[k] for k in ('n', 'p10', 'med', 'p90')}
    if key == 'stories':
        F['DEF']['story_lean'] = val['groups']
    if key == 'rehab':
        F['DEF']['rehab_permits'] = {k: val[k] for k in ('n', 'since', 'p10', 'p25', 'med', 'p75', 'p90')}
    p.write_text(json.dumps(F, indent=1, ensure_ascii=False))


def _values(pins):
    """Assessed values 2023-2026 for a list of PINs: {pin: {year: row}}."""
    A = {}
    for i in range(0, len(pins), 250):
        inl = ','.join(f"'{p}'" for p in pins[i:i + 250])
        for r in deal.soda(deal.COOK, 'uzyt-m557', f"pin in({inl}) AND year in('2023','2024','2025','2026')",
                           select='pin,year,mailed_tot,certified_tot,board_tot', limit=5000):
            A.setdefault(r['pin'], {})[r['year'][:4]] = r
    return A


def _final(r):
    for k in ('board_tot', 'certified_tot', 'mailed_tot'):
        if r.get(k):
            return float(r[k])


def tax():
    # 1. Chicago two-flats (class 2-11) that sold at arm's length in 2023, against what the Assessor valued
    #    them at in the 2024 citywide reassessment: mailed, certified, and after the Board of Review.
    sel = ('pin,sale_date,sale_price,deed_type,mydec_deed_type,is_multisale,num_parcels_sale,'
           'sale_filter_same_sale_within_365,sale_filter_less_than_10k,sale_filter_deed_type')
    S = deal.soda(deal.COOK, 'wvhk-k5uv', f"class='211' AND township_code in{CITY_TOWNSHIPS} AND "
                  "sale_date between '2023-01-01T00:00:00' and '2023-12-31T23:59:59'", select=sel, limit=50000)
    S = [s for s in S if not s.get('sale_filter_same_sale_within_365') and not s.get('sale_filter_less_than_10k')
         and not s.get('sale_filter_deed_type') and not s.get('is_multisale') and float(s.get('num_parcels_sale') or 1) == 1
         and s.get('deed_type') in ('Warranty', 'Trustee') and s.get('mydec_deed_type') != 'Special Warranty Deed'
         and float(s['sale_price']) >= 50000]
    price = {s['pin']: float(s['sale_price']) for s in S}
    A = _values(sorted(price))

    def ratio(year, field):
        v = sorted(float(A[p][year][field]) * 10 / pr for p, pr in price.items()
                   if A.get(p, {}).get(year, {}).get(field) and float(A[p][year][field]) > 0)
        n = len(v)
        return dict(n=n, p25=round(v[n // 4], 3), med=round(st.median(v), 3), p75=round(v[3 * n // 4], 3))
    out = dict(n_sales_2023=len(price), sold_2023_assessed_2023=ratio('2023', 'certified_tot'),
               sold_2023_assessed_2024={f: ratio('2024', f) for f in ('mailed_tot', 'certified_tot', 'board_tot')})
    v = sorted((pr, _final(A[p]['2024']) * 10 / pr) for p, pr in price.items() if '2024' in A.get(p, {}) and _final(A[p]['2024']))
    n = len(v)
    out['assessed_2024_by_price_quarter'] = [dict(lo=round(v[i * n // 4][0]), hi=round(v[(i + 1) * n // 4 - 1][0]),
                                                  med=round(st.median(x for _, x in v[i * n // 4:(i + 1) * n // 4]), 3)) for i in range(4)]
    # 2. Renovated flips resold before 2026: assessed market value (AV x 10) against the resale price, year by year.
    F = [f for f in deal.load('comps.json')['flips'] if f.get('reno', True) and f['date'] < '2026-01-01']
    A2 = _values(sorted({f['pin'] for f in F}))
    out['flips_assessed_vs_resale'] = {}
    for y in ('2024', '2025', '2026'):
        r = [_final(A2[f['pin']][y]) * 10 / f['price'] for f in F if y in A2.get(f['pin'], {}) and _final(A2[f['pin']][y])]
        out['flips_assessed_vs_resale'][y] = dict(n=len(r), med=round(st.median(r), 3))
    ch = [_final(A2[f['pin']]['2026']) / _final(A2[f['pin']]['2024']) for f in F
          if '2026' in A2.get(f['pin'], {}) and '2024' in A2[f['pin']] and _final(A2[f['pin']]['2024']) and _final(A2[f['pin']]['2026'])]
    out['flips_2026_vs_2024_assessment'] = dict(n=len(ch), med=round(st.median(ch), 3), share_raised_over_10pct=round(sum(c > 1.1 for c in ch) / len(ch), 2))
    _save('tax', out)
    print(json.dumps(out, indent=1))


def footprints(n=120):
    F = sorted((f for f in deal.load('comps.json')['flips'] if f.get('reno', True) and f.get('sf')), key=lambda f: f['pin'])
    F = F[::max(1, len(F) // n)][:n]          # an even spread through the list, the same buildings every run
    addr = deal.load('comps.json')['addr']
    pins = [f['pin'] for f in F]
    story = {}
    for i in range(0, len(pins), 250):
        inl = ','.join(f"'{p}'" for p in pins[i:i + 250])
        for r in deal.soda(deal.COOK, 'x54s-btds', f"pin in({inl}) AND year>=2024", select='pin,year,char_type_resd', limit=5000):
            if r['pin'] not in story or float(r['year']) > float(story[r['pin']]['year']):
                story[r['pin']] = r
    v, miss = [], 0
    for j, f in enumerate(F):
        fp = deal.footprint(f['lat'], f['lon'], addr.get(f['pin']))
        k = deal.STORYWORD.get((story.get(f['pin']) or {}).get('char_type_resd'))
        if fp.get('area') and k:
            v.append(f['sf'] / (fp['area'] * k))
        else:
            miss += 1
        if j % 20 == 0:
            print(j, len(v), flush=True)
    v.sort()
    m = len(v)
    out = dict(n=m, no_match=miss, p10=round(v[m // 10], 2), p25=round(v[m // 4], 2), med=round(st.median(v), 2),
               p75=round(v[3 * m // 4], 2), p90=round(v[9 * m // 10], 2))
    _save('footprints', out)
    print(json.dumps(out))


def rehab(since=None):
    """Reported cost of City of Chicago renovation permits whose description says interior work on a 2 or 3 unit building.
    Owners report the figure themselves and it tends to run low, so it is a yardstick, not a price."""
    import datetime as dt, re
    since = since or f'{dt.date.today().year - 1}-01-01'
    rows = deal.soda(deal.CHI, 'ydr8-5enu',
                     f"issue_date>='{since}T00:00:00' AND reported_cost>20000 AND permit_type='PERMIT - RENOVATION/ALTERATION' "
                     "AND upper(work_description) like '%INTERIOR%'", select='reported_cost,work_description', limit=50000)
    units = re.compile(r'(?<![\d-])(2|3|TWO|THREE)[- ]?(DWELLING UNITS?|D\.U\.|DU\b|FLAT|UNITS?\b|UNIT RESIDEN)')
    skip = re.compile(r'NEW CONSTRUCTION|ERECT|ADDITION OF \d+ (STORY|STORIES)')
    v = sorted(float(r['reported_cost']) for r in rows
               if units.search((r.get('work_description') or '').upper()) and not skip.search((r.get('work_description') or '').upper())
               and float(r['reported_cost']) <= 1500000)
    pc = lambda q: round(v[int((len(v) - 1) * q)])
    out = dict(n=len(v), pulled=len(rows), since=since, p10=pc(.1), p25=pc(.25), med=round(st.median(v)), p75=pc(.75), p90=pc(.9))
    _save('rehab', out)
    print(json.dumps(out))


def stories():
    """Lean of the worth number by the county's story count, per unit count. Same test as the backtest: each renovated flip
    is estimated with only the sales recorded before its resale, then compared with what it really resold for."""
    F = [f for f in deal.load('comps.json')['flips'] if f.get('reno', True)]
    pins = sorted({f['pin'] for f in F})
    ch = {}
    for i in range(0, len(pins), 80):
        inl = ','.join(f"'{p}'" for p in pins[i:i + 80])
        for r in deal.soda(deal.COOK, 'x54s-btds', f"pin in({inl}) AND year >= '2024'",
                           select='pin,year,char_type_resd', limit=5000):
            if r['pin'] not in ch or r['year'] > ch[r['pin']]['year']:
                ch[r['pin']] = r
    G = {}
    for f in F:
        k = deal.STORYWORD.get((ch.get(f['pin']) or {}).get('char_type_resd'))
        if not k:
            continue
        e = deal.estimate_arv(f['units'], f['lat'], f['lon'], f['ca'], excl_pin=f['pin'], sf=f.get('sf'), asof=f['date'], before=f['date'])
        if not e.get('arv'):
            continue
        g = 'under2' if k < 2 else '2' if k == 2 else '3plus'
        G.setdefault(f"{f['units']}:{g}", []).append(e['arv'] / f['price'] - 1)
    out = dict(n=sum(len(v) for v in G.values()),
               groups={k: dict(n=len(v), lean=round(st.median(v) * 100, 1), miss=round(st.median([abs(x) for x in v]) * 100, 1))
                       for k, v in sorted(G.items())})
    _save('stories', out)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['tax']:
        tax()
    elif a[:1] == ['footprints']:
        footprints(int(a[1]) if len(a) > 1 else 120)
    elif a[:1] == ['stories']:
        stories()
    elif a[:1] == ['rehab']:
        rehab(a[1] if len(a) > 1 else None)
    else:
        print(__doc__)
