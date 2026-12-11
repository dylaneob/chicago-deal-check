#!/usr/bin/env python3
"""Run the tool on real buildings and log what breaks. Python 3.9+, standard library only.

  python3 tests/run_addresses.py offline        every renovated flip in data/comps.json through the worth and money
                                                math at the price the flipper paid (no internet)
  python3 tests/run_addresses.py recheck        run again the live rows that errored, or were labeled "does not work" while
                                                creating 15%+ value (after a fix), keeping what the first run said in `first_run`
  python3 tests/run_addresses.py live [N]       the full `check` (county and city lookups) on the current listings
                                                in tests/addresses/listings.json plus N flips spread across
                                                community areas (default 80). Slow: the city portal takes 5-30 s each.

Writes tests/addresses/results-offline.json / results-live.json and prints a summary. For each building it logs:
crashes, errors the tool reported itself, data it could not find, sources that disagree, and impossible numbers.
"""
import collections, contextlib, io, json, math, sys, time, traceback
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import deal

OUT = ROOT / 'tests' / 'addresses'


def impossible(d):
    """Numbers that cannot be right, whatever the building."""
    r, S, bad = d['result'], d['inputs'], []
    num = lambda x: isinstance(x, (int, float)) and math.isfinite(x)
    for k in ('arv', 'all_in', 'keep', 'cash', 'loan', 'rehab', 'tax', 'value_created', 'holding'):
        if not num(r.get(k)):
            bad.append(f'{k} is not a number')
    if bad:
        return bad
    if r['arv'] <= 0:
        bad.append('worth <= 0')
    if not (400 <= S['sf'] <= 30000):
        bad.append(f"size {S['sf']} sq ft")
    if not (1 <= S['units'] <= 6):
        bad.append(f"units {S['units']}")
    if any(x <= 0 for x in S['rents']) or len(S['rents']) != S['units']:
        bad.append('rent <= 0 or wrong number of rents')
    if r['all_in'] < r['price'] or r['rehab'] < 0 or r['holding'] < 0 or r['loan'] < 0 or r['tax'] < 0 or S['ins'] < 0:
        bad.append('a negative cost')
    if abs(r['value_created'] - (r['arv'] - r['all_in'])) > 1:
        bad.append('value created != worth - all in')
    if r['loan'] > r['arv']:
        bad.append('loan bigger than the worth')
    if abs(r['keep']) > 20000:
        bad.append(f"kept each month {r['keep']:.0f}")
    # the check result must agree with the numbers under it
    res, vc = d['check']['result'], r['value_created']
    if res == 'no' and r['arv'] > r['price'] and vc >= .15 * r['arv'] and r['noi'] > 0:
        bad.append('labeled "does not work" while creating 15%+ of worth in value and covering its running costs')
    if res in ('ok', 'ok-fragile') and (vc < .15 * r['arv'] or r['keep'] < 0):
        bad.append('labeled "works" with thin value or negative monthly cash')
    if res != 'no' and (vc <= 0 or r['arv'] <= r['price']):
        bad.append('not labeled "does not work" with no value created')
    return bad


def one_live(tag, argv):
    row = dict(id=tag, argv=argv)
    t = time.time()
    sys.argv = ['deal.py', 'check'] + argv + ['--json']
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            deal.main()
        d = json.loads(buf.getvalue())
    except SystemExit as e:
        row.update(status='tool error', message=str(e)[:300])
        return row
    except Exception:
        row.update(status='CRASH', message=traceback.format_exc()[-600:])
        return row
    sub, r, c = d['subject'] or {}, d['result'], d['check']
    sz, city, fp = sub.get('size') or {}, sub.get('city') or {}, sub.get('footprint') or {}
    missing = [k for k, v in (('units', sub.get('units')), ('size', sub.get('bldg_sf')), ('year built', sub.get('year_built')),
                              ('assessed value', sub.get('assessed_value')), ('zoning', sub.get('zoning')),
                              ('footprint', fp.get('area')), ('sale history', sub.get('sale_history'))) if not v]
    missing += [k for k in ('violations_error', 'permits_error') if k in city]
    row.update(status='ok', seconds=round(time.time() - t, 1), address=sub.get('address'), area=sub.get('community_area'),
               cls=sub.get('assessor_class'), result=c['result'], arv=r['arv'], price=r['price'], value_created=round(r['value_created']),
               keep=round(r['keep']), units=d['inputs']['units'], sf=d['inputs']['sf'], missing=missing, flags=sz.get('flags', []),
               footprint=fp.get('area'), footprint_by=fp.get('matched_by'), open_violations=city.get('violations_open'),
               violation_cost=(d['inputs'].get('viol') or {}).get('total'), warnings=c['warnings'], impossible=impossible(d),
               n_unverified=len(c['unverified']), notes=sub.get('notes', []))
    return row


