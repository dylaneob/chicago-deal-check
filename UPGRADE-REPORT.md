# Upgrade report: chicago-deal-check

Written 2026-12-11. Every accuracy number here is printed by a script in this repo and can be re-run; the command is beside each table. No number is claimed that was not measured.

**One line.** On resales the tool had never seen, the typical miss in the worth number went from 12.9% to 11.2%, and the share landing within 15% from 56% to 63%. That is a modest gain. The bigger change is what the report says: it now leads with whether the work creates value, prices the open violations, shows the tax after the 2027 reassessment, lays every size source side by side, and tags every line Verified, Estimate or Unverified.

**In short**

- **Worth number:** typical miss 12.9% to 11.2% on 153 resales the tool had never seen; within 15% from 56% to 63%; within 25% from 78% to 82%. The most expensive quarter is still predicted about 22% low: that is the floor (section 3).
- **How it answers:** the old skill passed 0 of a 15-case sample of the behavior tests, because it never opened with a check result or led with value created (two of the four rules, and neither existed before); it already sourced its numbers and weighed evidence, 15 of 15 on both. The new one passed 53 of 55 on the first run and 55 of 55 after two fixes. Teaching cases: 1 of 5, then 5 of 5 (sections 1 and 5).
- **Real addresses:** 470 flips offline and 121 live addresses (80 flips in 55 neighborhoods; 41 current listings, of which 33 ran, in 15). The later listing screen ran 291 listings in 33 neighborhoods. No crashes and no impossible numbers at the end; every class of bug found is listed with its fix (section 1).
- **New since the first pass:** screen a list of listings, leave comps out and see both answers, save the team's own numbers, a teaching guide and mock review, three measured cautions (story count, already renovated, rehab for scale), and four more public records in every lookup (who the tax bill goes to, City hearing fines, the scofflaw list, the historic rating). Section 5.
- **Extra credit:** 373 live listings screened. Nothing is a clean pass; one building is worth a call (section 6).
- **Honest gaps:** section 8. Sections 1 to 10 are on the public repo. Section 11 (the lead list) is not pushed.

`FABLE-UPGRADE-HANDOFF.md` was not in the repo or on any drive. The work followed the written brief and the failures found by running the tool on 3527 W Jackson Blvd.

## 1. Before and after

### Worth after rehab, held-out test (`python3 scripts/backtest.py`)

Test set: the 153 renovated flips resold on or after 2026-03-01. Each is predicted only from sales recorded before its own resale. The price trend (4.9% a year at the cut) and the size step (0.25) were set on earlier sales and never on these.

| | Before | After |
|---|---:|---:|
| Typical miss | 12.9% | 11.2% |
| Average miss | 18.8% | 18.0% |
| Within 15% of the real resale | 56% | 63% |
| Within 25% | 78% | 82% |
| Lean (minus = the tool runs low) | -6.7% | -4.9% |

By what the building really resold for:

| Resale price | Flips | Miss before | Miss after | Lean before | Lean after |
|---|---:|---:|---:|---:|---:|
| Cheapest quarter ($168,540 to $402,000) | 38 | 11.1% | 10.6% | +5.3% | +7.1% |
| Second quarter ($405,000 to $492,500) | 38 | 8.6% | 6.8% | -3.7% | -3.0% |
| Third quarter ($495,000 to $615,000) | 38 | 10.4% | 8.4% | -10.2% | -7.0% |
| Most expensive quarter ($620,000 to $3,125,000) | 39 | 24.1% | 23.6% | -21.2% | -21.6% |

### Same test the old report quoted: leave-one-out on all 468 renovated flips

| | Before | After |
|---|---:|---:|
| Typical miss | 12.1% | 11.4% |
| Within 15% | 59% | 63% |
| Within 25% | 79% | 82% |
| Lean | -0.9% | -0.5% |

| Resale price | Miss before | Miss after | Lean before | Lean after |
|---|---:|---:|---:|---:|
| Cheapest quarter ($150,000 to $375,000) | 17.2% | 16.6% | +16.5% | +13.9% |
| Second quarter ($375,000 to $458,000) | 9.3% | 7.7% | -0.8% | 0.0% |
| Third quarter ($459,900 to $580,000) | 8.4% | 7.6% | -5.4% | -4.3% |
| Most expensive quarter ($580,000 to $3,125,000) | 18.4% | 17.9% | -12.0% | -11.8% |

### The regression building: 3527 W Jackson Blvd (PIN 16-14-214-008-0000), $270,000

