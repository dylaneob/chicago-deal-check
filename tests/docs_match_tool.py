#!/usr/bin/env python3
"""The numbers quoted in the hand-written guides must be the numbers the tool gives today.
Runs the homework building from its saved records (no internet) and looks for each figure in each guide.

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