def live(n_flips=80):
    C = deal.load('comps.json')
    L = json.loads((OUT / 'listings.json').read_text())['listings']
    jobs = [('listing: ' + x['address'], [x['address'], x['zip'], '--price', str(x['price'])]) for x in L]
    by = collections.defaultdict(list)
    for f in sorted((f for f in C['flips'] if f.get('reno', True)), key=lambda f: f['pin']):
        by[f['ca']].append(f)
    picks, i = [], 0
    while len(picks) < n_flips and any(by.values()):          # one from each community area in turn
        for ca in sorted(by):
            if by[ca] and len(picks) < n_flips:
                picks.append(by[ca].pop(i % len(by[ca]) if by[ca] else 0))
        i += 1
    jobs += [('flip: ' + f['pin'], ['--pin', f['pin'], '--price', str(round(f['buy_price']))]) for f in picks]
    rows = []
    for k, (tag, argv) in enumerate(jobs):
        rows.append(one_live(tag, argv))
        print(k + 1, len(jobs), rows[-1]['status'], rows[-1].get('seconds'), tag, flush=True)
        (OUT / 'results-live.json').write_text(json.dumps(rows, indent=1))
    summary(rows, 'live')


def recheck():
    """After a fix: run again every live row that errored, crashed or was flagged, and keep what the first run said."""
    rows = json.loads((OUT / 'results-live.json').read_text())
    n = 0
    for k, row in enumerate(rows):
        if row['status'] == 'ok' and not row['impossible'] and not (row['result'] == 'no' and row['value_created'] >= .15 * row['arv']):
            continue
        new = one_live(row['id'], row['argv'])
        new['first_run'] = row.get('first_run') or {a: row.get(a) for a in ('status', 'result', 'message', 'impossible') if row.get(a)}
        rows[k] = new
        n += 1
        print(n, new['status'], new.get('result'), row['id'], flush=True)
        (OUT / 'results-live.json').write_text(json.dumps(rows, indent=1))
    summary(rows, 'live, after re-running %d rows' % n)


def offline():
    C = deal.load('comps.json')
    rows = []
    for f in (f for f in C['flips'] if f.get('reno', True)):
        row = dict(id='flip: ' + f['pin'])
        sys.argv = ['deal.py', 'run', '--area', deal.title(f['ca']), '--units', str(f['units']), '--sf', str(f['sf']),
                    '--price', str(round(f['buy_price'])), '--json']
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                deal.main()
            d = json.loads(buf.getvalue())
            row.update(status='ok', result=d['check']['result'], arv=d['result']['arv'], price=d['result']['price'], resold=f['price'],
                       value_created=round(d['result']['value_created']), keep=round(d['result']['keep']), impossible=impossible(d),
                       warnings=d['check']['warnings'])
        except SystemExit as e:
            row.update(status='tool error', message=str(e)[:300])
        except Exception:
            row.update(status='CRASH', message=traceback.format_exc()[-600:])
        rows.append(row)
    (OUT / 'results-offline.json').write_text(json.dumps(rows, indent=1))
    summary(rows, 'offline')


def summary(rows, name):
    n = len(rows)
    st = collections.Counter(r['status'] for r in rows)
    ok = [r for r in rows if r['status'] == 'ok']
    print(f'\n{name}: {n} buildings |', ', '.join(f'{k} {v}' for k, v in st.items()))
    for r in rows:
        if r['status'] != 'ok':
            print('  ', r['status'], r['id'], '|', r['message'].strip().splitlines()[-1][:200])
    print('  check results:', dict(collections.Counter(r['result'] for r in ok)))
    imp = [(r['id'], r['impossible']) for r in ok if r['impossible']]
    print('  impossible numbers:', len(imp), imp[:10])
    print('  worth under price:', sum(1 for r in ok if r['arv'] < r['price']))
    if name == 'live':
        print('  areas covered:', len({r['area'] for r in ok}))
        print('  missing data:', dict(collections.Counter(m for r in ok for m in r['missing'])))
        print('  buildings with a size or story disagreement flagged:', sum(1 for r in ok if r['flags']))
        print('  footprint matched by:', dict(collections.Counter(str(r['footprint_by']) for r in ok)))
        print('  with open violations:', sum(1 for r in ok if r['open_violations']),
              '| priced:', sum(1 for r in ok if r['violation_cost']))
        print('  not class 2-11:', [(r['id'], r['cls']) for r in ok if r['cls'] != '211'][:12])
        print('  slowest:', sorted((r['seconds'] for r in ok), reverse=True)[:5], 'middle:', sorted(r['seconds'] for r in ok)[len(ok) // 2] if ok else None)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['offline']:
        offline()
    elif a[:1] == ['live']:
        live(int(a[1]) if len(a) > 1 else 80)
    elif a[:1] == ['recheck']:
        recheck()
    else:
        print(__doc__)
