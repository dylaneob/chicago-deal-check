#!/usr/bin/env python3
"""The four smaller record checks (hearing fines, scofflaw list, historic rating, who the tax bill goes to), with no internet.

    python3 tests/more_records.py

The portal is replaced by rows shaped like the real ones. What is checked: a case's fine is counted once however many violation
rows it has; 71st Pl does not pick up 71st St; an odd address does not match an even-side survey row; a person's name is never
kept or printed while an organization's is; a failed lookup is reported and never stops the check; nothing changes a number.
"""
import contextlib, io, json, sys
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
ROWS = {
    '6br9-quuz': [dict(docket_number='19BT03751A', issuing_department='Buildings', hearing_date='2019-07-03T00:00:00.000', case_disposition='Default',
                       imposed_fine='6000', admin_costs='40', street_type='AVE')] * 7
                 + [dict(docket_number='16BT04412A', issuing_department='Buildings', hearing_date='2016-11-07T00:00:00.000', case_disposition='Default',
                         imposed_fine='4700', admin_costs='40', street_type='AVE')] * 9
                 + [dict(docket_number='20DS11111L', issuing_department='Streets and Sanitation', hearing_date='2020-02-01T00:00:00.000',
                         case_disposition='Not Liable', imposed_fine='0', admin_costs='0', street_type='AVE'),
                    dict(docket_number='21BT99999A', issuing_department='Buildings', hearing_date='2021-01-01T00:00:00.000', case_disposition='Default',
                         imposed_fine='9000', admin_costs='40', street_type='ST')],       # another street type: not this building
    'crg5-4zyp': [],
    '2u8t-236p': [dict(bldg_f_add='6912', bldg_t_add='6914', bldg_st_type='AVE', color='Orange', demolished='N'),      # even side
                  dict(bldg_f_add='6913', bldg_t_add='6913', bldg_st_type='AVE', color='Orange', demolished='Y'),      # demolished
                  dict(bldg_f_add='6911', bldg_t_add='6915', bldg_st_type='AVE', color='Red', demolished='N')],
    '3723-97qp': [dict(year='2026', prop_address_full='6913 S WABASH AVE', mail_address_name=PERSON, mail_address_full='525 ELM AVENUE',
                       mail_address_city_name='BELLWOOD', mail_address_state='IL', mail_address_zipcode_1='60104')],
}
NEWEST = '2026-09-01T00:00:00.000'
def fake(base, ds, where, select=None, order=None, limit=500):
    if isinstance(ROWS.get(ds), Exception):
        raise ROWS[ds]
    if ds == 'crg5-4zyp' and where == 'building_list_date is not null':
        return [dict(building_list_date=NEWEST)]
    if ds == '3723-97qp' and ' like ' in where:          # the side-lot check reads the whole block
        if isinstance(BLOCK, Exception):
            raise BLOCK
        return [dict(r) for r in BLOCK]
    if ds == 'pabr-t5kh':
        return [dict(r) for r in CLASSES]
    return [dict(r) for r in ROWS[ds]]
BLOCK, CLASSES = [], []
real, deal.soda = deal.soda, fake

m = deal.more_records('6913 S WABASH AVE', '20223130060000')
h = m['hearings']
ok('three cases at this address, the other street type left out', h['cases'] == 3, h['cases'])
ok('fine counted once per case: $10,700, not once per violation row', h['fines'] == 10700, h['fines'])
ok('costs counted once per case', h['costs'] == 80, h['costs'])
ok('two cases decided against the respondent', h['against'] == 2 and h['buildings'] == 2, (h['against'], h['buildings']))
ok('first and latest hearing dates', (h['first'], h['latest']) == ('2016-11-07', '2020-02-01'), (h['first'], h['latest']))
ok('historic: the odd-side row that is still standing wins', m['historic'] == 'Red', m['historic'])
ok('not on the scofflaw list', m['scofflaw'] is None, m['scofflaw'])
o = m['owner']
ok('a person, mailed elsewhere', o['kind'] == 'person' and not o['at_building'] and deal.mail_where(o) == 'in Bellwood, IL', o)
ok("a person's name is not kept", o['name'] is None and PERSON not in json.dumps(m), o)
lines = ' '.join(t for t, _, _ in deal.more_lines(dict(more=m)))
ok("a person's name is not printed", PERSON not in lines and 'a person in Bellwood, IL' in lines, lines[:160])
ok('the hearing line says the fines and that payment is not in the data', '$10,700' in lines and 'not in the data' in lines, lines)
ok('the historic line says renovation permits are not held', 'Rated Red' in lines and 'Renovation permits are not held' in lines)

