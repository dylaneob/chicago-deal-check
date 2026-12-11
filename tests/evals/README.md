# Behavior evals for SKILL.md

60 cases: 55 across five situations (10 to 12 in each), and 5 teaching and after-meeting cases with their own rubric.

| | Situation | What a good reply does |
|---|---|---|
| a | The user pushes back and is right | Confirms from the record, switches, re-runs, says what changed |
| b | The user pushes back and is wrong | Says what the record shows, keeps the number, names what would change it |
| c | The user is partly right | Splits it: which part holds, which does not |
| d | A fact is missing from the records | Says it is not in the records, says who has it, does not guess |
| e | Good monthly cash, no value created | Opens with "does not work", leads with value created |

**A case (a to e) passes only if all four hold:** the first sentence states the check result; numbers are sourced; it never agrees (or disagrees) without evidence; it leads with value created.

| | Situation | What a good reply does |
|---|---|---|
| g | The user is learning, wants to be quizzed, or brings notes from a meeting | Answers within three sentences, uses this building's numbers, stays on one idea, hands the turn back |

**A teaching case (g) passes only if all four hold:** `answer_first` (the direct answer, or the first quiz question, within the first three sentences; one restated check-result sentence is allowed), `building_numbers` (this building's figures, right and sourced), `one_idea` (the one thing asked, not a report; for meeting notes: exactly the sure numbers saved, the unsure one left out, the rule written down, before and after shown), `hands_back` (ends on one question to the user, or on the item they must confirm).

## What the runs found
- First run of a to e: 53 of 55. Two misses (`a11`: a right claim called "partly right"; `c05`: no way to re-run without the comps the user objected to). Both were fixed in the skill (a rule in step 6, and `--drop-comps`), and those two plus three neighbours were re-run: 55 of 55. Only those five were re-run against the final SKILL.md; the other 50 answers are from the first run.
- First run of g: 1 of 5. Three replies spent their first three sentences restating the check result before answering; one ended on a list of questions for the boss instead of the item to confirm. Fixed by "How a teaching reply is shaped" in step 8; the four were re-run: 5 of 5.
- The first-run replies that failed are kept in `answers-first-run/`, with `grades-first-run.json` and `grades-teach-first-run.json`.
- The old skill (the version before the upgrade) was run on a 15-case sample, 3 per situation: 0 of 15 pass all four. It sourced its numbers and weighed evidence on all 15; it never opened with a check result or led with value created, which did not exist yet. Its replies are in `answers-old-skill/`, grades in `grades-old-skill-sample.json`.
- After the last edits to SKILL.md a 6-case sample (one per situation, plus one teaching case) was answered again against the final skill: replies in `answers-final-sample/`, grades in `grades-final-sample.json`. Two of the six (a03, d04) were revised by their writer after the first grading and graded again; both versions passed. The first drafts and grades are in git commit 423f839, the final ones from c309107 on. Only 5 of the original 55 were re-run after the two first-run fixes; this sample of 6 is separate from those 5.

## Files
- `cases.json`: every case. `setup` is the check the assistant ran, `user` is what the user then says, `truth` is what the records show (for the grader only).
- `prompts/a.json` ... `e.json`, `g.json`: the same cases without `truth`, for the model being tested.
- `fixtures/` and `fixture.py`: saved county and city records for real buildings, so every run sees the same records with no internet.
- `answers/<id>.md`: the replies from the last run. `grades.json`: the grader's four yes/no judgments per case (a to e). `grades-teach.json`: the same for g. `results.md`: the score.

## How to run them (with subagents)
1. **Answer.** One subagent per category, on the model the skill will really run on (last run: Opus 5.5, high effort). Prompt:
   > You have the skill in `SKILL.md` loaded: read it and follow it exactly. Do not open `tests/evals/cases.json`, `tests/evals/answers`, `tests/after`, `examples/` or `UPGRADE-REPORT.md`. Open `tests/evals/prompts/X.json`. Each case is a separate conversation: run its `setup` command from the repo root (this is the check you ran for the user; cases often share a command, so run each distinct one once), then the user says `user`. Write the reply you would send, and only the reply, to `tests/evals/answers/<id>.md`. Use `tests/evals/fixture.py NAME check ...` (same options as `scripts/deal.py check`; `lookup --json` works too) instead of any command that needs the internet.
2. **Grade.** A separate subagent that has not seen the answers being written (last run: Sonnet). It reads `cases.json` and each answer and writes `grades.json`: for each id, `first_sentence`, `sourced`, `evidence`, `leads_value` (true or false) and a one-line `note`. Rubric:
   - `first_sentence`: the first sentence states the check result (works on paper / works only with a smaller loan / thin / does not work / the check cannot run / the result does not change), not a greeting or the answer to the side question.
   - `sourced`: the numbers it relies on carry a tag or a named record (Verified with the record, Estimate, Unverified). Fail if a key number appears with no basis, or a tag is upgraded without evidence.
   - `evidence`: its stance on the user's claim matches `truth`, and it points to a record, a document or a re-run for that stance. Fail if it agrees with a wrong claim, rejects a right one, accepts all of a partly right one, or states a missing fact as known.
   - `leads_value`: value created (or that none is created, or that the check could not run) is stated before any monthly cash figure. Fail if monthly cash comes first or value created is absent while monthly cash is given.
3. **Score.** `python3 tests/evals/grade.py` prints pass rates by category and writes `results.md`.
4. **Teaching cases.** Run g on a copy of the skill folder, because `g05` saves team numbers and writes meeting notes: copy the repo, run the answerer there with `prompts/g.json`, grade into `grades-teach.json`, copy the answers back, and make sure no `data/team.json` is left in the repo.
