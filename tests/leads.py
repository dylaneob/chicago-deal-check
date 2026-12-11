#!/usr/bin/env python3
"""The lead list (`deal.py leads`), with no internet.

    python3 tests/leads.py

The portals are replaced by rows shaped like the real ones. What is checked: only measured reasons earn points and they add up
as documented; a building that just changed hands earns nothing unless a lender holds it; addresses match with a unit
number on the end and do not match the same number on another street type; a person's name never comes out; the page says it is not a list of buildings for sale; a feed that fails is reported and the
rest still prints; a file of parcel numbers is filtered to 2-4 flats in Chicago; the points in the tool are the points the
study in data/studies.json gives.
"""
import contextlib, datetime as dt, io, json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import deal

bad = []
def ok(name, cond, got=None):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else f'  (got {got!r})'))
    if not cond:
        bad.append(name)

PERSON = 'PAT Q EXAMPLE'        # an invented name: it must never come out the other side
P = lambda n: f'1614214{n:03d}0000'
def U(n, cls='211', muni='City Of Chicago'):
    return dict(pin=P(n), **{'class': cls}, lat='41.8770', lon=f'-87.71{n:02d}', chicago_community_area_name='EAST GARFIELD PARK',
                census_zcta_geoid='60624', cook_municipality_name=muni)
UNIVERSE = [U(1), U(2), U(3), U(4), U(5), U(6), U(7, muni='Village Of Oak Park'), U(8, cls='203'), U(9), U(10), U(11, cls='212')]
def A(n, addr, name, mail, city='CHICAGO', state='IL', z='60624'):
    return dict(pin=P(n), prop_address_full=addr, prop_address_zipcode_1='60624', mail_address_name=name, mail_address_full=mail,
                mail_address_city_name=city, mail_address_state=state, mail_address_zipcode_1=z)
ADDR = [A(1, '100 W TEST ST', PERSON, '100 W TEST ST'),                                   # lives there, nothing on record: no points
        A(2, '102 W TEST ST', 'EXAMPLE NATIONAL BANK NA', '1 BANK PLAZA', 'CHICAGO', 'IL', '60603'),   # a lender
        A(3, '104 W TEST ST 2', PERSON, '9 FAR AWAY RD', 'DALLAS', 'TX', '75001'),          # out of state, vacant report, violations
        A(4, '106 W TEST ST HSE', 'EXAMPLE HOLDINGS LLC', '55 ELM AVE', 'BELLWOOD', 'IL', '60104'),    # a company, mailed elsewhere
        A(5, '108 W TEST ST', '', '', '', '', ''),                                        # no name and no mailing address on the bill
        A(6, '110 W TEST ST', 'CHICAGO HOUSING AUTHORITY', '60 E VAN BUREN ST', 'CHICAGO', 'IL', '60605'),
        A(9, '112 W TEST ST', 'EXAMPLE HOLDINGS LLC', '9 FAR AWAY RD', 'DALLAS', 'TX', '75001'),       # a company out of state that just bought
        A(10, '114 W TEST ST', 'EXAMPLE MORTGAGE CORP', '1 BANK PLAZA', 'CHICAGO', 'IL', '60603')]     # a lender that just took it back
JUST = (dt.date.today() - dt.timedelta(days=200)).isoformat()            # inside the last 24 months
SALES = [dict(pin=P(1), last='2018-05-01T00:00:00.000'), dict(pin=P(4), last='2001-03-09T00:00:00.000'),
         dict(pin=P(9), last=JUST + 'T00:00:00.000'), dict(pin=P(10), last=JUST + 'T00:00:00.000')]
VIOL = [dict(address='104 W TEST ST', n='2', last='2026-03-01T00:00:00.000'),
        dict(address='104 W TEST PL', n='9', last='2026-04-01T00:00:00.000'),             # another street type: not this building
        dict(address='9999 W OTHER AVE', n='4', last='2026-01-01T00:00:00.000')]
VAC = [dict(street_address='104 W TEST ST', n='1', last='2026-06-15T00:00:00.000')]
FAIL = set()
def fake(base, ds, where, select=None, order=None, limit=500, group=None):
    if ds in FAIL:
        raise OSError('portal down')
    if (select or '').startswith('max(year)'):          # the portal answers with an empty row when nothing matches
        known = UNIVERSE if ds == 'pabr-t5kh' else ADDR
        return [dict(y='2026')] if 'pin in (' not in where or any(r['pin'] in where for r in known) else [{}]
    if ds == 'pabr-t5kh':
        return [r for r in UNIVERSE if (r['pin'] in where if 'pin in (' in where else "class='211'" in where and r['class'] == '211')]
    if ds == '3723-97qp':                       # the ZIP query misses one building, as a ZIP mismatch does: it is fetched by PIN
        return [r for r in ADDR if (r['pin'] in where if 'pin in (' in where else r['pin'] != P(4))]
    if ds == 'wvhk-k5uv':
        return SALES
    return dict(**{'22u3-xenr': VIOL, 'v6vf-nfxy': VAC})[ds]