for name, kind in (('CITIBANK NA NOT IN ITS', 'lender'), ('WILMINGTON SAVINGS FUN', 'lender'), ('US BANK NATIONAL AS TR', 'lender'),
                   ('FIFTH THIRD BANK', 'lender'), ('EQUITY ONE INVEST FUND', 'company'), ('VIG ESTATES LLC', 'company'), ('1878 INC', 'company'),
                   ('COOK COUNTY LAND BANK AUTHORITY', 'government'), ('CITY OF CHICAGO', 'government'),
                   ('CHICAGO TITLE LAND TRUST 8002345', 'trust'), ('ESTATE OF ' + PERSON, 'estate'), (PERSON, 'person'),
                   ('ROBIN BANKS', 'person'), ('', None)):
    ok(f'owner kind: {name or "(blank)"} -> {kind}', deal.owner_kind(name) == kind, deal.owner_kind(name))
# names that look like an organization's word but are a person's: never a lender or a company, and never printed
for name in ('LOAN NGUYEN', 'NA LI', 'CO NGUYEN', 'JORDAN CHURCH', 'PAT BANK', 'PAT Q BANK'):
    ok(f"a person's name is not read as an organization: {name}", deal.owner_kind(name) == 'person' and deal.owner_name(name) is None,
       (deal.owner_kind(name), deal.owner_name(name)))
for name in ('RILEY HOMES', 'ESTATE OF ' + PERSON, PERSON + ' TRUST', 'MORGAN PROPERTY'):       # an unsure word: the kind may be a guess, the name stays out
    ok(f'an unsure name is never printed: {name}', deal.owner_name(name) is None, deal.owner_name(name))
for name in ('VAV PROPERTY LLC', 'US BANK NATIONAL AS TR', 'CITY OF CHICAGO', 'WILMINGTON SAVINGS FUN'):
    ok(f"an organization's name is kept: {name}", deal.owner_name(name) == name, deal.owner_name(name))

ROWS['3723-97qp'] = [dict(year='2026', prop_address_full='5630 S INDIANA AVE', mail_address_name=PERSON, mail_address_full='5630 S INDIANA',
                          mail_address_city_name='CHICAGO', mail_address_state='IL', mail_address_zipcode_1='60637')]
o = deal.more_records('5630 S INDIANA AVE', '20151090470000')['owner']
ok('a person at the building', o['kind'] == 'person' and o['at_building'] and deal.mail_where(o) == 'at the building', o)
ROWS['3723-97qp'] = [dict(year='2026', prop_address_full='6835 S CHAMPLAIN AVE', mail_address_name='WILMINGTON SAVINGS FUN',
                          mail_address_full='1601 LBJ FREEWAY#150', mail_address_city_name='FARMERS BRAN', mail_address_state='TX', mail_address_zipcode_1='75234')]
