#!/usr/bin/env python3
"""Rebuild data/comps.json from Cook County open data. Python 3.9+, standard library only, no API key.
Takes about 5 minutes. Run it every month or two so the sales stay current.

  python3 scripts/refresh_data.py                 # last 24 months of sales, flips bought up to 30 months before that
  python3 scripts/refresh_data.py --cut 2024-12-01 --history 2022-06-01

What it does
  1. Pulls every recorded sale of a class 2-11 building (2-6 unit apartment building) in the City of Chicago
     townships (codes 70-77) from the Assessor's parcel sales file. Buyer and seller names are NOT downloaded.
  2. Adds unit count and building size (Assessor residential characteristics) and community area, ZIP,
     latitude and longitude (Assessor parcel universe).
  3. Keeps "market" sales: warranty or trustee deeds, no special warranty deeds, not flagged by the Assessor, one parcel,
     $50,000 and up, 2-4 units, sold on or after --cut.
  4. Finds flips: the same parcel bought and then resold 90-730 days later for at least 1.35x and $60,000 more,
     where the resale is a market sale. A flip that resold in the bottom quarter of its area's prices is
     marked as a wholesale flip, not a renovation, and is left out of the worth estimate.
  5. Looks up street addresses, runs the backtest, writes data/comps.json.
Then run: python3 scripts/build_page.py
"""
import argparse, collections, datetime as dt, json, statistics as st, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COOK = 'https://datacatalog.cookcountyil.gov/resource/'
UA = {'User-Agent': 'chicago-deal-check/1.0'}
UNITWORD = {'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5, 'Six': 6}
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def q(ds, where, select=None, order=None, limit=50000, offset=0):
    p = {'$where': where, '$limit': str(limit), '$offset': str(offset)}
    if select:
        p['$select'] = select
    if order:
        p['$order'] = order
    url = COOK + ds + '.json?' + urllib.parse.urlencode(p)
    err = None
    for _ in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120))
        except Exception as e:  # the portal drops a request now and then
            err = e
            time.sleep(3)
    raise err


def month_start(d, back):
    y, m = d.year, d.month - back
    while m <= 0:
        y, m = y - 1, m + 12
    return dt.date(y, m, 1)


def nice(d):
    return f'{MONTHS[d.month - 1]} {d.day} {d.year}'


