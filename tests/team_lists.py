#!/usr/bin/env python3
"""The three team lists (`wholesalers.py`, `lenders.py`, `contractors.py`), with no internet.

    python3 tests/team_lists.py

What is checked: a person's name never comes out (a person who lends, a loan from a person's retirement account, a
contractor registered under a person's name, a person who resells fast); banks are told from private lenders; a home
buyer's own mortgage is left out of the lender list; one series LLC is one lender; a wholesaler is the buyer of one sale
and the seller of the next, and two different companies are not joined; permit contacts are sorted by trade and owners
are never counted as contractors; the saved Clerk file holds organizations only.
"""
import json, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import deal, lenders as L, contractors as K, wholesalers as W, taxdeeds as T

bad = []
def ok(name, cond, got=None):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else f'  (got {got!r})'))
    if not cond:
        bad.append(name)

# wholesalers: the same company on both sides
ok('a wholesaler is the buyer of one sale and the seller of the next',
   W.same_company('GRANDVIEW CAPITAL, LLC', 'GRANDVIEW CAPITAL LLC') and W.same_company('NATIONAL FAST OFFER LLC', 'NATL FAST OFFER LLC'))
ok('two different companies are not joined', not W.same_company('SECOND CITY EQUITY LLC', 'SECOND CITY RENEWAL LLC')
   and not W.same_company('', 'ABC HOMES LLC'))

# contractors: trades
cases = {'CONTRACTOR-GENERAL CONTRACTOR': 'general', 'GENERAL CONTRACTOR': 'general', 'ELECTRICAL CONTRACTOR': 'electrical',
         'CONTRACTOR-PLUMBER/PLUMBING': 'plumbing', 'CONTRACTOR-VENTILATION': 'heating and cooling', 'CONTRACTOR-REFRIGERATION': 'heating and cooling',
         'MASON CONTRACTOR': 'masonry', 'OWNER AS GENERAL CONTRACTOR': None, 'OWNER': None, 'EXPEDITOR': None, 'ARCHITECT': None, '': None}
ok('permit contacts are sorted by trade; an owner is never a contractor', all(K.trade(k) == v for k, v in cases.items()),
   {k: K.trade(k) for k in cases})
ok('a contractor under a person\'s own name is not shown', T.kind('PAT Q EXAMPLE') == 'person' and T.kind('ECO-LIFE DESIGNING, LLC') == 'organization')

# lenders: import from made-up Clerk rows, with no internet
deal.by_pins = lambda *a, **k: [dict(pin='00000000000005', sale_date='2025-03-01T00:00:00.000', seller_name='SELLCO HOLDINGS LLC')]
raw = {
 '00000000000001': dict(buy='2025-01-10', loan=dict(no='1', rec='2025-01-20', amount=300000, grantors=['FLIPCO LLC'], grantees=['KIAVI FUNDG INC'])),
 '00000000000002': dict(buy='2025-01-10', loan=dict(no='2', rec='2025-01-20', amount=200000, grantors=['FLIPCO LLC'], grantees=['PAT Q EXAMPLE'])),
 '00000000000003': dict(buy='2025-01-10', loan=dict(no='3', rec='2025-01-20', amount=200000, grantors=['FLIPCO LLC'],
                                                    grantees=['EQUITY TRUST CO', 'CUSTODIAN FBO PAT Q EXAMPLE IRA'])),
 '00000000000004': dict(buy='2025-01-10', loan=dict(no='4', rec='2025-01-20', amount=400000, grantors=['PAT Q EXAMPLE'],
                                                    grantees=['BIG HOME MTG CORP', 'MORTGAGE ELECTRONIC REGISTRATION SYSTEMS INC'])),
 '00000000000005': dict(buy='2025-03-01', loan=dict(no='5', rec='2025-03-05', amount=100000, grantors=['FLIPCO LLC'], grantees=['SELLCO HOLDINGS LLC'])),
 '00000000000006': dict(buy='2025-01-10', loan=dict(no='6', rec='2025-01-20', amount=250000, grantors=['FLIPCO LLC'], grantees=['LOAN FUNDER LLC SERIES 12345'])),
 '00000000000007': dict(buy='2025-01-10', loan=dict(no='7', rec='2025-01-20', amount=250000, grantors=['FLIPCO LLC'], grantees=['OLD SECOND NATL BK'])),
}
tmp = Path(tempfile.mkdtemp())
(tmp / 'raw.json').write_text(json.dumps(raw))
D = L.import_clerk([tmp / 'raw.json'], out=tmp / 'lenders.json')
text = (tmp / 'lenders.json').read_text()
ok('no person\'s name is saved: not a person who lends, not a retirement account, not a borrower', 'EXAMPLE' not in text and 'FLIPCO' not in text, text[:300])
kinds = {r['pin'][-1]: r['lenders'][0]['kind'] for r in D['loans']}
ok('a person who lends and a retirement account are kept as kinds', kinds.get('2') == 'person' and kinds.get('3') == 'retirement', kinds)
ok('a loan made by the seller is marked as seller financing', any(r['lenders'][0]['seller'] for r in D['loans'] if r['pin'].endswith('5')))
ok('banks are told from private lenders', L.lender_kind('OLD SECOND NATL BK') == 'bank' and L.lender_kind('KIAVI FUNDG INC') == 'private'
   and L.lender_kind('FIRST MIDWEST BK') == 'bank' and L.lender_kind('COMMERCIAL LENDER LLC') == 'private')
F0 = {f'0000000000000{i}': dict(pin=f'0000000000000{i}', reno=True, buy_date='2025-01-10', buy_price=150000, date='2025-09-01', price=400000,
                                 ca='AUSTIN', zip='60644', units=2) for i in range(1, 8)}
real_load, real_file = deal.load, L.FILE
deal.load = lambda n: dict(flips=list(F0.values()), addr={}) if n == 'comps.json' else real_load(n)
L.FILE = tmp / 'lenders.json'
R = L.build(kinds=('all',))
names = [x['name'] for x in R['lenders']]
ok('a home buyer\'s own mortgage is left out', 'BIG HOME MTG CORP' not in names and R['read']['counts'].get('home loan to a person') == 1, R['read']['counts'])
ok('one series LLC is one lender, shown without the series number', 'LOAN FUNDER LLC' in names, names)
deal.load, L.FILE = real_load, real_file

# the saved Clerk file
p = ROOT / 'data' / 'lenders-clerk.json'
if p.exists():
    S = json.loads(p.read_text())
    shown = [x['name'] for r in S['loans'] for x in r['lenders'] if x['name']]
    ok(f'the saved Clerk file names organizations only ({len(shown)} names)', all(T.kind(n) == 'organization' and not L.IRA.search(n) for n in shown),
       [n for n in shown if T.kind(n) != 'organization' or L.IRA.search(n)][:5])
    ok('the saved Clerk file keeps no borrower name', all(set(r) == {'pin', 'doc', 'rec', 'amount', 'borrower', 'mers', 'lenders'}
                                                      and r['borrower'] in ('organization', 'person', 'land trust', 'government', 'unknown') for r in S['loans']))
print('all pass' if not bad else f'{len(bad)} failed')
sys.exit(1 if bad else 0)