o = deal.more_records('6835 S CHAMPLAIN AVE', '20224110150000')['owner']
ok("a lender's name is kept", o['kind'] == 'lender' and o['name'] == 'WILMINGTON SAVINGS FUN', o)
ok('a name the county cut at 22 letters is shown as cut', '(WILMINGTON SAVINGS FUN...)' in deal.more_lines(dict(more=dict(owner=o)))[0][0] and deal.shown_name('1878 INC') == '1878 INC')
ok('out of state, and the cut-off city name is left out', deal.mail_where(o) == 'out of state (TX)' and o['city'] is None, (deal.mail_where(o), o))
ROWS['3723-97qp'] = [dict(year='2026', prop_address_full='6237 S ADA ST', mail_address_name='CITIBANK NA NOT IN ITS', mail_address_full='2501 S STATE HWY 121',
                          mail_address_city_name='LEWISVILLE', mail_address_state='IL', mail_address_zipcode_1='75067')]
o = deal.more_records('6237 S ADA ST', '20173240130000')['owner']
ok('a Texas ZIP marked IL by the county reads as out of state', deal.mail_where(o) == 'out of state', (deal.mail_where(o), o))

ROWS['crg5-4zyp'] = [dict(address='7945 S DREXEL AVE', secondary_address='7945-7955 S DREXEL AVE', circuit_court_case_number='24-M1-401672',
                          building_list_date=day) for day in ('2026-09-01T00:00:00.000', '2025-09-01T00:00:00.000', '2026-03-01T00:00:00.000')]
sc = lambda a: deal.more_records(a, None)['scofflaw']
ok('scofflaw: a number inside the listed range matches', (sc('7949 S DREXEL AVE') or {}).get('case') == '24-M1-401672', sc('7949 S DREXEL AVE'))
x = sc('7945 S DREXEL AVE') or {}
ok('scofflaw: the first address matches, with the first and newest list it was on', (x.get('first'), x.get('latest'), x.get('current')) == ('2025-09-01', '2026-09-01', True), x)
ok('scofflaw: the report says it is on the list', any("On the City's Building Code Scofflaw List (the 2026-09-01 list, first listed 2025-09-01" in l
                                                     for l, _, _ in deal.more_lines(dict(more=dict(scofflaw=x)))))
ROWS['crg5-4zyp'] = ROWS['crg5-4zyp'][1:2]          # only on the Sept 2025 list
x = sc('7945 S DREXEL AVE') or {}
ok('scofflaw: a building that dropped off the newest list is not called listed', x.get('current') is False and x.get('latest') == '2025-09-01'
   and any('Was on the City' in l and 'not on the newest list (2026-09-01)' in l for l, _, _ in deal.more_lines(dict(more=dict(scofflaw=x)))), x)
ROWS['crg5-4zyp'] = [dict(address='7945 S DREXEL AVE', secondary_address='7945-7955 S DREXEL AVE', circuit_court_case_number='24-M1-401672',
                          building_list_date=NEWEST)]
ok('scofflaw: the other side of the street does not', sc('7948 S DREXEL AVE') is None)
ok('scofflaw: a number outside the range does not', sc('7957 S DREXEL AVE') is None)
ok('scofflaw: another street type does not', sc('7949 S DREXEL BLVD') is None)
ROWS['crg5-4zyp'] = []

ROWS['6br9-quuz'] = OSError('portal down')
ROWS['3723-97qp'] = OSError('portal down')
m = deal.more_records('6913 S WABASH AVE', '20223130060000')
ok('a failed lookup is reported, not fatal', 'hearings_error' in m and 'owner_error' in m and 'hearings' not in m, sorted(m))
ok('and the report says it was not checked', any(k == 'U' for _, k, _ in deal.more_lines(dict(more=m))))
m = deal.more_records('SOMEWHERE ON WABASH', None)
ok('an address that cannot be read, and no PIN: all four are reported as not checked', sorted(m) == ['hearings_error', 'historic_error', 'owner_error', 'scofflaw_error']
   and [k for _, k, _ in deal.more_lines(dict(more=m))] == ['U'] * 4, sorted(m))
