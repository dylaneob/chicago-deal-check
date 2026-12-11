#!/usr/bin/env python3
"""Does the web calculator give the same numbers as deal.py? Needs Node (to run the page's own JavaScript).

  python3 tests/page_matches_cli.py

Runs the page's calculator on its starting inputs and compares with `deal.py run` on the same inputs.
"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / 'data' / 'facts.json').read_text())['DEF']['start']
try:
    page = json.loads(subprocess.run(['node', str(ROOT / 'tests' / 'page_matches_cli.js'), str(ROOT / 'docs' / 'index.html')],
                                     capture_output=True, text=True, check=True).stdout)['sample']
except FileNotFoundError:
    raise SystemExit('Node is not installed: cannot run the page. Skipped.')
cli = json.loads(subprocess.run([sys.executable, str(ROOT / 'scripts' / 'deal.py'), 'run', '--area', D['ca'], '--units', str(D['units']),
                                 '--sf', str(D['sf']), '--price', str(D['price']), '--json'], capture_output=True, text=True, check=True).stdout)['result']
pairs = [('worth after rehab', page['arv'], cli['arv']), ('all in', page['allIn'], cli['all_in']), ('kept each month', page['keep'], cli['keep']),
         ('cash at refinance', page['cash'], cli['cash']), ('value created', page['vc'], cli['value_created'])]
bad = 0
for name, a, b in pairs:
    ok = abs(a - b) < 1
    bad += not ok
    print(f"{'ok  ' if ok else 'DIFF'} {name:20s} page {a:>12,.0f}   deal.py {b:>12,.0f}")
raise SystemExit(1 if bad else 0)
