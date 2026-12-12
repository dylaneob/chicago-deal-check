#!/usr/bin/env python3
"""The tax-deed list (`taxdeeds.py`), with no internet.

    python3 tests/taxdeeds.py

What is checked: a person's name never comes out (not as a company, a seller or a buyer, and not in the saved Clerk file);
public bodies and land trusts are told apart from companies; one company's spellings are joined (the Clerk shortens words,
old records cut names at 25 letters) and two different companies are not; deeds from the Circuit Court Clerk are not
counted as tax deeds; a ZIP or type narrows the counts; the saved Clerk file says how far it was searched.
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import taxdeeds as T

bad = []
def ok(name, cond, got=None):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else f'  (got {got!r})'))
    if not cond:
        bad.append(name)

# who is who
people = ['PAT Q EXAMPLE', 'RAJ DEV SHARMA', 'MARY FIN JONES', 'JOHN CAP', 'DEV PATEL', 'MARIA HOLDINGSWORTH', 'SMITH JOHN & JANE',
          'EQUITY TRUST COMPANY, CUSTODIAN FBO PAT Q EXAMPLE', 'EQUITY TRUST CO FBO PAT Q EXAMPLE IRA', 'IRA SERVICES TRUST CO CUST FBO PAT EXAMPLE',
          'PAT Q EXAMPLE ROTH IRA LLC', 'NUVIEW TRUST CO F/B/O PAT EXAMPLE']
ok('people are people, even with a short business word in the name (Dev, Cap, Fin) or held in a retirement account (FBO, IRA, custodian)', all(T.kind(n) == 'person' for n in people),
   {n: T.kind(n) for n in people})
gov = ['COUNTY OF COOK, D/B/A COO', 'COOK COUNTY LAND BK AUTH', 'COOK COUNTY LAND BANK AUTHORITY', 'CITY OF CHICAGO', 'VILLAGE OF ROBBINS',
       'COMMUNITY INITIATIVES INC']
ok('the Land Bank, the City, towns and the City\'s nonprofit buyer are public bodies, not investors', all(T.kind(n) == 'government' for n in gov),
   {n: T.kind(n) for n in gov})
ok('a land trust is a land trust (its owner is hidden)', T.kind('CHICAGO TITLE LAND TRUST CO TR# 8002') == 'land trust', T.kind('CHICAGO TITLE LAND TRUST CO TR# 8002'))
orgs = ['WHEELER FIN INC', 'WHEELER FINANCIAL, INC.', 'FIRST NATIONAL ACQUISITIO', 'EDIFICE GENERAL CONSTRUCTI', 'JEHM FINANCIAL',
        'LONGSTREET CAPITAL FUNDIN', 'SWEET HOME CHICAGO MANAGE', 'SEEM GRP LLC', 'M&O PARTNER HOLDINGS LLC']
ok('companies are companies, in full, as the Clerk shortens them, and cut at 25 letters', all(T.kind(n) == 'organization' for n in orgs),
   {n: T.kind(n) for n in orgs})
ok('shown() gives a person only as "a person"', T.shown('PAT Q EXAMPLE') == 'a person' and T.shown('') == 'not recorded'
   and T.shown('CORTEZZ LLC') == 'CORTEZZ LLC', (T.shown('PAT Q EXAMPLE'), T.shown('')))

# one company, many spellings
pairs = [('WHEELER FINANCIAL, INC.', 'WHEELER FIN INC'), ('LONGSTREET CAPITAL FUNDIN', 'LONGSTREET CAP FUNDG LLC'),
         ('SEEM GROUP LLC', 'SEEM GRP LLC'), ('M&O PARTNER HOLDINGS, LLC', 'M & O PARTNER HOLDINGS LLC'),
         ('ED INVESTMENTS &AMP; CONS', 'ED INV CONST INC'), ('MAHARAJA LLC SERIES 6', 'MAHARAJA LLC SERIES 5'),
         ('AXERT LLC - 4381 SERIES', 'AXERT LLC'), ('FIRST NATL ACQUISITIONS LLGWHICH', 'FIRST NATIONAL ACQUISITIONS LLC')]
ok('one company\'s spellings share a key', all(T.key(a) == T.key(b) for a, b in pairs), [(a, T.key(a), T.key(b)) for a, b in pairs if T.key(a) != T.key(b)])
m = T.merge_keys([T.key('FIRST NATIONAL ACQUISITIO'), T.key('FIRST NATIONAL ACQUISITIONS LLC')])
ok('a name cut at 25 letters joins the full name it starts', m[T.key('FIRST NATIONAL ACQUISITIO')] == T.key('FIRST NATIONAL ACQUISITIONS LLC'), m)
m2 = T.merge_keys([T.key('RED PINE PROPERTIES LLC'), T.key('RED CHERRY PROPERTIES LLC'), T.key('SABRE INV LLC'), T.key('SABRE INVESTMENTS GROUP LLC')])
ok('two different companies are not joined', len(set(m2.values())) == 4, m2)

# what counts as a tax deed in the sales file
ok('a County Clerk deed is a tax deed', T.is_deed({'seller_name': 'COOK COUNTY CLERK'}) and T.is_deed({'seller_name': 'DAVID D ORR COUNTY CLERK'}))
ok('a Circuit Court Clerk deed is not', not T.is_deed({'seller_name': 'CLERK OF THE CIRCUIT COURT OF COOK COUNTY'}))
ok('the state form\'s "Tax Deed" counts', T.is_deed({'seller_name': 'SOMEONE', 'mydec_deed_type': 'Tax Deed'}))

# the Clerk import: no person kept, no circuit deed, how far it was searched
raw = [dict(doc='1', rec='1/14/2021', exe='12/17/2020', type='DEED', **{'from': 'COOK COUNTY CLERK'}, to='PAT Q EXAMPLE',
            pin='16-14-214-001-0000 1 W EXAMPLE ST, CHICAGO', win='1/1/2021'),
       dict(doc='2', rec='2/3/2026', exe='1/20/2026', type='DEED', **{'from': 'COUNTY CLERK OF COOK COUNTY'}, to='CORTEZZ LLC',
            pin='16-14-214-002-0000 2 W EXAMPLE ST, CHICAGO', win='2/1/2026'),
       dict(doc='3', rec='9/3/2026', exe='9/1/2026', type='DEED', **{'from': 'CLERK OF THE CIRC CRT OF COOK COUNTY'}, to='GOOD CO LLC',
            pin='16-14-214-003-0000 3 W EXAMPLE ST, CHICAGO', win='9/1/2026'),
       dict(doc='4', rec='11/20/2026', exe='11/2/2026', type='DEED', **{'from': 'COOK COUNTY CLERK'}, to='CHICAGO TITLE LAND TRUST CO TR# 9',
            pin='16-14-214-004-0000 4 W EXAMPLE ST, CHICAGO', win='11/16/2026')]
tmp_in, tmp_out = ROOT / 'tests' / '_taxdeeds_raw.json', ROOT / 'tests' / '_taxdeeds_clerk.json'
try:
    tmp_in.write_text(json.dumps(raw))
    D = T.import_clerk(tmp_in, tmp_out, read='2026-12-12')
    text = tmp_out.read_text()
finally:
    for f in (tmp_in, tmp_out):
        f.unlink(missing_ok=True)
ok('the saved Clerk file never holds a person\'s name', 'PAT Q EXAMPLE' not in text and 'A PERSON' in text, text[:200])
ok('a Circuit Court Clerk deed is left out of the Clerk file', [d['doc'] for d in D['deeds']] == ['1', '2', '4'], [d['doc'] for d in D['deeds']])
ok('a land trust is kept as "A LAND TRUST"', D['deeds'][-1]['to'] == 'A LAND TRUST', D['deeds'][-1])
ok('the file says how far it was searched and the newest deed found', D['searched_to'] == '2026-11-30' and D['through'] == '2026-11-20',
   (D['searched_to'], D['through']))
ok('the deed date is the date signed, the parcel number has no dashes', D['deeds'][1]['date'] == '2026-01-20' and D['deeds'][1]['pin'] == '16142140020000',
   D['deeds'][1])

# the saved Clerk file in the repo
CF = ROOT / 'data' / 'taxdeeds-clerk.json'
if CF.exists():
    C = json.loads(CF.read_text())
    names = {d['to'] for d in C['deeds']}
    leaked = sorted(n for n in names if n not in ('A PERSON', 'A LAND TRUST', '') and (T.kind(n) == 'person' or re.search(r'\bFBO\b|\bIRA\b|CUSTODIAN', n)))
    ok('data/taxdeeds-clerk.json: every name is a company or public body', not leaked, leaked[:10])
    ok('data/taxdeeds-clerk.json: no Circuit Court Clerk deed', not any('CIRC' in d.get('grantor', '') for d in C['deeds']))
else:
    ok('data/taxdeeds-clerk.json is in the repo', False, 'missing')

# a ZIP narrows the counts
P = lambda z, took, sold_by, months=None, price=None, t='house', dd='2024-01-01': dict(pin='1', address='x', city='Chicago', zip=z, type=t,
     deed_date=dd, took=took, sale_date='2024-06-01' if sold_by else None, months=months, price=price, parcels=None, sold_by=sold_by, buyer='a person')
o = dict(name='CORTEZZ LLC', key='CORTEZZ', n=3, properties=[P('60624', True, 'this company', 5, 40000), P('60624', True, None),
                                                             P('60644', True, 'this company', 9, 90000, t='2-6 unit apartment building')])
z = T.narrow([o], '60624')[0]
ok('a ZIP recounts the company on that ZIP only', (z['n'], z['took'], z['sold'], z['median_price']) == (2, 2, 1, 40000), (z['n'], z['took'], z['sold'], z['median_price']))
t = T.narrow([o], None, '2-6')[0]
ok('a type recounts the company on that type only', (t['n'], t['sold'], t['median_months']) == (1, 1, 9), (t['n'], t['sold'], t['median_months']))
ok('a company with nothing in the ZIP drops out', T.narrow([o], '60612') == [])

# call first: who sells what it takes, and the file for a skip-trace tool
def P(pin, deed, took=True, sale=None, mine=True, addr='1 N Test St', z='60624'):
    return dict(pin=pin, address=addr, city='CHICAGO', zip=z, type='house', deed_date=deed, took=took, sale_date=sale,
                months=3 if sale else None, price=90000 if sale else None, parcels=None,
                sold_by=('this company' if mine else 'a person') if sale else None, buyer='a person' if sale else None)
def O(name, ps, recent=None):
    mine = [p for p in ps if p['sold_by'] == 'this company']
    return dict(name=name, properties=ps, median_months=3 if mine else None, median_price=90000 if mine else None, recent=recent)
seller = O('FAST SELLER LLC', [P(f'1{i:013d}', '2024-01-01', sale='2025-02-01') for i in range(5)] + [P('20000000000009', '2025-06-01', addr='9 S Held Ave')])
older = O('OLD SELLER LLC', [P(f'3{i:013d}', '2019-01-01', sale='2020-01-01') for i in range(6)])
keeper = O('KEEPER LLC', [P(f'4{i:013d}', '2025-01-01', sale='2025-05-01') for i in range(5)] + [P(f'5{i:013d}', '2025-01-01') for i in range(6)])
few = O('FEW LLC', [P(f'6{i:013d}', '2025-01-01', sale='2025-05-01') for i in range(4)])
busy = O('BUSY LLC', [P(f'7{i:013d}', '2023-01-01', sale='2025-03-01') for i in range(8)])
R = T.call_first([seller, older, keeper, few, busy])
names = [r['name'] for r in R]
ok('call first keeps a company that sold 5+ of its tax-deed properties, half or more, and is active since 2025',
   names == ['BUSY LLC', 'FAST SELLER LLC'], names)
ok('call first drops one that sold under half, one under 5, and one not active since 2025', not {'KEEPER LLC', 'FEW LLC', 'OLD SELLER LLC'} & set(names))
ok('a company with an old record but a recorded sale in 2025 counts as active',
   'OLD SELLER LLC' in [r['name'] for r in T.call_first([O('OLD SELLER LLC', older['properties'], recent=dict(last='2025-03-01'))])])
ok('call first counts only properties the company both took and sold (not ones a sister company took)',
   T.call_first([O('SISTER SELLER LLC', [P(f'8{i:013d}', '2025-01-01', took=False, sale='2025-05-01') for i in range(6)] + [P(f'9{i:013d}', '2025-01-01') for i in range(2)])]) == [])
# a person's name inside a company's name is cut out
mixed = {'DISCOVERY INVESTMENTS AND ACQUISITIONS LLC., SIGNED BY PAT Q EXAMPLE, SOLE MANAGER-MEMBER': 'DISCOVERY INVESTMENTS AND ACQUISITIONS LLC.',
         'PAT Q EXAMPLE AS MANAGER OF EXAMPLE EQUITY, LLC': 'EXAMPLE EQUITY, LLC',
         'PAT EXAMPLE AND HELPING HANDS GLOBAL MINISTRY, INC.': 'HELPING HANDS GLOBAL MINISTRY, INC.',
         'VENTURE FOUR LLC; PAT Q EXAMPLE AND LARA LEGACY INVESTMENTS LLC': 'VENTURE FOUR LLC'}
ok("a person's name inside a company's name is cut out (signed by, as manager of, a person and a company, several grantees)",
   all(T.shown(k) == v for k, v in mixed.items()), {k: T.shown(k) for k in mixed})
keep = ['URBAN DESIGN AND CONSTRUCTION LLC', 'IDEAL DESIGN & RENOVATION LLC', 'A & A INVESTMENT GROUP LLC', 'ALBANY BK AND TRUST COMPANY N A']
ok('a company name with AND or & in it is left whole', all(T.shown(k) == k for k in keep), {k: T.shown(k) for k in keep})
rows = list(T.call_first_rows(R))
ok('the file has one row per company, ranked, with a property it still holds (or none) and its parcel number',
   rows[1][:2] == [2, 'FAST SELLER LLC'] and rows[1][9] == '9 S Held Ave' and rows[1][13] == '20000000000009' and rows[0][9] == ''
   and len(rows[0]) == len(T.CSV_HEAD), rows)
ok('the file names companies only: no person, no phone', all(T.kind(r[1]) == 'organization' for r in rows)
   and not any('PHONE' in h.upper() for h in T.CSV_HEAD))

print('taxdeeds: ' + ('all pass' if not bad else f'{len(bad)} FAILED: ' + '; '.join(bad)))
sys.exit(1 if bad else 0)