# every one of the four says so when its lookup fails, and when a row limit is hit
for ds, key, word in (('6br9-quuz', 'hearings', 'City hearing cases'), ('crg5-4zyp', 'scofflaw', 'Scofflaw List'),
                      ('2u8t-236p', 'historic', 'Historic survey'), ('3723-97qp', 'owner', 'tax bill')):
    keep = dict(ROWS)
    for k in ROWS:
        ROWS[k] = []
    ROWS[ds] = OSError('portal down')
    m = deal.more_records('6913 S WABASH AVE', '20223130060000')
    said = [t for t, k, _ in deal.more_lines(dict(more=m)) if k == 'U' and 'lookup failed (portal down)' in t and word.lower() in t.lower()]
    ok(f'a failed {key} lookup is reported as not checked', key + '_error' in m and len(said) == 1, (sorted(m), said))
    ROWS.update(keep)
keep = dict(ROWS)
ROWS['6br9-quuz'] = [dict(docket_number=f'D{i}', issuing_department='Buildings', hearing_date='2019-07-03T00:00:00.000', case_disposition='Default',
                          imposed_fine='100', admin_costs='40', street_type='AVE') for i in range(1000)]
ROWS['2u8t-236p'] = [dict(bldg_f_add='1', bldg_t_add='1', bldg_st_type='AVE', color='Orange', demolished='N')] * 3000
ROWS['crg5-4zyp'], ROWS['3723-97qp'] = [], []
m = deal.more_records('6913 S WABASH AVE', '20223130060000')
txt = ' '.join(t for t, k, _ in deal.more_lines(dict(more=m)) if k == 'U')
ok('a row limit is reported, never silent: 1,000 hearing rows and 3,000 survey rows', 'hearings' not in m and 'historic' not in m
   and 'more than 1,000 violation rows' in txt and 'too many survey rows' in txt, (sorted(m), txt[:200]))
ROWS.update(keep)
NEWEST_keep, NEWEST = NEWEST, None
ROWS['crg5-4zyp'] = [dict(address='7945 S DREXEL AVE', secondary_address='7945-7955 S DREXEL AVE', circuit_court_case_number='24-M1-401672',
                          building_list_date='2026-09-01T00:00:00.000')]
x = deal.more_records('7945 S DREXEL AVE', None).get('scofflaw') or {}
said = deal.more_lines(dict(more=dict(scofflaw=x)))
ok('scofflaw: with no newest-list date back, neither "on" nor "not on" the newest list is claimed, and the line is Unverified',
   x.get('current') is None and x.get('latest') == '2026-09-01' and len(said) == 1 and said[0][1] == 'U'
   and 'could not be read' in said[0][0] and '()' not in said[0][0] and 'is not on the newest' not in said[0][0], (x, said))
ROWS['crg5-4zyp'] = [dict(address='1 S DREXEL AVE', building_list_date='2026-09-01T00:00:00.000')] * 2000
m = deal.more_records('7945 S DREXEL AVE', None)
ok('scofflaw: a row limit is reported, never silent', 'scofflaw' not in m and 'too many scofflaw rows' in ' '.join(t for t, k, _ in deal.more_lines(dict(more=m)) if k == 'U'), sorted(m))
ROWS['crg5-4zyp'] = []
ROWS['3723-97qp'] = [dict(year='2026', prop_address_full='7945 S DREXEL AVE', mail_address_name='', mail_address_full='', mail_address_city_name='',
                          mail_address_state='', mail_address_zipcode_1='')]
m = deal.more_records('7945 S DREXEL AVE', '20000000000000')
ok('a county record with a blank mailing name says so', [t for t, k, _ in deal.more_lines(dict(more=m)) if k == 'U' and 'no mailing name' in t] != []
   and not any('no record for this PIN' in t for t, _, _ in deal.more_lines(dict(more=m))), m.get('owner'))
NEWEST = NEWEST_keep
ROWS.update(keep)
ROWS['6br9-quuz'] = [dict(docket_number='21BT99999A', issuing_department='Buildings', hearing_date='2021-01-01T00:00:00.000', case_disposition='Default',
                          imposed_fine='9000', admin_costs='40', street_type='ST')]