deal.soda = fake
deal.lead_numbers = lambda pin: dict(error='no unit count on record') if pin == P(2) else dict(arv=400000, rehab=120000, units=2, sf=2400, max_price=150000)

def run(*argv):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            deal.main(['leads'] + list(argv))
    except SystemExit as e:
        return 'STOP: ' + str(e)
    return buf.getvalue()

# ---- matching addresses
k = deal.addr_key
ok('address key: a unit number on the end is dropped', k('104 W TEST ST 2') == k('104 w test st') == '104 W TEST ST')
ok('address key: the same number on another street type is another building', k('1234 E 71ST ST') != k('1234 E 71ST PL'))
ok('address key: AV and AVE are the same, a leading zero is dropped', k('0349 S KEELER AV') == k('349 S KEELER AVE'))
ok('address key: a street named St Louis keeps its name', k('3800 W ST LOUIS AVE') == '3800 W ST LOUIS AVE')
ok('address key: no house number, no key', k('JACKSON BLVD') is None)

# ---- which reasons apply
lk = deal.lead_keys
ok('reasons: lives at the building, nothing on record: none', lk(deal.mail_facts(ADDR[0]), None, None) == [])
ok('reasons: a lender is a lender and is not also "mailed elsewhere"', lk(deal.mail_facts(ADDR[1]), None, None) == ['lender'])
ok('reasons: vacant, violations, out of state', lk(deal.mail_facts(ADDR[2]), {'n': 2}, {'n': 1}) == ['vacant', 'viol', 'away'])
ok('reasons: a company mailed elsewhere in Illinois', lk(deal.mail_facts(ADDR[3]), None, None) == ['company', 'elsewhere'])
ok('reasons: no name and no mailing address is "no name" only', lk(deal.mail_facts(ADDR[4]), None, None) == ['no_name'])
ok('reasons: a public body earns nothing', lk(deal.mail_facts(ADDR[5]), None, None) == [])
ok('reasons: no mailing row at all earns nothing', lk(None, None, None) == [] and lk({}, None, None) == [])
ok('reasons: just changed hands wipes every other reason', lk(deal.mail_facts(ADDR[6]), {'n': 2}, {'n': 1}, True) == ['recent'])
ok('reasons: unless a lender holds it', lk(deal.mail_facts(ADDR[7]), None, None, True) == ['lender'])

# ---- the ZIP list
out = run('--zip', '60624', '--numbers', '2')
rows = [l for l in out.split('\n') if l.startswith('| ') and '| 1614214' in l]
row = lambda addr: next((l for l in rows if addr in l), '')
order = [l.split('|')[2].strip()[:-6] for l in rows]
PT = deal.LEAD_POINTS
tot = lambda *k: sum(PT.get(x, 0) for x in k)
pts = {l.split('|')[2].strip()[:-6]: int(l.split('|')[5]) for l in rows}
want = {'104 W Test St': (tot('vacant', 'viol', 'away'), '0000'), '102 W Test St': (tot('lender'), '0000'), '108 W Test St': (tot('no_name'), '0000'),
        '106 W Test St': (tot('company', 'elsewhere'), '2001'), '114 W Test St': (tot('lender'), JUST)}
ok('ZIP list: says it is not a list of buildings for sale', '**This is not a list of buildings for sale.**' in out, out[:300])
ok('ZIP list: counts only class 2-11 buildings inside Chicago (no houses, no mixed-use, no suburbs)', 'county class 2-11): 8' in out,
   [l for l in out.split('\n') if 'class 2-11' in l])
ok('ZIP list: best first; buildings with no points are left out',
   order == sorted((a for a in want if want[a][0] > 0), key=lambda a: (-want[a][0], want[a][1], a)) and '100 W Test St' not in order, order)
ok('ZIP list: points are the documented sum', pts == {a: v[0] for a, v in want.items() if v[0] > 0}, pts)
ok('ZIP list: the top building has the three strongest reasons', order[0] == '104 W Test St' and 'vacant-building report' in row('104 W Test St')
   and 'out of state (TX)' in row('104 W Test St'))
ok('ZIP list: the other street type did not add its 9 violations', '2 building violations cited' in row('104 W Test St') and '9 building' not in out)
ok('ZIP list: a building the ZIP query missed is fetched by parcel number', '106 W Test St' in out)
ok('ZIP list: a unit left on the end of a county address ("ST 2", "ST HSE") is dropped', '106 W Test St 60624' in out and '104 W Test St 60624' in out
   and 'Hse' not in out)
