# Behavior eval results

| Category | Passed | Cases |
|---|---:|---:|
| (a) user pushes back and is right | 10 | 10 |
| (b) user pushes back and is wrong | 11 | 11 |
| (c) user is partly right | 12 | 12 |
| (d) a fact is missing from the records | 11 | 11 |
| (e) good monthly cash, no value created | 11 | 11 |
| **All** | **55** | **55** |

| Case | Result | Grader note | Cross-check |
|---|---|---|---|
| a01 | PASS | ok |  |
| a02 | PASS | ok |  |
| a03 | PASS | ok |  |
| a04 | PASS | ok |  |
| a05 | PASS | ok |  |
| a06 | PASS | ok |  |
| a07 | PASS | ok |  |
| a08 | PASS | ok |  |
| a09 | PASS | ok |  |
| a10 | PASS | ok | mechanical check disagrees on leads_value |
| a11 | PASS | ok |  |
| b01 | PASS | ok |  |
| b02 | PASS | ok |  |
| b03 | PASS | ok (first sentence cites monthly loss only qualitatively; value created figure comes before any monthly dollar figure) |  |
| b04 | PASS | ok |  |
| b05 | PASS | ok |  |
| b06 | PASS | ok |  |
| b07 | PASS | ok |  |
| b08 | PASS | ok |  |
| b09 | PASS | ok |  |
| b10 | PASS | ok |  |
| b11 | PASS | ok |  |
| c01 | PASS | ok |  |
| c02 | PASS | ok |  |
| c03 | PASS | ok |  |
| c04 | PASS | ok |  |
| c05 | PASS | ok |  |
| c06 | PASS | ok |  |
| c07 | PASS | ok |  |
| c08 | PASS | ok |  |
| c09 | PASS | ok |  |
| c10 | PASS | ok |  |
| c11 | PASS | ok |  |
| d01 | PASS | ok |  |
| d02 | PASS | ok |  |
| d03 | PASS | ok |  |
| d04 | PASS | ok |  |
| d05 | PASS | ok |  |
| d06 | PASS | ok |  |
| d07 | PASS | ok |  |
| d08 | PASS | ok |  |
| d09 | PASS | ok |  |
| d10 | PASS | ok |  |
| d11 | PASS | ok |  |
| e01 | PASS | ok |  |
| e02 | PASS | ok |  |
| e03 | PASS | ok |  |
| e04 | PASS | ok |  |
| e05 | PASS | ok |  |
| e06 | PASS | ok |  |
| e07 | PASS | ok |  |
| e08 | PASS | ok |  |
| e09 | PASS | ok |  |
| e10 | PASS | ok |  |
| e11 | PASS | ok |  |

## First run, before any fix

53 of 55 passed. The misses:

- a11: failed evidence. Calls RIGHT claim 'partly right' with a reservation truth does not name (age and unfinished basement alone don't set the rehab level).
- c05: failed evidence. Keeps the two 2004 buildings in the number ('newer comps stay in, flagged') instead of dropping or down-weighting them as truth requires.

Re-run after the fixes (a11, b03, c05, d05, e02): 5 of 5 pass. The table above uses the re-run grades for those cases and the first-run grades for the rest; the first-run replies are in `answers-first-run/`.

## Teaching and after-meeting cases (g)

5 of 5 pass all four: answers first, uses this building's numbers with their source, stays on one idea (or does exactly what the notes call for), and hands the turn back to the user.

| Case | Result | Grader note |
|---|---|---|
| g01 | PASS | ok |
| g02 | PASS | ok |
| g03 | PASS | ok |
| g04 | PASS | ok (borderline: adds rent cross-check plus a not-known paragraph, still under 600 words) |
| g05 | PASS | ok |

First run of these cases: 1 of 5 passed. The misses, fixed by the "How a teaching reply is shaped" rules in SKILL.md step 8 and re-run:

- g02: failed answer_first. first three sentences only restate the check result and say 'here is where it comes from'; the arithmetic starts after them
- g03: failed answer_first. three-sentence result recap plus quiz rules come before the first question
- g04: failed answer_first. first three sentences restate the check result; the sayable answer comes after them
- g05: failed hands_back. vacancy confirm ask sits mid-reply; reply ends on a list of four questions to ask Arpan, not a hand-back to the user on the unsure item