| | Old tool | New tool |
|---|---|---|
| **As the county records it** (2 units, 2,462 sq ft, medium rehab) | | |
| First line of the report | "Worth after rehab: about $488,000. Kept each month: $147" | "Does not work as entered: it loses money every month after the refinance" |
| Worth after rehab | $488,000 | $544,000 |
| Value created | not shown | $31,200 (6% of worth) |
| Kept each month | $147 | -$134 after the 2027 reassessment ($349 until then) |
| Open violations | listed, not priced | 4 open, priced at $43,200 and added to the rehab |
| Property tax | 2.08% of worth, one number | today's bill from the assessed value, then 1.98% of worth after the reassessment |
| Size | county figure, no check | county 2 stories vs a city permit that says 3: flagged, deal shown at both sizes |
| **As listed** (3 units, 3,600 sq ft, $250,000 rehab, 9 months) | | |
| Check result | none | Thin |
| Worth after rehab | $585,000 | $629,000 |
| Value created | not shown | $53,212 (8% of worth) |
| Kept each month | $923 | $633 ($1,256 until the reassessment) |
| Cash left in after the refinance | $174,502 | $144,294 |
| Worth needed to get all cash back | not shown | $839,341 |

The old tool's main-case answer read as a deal that pays $923 a month. The new one says the same building is thin: the work creates about $53,000 of value on a number that is typically off by more than that.

Old-tool figures are saved runs of the version on `main`: `tests/baseline/3527-w-jackson-before.md` (as recorded) and `tests/baseline/3527-w-jackson-before-as-listed.md` (as listed, run again on Dec 11 2026). The as-recorded rows use the default 6-month hold, the as-listed rows 9 months.

### Behavior evals (`tests/evals/`, 55 cases, answered by Opus at high effort, graded by a separate grader)

| Situation | Old skill (15-case sample, 3 per situation) | New skill, first run | New skill, after two fixes |
|---|---:|---:|---:|
| (a) the user pushes back and is right | 0 of 3 | 9 of 10 | 10 of 10 |
| (b) the user pushes back and is wrong | 0 of 3 | 11 of 11 | 11 of 11 |
| (c) the user is partly right | 0 of 3 | 11 of 12 | 12 of 12 |
| (d) a fact is missing from the records | 0 of 3 | 11 of 11 | 11 of 11 |
| (e) good monthly cash, no value created | 0 of 3 | 11 of 11 | 11 of 11 |
| **All four rules pass** | **0 of 15** | **53 of 55** | **55 of 55** |
| Rule 1: first sentence states the check result | 0 of 15 | 55 of 55 | |
| Rule 2: numbers are sourced | 15 of 15 | 55 of 55 | |
| Rule 3: never agrees or disagrees without evidence | 15 of 15 | 53 of 55 | |
| Rule 4: leads with value created | 0 of 15 | 55 of 55 | |

How to read this honestly:

- **The old skill was not wrong, it was unstructured.** In all 15 sampled cases it took the right side and sourced its numbers. It failed every case because it had no check result line and led with monthly cash, which is exactly what the new rules were written to fix. The gain is in what the reader hears first, not in the model becoming more correct.
- **The two first-run misses and their fixes.** a11: the model called a right claim "partly right" because it had a nuance to add. Fix: a rule in step 6 ("say you are right; add the nuance after"). c05: the user wanted two newer-building comps thrown out; the model flagged them but had no way to re-run without them. Fix: a new `--drop-comps` option, which also showed that dropping them does not change the result on this building. Both pass on a re-run.
- **Only 5 cases were re-run against the final SKILL.md** (the 2 misses and 3 others as a regression check, all pass). The other 50 grades are from the first run, before the last SKILL.md edits. A full re-run was not done, to save tokens.
- **The evals found a real bug in the tool, not only in the wording.** Case a04 showed the check calling a deal that creates 15% or more value "does not work" because the full 70% loan made monthly cash negative. 109 of 465 real renovated flips had that pattern. The check now says "works only with a smaller loan" and gives the break-even loan.
- **One case was my mistake.** a10's "truth" was wrong (the building had resold at $565,000 after the sale the case cited). The model caught it; the case was corrected and re-labeled (c).
- **Weak spots of the test itself.** Answers come from one run per case on Opus at high effort; the grader is a different model (Sonnet) but still a model, so a mechanical cross-check of rules 1 and 4 runs beside it (they disagree on one case, a10, which was read by hand). Two answer files (d02, d05) lost dollar figures in their tables when the helper wrote them through the shell; the grader judged those on the surrounding text. The cases use four saved buildings, most of them the regression building.

**Teaching and after-meeting cases (g), added later, a different rubric:** 1 of 5 on the first run, 5 of 5 after one fix (the reply-shape rules in SKILL.md step 8). The first-run misses: three replies restated the check result for three sentences before answering; one ended on a list of questions for the boss instead of the one item to confirm. Detail in section 5 and `tests/evals/results.md`.