def main():
    ap = argparse.ArgumentParser()
    today = dt.date.today()
    ap.add_argument('--cut', help='first sale date counted as a comp (default: 24 months back)')
    ap.add_argument('--history', help='first sale date pulled, to catch flip purchases (default: 30 months before --cut)')
    a = ap.parse_args()
    cut = dt.date.fromisoformat(a.cut) if a.cut else month_start(today, 24)
    hist = dt.date.fromisoformat(a.history) if a.history else month_start(cut, 30)
    print('comps from', cut, '| sales pulled from', hist, flush=True)

    # 1. sales (no names)
    sel = ('pin,class,township_code,sale_date,sale_price,deed_type,mydec_deed_type,is_multisale,num_parcels_sale,'
           'sale_filter_same_sale_within_365,sale_filter_less_than_10k,sale_filter_deed_type')
    where = ("class='211' AND township_code in('70','71','72','73','74','75','76','77') "
             f"AND sale_date>='{hist.isoformat()}T00:00:00'")
    sales, off = [], 0
    while True:
        part = q('wvhk-k5uv', where, select=sel, order='sale_date,pin', offset=off)
        sales += part
        off += len(part)
        if len(part) < 50000:
            break
    seen, S = set(), []
    for s in sales:
        k = (s['pin'], s['sale_date'], s['sale_price'])
        if k not in seen:
            seen.add(k)
            S.append(s)
    print('sales', len(S), flush=True)

    # 2. building facts for parcels with a sale since the cut
    pins = sorted({s['pin'] for s in S if dt.date.fromisoformat(s['sale_date'][:10]) >= cut})
    chars, uni = {}, {}
    for i in range(0, len(pins), 250):
        inl = ','.join(f"'{p}'" for p in pins[i:i + 250])
        for r in q('x54s-btds', f'pin in({inl}) AND year>={today.year - 3}',
                   select='pin,year,char_apts,char_bldg_sf,char_yrblt,char_beds'):
            if r['pin'] not in chars or float(r['year']) > float(chars[r['pin']]['year']):
                chars[r['pin']] = r
        for r in q('pabr-t5kh', f'pin in({inl})', select='pin,zip_code,chicago_community_area_name,lat,lon,year'):
            if r['pin'] not in uni or str(r.get('year', '')) >= str(uni[r['pin']].get('year', '')):
                uni[r['pin']] = r
        print(' building facts', min(i + 250, len(pins)), '/', len(pins), flush=True)

    # 3. rows, market sales
    def fl(x):
        try:
            return float(x)
        except (TypeError, ValueError):
            return None
    rows = []
    for s in S:
        c, u = chars.get(s['pin'], {}), uni.get(s['pin'], {})
        rows.append(dict(
            pin=s['pin'], date=s['sale_date'][:10], price=float(s['sale_price']),
            deed=s.get('mydec_deed_type') or s.get('deed_type'), dt=s.get('deed_type'),
            clean=(not s.get('sale_filter_same_sale_within_365') and not s.get('sale_filter_less_than_10k')
                   and not s.get('sale_filter_deed_type') and not s.get('is_multisale')
                   and float(s.get('num_parcels_sale') or 1) == 1),
            units=UNITWORD.get(c.get('char_apts')), sf=fl(c.get('char_bldg_sf')),
            yb=int(fl(c.get('char_yrblt'))) if fl(c.get('char_yrblt')) else None,
            ca=u.get('chicago_community_area_name'), zip=u.get('zip_code'),
            lat=round(fl(u.get('lat')), 5) if fl(u.get('lat')) else None, lon=round(fl(u.get('lon')), 5) if fl(u.get('lon')) else None))
    D = dt.date.fromisoformat

    def is_market(r):
        return (D(r['date']) >= cut and r['clean'] and r['dt'] in ('Warranty', 'Trustee')
                and r['deed'] != 'Special Warranty Deed' and r['price'] >= 50000 and r['units'] in (2, 3, 4)
                and r['ca'] and r['lat'] is not None)
    for r in rows:
        r['market'] = is_market(r)
    keep = ('pin', 'date', 'price', 'units', 'sf', 'yb', 'ca', 'zip', 'lat', 'lon')
    market = [{k: r[k] for k in keep} for r in rows if r['market']]

    # 4. flips
    bypin = collections.defaultdict(list)
    for r in rows:
        bypin[r['pin']].append(r)
    flips = []
    for L in bypin.values():
        L.sort(key=lambda r: r['date'])
        for b, s in zip(L, L[1:]):
            days = (D(s['date']) - D(b['date'])).days
            if (s['market'] and 90 <= days <= 730 and b['price'] >= 10000 and s['price'] >= 1.35 * b['price']
                    and s['price'] - b['price'] >= 60000):
                f = {k: s[k] for k in keep}
                f.update(buy_date=b['date'], buy_price=b['price'], buy_deed=b['deed'], days=days)
                flips.append(f)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import deal
    n_reno = deal.flag_renovated(market, flips)
    print('market sales', len(market), 'flips', len(flips), 'of which renovated', n_reno, flush=True)

    # 5. addresses
    need = sorted({r['pin'] for r in market} | {f['pin'] for f in flips})
    addr = {}
    for i in range(0, len(need), 250):
        inl = ','.join(f"'{p}'" for p in need[i:i + 250])
        for r in q('78yw-iddh', f'pin in({inl})', select='pin,cmpaddabrv'):
            if r.get('cmpaddabrv'):
                addr.setdefault(r['pin'], r['cmpaddabrv'])
    print('addresses', len(addr), flush=True)

    zipca = collections.defaultdict(collections.Counter)
    for r in market:
        if r['zip']:
            zipca[r['zip']][r['ca']] += 1
    DIS = ('Special Warranty Deed', 'Judicial Sale', "Sheriff's Deed", 'Tax Deed', 'Deed in lieu of Foreclosure', "Judge's Deed")
    mix = collections.Counter(r['deed'] for r in rows)
    last = max(D(r['date']) for r in market)
    meta = dict(
        built=today.isoformat(), cut=cut.isoformat(), history=hist.isoformat(),
        window=f'{nice(cut)} to {nice(last)}', history_label=f'{MONTHS[hist.month - 1]} {hist.year}',
        n_market=len(market), n_flips=len(flips), n_reno=n_reno, n_sales_all=len(rows), deedmix=mix.most_common(),
        n_bank=mix.get('Special Warranty Deed', 0), n_auction=mix.get('Judicial Sale', 0), n_taxdeed=mix.get('Tax Deed', 0),
        n_flip_bank=sum(f['buy_deed'] == 'Special Warranty Deed' for f in flips),
        n_flip_auction=sum(f['buy_deed'] == 'Judicial Sale' for f in flips),
        n_flip_distressed=sum(f['buy_deed'] in DIS for f in flips),
        flip_med_buy=round(st.median(f['buy_price'] for f in flips)),
        flip_med_sell=round(st.median(f['price'] for f in flips)),
        flip_med_days=round(st.median(f['days'] for f in flips)))
    out = dict(meta=meta, zip={z: ' '.join(w.capitalize() for w in c.most_common(1)[0][0].split()) for z, c in zipca.items()},
               addr=addr, market=market, flips=flips)
    (ROOT / 'data').mkdir(exist_ok=True)
    (ROOT / 'data' / 'comps.json').write_text(json.dumps(out, separators=(',', ':')))
    print('wrote data/comps.json', (ROOT / 'data' / 'comps.json').stat().st_size, 'bytes')

    import backtest
    out['meta']['backtest'] = {m: backtest.run(m) for m in ('blend', 'mile', 'area')}
    (ROOT / 'data' / 'comps.json').write_text(json.dumps(out, separators=(',', ':')))
    print('backtest', out['meta']['backtest']['blend'])


if __name__ == '__main__':
    main()