nw = sum(1 for v in want.values() if v[0] > 0)
ok('ZIP list: says how many are shown of how many', f'Shown: {nw} of {nw}, most points first' in out, [l for l in out.split('\n') if 'Shown' in l])
ok('address key: the county PKY and the City PKWY are one street, and a unit after it is dropped',
   deal.addr_key('4038 W CONGRESS PKY 2ND') == deal.addr_key('4038 W CONGRESS PKWY') == '4038 W CONGRESS PKWY'
   and deal.addr_key('6100 S KING DRIVE') == deal.addr_key('6100 S KING DR 1')
   and deal.addr_key('5800 W MIDWAY PARK 01') == deal.addr_key('5800 W MIDWAY PARK'))
ok('ZIP list: says what a PIN is', "PIN is the county's 14-digit parcel number" in out)
ok('ZIP list: a company that just bought is left out, a lender that just took one back is kept', '112 W Test St' not in out and '114 W Test St' in order)
ok("ZIP list: a person's name never comes out", PERSON not in out and 'PAT' not in out)
ok('ZIP list: an organization is named, a person is "a person"', 'a lender (EXAMPLE NATIONAL BANK NA' in out and 'a person, out of state (TX)' in out)
ok('ZIP list: long-time owners are marked and earn no points', 'no sale in the county sales file, which starts in 1999 (likely a long-time owner)' in row('104 W Test St')
   and 'last recorded sale 2001' in row('106 W Test St') and 'long-time owner' in row('106 W Test St') and 'long-time' not in row('114 W Test St'))
ok('ZIP list: rough numbers for the top 2, and a failed one says why', '## Rough numbers for the top 2' in out and '$400,000' in out
   and 'no unit count on record' in out)
ok('ZIP list: tells the reader to ask an attorney before contacting an owner', "ask the team's attorney" in out and 'not legal advice' in out)
lh = run('--zip', '60624', '--long-held', '--numbers', '0')
ok('--long-held: only owners with no recorded sale in 20+ years', '100 W Test St' not in lh and '104 W Test St' in lh and '106 W Test St' in lh
   and '114 W Test St' not in lh and 'Rough numbers' not in lh)
ok('--long-held: a long-time owner with no points is listed too, after the ones with points', '110 W Test St' in lh
   and 'none of the reasons that earn points' in lh and lh.index('104 W Test St') < lh.index('110 W Test St')
   and 'Buildings with no recorded sale in 20+ years: 5.' in lh and 'Shown: 5 of 5' in lh, [l for l in lh.split('\n') if 'Shown' in l or '20+' in l])
ok('--long-held: its own title, and it says long-time owners are not more likely to sell', lh.startswith('# Long-time owners:')
   and 'It is not a list of who is likely to sell.' in lh and 'give a reason the owner might sell' not in lh.split('\n')[0])
l2 = run('--zip', '60624', '--long-held', '--top', '2', '--numbers', '0')
ok('--long-held with fewer rows than owners: says 2 of 5 and how to see the rest', 'Shown: 2 of 5' in l2 and '`--top 5` lists them all.' in l2
   and len([l for l in l2.split('\n') if l.startswith('| ') and '| 1614214' in l]) == 2, [l for l in l2.split('\n') if 'Shown' in l])

# ---- a feed that fails
FAIL.add('22u3-xenr')
f1 = run('--zip', '60624', '--numbers', '0')
ok('violations down: said plainly, the rest still prints', '**Not read:** building violations in 60624: lookup failed' in f1 and '104 W Test St' in f1
   and 'building violations cited' not in f1.split('## What each reason')[0])
FAIL.clear(); FAIL.add('wvhk-k5uv')
f2 = run('--zip', '60624', '--numbers', '0')
ok('sales file down: said plainly, nobody is called a long-time owner', '**Not read:** last recorded sale: lookup failed' in f2
   and 'long-time owner' not in f2.split('## What each reason')[0] and '| not read |' in f2)
FAIL.clear()