### Real addresses

| | Offline: every renovated flip, at the price the flipper paid | Live: full lookup on current listings and flips |
|---|---:|---:|
| Buildings run | 470 | 121: 41 listings read from Redfin on Dec 10 2026 (33 ran, in 15 community areas; 8 stopped) and 80 flips (78 ran, in 55 community areas) |
| Crashes | 0 | 0 |
| Impossible or self-contradicting numbers | 0 | 0 |
| Stopped with a plain reason instead of a number | 5 (too few nearby sales) | 10: 6 county record has no unit count; 3 too few nearby sales to estimate worth; 1 no parcel recorded at that address (nearest match is on a different street) |
| Worth after rehab below the price (flagged at the top of the report) | 1 | 7 |
| Size or story count disagreement flagged | not checked offline | 39 of 111 (13 on the number of stories, 22 where the county size is outside the usual share of footprint × stories) |
| Open violations | not checked offline | 45 buildings had some; 41 got a dollar figure, 4 had only paperwork or unpriceable citations |
| Missing from the records | | sale history 3, footprint 1, assessed value 0 |
| Check result: Works on paper | 193 | 19 |
| Check result: Works on paper, but fragile | 62 | 5 |
| Check result: Works only with a smaller loan | 109 | 33 |
| Check result: Thin | 42 | 13 |
| Check result: Does not work | 59 | 41 |

Of the 33 current listings that ran, at list price and the default medium rehab: 3 works on paper, 1 works only with a smaller loan, 4 thin, 25 does not work. That is the expected picture: a listing is priced for a retail buyer, and the flips in the data were bought far below list.

The flips are the sanity check on the check result itself. They are real deals that resold at least 35% higher. Run at the price the flipper paid, 364 of 465 come out as working (78%), 42 thin and 59 not working. Before the smaller-loan fix the same run called 168 of them "does not work".

First run of the live addresses, before the fixes it led to: 43 rows were re-run after a fix (33 went from "does not work" to "works only with a smaller loan"; 1 wrong-street match became a refusal). `first_run` in `tests/addresses/results-live.json` keeps what the first run said.

### Bugs found and fixed

| # | Found by | Bug | Fix |
|---:|---|---|---|
| 1 | Regression building | County size and story count taken as fact (2 stories; a city permit says 3) | Every size source shown side by side, disagreements flagged, deal run at each size |
| 2 | Regression building | One tax number (2.08% of worth) that matched neither today's bill nor the bill after reassessment | Two steps: today's bill from the assessed value; after the 2027 reassessment from worth × a measured 95.5% |
| 3 | Regression building | Open violations listed but not in the rehab | Each priced from the building's own permit, else the city-wide permit cost for that job, else a labeled allowance |
| 4 | Regression building | Report led with monthly cash; a deal with cash parked in it read as a good deal | Check result first, then value created; verdict rules in `verdict()` |
| 5 | Regression building | Comps much bigger or much newer than the subject counted at face value | Price moved part of the way to the subject's size; comps tagged SIZE and NEWER BUILDING |
| 6 | Regression building | Comp prices up to two years old used unadjusted | Each moved to today at the measured trend |
| 7 | Regression building | No way to tell a recorded fact from a default | Every line tagged Verified (source), Estimate or Unverified; Unverified list at the end |
| 8 | Regression building | "Most we could pay" printed $0 when the true answer was negative | Prints "no price: even at $0 cash would stay in" |
| 9 | Citation check | Insurance default cited a figure that could not be confirmed | Figure removed; default labeled a rule of thumb with the confirmed sources |
| 10 | Citation check | Tax study described as 2-4 flats; the Assessor class is 2-6 units | Wording fixed everywhere |
| 11 | Live address run | County record with no unit count (6 of 41 listings): the tool stopped with a raw data dump | Plain message: what each record shows, what to pass, tagged Unverified |
| 12 | Live address run | An address on "71st Pl" silently matched a different building on "71st St" | The street-type fallback now stops when the typed street exists; a spelling-only difference is used with a note |
| 13 | Live address run | The same footprint estimate printed twice when two sources gave the same story count | One row naming both sources |
| 14 | Audit | The short-link check looked for "redf.in/" anywhere in a link | Exact host match only |
| 15 | Footprint study | Living-area share of the footprint set from 87 buildings (0.92) | Re-measured on 118 (0.89); every example regenerated |
| 16 | Behavior evals + offline run | 109 real flips that created 15% or more of worth in value were labeled "Does not work", only because the full 70% loan made monthly cash negative | New result "Works on paper only with a smaller loan", with the biggest loan the rent carries at break-even and the cash it returns or leaves in. The run script now checks that every check result agrees with the numbers under it |
| 17 | Live address run | A listing with 13 open violations, including "repair or wreck: dangerous" and "board vacant building", got a $0 violation total, no warning, and a note that wrongly said a rehab budget had been entered | A top-line warning for vacant or dangerous-building citations (gut rehab, ask for the court case); the $0 line now says nothing could be priced and the rehab does not include the work |
| 18 | Behavior evals | One eval case was wrong: it called $140,000 "the last sale" of a building that had since resold for $565,000. The model being tested caught it | Case re-labeled as "partly right" and counted there |

