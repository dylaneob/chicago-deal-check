#!/usr/bin/env python3
"""Run deal.py against saved records instead of the internet, so the behavior evals see the same records every time.

  python3 tests/evals/fixture.py 3527-w-jackson check --price 270000 [any other `deal.py check` option]
  python3 tests/evals/fixture.py 3527-w-jackson lookup --json
  python3 tests/evals/fixture.py --save NAME "ADDRESS" ZIP      needs internet: saves the records as a new fixture

Fixtures are tests/evals/fixtures/NAME.json: exactly what `deal.py lookup` returned on the day they were saved.
"""
import copy, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'scripts'))
import deal

a = sys.argv[1:]
if not a or a[0] in ('-h', '--help'):
    raise SystemExit(__doc__)
if a[0] == '--save':
    sub = deal.lookup(a[2], a[3] if len(a) > 3 else None, None)
    (HERE / 'fixtures' / (a[1] + '.json')).write_text(json.dumps(sub, indent=1))
    raise SystemExit(f"saved {a[1]}: {sub['address']}, units {sub['units']}, {sub['bldg_sf']} sq ft")
p = HERE / 'fixtures' / (a[0] + '.json')
if not p.exists():
    raise SystemExit(f'No fixture called {a[0]}. Have: ' + ', '.join(sorted(x.stem for x in (HERE / 'fixtures').glob('*.json'))))
sub = json.loads(p.read_text())
if hasattr(deal, 'size_evidence'):
    sub['size'] = deal.size_evidence(sub)    # recomputed, so a recalibrated living-area share shows up
deal.lookup = lambda *x, **k: copy.deepcopy(sub)
sys.argv = ['deal.py', a[1] if len(a) > 1 else 'check', sub['address'], sub['zip']] + a[2:]
deal.main()