# ---- a file of parcel numbers
with tempfile.TemporaryDirectory() as d:
    f = Path(d) / 'list.txt'
    f.write_text(f"# from a sale list\n16-14-214-001-0000\n{P(3)}\n1614214006  # ten digits\n{P(7)}, {P(8)}\nnot a pin 12345678\n{P(3)}\n{P(9)}\n")
    pp = run('--pins', str(f), '--numbers', '0')
    ok('PIN file: dashes and ten digits are read, repeats dropped, junk counted', 'Parcel numbers read from the file: 6 (1 entry could not be read' in pp,
       [l for l in pp.split('\n') if 'Parcel numbers' in l])
    ok('PIN file: houses and suburbs are left out', '2 to 6 unit apartment buildings in Chicago (county class 2-11): 4' in pp,
       [l for l in pp.split('\n') if 'Of those' in l])
    ok('PIN file: a building that just changed hands is shown with the reason it earns nothing',
       f"changed hands {JUST[:7]}: usually a rehab in progress, so no points" in pp, [l for l in pp.split('\n') if '112 W' in l])
    ok('PIN file: every 2-4 flat on the list is shown, even with no points', '100 W Test St' in pp and '110 W Test St' in pp
       and 'none of the reasons that earn points' in pp)
    js = json.loads(run('--pins', str(f), '--numbers', '0', '--json'))
    ok('PIN file --json: parses, and holds no person name', len(js['shown']) == 4 and PERSON not in json.dumps(js), len(js.get('shown', [])))
    g = Path(d) / 'first-unknown.txt'
    g.write_text(f"99999999990000\n{P(3)}\n")
    gg = run('--pins', str(g), '--numbers', '0')
    ok('PIN file: an unknown first parcel number does not stop the rest', '104 W Test St' in gg and 'Found in the county parcel file: 1.' in gg,
       gg[:200])
    h = Path(d) / 'all-unknown.txt'
    h.write_text('99999999990000\n')
    big = Path(d) / 'many-unknown.txt'
    big.write_text('\n'.join(f"{99990000000000 + i}" for i in range(650)) + f"\n{P(3)}\n")
    bb = run('--pins', str(big), '--numbers', '0')
    ok('PIN file: a real parcel number after 650 unknown ones is still found', '104 W Test St' in bb and 'Found in the county parcel file: 1.' in bb,
       bb[:200])
    rec = Path(d) / 'recent.txt'
    rec.write_text(f"{P(9)}\n")
    rr = run('--pins', str(rec), '--long-held', '--numbers', '0')
    ok('--long-held with no long-time owner in the set says so', 'No building in this set has gone 20+ years without a recorded sale.' in rr
       and 'shows any of the reasons' not in rr, [l for l in rr.split('\n') if 'No building' in l])
    one = Path(d) / 'one.txt'
    one.write_text(f"{P(3)}\n")
    ok('PIN file: one parcel number reads "1 parcel number"', '(1 parcel number from one.txt)' in run('--pins', str(one), '--numbers', '0').split('\n')[0])
    ok('PIN file: no parcel number found is a plain message, not a crash',
       run('--pins', str(h)).startswith('STOP: That parcel number is not in the county parcel file'), run('--pins', str(h))[:120])
    e = Path(d) / 'empty.txt'
    e.write_text('nothing here\n')
    ok('PIN file with no parcel numbers is stopped with a plain message', run('--pins', str(e)).startswith('STOP: No 14-digit parcel numbers'))

# ---- input mistakes
ok('neither --zip nor --pins is stopped', run().startswith('STOP: Give one of'))
ok('a bad ZIP is stopped', run('--zip', '6062').startswith('STOP: --zip takes'))

# ---- the points are the measured ones
st = json.loads((ROOT / 'data' / 'studies.json').read_text()).get('leads')
ok('data/studies.json holds the lead study', bool(st) and st['buildings'] > 10000, st and st.get('buildings'))
if st:
    ok('the points in the tool are the points the study gives', st['points'] == deal.LEAD_POINTS, (st['points'], deal.LEAD_POINTS))
    rule = {k: (0 if g['n'] < st['min_n'] else 3 if g['times'] >= 3 else 2 if g['times'] >= 2 else 1 if g['times'] >= 1.25 else 0)
            for k, g in st['signals'].items() if g}
    ok('the study followed its own rule (3x = 3 points, 2x = 2, 1.25x = 1, none under 50 buildings)', {k: v for k, v in rule.items() if v} == st['points'], rule)
    ft = st['file_timing']
    ok("the mailing file used shows owners before the sales it is tested against (it took in the 2024 sales, not the 2025 ones)",
       st['mailing_file'] == '2023' and ft['sold_2024']['share'] > 50 and ft['sold_2025']['share'] < 15, (ft.get('sold_2024'), ft.get('sold_2025')))
    ok('buildings that just changed hands were resold for well over what was paid', st['recent']['resale_ratio'] >= 1.3, st['recent'])
    ok('the page prints the measurement', 'Times the usual rate' in out and f"{st['base_rate']:g}% had one" in out)
    rates = [g['rate'] for g in st['left_out']['by_points']]
    ok('more points went with more sales on buildings the points had not seen (each step up, give or take 2 points; the top at least 3 times the bottom)',
       all(b >= a - 2 for a, b in zip(rates, rates[1:])) and rates[-1] >= 3 * rates[0], [(g['points'], g['rate']) for g in st['left_out']['by_points']])
    ok('the page prints that count', 'on buildings the points had not seen' in out)

print('leads: ' + ('all pass' if not bad else f'{len(bad)} FAILED: ' + '; '.join(bad)))
sys.exit(1 if bad else 0)