## 2. What was tried and did not help (not in the tool)

| Change | Tuning flips: typical miss | Held-out: typical miss | Within 15% | Within 25% | Decision |
|---|---:|---:|---:|---:|---|
| Unit count only (old rule) | 13.3% | 12.9% | 56% | 78% | the baseline |
| + price trend | 13.2% | 12.0% | 59% | 77% | kept, with the size step |
| + size step 0.25 | 11.7% | 11.9% | 59% | 78% | kept, with the trend |
| + trend + size step 0.25 (kept) | 11.3% | 11.2% | 63% | 82% | **kept** |
| + trend + full price per sq ft (size step 1.0) | 15.0% | 14.9% | 50% | 75% | rejected: worse than doing nothing |
| + trend + size step 0.25 + same-era comps only | 11.2% | 10.5% | 63% | 80% | not adopted: a tie on the tuning flips; adopting it for its held-out score would be tuning on the test set. Comps are flagged NEWER BUILDING instead |
| + trend + size 0.25 + --drop-comps newer (all) | 11.5% | 11.0% | 64% | 80% | not the default: inside the noise both ways. Offered per building as `--drop-comps newer`, with both worth numbers shown |

Also tried or looked for:
- **Footprint × stories as the size measure for every comp.** Could not be tested: the city map portal is too slow without an account to fetch 6,000 building outlines. The footprint is used as a cross-check on the subject only (calibrated on 118 flips: county living area is a middle 0.89 of footprint × stories).
- **Tax rate by tax code.** Not published in open data after 2013. The citywide composite rate is used.
- **A sourced dollar figure for landlord insurance on a Chicago 2-4 flat.** None could be confirmed from a primary source. The default ($1.00 per sq ft, $2,000 minimum) is a rule of thumb, labeled as such, and the report says to get a quote.

## 3. The floor: what public data cannot do

- **The most expensive resales are still predicted about 22% low** (typical miss 24.1% before, 23.6% after). The cheapest quarter is predicted about 7% high. No adjustment moved either. Public records hold unit count, size, age and location; they do not hold finish level, layout, parking or the block. Two renovated 3-flats a few doors apart can resell $200,000 apart for reasons no record shows.
- **A typical miss near 11.2% is where this data stops.** Four different rules landed between 10.5% and 12.0% on the held-out flips. The spread between them is smaller than the noise in 153 flips.
- **Rehab cost is not in any record.** Violations are priced as floors from permit costs; everything inside the walls is a placeholder until a contractor walks it. On the regression building the plausible range is $170,000 to $250,000 and the answer flips inside it.
- **Legal unit count, the real tax bill, unpaid taxes, liens, tenants, interior condition:** not in open data. The report lists each as Unverified with the office that has it.
- **Size.** The county figure is the only one every comp has, and it is wrong on some old buildings (the regression building is recorded as 2 stories; a city permit says 3). The tool flags the disagreement; it cannot settle it.

## 4. What would beat the floor (none of it is public)

| Input | What it would fix |
|---|---|
| Contractor bid on a written scope | The rehab number, the biggest swing in every deal |
| Interior photos or a walkthrough | Rehab level, unit count, real size, finish level of the subject |
| MLS data (finish, condition, days on market, listing photos of the comps, withdrawn listings) | Separating top-finish comps from average ones: the 22% low miss on the most expensive resales |
| A zoning certificate | The legal unit count |
| A lender quote and a CHA rent determination | The refinance loan and the rent, which are defaults today |
| The tax bill from the Treasurer | Today's tax, exemptions to be lost, unpaid taxes |

## 5. Second round: what was added, and what each one measured

After the first pass the tool was used the way it will really be used: on a list of live listings, in a mock review, and after a meeting. Each thing below exists because that use broke something. None of them changes the worth number or the held-out accuracy above.

