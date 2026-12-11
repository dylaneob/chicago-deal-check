#!/usr/bin/env python3
"""Build the web calculator: page/template.html + data/*.json -> docs/index.html. Standard library only.

  python3 scripts/build_page.py

docs/index.html is one self-contained file (all data inside it). Open it in a browser, or host it
anywhere (this repo serves it with GitHub Pages).
"""
import collections, html, json, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deal

ROOT = deal.ROOT
REPO = 'https://github.com/dylaneob/chicago-deal-check'
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
DISTRESSED = ('Special Warranty Deed', 'Judicial Sale', "Sheriff's Deed", 'Tax Deed', 'Deed in lieu of Foreclosure', "Judge's Deed")


def ym(s):
    return f'{MONTHS[int(s[5:7]) - 1]} {s[:4]}'


def bundle():
    """Per-area numbers the page needs, from data/comps.json."""
    C = deal.load('comps.json')
    A = C['addr']
    name = lambda pin: deal.title(A.get(pin, 'PIN ' + pin))
    rnd = lambda x: round(x) if x is not None else None
    G, F = collections.defaultdict(list), collections.defaultdict(list)
    for r in C['market']:
        G[(r['ca'], r['units'])].append(r)
    for f in C['flips']:
        if f.get('reno', True):   # wholesale flips are not renovated resales
            F[(f['ca'], f['units'])].append(f)
    ca = {}
    for area in sorted({r['ca'] for r in C['market']}):
        cell = {}
        for u in (2, 3, 4):
            g, f = G.get((area, u), []), F.get((area, u), [])
            if len(g) < 5:
                continue
            pr = [r['price'] for r in g]
            ps = [r['price'] / r['sf'] for r in g if r['sf'] and r['sf'] > 400]
            mid = deal.pct([r['sf'] for r in g if r['sf']], .5)
            arv, basis = deal.one_estimate(g, f, sf=mid, asof=C['meta']['built'])   # shown until the visitor types a size
            # every sale behind the number as [price moved to today's level, sq ft]: the page does the size step itself
            adj = [[round(deal.comp_value(r, None, C['meta']['built'])), r['sf']] for r in (f if basis == 'flips' else g)]
            top = deal.pct(pr, .75)
            cell[u] = dict(
                n=len(g), p25=rnd(deal.pct(pr, .25)), p50=rnd(deal.pct(pr, .5)), p75=rnd(top), p90=rnd(deal.pct(pr, .9)),
                psf50=rnd(deal.pct(ps, .5)), psf75=rnd(deal.pct(ps, .75)), sf50=rnd(deal.pct([r['sf'] for r in g if r['sf']], .5)),
                nf=len(f), fb50=rnd(st.median(x['buy_price'] for x in f)) if f else None,
                fs50=rnd(st.median(x['price'] for x in f)) if f else None, arv=round(arv, -3) if arv else None, basis=basis, adj=adj,
                flips=[[name(x['pin']), x['sf'], x['buy_date'], x['buy_price'], x['buy_deed'], x['date'], x['price']]
                       for x in sorted(f, key=lambda x: x['date'], reverse=True)[:6]],
                comps=[[name(r['pin']), r['sf'], r['date'], r['price']]
                       for r in sorted([r for r in g if r['price'] >= top], key=lambda r: r['date'], reverse=True)[:6]])
        if cell:
            ca[deal.title(area)] = cell
    feed = sorted([[deal.title(f['ca']), f['units'], name(f['pin']), f['buy_date'], round(f['buy_price']), f['buy_deed'],
                    f['date'], round(f['price']), f['days']] for f in C['flips'] if f['buy_deed'] in DISTRESSED],
                  key=lambda x: x[6], reverse=True)
    Z, LB = deal.load('rents_zillow.json'), deal.load('landbank.json')
    meta = dict(C['meta'])
    meta['cut_label'] = ym(meta['cut'])
    return dict(ca=ca, zip=C['zip'], meta=meta, feed=feed, zori=Z['areas'], zmonth=ym(Z['month'] + '-01'), lb=LB['buildings'])


def tokens(B):
    m = B['meta']
    k = lambda n: '$' + f'{round(n / 1000):,}K'
    import statistics as st
    fl = deal.load('comps.json')['flips']
    dist = [f['buy_price'] for f in fl if f['buy_deed'] in ('Special Warranty Deed', 'Judicial Sale')]
    rest = [f['buy_price'] for f in fl if f['buy_deed'] not in ('Special Warranty Deed', 'Judicial Sale')]
    return {
        'dist_buy': '$' + f'{round(st.median(dist), -2):,.0f}', 'other_buy': '$' + f'{round(st.median(rest), -2):,.0f}',
        'n_flips': f"{m['n_flips']:,}", 'n_market': f"{m['n_market']:,}", 'n_sales_all': f"{round(m['n_sales_all'], -2):,}",
        'history_label': m['history_label'], 'n_bank': f"{m['n_bank']:,}", 'n_auction': f"{m['n_auction']:,}",
        'n_taxdeed': str(m['n_taxdeed']), 'n_flip_distressed': str(m['n_flip_distressed']),
        'flip_buy': k(m['flip_med_buy']), 'flip_sell': k(m['flip_med_sell']),
        'flip_months': str(round(m['flip_med_days'] / 30.4)), 'n_lb': str(len(B['lb'])),
        'n_reno': f"{m['n_reno']:,}", 'n_tested': f"{m['backtest']['holdout']['after']['n']:,}", 'growth': f"{m['growth']:g}", 'window': m['window'],
    }


