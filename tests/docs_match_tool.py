#!/usr/bin/env python3
"""The numbers quoted in the hand-written guides must be the numbers the tool gives today.
Runs the homework building, and the extra-credit buildings, from their saved records (no internet) and looks for each
figure in each guide.

    python3 tests/docs_match_tool.py
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = [sys.executable, '-I', str(ROOT / 'tests' / 'evals' / 'fixture.py'), '3527-w-jackson', 'check', '--price', '270000']
MAIN = ['--units', '3', '--beds', '3,3,2', '--sf', '3600', '--rehab-total', '250000', '--hold', '9']


def run(extra):
    return json.loads(subprocess.run(FIX + extra + ['--json'], capture_output=True, text=True, check=True).stdout)


def usd(n, to=1):
    return '${:,.0f}'.format(round(n / to) * to)


def main():
    m, d = run(MAIN), run([])
    y, c, S = m['result'], m['check'], m['inputs']
    before = y['keep'] + (y['tax_full'] - S['tax_now']) / 12          # monthly cash until the reassessment reaches the bill
    exact = {
        'worth after rehab': usd(y['arv']), 'all in': usd(y['all_in']), 'value created': usd(y['value_created']),
        'buy closing': usd(y['buy_closing']), 'holding': usd(y['holding']), 'loan': usd(y['loan']),
        'cash left in': usd(-y['cash']), 'worth needed': usd(c['worth_needed_all_cash_back']),
        'rent a month': usd(y['rent_month']), 'income after costs a month': usd(y['noi'] / 12),
        'mortgage a month': usd(y['mortgage_year'] / 12), 'kept each month': usd(y['keep']),
        'kept until reassessment': usd(before), 'tax now': usd(S['tax_now']), 'tax after': usd(y['tax_full']),
        'coverage ratio': f"{y['lender_dscr']:.2f}", '2-flat value created': usd(d['result']['value_created']),
        'worth 10% less: value created': usd(y['value_created'] - .1 * y['arv'], 100).replace('$-', '−$'),
    }
    rounded = {
        'worth after rehab': usd(y['arv']), 'all in': usd(y['all_in'], 1000), 'value created': usd(y['value_created'], 1000),
        'kept each month': usd(y['keep'], 10), 'kept until reassessment': usd(before, 10), 'cash left in': usd(-y['cash'], 1000),
    }
    docs = {'references/teach.md': exact, 'HOMEWORK.md': rounded,
            'examples/3527-w-jackson/README.md': {k: exact[k] for k in ('worth after rehab', 'all in', 'value created', 'cash left in',
                                                                         'loan', 'holding', 'mortgage a month', 'tax after', 'tax now')}}
    # the extra-credit write-up: the homework building and the alternatives, each from its saved records
    def other(name, price, beds, level, *more):
        cmd = [sys.executable, '-I', str(ROOT / 'tests' / 'evals' / 'fixture.py'), name, 'check', '--price', str(price), '--beds', beds,
               '--rehab', level, '--hold', '9', *more, '--json']
        return json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    vc = lambda r: usd(r['result']['value_created']).replace('$-', '−$')
    J = ['--units', '3', '--beds', '3,3,2', '--sf', '3600', '--hold', '9', '--rehab']
    ind = {lv: other('5630-s-indiana', 180000, '2,2', lv) for lv in ('medium', 'full', 'gut')}
    ada = {lv: other('6237-s-ada', 129900, '2,2', lv) for lv in ('medium', 'full')}
    thr = {lv: other('4808-s-throop', 149900, '2,2', lv) for lv in ('medium', 'full')}
    car = other('8626-s-carpenter', 149900, '2,2', 'medium')
    be = ind['full']['check']['break_even_loan']
    docs['examples/extra-credit/README.md'] = {
        'homework value created': exact['value created'], 'homework cash left in': exact['cash left in'],
        'homework at medium': vc(run(J + ['medium'])), 'homework at full': vc(run(J + ['full'])), 'homework at gut': vc(run(J + ['gut'])),
        'Indiana at medium': vc(ind['medium']), 'Indiana at full': vc(ind['full']), 'Indiana at gut': vc(ind['gut']),
        'Indiana worth': usd(ind['full']['result']['arv']), 'Indiana rehab at full': usd(ind['full']['result']['rehab']),
        'Indiana kept each month': usd(ind['full']['result']['keep']).replace('$-', '−$'), 'Indiana cash left in': usd(-ind['full']['result']['cash']),
        'Indiana break-even loan': usd(be['loan'], 1000), 'Indiana cash in at that loan': usd(-be['cash']),
        'Indiana worth from 1 mile': usd(other('5630-s-indiana', 180000, '2,2', 'full', '--method', 'mile')['result']['arv']),
        'Ada at medium': vc(ada['medium']), 'Ada at full': vc(ada['full']), 'Ada cash left in': usd(-ada['medium']['result']['cash']),
        'Throop at medium': vc(thr['medium']), 'Throop at full': vc(thr['full']), 'Carpenter at medium': vc(car),
        'Carpenter kept each month': usd(car['result']['keep']).replace('$-', 'loses $'),
        'Throop kept at 3,2': usd(other('4808-s-throop', 149900, '3,2', 'medium')['result']['keep']),
        'Carpenter kept with 3-bedroom units': usd(other('8626-s-carpenter', 149900, '3,3', 'medium')['result']['keep']),
    }
    bad = 0
    for path, want in docs.items():
        text = (ROOT / path).read_text()
        missing = {k: v for k, v in want.items() if v not in text}
        print(('ok   ' if not missing else 'FAIL ') + f'{path}: {len(want) - len(missing)} of {len(want)} figures match the tool'
              + (': missing ' + ', '.join(f'{k} {v}' for k, v in missing.items()) if missing else ''))
        bad += bool(missing)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
