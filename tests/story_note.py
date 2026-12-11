#!/usr/bin/env python3
"""The story-count note and the already-renovated warning. The story-count note is printed only for a group that leans (15+ flips, 5% or more), never changes the worth number.
Runs offline on saved records: python3 tests/story_note.py"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
FX = [sys.executable, '-I', str(ROOT / 'tests/evals/fixture.py')]
bad = 0


def run(name, *args):
    return subprocess.run(FX + [name, 'check', *args], capture_output=True, text=True, cwd=ROOT).stdout


def ok(cond, what):
    global bad
    bad += not cond
    print(('ok  ' if cond else 'FAIL'), what)


T = json.loads((ROOT / 'data/facts.json').read_text())['DEF'].get('story_lean') or {}
ok('2:under2' in T and '2:2' in T, 'data/facts.json holds the measured table (scripts/studies.py stories)')
# a two-unit the county records as 1 story: note printed, with the measured figures
a = ['--price', '139900', '--beds', '3,3']
txt = run('6835-s-champlain', *a)
d = json.loads(run('6835-s-champlain', *a, '--json'))
sl = d['check']['story_lean']
g = T['2:under2']
ok(sl and sl['n'] == g['n'] and sl['lean'] == g['lean'], f"1-story two-unit: check.story_lean carries the measured lean ({g['lean']}% on {g['n']} flips)")
ok('**Story count:**' in txt and f"{g['n']} renovated 2-unit flips" in txt, 'report prints the Story count line')
ok('Story count: the county records' in txt.split('## Unverified')[-1], 'and lists it under Unverified')
ok(abs(sl['arv_at_lean'] - round(d['result']['arv'] / (1 + g['lean'] / 100), -3)) < 1, 'worth at that lean is arithmetic on the worth number')
ok(g['n'] >= 15 and abs(g['lean']) >= 5, 'the group clears the bar: 15+ flips and a lean of 5% or more')
# the homework building (county: 2 story, run at 3 units): group leans 1%, so no note and no change
b = ['--price', '270000', '--units', '3', '--beds', '3,3,2', '--sf', '3600', '--rehab-total', '250000', '--hold', '9']
txt2 = run('3527-w-jackson', *b)
d2 = json.loads(run('3527-w-jackson', *b, '--json'))
ok('**Story count:**' not in txt2 and d2['check']['story_lean'] is None, 'homework building: no note (its group leans under 5%)')
ok(round(d2['result']['arv']) == 629000, 'and its worth number is unchanged at 629,000')
# permits for interior work since the last sale: warned on the one-story building, not on the homework building
rs = d['check']['renovated_since_sale']
ok(rs and rs['latest'] == '2020-09-29' and rs['since'] == '2020-09-25', 'interior renovation permit after the last sale is picked up (2020-09-29, sale 2020-09-25)')
ok('city permits show interior renovation work since the last sale' in txt, 'and the report warns that the asking price is then the evidence of worth')
ok(d2['check']['renovated_since_sale'] is None and 'interior renovation work since' not in txt2, 'homework building: its 2024 porch permit is exterior work, so no warning')
print('story note:', 'all pass' if not bad else f'{bad} FAILED')
sys.exit(1 if bad else 0)