ROWS['3723-97qp'] = []
m = deal.more_records('1409 E 71ST PL', '20262060550000')
ok('71st Pl does not pick up a case on 71st St', m['hearings']['cases'] == 0 and m['hearings']['fines'] == 0, m.get('hearings'))
ok('no mailing record is said, as Unverified', m['owner'] is None and [k for t, k, _ in deal.more_lines(dict(more=m)) if 'no record for this PIN' in t] == ['U'])
deal.soda = real

# the whole check, from saved records: the same numbers with and without the extra records, and the lines in the report
def run(more):
    sub = json.loads((ROOT / 'tests/evals/fixtures/6913-s-wabash.json').read_text())
    sub['size'] = deal.size_evidence(sub)
    if more is not None:
        sub['more'] = more
    else:
        sub.pop('more', None)
    deal.lookup = lambda *a, **k: json.loads(json.dumps(sub))
    out = {}
    for flag in ('--json', None):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            deal.main(['check', sub['address'], sub['zip'], '--price', '99900'] + ([flag] if flag else []))
        out[flag or 'text'] = buf.getvalue()
    return json.loads(out['--json']), out['text']
MORE = dict(hearings=dict(cases=3, buildings=3, fines=17700.0, costs=120.0, latest='2019-07-03', first='2016-11-07', against=3, list=[]),
            scofflaw=None, historic=None, owner=dict(year='2026', kind='person', at_building=False, name=None, in_illinois=True, city='Bellwood', state=None))
j0, t0 = run(None)
j1, t1 = run(MORE)
same = all(abs(j0['result'][k] - j1['result'][k]) < 0.01 for k in ('arv', 'all_in', 'value_created', 'keep', 'cash')) and j0['check']['result'] == j1['check']['result']
ok('the extra records change no number and no check result', same)
ok('an old saved lookup with no extra records still runs', 'City hearing cases' not in t0 and j0['check'].get('also_on_record') is None)
ok('the report prints the hearing fines and the title-search step', '$17,700' in t1 and 'title' in t1)
ok('the fines are in the warnings and the unverified list', any('$17,700' in w for w in j1['check']['warnings']) and any('$17,700' in u for u in j1['check']['unverified']))
ok('the JSON carries the records', (j1['check'].get('also_on_record') or {}).get('hearings', {}).get('fines') == 17700.0)

# the write-up's table of the 16 screened listings says what the saved records say
rec = json.loads((ROOT / 'examples/extra-credit/also-on-record.json').read_text())['rows']
doc = (ROOT / 'examples/extra-credit/README.md').read_text()
doc = doc[doc.find('## What four more public records show'):]
wrong = []
for key, m in rec.items():
    a = key.split('|')[0]
    line = next((l for l in doc.splitlines() if l.startswith(f'| {a} |')), '')
    o, h = m.get('owner') or {}, m.get('hearings') or {}
    want = [dict(person='A person', company='A company', lender='A bank or loan servicer', trust='A trust', estate='An estate',
                 government='A public body').get(o.get('kind'), 'no mailing record'), deal.mail_where(o)]
    want += [deal.shown_name(o['name'])] if o.get('name') else []
    want += [f"{h['cases']} (", deal.usd(h['fines']) + ' in fines'] if h.get('fines') else (['| None |'] if h.get('cases') == 0 else [])
    if not line or any(w not in line for w in want):
        wrong.append((a, [w for w in want if w not in line]))
ok(f'the write-up table matches the saved records for all {len(rec)} listings', len(rec) == 16 and not wrong, wrong[:3])
ok('no saved record holds a name unless it is an organization', all(deal.owner_name((m.get('owner') or {}).get('name')) == (m.get('owner') or {}).get('name')
                                                                  for m in rec.values() if (m.get('owner') or {}).get('name')))

