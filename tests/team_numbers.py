#!/usr/bin/env python3
"""The team's own numbers (deal.py team set ...) must change the result, be named in the report, lose to a
flag typed on the command line, and leave no trace once cleared. Runs offline on a saved building.

    python3 tests/team_numbers.py
"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEAM = ROOT / 'data' / 'team.json'
DEAL = [sys.executable, '-I', str(ROOT / 'scripts' / 'deal.py')]
FIX = [sys.executable, '-I', str(ROOT / 'tests' / 'evals' / 'fixture.py'), '3527-w-jackson', 'check', '--price', '270000']


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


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
    bad = []

    def check(name, ok, detail=''):
        print(('ok   ' if ok else 'FAIL ') + name + (': ' + detail if detail and not ok else ''))
        if not ok:
            bad.append(name)
    try:
        _, base = run(FIX)
        base_j = json.loads(run(FIX + ['--json'])[1])
        check('no team numbers: report says nothing about a team', 'team number' not in base.lower())

        code, out = run(DEAL + ['team', 'set', 'rate', '7', '--who', 'Test lender'])
        check('set rate 7', code == 0 and TEAM.exists(), out)
        code, out = run(DEAL + ['team', 'set', 'rehab_medium', '75', '--who', 'Test GC', '--note', 'two-flat average'])
        check('set rehab_medium 75', code == 0, out)
        _, rep = run(FIX)
        j = json.loads(run(FIX + ['--json'])[1])
        check('rate 7 is used', j['inputs']['rate'] == 7 and j['result']['mortgage_year'] < base_j['result']['mortgage_year'])
        check('rehab $75 a sq ft is used', j['inputs']['psf'] == 75 and j['result']['rehab'] > base_j['result']['rehab'])
        check('report names who gave each number', 'team number: Test lender' in rep and 'team number: Test GC' in rep)
        check('a team rehab rate is still not called a bid', 'Still not a bid for this building' in rep)
        check('json lists the team numbers in effect', set(j['inputs']['team']) == {'rate', 'psf'})

        j2 = json.loads(run(FIX + ['--rate', '9', '--rehab-psf', '50', '--json'])[1])
        check('a typed flag beats the team number', j2['inputs']['rate'] == 9 and j2['inputs']['psf'] == 50 and not j2['inputs']['team'])

        code, out = run(DEAL + ['team', 'set', 'ltv', '0.7', '--who', 'x'])
        check('a percent typed as a fraction is refused', code != 0 and 'percent' in out, out)
        code, out = run(DEAL + ['team', 'set', 'bogus', '1'])
        check('an unknown name is refused', code != 0 and 'not a number the tool takes' in out, out)
        _, shown = run(DEAL + ['team'])
        check('team shows both numbers and the public defaults', 'Test lender' in shown and '| 60 |' in shown, shown)

        code, out = run(DEAL + ['team', 'clear'])
        check('clear removes the file', code == 0 and not TEAM.exists(), out)
        check('after clear the report is the same as before', run(FIX)[1] == base)
    finally:
        if TEAM.exists():
            TEAM.unlink()
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