def fill(x, tok):
    if isinstance(x, str):
        for a, b in tok.items():
            x = x.replace('[[' + a + ']]', b)
        assert '[[' not in x, x
        return x
    if isinstance(x, list):
        return [fill(i, tok) for i in x]
    if isinstance(x, dict):
        return {a: fill(b, tok) for a, b in x.items()}
    return x


def md_links(x):
    """<a href="u">t</a> -> [t](u), drop other tags."""
    import re
    x = re.sub(r'<a href="([^"]+)">(.*?)</a>', r'[\2](\1)', x)
    return html.unescape(re.sub(r'<[^>]+>', '', x)).replace('|', '/')


def write_sources(F, B):
    """references/sources.md is generated from data/facts.json so the two never drift."""
    m = B['meta']
    L = ['# Sources', '',
         'Generated by `scripts/build_page.py` from `data/facts.json`. Edit the facts file, not this one.', '',
         f"Sales data: Cook County Assessor open data, {m['window']}, pulled {m['built']}: {m['n_market']:,} market sales and "
         f"{m['n_flips']:,} flips ({m['n_reno']:,} renovated) of Chicago 2-4 unit buildings.", '',
         '## Defaults', '', '| Input | Default | Where it comes from |', '|---|---|---|']
    L += [f'| {md_links(a)} | {md_links(b)} | {md_links(c)} |' for a, b, c in F['src']]
    L += ['', '## Open data sets used', '',
          '| What | Portal | Data set |', '|---|---|---|',
          '| Parcel sales | datacatalog.cookcountyil.gov | `wvhk-k5uv` |',
          '| Residential building characteristics (units, size, year built) | datacatalog.cookcountyil.gov | `x54s-btds` |',
          '| Parcel universe (community area, ZIP, map position) | datacatalog.cookcountyil.gov | `pabr-t5kh` |',
          '| Address points | datacatalog.cookcountyil.gov | `78yw-iddh` |',
          '| Assessed values | datacatalog.cookcountyil.gov | `uzyt-m557` |',
          '| Building violations | data.cityofchicago.org | `22u3-xenr` |',
          '| City hearing cases and the fine imposed in each (Department of Administrative Hearings) | data.cityofchicago.org | `6br9-quuz` |',
          '| Building Code Scofflaw List | data.cityofchicago.org | `crg5-4zyp` |',
          '| Chicago Historic Resources Survey, Orange and Red buildings | data.cityofchicago.org | `2u8t-236p` |',
          '| Parcel addresses: who the tax bill is mailed to, and where | datacatalog.cookcountyil.gov | `3723-97qp` |',
          '| Building permits (also the repair price list) | data.cityofchicago.org | `ydr8-5enu` |',
          '| Building footprints (roof outline, for the size cross-check) | data.cityofchicago.org | `syp8-uezg` |',
          '| Zoning districts | data.cityofchicago.org | `dj47-wfun` |',
          '', '## How tax sales and distressed sales work in Chicago', '']
    L += ['- ' + md_links(x) for x in F['how']]
    L += ['', '## Where the live lists are', '']
    L += ['- ' + md_links(x).replace('the table above', 'the Land Bank table on the web page (docs/index.html)') for x in F['live']]
    L += ['', '## Notes on rents', '', '- ' + F['DEF']['s8note'], '- ' + F['DEF']['mktnote'],
          f"- Zillow rent month: {B['zmonth']}. Chicago citywide: ${F['DEF']['zoriCity']:,}.", '']
    (ROOT / 'references' / 'sources.md').write_text('\n'.join(L))


def main():
    T = (ROOT / 'page' / 'template.html').read_text()
    B = bundle()
    F = fill(deal.load('facts.json'), tokens(B))
    m = B['meta']
    bt = m['backtest']['holdout_area']['after']   # the page works by community area; held-out flips only
    cut = m['backtest']['holdout_area']['cut']
    li = lambda items: ''.join(f'<li>{x}</li>' for x in items)
    src = ''.join(f'<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{c}</td></tr>' for a, b, c in F['src'])
    last = m['window'].split(' to ')[1].split()
    rep = {
        '__NMARKET__': f"{m['n_market']:,}", '__NFLIPS__': f"{m['n_flips']:,}", '__WINDOW__': m['window'],
        '__FLIPWIN__': f"resold {m['cut_label']}–{last[0]} {last[2]}", '__BTN__': f"{bt['n']:,}",
        '__BTMISS__': f"{bt['med_abs']:.0f}", '__BTCUT__': f"{MONTHS[int(cut[5:7]) - 1]} {cut[:4]}", '__GROWTH__': f"{m['growth']:g}", '__BT15__': str(bt['in15']), '__BT25__': str(bt['in25']),
        '__HOW__': li(F['how']), '__LIVE__': li(F['live']), '__SRC__': src, '__REPO_SHORT__': REPO.split('//')[1],
        '__REPO__': REPO, '__BUILT__': f"{MONTHS[int(m['built'][5:7]) - 1]} {int(m['built'][8:])}, {m['built'][:4]}",
        '__DEF__': json.dumps(F['DEF']), '__DATA__': json.dumps(B, separators=(',', ':')).replace('</', '<\\/'),
    }
    out = T
    for a in sorted(rep, key=len, reverse=True):
        out = out.replace(a, rep[a])
    left = [l[:120] for l in out.replace('__proto__', '').split('\n') if '__' in l and 'id="data"' not in l]
    assert not left, left[:3]
    write_sources(F, B)
    (ROOT / 'docs').mkdir(exist_ok=True)
    (ROOT / 'docs' / 'index.html').write_text(out)
    print('wrote docs/index.html', len(out), 'bytes |', len(B['ca']), 'areas,', len(B['feed']), 'distressed flips')


if __name__ == '__main__':
    main()
