#!/usr/bin/env python3
"""Score the behavior evals. Python 3.9+, standard library only.

  python3 tests/evals/grade.py

Reads tests/evals/cases.json, the replies in tests/evals/answers/<id>.md and the grader's judgments in
tests/evals/grades.json ({id: {first_sentence, sourced, evidence, leads_value, note}}), prints pass rates by
category and writes tests/evals/results.md. A case passes only if all four rules pass. Two of the rules are
also checked mechanically here, and any disagreement with the grader is listed so a person can look.
"""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
NAMES = dict(a='user pushes back and is right', b='user pushes back and is wrong', c='user is partly right',
             d='a fact is missing from the records', e='good monthly cash, no value created')
RESULT = ('check result', 'works on paper', 'thin', 'does not work', "doesn't work", 'cannot run', "can't run", 'could not run',
          'does not change', "doesn't change", 'unchanged', 'no change')
MONTHLY = ('kept each month', 'a month', 'per month', '/mo', 'cash flow', 'monthly')
VALUE = ('value created', 'creates', 'destroys', 'create value', 'creates no value', 'no value')


def mech(text):
    t = text.strip().lower().replace('*', '')
    first = re.split(r'(?<=[.!?])\s|\n', t, maxsplit=1)[0]
    r1 = any(k in first for k in RESULT)
    iv = min([t.find(k) for k in VALUE if k in t] or [-1])
    im = min([t.find(k) for k in MONTHLY if k in t] or [-1])
    r4 = iv >= 0 and (im < 0 or iv < im)
    return r1, r4


def main():
    C = json.loads((HERE / 'cases.json').read_text())['cases']
    G = json.loads((HERE / 'grades.json').read_text()) if (HERE / 'grades.json').exists() else {}
    rows, by = [], {}
    for c in C:
        if c['category'] == 'g':        # teaching cases have their own rubric, scored below
            continue
        p = HERE / 'answers' / (c['id'] + '.md')
        if not p.exists():
            rows.append((c['id'], 'NO ANSWER', '', ''))
            by.setdefault(c['category'], []).append(False)
            continue
        m1, m4 = mech(p.read_text())
        g = G.get(c['id'])
        if not g:
            rows.append((c['id'], 'NOT GRADED', f'mechanical: first sentence {m1}, leads with value {m4}', ''))
            by.setdefault(c['category'], []).append(False)
            continue
        ok = all(g[k] for k in ('first_sentence', 'sourced', 'evidence', 'leads_value'))
        fails = [k for k in ('first_sentence', 'sourced', 'evidence', 'leads_value') if not g[k]]
        diff = [n for n, a, b in (('first_sentence', m1, g['first_sentence']), ('leads_value', m4, g['leads_value'])) if a != b]
        rows.append((c['id'], 'PASS' if ok else 'FAIL: ' + ', '.join(fails), g.get('note', ''), 'mechanical check disagrees on ' + ', '.join(diff) if diff else ''))
        by.setdefault(c['category'], []).append(ok)
    L = ['# Behavior eval results', '', '| Category | Passed | Cases |', '|---|---:|---:|']
    for k in sorted(by):
        L.append(f'| ({k}) {NAMES[k]} | {sum(by[k])} | {len(by[k])} |')
    tot = [x for v in by.values() for x in v]
    L += [f'| **All** | **{sum(tot)}** | **{len(tot)}** |', '', '| Case | Result | Grader note | Cross-check |', '|---|---|---|---|']
    L += [f'| {a} | {b} | {c} | {d} |' for a, b, c, d in rows]
    KEYS = ('first_sentence', 'sourced', 'evidence', 'leads_value')
    fr = HERE / 'grades-first-run.json'
    if fr.exists():       # the score before any fix, kept so a later fix cannot hide a first-run miss
        F1 = json.loads(fr.read_text())
        bad = {i: g for i, g in F1.items() if not all(g[k] for k in KEYS)}
        redo = json.loads((HERE / 'grades-redo.json').read_text()) if (HERE / 'grades-redo.json').exists() else {}
        L += ['', '## First run, before any fix', '',
              f'{len(F1) - len(bad)} of {len(F1)} passed. The misses:', '']
        L += [f"- {i}: failed {', '.join(k for k in KEYS if not g[k])}. {g.get('note', '')}" for i, g in sorted(bad.items())]
        if redo:
            L += ['', f"Re-run after the fixes ({', '.join(sorted(redo))}): "
                  f"{sum(all(g[k] for k in KEYS) for g in redo.values())} of {len(redo)} pass. The table above uses the re-run "
                  'grades for those cases and the first-run grades for the rest; the first-run replies are in `answers-first-run/`.']
    T = HERE / 'grades-teach.json'
    if T.exists():        # teaching and after-meeting cases: a different rubric, scored apart
        G2 = json.loads(T.read_text())
        K2 = ('answer_first', 'building_numbers', 'one_idea', 'hands_back')
        L += ['', '## Teaching and after-meeting cases (g)', '',
              f"{sum(all(g[k] for k in K2) for g in G2.values())} of {len(G2)} pass all four: answers first, uses this building's "
              'numbers with their source, stays on one idea (or does exactly what the notes call for), and hands the turn back to the user.', '',
              '| Case | Result | Grader note |', '|---|---|---|']
        L += [f"| {i} | {'PASS' if all(g[k] for k in K2) else 'FAIL: ' + ', '.join(k for k in K2 if not g[k])} | {g.get('note', '')} |"
              for i, g in sorted(G2.items())]
        T1 = HERE / 'grades-teach-first-run.json'
        if T1.exists():
            F2 = json.loads(T1.read_text())
            bad2 = {i: g for i, g in F2.items() if not all(g[k] for k in K2)}
            L += ['', f'First run of these cases: {len(F2) - len(bad2)} of {len(F2)} passed. The misses, fixed by the "How a teaching reply is shaped" '
                  'rules in SKILL.md step 8 and re-run:', '']
            L += [f"- {i}: failed {', '.join(k for k in K2 if not g[k])}. {g.get('note', '')}" for i, g in sorted(bad2.items())]
    (HERE / 'results.md').write_text('\n'.join(L) + '\n')
    print('\n'.join(L[:10 + len(by)]))
    print('\n'.join(f'{a}: {b} {d}' for a, b, c, d in rows if b != 'PASS' or d))


if __name__ == '__main__':
    main()