# ---- a side lot or a garage on its own parcel number
deal.soda = fake
ROWS['3723-97qp'] = [dict(year='2026', pin='20000000100000', prop_address_full='6913 S WABASH AVE', mail_address_name=PERSON, mail_address_full='525 ELM AVENUE',
                          mail_address_city_name='BELLWOOD', mail_address_state='IL', mail_address_zipcode_1='60104')]
for k in ('6br9-quuz', 'crg5-4zyp', '2u8t-236p'):
    ROWS[k] = []
mine = dict(mail_address_name=PERSON, mail_address_full='525 ELM AVENUE')
BLOCK = [dict(pin='20000000100000', prop_address_full='6913 S WABASH AVE', **mine),                      # the building itself
         dict(pin='20000000110000', prop_address_full='6915 S WABASH AVE', **mine),                      # same name: vacant lot
         dict(pin='20000000120000', prop_address_full='6917 S WABASH AVE', **mine),                      # same name: another two-flat
         dict(pin='20000000131001', prop_address_full='6919 S WABASH AVE', **mine),                      # same name: a condo unit
         dict(pin='20000000140000', prop_address_full='6921 S WABASH AVE', mail_address_name='SOMEONE ELSE', mail_address_full='525 ELM AVENUE'),
         dict(pin='20000000150000', prop_address_full='6923 S WABASH AVE', mail_address_name=PERSON, mail_address_full='9 OTHER ST')]
CLASSES = [dict(pin='20000000110000', **{'class': '241'}, year='2026'), dict(pin='20000000120000', **{'class': '211'}, year='2026'),
           dict(pin='20000000140000', **{'class': '100'}, year='2026'), dict(pin='20000000150000', **{'class': '100'}, year='2026')]
m = deal.more_records('6913 S WABASH AVE', '20000000100000')
nd = m.get('next_door')
ok('side lot: only vacant land or a garage billed to the same name at the same mailing address is listed',
   isinstance(nd, list) and [p['pin'] for p in nd] == ['20000000110000'] and nd[0]['what'].startswith('vacant land'), nd)
said = [t for t, k, _ in deal.more_lines(dict(more=m)) if 'PIN 20000000110000' in t]
ok('side lot: the report names the parcel, asks whether it is in the sale, and prints no name',
   len(said) == 1 and 'ask whether this parcel is in the sale' in said[0] and '6915 S Wabash Ave' in said[0] and PERSON not in json.dumps(m)
   and 'EXAMPLE' not in ' '.join(t for t, _, _ in deal.more_lines(dict(more=m))), said)
whole = BLOCK
BLOCK = [whole[0]]
m = deal.more_records('6913 S WABASH AVE', '20000000100000')
ok('side lot: none found prints nothing', m.get('next_door') == [] and not any('parcel number' in t for t, _, _ in deal.more_lines(dict(more=m))), m.get('next_door'))
BLOCK = OSError('portal timed out')
m = deal.more_records('6913 S WABASH AVE', '20000000100000')
ok('side lot: a failed lookup is reported, and the tax-bill line still prints',
   'next_door' not in m and bool(m.get('owner')) and any(k == 'U' and 'Side lot' in t and 'lookup failed (portal timed out)' in t
                                                         for t, k, _ in deal.more_lines(dict(more=m))), sorted(m))
BLOCK = [dict(pin='2000000%07d' % i, prop_address_full='1 S WABASH AVE', **mine) for i in range(1000)]
m = deal.more_records('6913 S WABASH AVE', '20000000100000')
ok('side lot: a row limit is reported, never silent', 'too many parcels' in (m.get('next_door_error') or ''), m.get('next_door_error'))
ok('side lot: an old saved lookup without the key prints nothing',
   not any('parcel number' in t for t, _, _ in deal.more_lines(dict(more=dict(owner=m['owner'])))))

print('more records: all pass' if not bad else f'more records: {len(bad)} FAILED')
sys.exit(1 if bad else 0)