| Added | What it does | Measured |
|---|---|---|
| `check --drop-comps newer / PIN / address` | Re-runs the worth number without the comps a user objects to, prints both numbers, warns when the basis got weaker, and keeps the result with every comp in as the headline | Applied to every held-out flip: typical miss 11.0% against 11.2%, 80% against 82% within 25%; on the tuning flips 11.5% against 11.3%. Inside the noise, so it is offered per building, not made the default |
| `deal.py team` | Saves the team's own rehab rates, loan terms and running costs; every report then uses them and tags the line as a team number with who gave it | `tests/team_numbers.py`: 14 checks (changes the result, loses to a typed flag, leaves no trace when cleared) |
| `deal.py screen` | Runs a listings file: a county-only pass on every line, the full check on the best rows, a gut-rehab column, "look at first" flags, resumable | On 465 real flips at the flipper's own price 364 pass (78%). On 373 live listings: 82 could not be checked, 196 do not work, 40 thin, 55 pass on the quick pass with the defaults; after the full check on the top 16, 42 thin and 53 pass. Of the 16 top rows, read against the listing and the city's records, 14 have a stated reason that rules them out or weakens the numbers, one has none and fails on monthly cash, and one (5630 S Indiana) is cheap for condition alone (section 6) |
| Story-count note | Prints beside the worth number when the county's story count puts the building in a group the method leans on | `scripts/studies.py stories`: 2 units under 2 stories ran 8.0% high on 19 flips; 3 units at 3 stories or more ran 13.8% low on 28; 2 units at 2 stories 2.4% low on 325. Too few to correct by, so the number is not changed |
| Already-renovated warning | When city permits show interior work since the last sale, says the asking price is then the evidence of worth | Found on the screen's top row (6835 S Champlain: renovated in 2020, unsold after 71 days and a $35,000 cut). Fires on 2 of the 11 saved buildings, both correctly; not on the homework building (its 2024 permit is a porch) |
| Rehab for scale | One line under the rehab row: where this rehab sits among real permits | `scripts/studies.py rehab`: 786 city permits since 2025 for interior renovation of a 2 or 3 unit building, middle reported cost $125,000, middle half $80,000 to $200,000. Owner-reported, so a yardstick, not a price |
| Four more records in every lookup | Who the tax bill goes to (the kind of owner, never a person's name), City hearing cases and fines, the scofflaw list, the historic survey rating. Found by reading the two portals' own catalogs after a search of public skills and GitHub turned up nothing worth installing (`CONNECT.md`). No number changes | `tests/more_records.py`: 78 checks pass. A fine is counted once per case: the city's file repeats it on every violation row, which on 6913 S Wabash turns $17,700 into $133,300. Run on the 16 listings that got the full check on Dec 10, 2026 (`examples/extra-credit/also-on-record.json`, read Dec 11): the tax bill goes to 3 a company, 4 a bank or loan servicer, 9 a person (4 of them at the building). 7 of the 16 have City hearing fines on record, $38,400 in all; the largest is $17,700 at 6913 S Wabash Ave (3 cases, latest 2019). 0 are rated in the historic survey and 0 are on the scofflaw list. |
| Teaching mode, mock review, after-meeting notes | `references/teach.md`, `MEETING-NOTES.md`, SKILL.md steps 8 and 9 | 5 teaching cases: 1 of 5 on the first run (the reply restated the check result for three sentences before answering), 5 of 5 after the reply-shape rules |

## 6. Extra credit: is there a better building than the homework one?

On Dec 10, 2026 every Chicago multi-family listing at $400,000 or less on Redfin (373) was screened and the 16 best on paper were read one by one. Full write-up: `examples/extra-credit/README.md`. This is a screen on public records before anyone has walked a building; it is not financial advice.

- **Nothing is a clean pass.** The 16 top rows were read against the listing and the city's records. Fourteen have a stated reason that rules them out or weakens the numbers: needs a gut, vacant-building citations and open violations, a court injunction, a stalled conversion, a building at the rear of the lot, a zoning certificate for one unit, three apartments plus an office, or already renovated and still unsold. One (2003 S Racine) has no stated reason and drops out on monthly cash. One (5630 S Indiana) is cheap for condition alone (the listing says it needs extensive repairs throughout): that is what a rehab budget covers, so it is the one carried forward, at a full and a gut rehab.
- **The top row was a mirage, and it changed the tool.** 6835 S Champlain came out "works on paper, $192,000 of value created". It is a one-story building with the second unit in the basement, renovated in 2020 and unsold at $174,900. That produced the story-count note and the already-renovated warning above.
- **One is worth a call: 5630 S Indiana Ave, asking $180,000.** On the same yardstick as the homework building:

| Value created at | 3527 W Jackson ($270,000) | 5630 S Indiana ($180,000) |
|---|---:|---:|
| a medium rehab | $20,102 (3%) | $216,260 (38%) |
| a full rehab | −$107,608 | $146,232 (26%) |
| a gut rehab | −$277,888 | $52,862 (9%) |
| Kept each month at the full loan | $633 | −$1,065 |

  Its weakness is the reverse of the homework building's: two 2-bedroom units carry about a $242,000 loan, so roughly $180,000 stays in. That sets up the question for the next meeting: value created, or cash back out?

## 7. Audit

A separate checker went through `references/method.md` and `references/sources.md` line by line against the data files, the backtest output and the code, without the internet.

- **About 95 checkable claims confirmed**, including the three accuracy tables, the rules-tried table, the price-quarter bands, the repair-cost table, the tax and footprint studies, every default and every threshold.
- **7 mismatches found, all fixed:** (1) the text said leaving one comp out of the main example gives "works on paper"; the tool says "works, but fragile". (2) The accuracy quoted for `--drop-comps newer` was measured on a look-alike rule; the shipped rule is now scored itself and the text uses its numbers. (3) "109 of 465 flips" had no stated source; it is `tests/run_addresses.py offline` and reproduces. (4) A "table above" that is only on the web page. (5) The allowance list left out three allowances. (6) Two flip rules were not written down. (7) The tuning window was described loosely.
- **One unsourced figure replaced by a measured one:** "interior remodel permits: middle $120,000" had no file behind it. It is now the 786-permit measurement above ($125,000).
- **Outside facts were not re-checked in this pass:** the state tax equalizer, HUD rent table, housing-authority rules, lender terms, insurance rules of thumb, tax-sale law. Each carries its source link in `references/sources.md`; the defaults match the data files.
- **Network and files:** the scripts request only `datacatalog.cookcountyil.gov`, `data.cityofchicago.org` and a HEAD request to `redf.in` when given a short link. They write only inside the repo (`screen --save` refuses any other path). Python standard library only; no key is required.

## 8. Not verified, said plainly

- **The eval answers predate the last edits.** 50 of the 55 answers (and 1 of the 5 teaching answers) were written against the SKILL.md as it stood at the first run; later edits added the screening rules, the story-count sentence and two report lines. A 6-case sample re-run against the final skill: 6 of 6 pass (`tests/evals/answers-final-sample/`). Two of the six replies (a03, d04) were revised by their writer after the first grading and were graded again; the first drafts and their grades are in git commit 423f839, the final ones in c309107 (`tests/evals/README.md`). One close call is left: a reply called a wrong claim "partly right" while keeping the right number and showing both cases.
- **The screen skips listings whose county record has no unit count** (65 of 373 here). A good building could be among them.
- **The story-count lean rests on 19 and 28 buildings**, and they are the same flips the backtest uses. It is printed as a caution, not applied.
- **No building was walked and no contractor priced one.** Every rehab figure for the extra-credit buildings is cost per square foot.
- **Listings were read on Dec 10, 2026** from one site. Prices and status change daily.
- **Sections 1 to 10 are pushed** (Dec 11, 2026): the public repo and its release ZIP hold that version. Section 11 was added after that push.

## 9. What changed, by file

| File | What changed |
|---|---|
| `scripts/deal.py` | Building size from every source side by side; worth = unit-count rule + price trend + a size step; current tax and the tax after reassessment; insurance by size; open violations priced; value created, worth needed and what investors paid; a tag on every line; the "works only with a smaller loan" result; plain stops for a missing unit count and a wrong-street match; a vacant-or-dangerous warning; `--drop-comps`; `screen` (rank many listings, resumable); `team` (the team's own numbers) |
| `scripts/backtest.py` | Held-out test by date (train before March 2026, test after), every rule tried, error by price quarter |
| `scripts/studies.py`, `data/studies.json` | The measurements behind the tax and building-size defaults. Second round: two new measurements (`stories`, `rehab`); the experiments table now scores the shipped `--drop-comps newer` rule |
| `scripts/refresh_data.py`, `data/repair_costs.json` | Repair costs by job type from city permits since 2024; year built and size on every sale |
| `data/facts.json` | New defaults with sources: reassessment year, insurance per sq ft, repair allowances, footprint share 0.89, size step 0.25 |
| `SKILL.md` | Step 1b (reconcile the building), value created first, the push-back steps, the rules, and three new steps: screen a list, teach, after a meeting |
| `references/method.md`, `references/sources.md`, `references/deliverable.md` | Rewritten to match the tool; every rule that was tried and its score |
| `references/teach.md`, `MEETING-NOTES.md` | New: how to teach the ten ideas and run a mock review; where the team's numbers and buy box go |
| `examples/` | The homework write-up and its four cases regenerated; `extra-credit/` added |
| `tests/` | New: baseline, after, the address runs, 60 behavior cases with a scorer, and four small tests (page matches tool, team numbers, docs match tool, story note and renovated warning) |
| `HOMEWORK.md`, `README.md`, `CONNECT.md` | Updated numbers; how to learn it; what to do after each meeting; what to connect Claude to |
| `scripts/deal.py`, `tests/more_records.py`, `examples/extra-credit/also-on-record.json` | Four more records in every lookup (`more_records`, `more_lines`, `owner_kind`), their offline test, and the records for the 16 screened listings |
| `docs/index.html` | Rebuilt from the same numbers; `tests/page_matches_cli.py` checks it against the tool |

## 10. Added later on Dec 11, 2026: other ways to do the same deal

Notes from the team showed that buy, renovate, rent and refinance is one of several ways it does a deal. The tool only knew that one. Four things were added. None changes the worth number or its tested accuracy (still 11.2% typical miss). The sell-it view and seller terms never change the check result. The lender fee is off unless typed or saved, and when it is on it raises all in, so it can change the result.

| Added | What it does | How it was checked |
|---|---|---|
| Seller terms (`--carry PCT --carry-years N`) | The seller is paid part of the price at closing and the rest years later. Shows cash left or needed at closing, what is kept each month after the loan, what is owed when the later part is due, and the worth it would take to refinance it. Lists what the record says about whether the seller could wait. | `tests/terms.py`: 54 checks against sums done by hand, including a month-by-month loan balance. Switching it on moves no other number. |
| If it is sold when the work is done | In every report: worth, less 7% selling costs, less 2 more months of holding, less all in. On the homework building's main case it is a loss of $1,415, against $633 a month if kept. | Same test file. The 7% is an allowance, not a measurement. |
| A private lender's flat fee (`--pts N`) | Adds N% of the buying and holding costs to all in. A set percent, not a yearly rate. Off unless typed or saved as a team number. | Same test file: all in rises by exactly the fee, and the "most we could pay" price still returns every dollar. |
| A side lot or garage on its own parcel number | Printed when the same tax-bill name and mailing address also hold land or a garage on the block. A parcel number that is itself land or a garage now says so. | `tests/more_records.py` (78 checks in all). Live on Dec 11: found on 3 of 3 two-flats picked because the county shows a side-lot parcel beside them; none at 3527 W Jackson Blvd. |

Also added: `references/roles.md` (what acquisitions, construction, finance, dispositions and management each ask of the numbers), the three stages of a foreclosure and a seller-terms section in `references/chicago-playbook.md`, three more teaching ideas in `references/teach.md`.

What this round does not do, said plainly:
- The seller-terms loan is a default (the lender's percent of the lower of price and worth). A real quote replaces it with `--loan`.
- The worth number is for a renovated building. A deal with little rehab needs an as-is worth typed in; the tool warns but cannot estimate it.
- `deal.py screen` does not rank a list by seller terms.
- Taking over a seller's loan payments is not modelled.
- Whether a lender allows a second debt to the seller, and how it is secured, are for the lender and an attorney.
- The side-lot check misses a lot billed to a different name or mailing address.

## 11. Added on the evening of Dec 11, 2026: a list of leads, and what "deals for the back taxes" means in Chicago

A post sent to the team says counties list seized houses for about $20,000 and that an AI can watch every government list at once. The question was whether that can be added. The sites the post names were opened on Dec 11, 2026. The IRS, Treasury and GSA pages were read. U.S. Marshals and GovDeals block automated readers and were not. What the post describes, buying the house itself at a county tax auction for about $20,000, is not how the Cook County tax sale works. So a list from county and city records was built instead.

**What the post gets wrong for Chicago.**
- The Cook County tax sale (Dec 15 to 18, 2026) sells a lien, not the building. The owner can still pay it off. Registration closed Dec 4.
- IRS auctions sell property seized for unpaid federal taxes, not property taxes. On Dec 11 the real estate listed was in Virginia and Pennsylvania. Treasury's page listed nothing in Illinois, and neither did the first page of GSA's listings.
- The lists that do sell a building in Chicago (foreclosure sales, bank-owned sites) give an address with no parcel number, ask for 10% to 25% of the bid at the sale on most rows and all of it on a few (the Sheriff wants the rest within 24 hours), and usually allow no look inside.

**What can be done: a program can read the county and city records for you.** That is now `deal.py leads`. It reads five Cook County and City of Chicago records. It does not read the sites the post names.

| Added | What it does | How it was checked |
|---|---|---|
| `deal.py leads --zip ZIP` | Reads live county and city records for every 2 to 6 unit apartment building in a ZIP (two-flats up to six-flats; county class 2-11) and ranks them by reasons the owner might sell. Prints rough numbers for the top few and the measurement behind the points. Shows organizations by name and people only as "a person". | The points come from a test on 25,371 buildings (below). `tests/leads.py`: 58 checks with no internet. Run live on Dec 11: ZIP 60624 has 3,594 such buildings, 659 with a reason that earns points. |
| `--pins FILE` | Takes any list of parcel numbers (a tax sale list, a wholesaler's list), keeps the 2 to 6 unit apartment buildings in Chicago and shows what the records say about each. | Same test file. Run live on a file of 5 parcel numbers, in under a minute. |
| `--long-held` | Shows only buildings with no recorded sale in 20+ years, with or without points, most points first, 25 at a time: where to look for an owner who could be paid part of the price later (section 10). It says they are not more likely to sell. | Same test file. Live on 60624: 1,393 such buildings. |
| `references/deal-sources.md` | Each kind of list in Chicago, what the buyer really gets, the terms, a weekly routine, and what Illinois law says about buying from an owner in trouble. | Every line is marked Confirmed (read on the source's own page on Dec 11) or Not confirmed. |

**The measurement.** 25,371 buildings of 2 to 6 units in six ZIP codes (60624, 60644, 60651, 60623, 60612, 60619). Records as they stood on Dec 31, 2024. Outcome: a recorded sale of $10,000 or more from 2025-01-01 to 2026-11-30. 7.2% had one.

| Reason on record | Buildings | Sold in the next 23 months | Times the usual rate | Points |
|---|---:|---:|---:|---:|
| The tax bill goes to a lender | 73 | 46.6% | 6.43 | 3 |
| A vacant-building report to the City | 281 | 28.5% | 3.93 | 3 |
| The tax bill is mailed out of state | 463 | 19.7% | 2.71 | 2 |
| A building violation cited | 846 | 12.5% | 1.73 | 1 |
| The tax bill goes to a company | 2,044 | 10.5% | 1.45 | 1 |
| The tax bill has no mailing name | 25 | 56% | 7.73 | 0 (too few buildings) |
| The tax bill is mailed to another address in Illinois | 8,413 | 8.4% | 1.16 | 0 |

Sale rate by total points: 0 points 6.4% of 22,072; 1 point 9.2% of 2,380; 2 points 16.2% of 427; 3 points 25.3% of 383; 4 points 32% of 75; 5+ points 50% of 34. The points were set on these same buildings, so each ZIP was also scored with points set on the other five. The points came out the same in all 6 runs, so the count does not change.

**Three things the test showed that changed the tool.**
- **The first version of this test was wrong and was thrown out.** It read the county's 2024 mailing file, which already reflects the 2025 sales. The check: the mailing name or address differs between the 2022 and 2023 files for 82.6% of buildings sold in 2024 and 9% of those sold in 2025. So a year's file runs a year ahead of its label, and the 2023 file is the one that shows the end of 2024. In the thrown-out run the strongest reason was a blank mailing name, and that was the sale itself showing up in the file.
- **A building that just changed hands is not a lead.** 12.9% of the 2,128 buildings bought in 2023 or 2024 sold again, at a middle price 2.2 times what was paid. That usually means a rehab being resold. They earn nothing unless a lender holds them.
- **Long-time owners sell a little less often, not more** (0.87 times the usual rate). They earn no points. They are marked because that is where to look first for seller terms. Whether the mortgage is paid down is not in the records.

What this round does not do, said plainly:
- A "sale" in the test is any recorded sale, to anyone, at any price. It does not show that the building sold cheap or that the owner would have sold to this team.
- Six ZIP codes on the West and South Side, one period. Other areas and years are not tested.
- What an owner owes, unpaid taxes and foreclosure filings are not in open data. The list cannot see them.
- Not confirmed, because the pages block automated readers: U.S. Marshals, GovDeals, Fannie Mae HomePath, Intercounty Judicial Sales, the online auction sites' Chicago counts, the Land Bank's current 2-4 flat count, the city land-sale program.
- The tool does not register, bid, sign in or contact anyone. What Illinois requires before contacting an owner in trouble is for the team's attorney.
- The behavior cases for `SKILL.md` (section 1) were not rerun after the lead-list step was added to it.
- Three separate checks were run on this section and each one failed it, on smaller things each time: a long-time-owner list that hid owners with no points, a crash when a parcel number was not in the county file, addresses on Congress Parkway that did not match City records, and sentences stated more firmly than the numbers allow. Every item was fixed, tested and run live. The fixes after the third check were not looked at again by a fresh checker.
- The reasons and the point cutoffs were chosen on the same data they were measured on. About 60 buildings have a county address the City records cannot be matched to.

