#!/usr/bin/env python3
"""Seller terms (part of the price now, part years later), the sell-it view and the flat private-lender fee. Runs offline.

    python3 tests/terms.py

What is checked: the arithmetic against sums done here by hand; that none of the three changes the check result or any other
number unless it is switched on; that the team's saved numbers switch them on and are named; that a typed-in mistake is
stopped with a plain message.
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEAM = ROOT / 'data' / 'team.json'
DEAL = [sys.executable, '-I', str(ROOT / 'scripts' / 'deal.py')]
RUN = DEAL + ['run', '--zip', '60624', '--units', '2', '--sf', '2400']
FIX = [sys.executable, '-I', str(ROOT / 'tests' / 'evals' / 'fixture.py'), '3527-w-jackson', 'check', '--price', '270000']
bad = []


def ok(name, cond, got=None):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else f'  (got {got!r})'))
    if not cond:
        bad.append(name)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def js(cmd):
    code, out = run(cmd + ['--json'])
    return json.loads(out) if code == 0 else sys.exit('could not run: ' + ' '.join(cmd[3:]) + '\n' + out[-400:])


def near(a, b, tol=1.0):
    return abs(a - b) <= tol


def main():
    """The test runs on the public defaults. Saved team numbers are set aside while it runs and put back after, pass or fail."""
    kept = TEAM.with_name('team.json.kept-during-test')
    if TEAM.exists():
        TEAM.replace(kept)
    try:
        checks()
    finally:
        if kept.exists():
            kept.replace(TEAM)
            print('Your saved team numbers were set aside for this test and are back in data/team.json.')


def checks():
    # ---- seller terms, the simplest case: nothing but the price, the loan and the split
    plain = ['--price', '120000', '--rehab-total', '0', '--hold', '1', '--close', '0', '--rc', '0']     # 1 month is the least the tool takes
    j = js(RUN + plain + ['--carry', '30', '--carry-years', '6', '--loan', '90000'])
    t = j['check']['seller_terms']
    ok('paid at closing = 70% of the price', near(t['now'], 84000), t['now'])
    ok('paid later = 30% of the price, no interest', near(t['later'], 36000) and near(t['due'], 36000), (t['later'], t['due']))
    ok('cash left at closing = loan - first part - the one month of holding, when there are no other costs',
       near(t['cash_at_closing'], 6000 - j['result']['holding']) and j['result']['all_in'] == 120000 + j['result']['holding'], t['cash_at_closing'])
    ok('owed on day one = loan + later part', near(t['owed_day_one'], 126000), t['owed_day_one'])
    ok('set aside each month = later part / months', near(t['set_aside'], 36000 / 72, .01), t['set_aside'])
    rate, term = j['inputs']['rate'], j['inputs']['term']
    m = rate / 1200
    pay = 90000 * m / (1 - (1 + m) ** -(term * 12))
    bal = 90000.0
    for _ in range(72):                       # month by month, the long way
        bal = bal * (1 + m) - pay
    ok('loan payment matches a hand sum', near(t['payment'], pay, .01), (t['payment'], pay))
    ok('loan balance in year 6 matches a month-by-month sum', near(t['loan_balance_then'], bal), (t['loan_balance_then'], bal))
    ok('owed in year 6 = balance + later part', near(t['owed_then'], bal + 36000), t['owed_then'])
    ok('worth needed to refinance it = owed / loan percent', near(t['worth_needed_then'], (bal + 36000) / (j['inputs']['ltv'] / 100)), t['worth_needed_then'])
    ok('kept each month = income after costs - loan payment', near(t['keep'], j['result']['noi'] / 12 - pay, .01), t['keep'])
    ok('kept after setting aside', near(t['keep_after_set_aside'], t['keep'] - t['set_aside'], .01))

    j2 = js(RUN + plain + ['--carry', '30', '--carry-years', '6', '--loan', '90000', '--carry-rate', '5'])
    ok('interest on the later part compounds yearly', near(j2['check']['seller_terms']['due'], 36000 * 1.05 ** 6), j2['check']['seller_terms']['due'])

    # ---- costs come out of the closing cash
    j3 = js(RUN + ['--price', '120000', '--rehab-total', '5000', '--carry', '30', '--carry-years', '6', '--loan', '90000'])
    t3, y3 = j3['check']['seller_terms'], j3['result']
    want = 90000 * (1 - j3['inputs']['rc'] / 100) - (y3['all_in'] - 36000)
    ok('closing cash = loan less loan costs, less everything spent except the later part', near(t3['cash_at_closing'], want), (t3['cash_at_closing'], want))

    # ---- default loan: the lender's percent of the LOWER of price and worth, never more than the rent carries
    j4 = js(RUN + ['--price', '120000', '--rehab-total', '5000', '--carry', '30', '--carry-years', '6'])
    t4 = j4['check']['seller_terms']
    cap = j4['inputs']['ltv'] / 100 * min(120000, j4['result']['arv'])
    ok('no --loan: sized on the lower of price and worth', near(t4['loan'], min(cap, j4['result']['loan'])) and not t4['loan_entered'], t4['loan'])

    # ---- flags say the plain thing
    j5 = js(RUN + ['--price', '300000', '--rehab-total', '0', '--carry', '50', '--carry-years', '3', '--loan', '100000'])
    f5 = ' '.join(j5['check']['seller_terms']['flags'])
    ok('cash needed at closing is flagged', 'of cash at closing' in f5 and j5['check']['seller_terms']['cash_at_closing'] < 0, f5)
    j6 = js(RUN + ['--price', '300000', '--rehab-total', '0', '--carry', '50', '--carry-years', '2', '--loan', '340000', '--arv', '320000'])
    f6 = ' '.join(j6['check']['seller_terms']['flags'])
    ok('owing more than the worth is flagged', 'More is owed on day one' in f6, f6)
    ok('rent that carries the loan but not the savings is flagged', 'but not saving for the later part' in f6, f6)
    j7 = js(RUN + ['--price', '300000', '--rehab-total', '0', '--carry', '50', '--carry-years', '2', '--loan', '700000'])
    f7 = ' '.join(j7['check']['seller_terms']['flags'])
    ok('rent that cannot carry the loan is flagged, and so is the lender test', 'does not cover the loan payment' in f7 and 'income test fails' in f7, f7)

    # ---- off by default, and switching it on moves no other number
    a = js(RUN + ['--price', '120000'])
    b = js(RUN + ['--price', '120000', '--carry', '30', '--carry-years', '6'])
    ok('no --carry: no seller terms in the output', a['check']['seller_terms'] is None)
    ok('seller terms change no number and not the check result',
       a['result'] == b['result'] and a['check']['result'] == b['check']['result'] and a['scenarios'] == b['scenarios'])
    _, ra = run(RUN + ['--price', '120000'])
    _, rb = run(RUN + ['--price', '120000', '--carry', '30', '--carry-years', '6'])
    ok('report: the section appears only with --carry', '## Seller terms' not in ra and '## Seller terms' in rb and 'On the seller terms entered' in rb)
    ok('report: little rehab gets the as-is warning, a real rehab does not',
       'only holds if this' in run(RUN + ['--price', '120000', '--rehab-total', '0', '--carry', '30', '--carry-years', '6'])[1] and 'only holds if this' not in rb)
    ok('report: says it is not legal advice and what to ask', 'not legal advice' in rb and 'second debt to the seller' in rb)

    # ---- mistakes are stopped
    code, out = run(RUN + ['--price', '120000', '--carry', '30'])
    ok('--carry without the years is stopped with a plain message', code != 0 and '--carry-years' in out, out[-200:])
    code, out = run(RUN + ['--price', '120000', '--loan', '50000'])
    ok('--loan without --carry is stopped', code != 0 and '--carry' in out, out[-200:])
    code, out = run(RUN + ['--price', '120000', '--carry', '130', '--carry-years', '5'])
    ok('--carry over 99 is stopped', code != 0 and '1 to 99' in out, out[-200:])

    # ---- the sell-it view
    s = a['check']['if_sold']
    y = a['result']
    more = 2 * y['holding'] / a['inputs']['hold']
    ok('sell-it view: selling costs default to 7% of the sale price', s['selling_pct'] == 7 and near(s['selling_costs'], y['arv'] * .07), s)
    ok('sell-it view: 2 more months of holding', near(s['extra_holding'], more), (s['extra_holding'], more))
    ok('sell-it view: left = worth - selling costs - all in - extra holding', near(s['left'], y['arv'] * .93 - y['all_in'] - more), s['left'])
    s6 = js(RUN + ['--price', '120000', '--sell', '6'])['check']['if_sold']
    ok('--sell 6 lowers the selling costs', near(s6['selling_costs'], y['arv'] * .06) and s6['left'] > s['left'], s6)
    ok('report: the sell-it section is always there', '## If it is sold when the work is done' in ra)

    # ---- the flat private-lender fee
    p = js(RUN + ['--price', '120000', '--pts', '20'])
    yp = p['result']
    fee = (y['buy_closing'] + y['holding']) * .20
    ok('no --pts: no fee', y['private_fee'] == 0)
    ok('--pts 20: fee = 20% of buying and holding costs', near(yp['private_fee'], fee), (yp['private_fee'], fee))
    ok('--pts 20: all in rises by exactly the fee', near(yp['all_in'], y['all_in'] + fee), (yp['all_in'], y['all_in'] + fee))
    ok('--pts 20: the fee row is in Money in, and does not claim the fee ignores the months',
       'Private lender fee (20% of the' in run(RUN + ['--price', '120000', '--pts', '20'])[1]
       and '5 months or 12' not in run(RUN + ['--price', '120000', '--pts', '20'])[1])
    grades = [js(RUN + ['--price', '200000', '--pts', v])['check']['result'] for v in ('0', '60')]
    ok('--pts is a real cost: a large fee can lower the check result (the docs say so)', grades[0] != grades[1], grades)
    both = run(RUN + ['--price', '120000', '--pts', '20', '--carry', '30', '--carry-years', '6'])[1]
    ok('seller terms with a lender fee: the cash row names the fee', 'rehab, holding and the private lender fee)' in both)
    pj = js(RUN + ['--price', '120000', '--pts', '20', '--hold', '4'])
    want = 2 * pj['result']['holding'] / 4 * 1.2
    prow = [l for l in run(RUN + ['--price', '120000', '--pts', '20', '--hold', '4'])[1].split('\n') if 'more months of holding' in l][0]
    ok('sell-it view with a lender fee: 2 more months of holding carry the fee, and the row says so',
       near(pj['check']['if_sold']['extra_holding'], want) and 'with the 20% private lender fee on them' in prow
       and 'private lender fee' not in [l for l in ra.split('\n') if 'more months of holding' in l][0], (pj['check']['if_sold']['extra_holding'], want))
    f5, f12 = (js(RUN + ['--price', '120000', '--pts', '3', '--hold', h])['result'] for h in ('5', '12'))
    ok('--pts: the fee is the same percent at 5 and 12 months, of a base that grows with the months',
       near(f5['private_fee'], (f5['buy_closing'] + f5['holding']) * .03) and near(f12['private_fee'], (f12['buy_closing'] + f12['holding']) * .03)
       and f12['private_fee'] > f5['private_fee'], (f5['private_fee'], f12['private_fee']))
    r7 = run(RUN + ['--price', '120000', '--sell', '7'])[1]
    ok('selling costs: the default is labelled an allowance, a typed 7 is labelled entered',
       'an allowance: set yours with --sell' in ra and 'an allowance: set yours with --sell' not in r7
       and [l for l in r7.split('\n') if l.startswith('| Selling costs (7%')][0].count('entered') == 1)
    mp = p['max_price_all_cash_back']
    z = js(RUN + ['--price', str(round(mp, 2)), '--pts', '20'])
    ok('--pts 20: at the "most we could pay" price the refinance returns every dollar', abs(z['result']['cash']) < 5, z['result']['cash'])

    # ---- the team's saved numbers switch seller terms on and are named
    try:
        for k, v in (('carry', '30'), ('carry_years', '6'), ('pts', '20'), ('sell', '6')):
            code, out = run(DEAL + ['team', 'set', k, v, '--who', 'Test partner'])
            ok(f'team set {k} {v}', code == 0, out[-200:])
        _, rep = run(FIX)
        jt = json.loads(run(FIX + ['--json'])[1])
        ok('team carry: seller terms appear with no flag typed', jt['check']['seller_terms'] and jt['check']['seller_terms']['pct_later'] == 30
           and jt['check']['seller_terms']['years'] == 6)
        ok('team numbers are named in the report', 'Test partner' in rep and 'team number' in rep.lower())
        ok('team pts and sell are used', near(jt['result']['private_fee'], (jt['result']['buy_closing'] + jt['result']['holding']) * .2)
           and jt['check']['if_sold']['selling_pct'] == 6)
        ok('a saved lookup also says whether the seller could wait', any('tax bill goes to' in x.lower() for x in jt['check']['seller_could_wait'] or []),
           jt['check'].get('seller_could_wait'))
        jo = json.loads(run(FIX + ['--json', '--carry', '0', '--pts', '0'])[1])
        ok('a typed 0 switches the team number off for one run', jo['check']['seller_terms'] is None and jo['result']['private_fee'] == 0)
        code, out = run(DEAL + ['team', 'set', 'carry_years', '0', '--who', 'x'])
        ok('team set carry_years 0 is refused', code != 0, out[-150:])
        code, out = run(DEAL + ['team', 'names'])
        ok('team names lists the new numbers', all(k in out for k in ('carry_years', 'carry_rate', 'pts', 'sell')))
    finally:
        run(DEAL + ['team', 'clear'])
    ok('cleared: no team file left', not TEAM.exists())
    base = json.loads(run(FIX + ['--json'])[1])
    ok('after clearing, the homework building is back to no seller terms and no fee',
       base['check']['seller_terms'] is None and base['result']['private_fee'] == 0)
    print('terms: ' + ('all pass' if not bad else f'{len(bad)} FAILED: ' + '; '.join(bad)))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
