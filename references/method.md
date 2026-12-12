# How the numbers are calculated

Read this before defending a number. Everything here is what `scripts/deal.py` does; nothing is hidden. Every figure on this page can be re-run: `scripts/backtest.py` (accuracy), `scripts/studies.py` (property tax and building size), `scripts/refresh_data.py --repairs-only` (repair prices).

## 0. The three questions, in order

1. **Value created = worth after rehab − all in.** All in is price + buy closing costs + rehab + holding costs. If this is zero or negative, nothing else matters: the work costs more than it adds.
2. **Worth after rehab.** Section 1.
3. **Kept each month**, and the cash left in the deal after the refinance. Section 2.

The report opens with a one-line check result built from these, in this order of tests:

| Result | When |
|---|---|
| Does not work | worth after rehab ≤ the purchase price; or value created ≤ 0; or kept each month < 0 while value created is under 15% of worth (or the rent does not cover the running costs even with no mortgage) |
| Works on paper only with a smaller loan | kept each month < 0 at the full refinance loan, but value created is 15% of worth or more and the rent covers the running costs. The report gives the biggest loan the rent carries at break-even and the cash that loan returns or leaves in |
| Thin | value created is under 15% of worth (about the usual miss in the worth number, so it could be zero) |
| Works on paper, but fragile | passes the above, but loses money monthly when rents are 10% lower, the rate 1 point higher and worth 10% lower together |
| Works on paper | passes all of it |

Why the smaller-loan result exists: 109 of the 465 renovated flips the check can run on (`python3 tests/run_addresses.py offline`: every flip in the data, at the price the flipper paid, medium rehab on the county's size), lose money each month at the full 70% loan while creating 15% of worth or more in value. Calling those "does not work" was wrong: the owner can borrow less. The first version of the check did call them that; the behavior evals caught it.

Three more lines sit beside it:
- **Worth needed to get all cash back at the refinance** = all in ÷ (loan percent × (1 − refinance cost percent)). If the lender's income test would cap the loan first, the report says no worth is enough and why.
- **This price vs what investors paid for the comps.** The comps are buildings somebody bought, renovated and resold. The report shows the middle price those investors paid (and per square foot) next to this price.
- **Price at which value created is 15% of worth.**

**Tags.** Every line in the report carries one: **Verified** (read from a named public record), **Estimate** (the tool's arithmetic on records, or a sourced default), **Unverified** (typed in, or not in any public record). The report ends with the list of Unverified items.

## 1. Worth after rehab

**Idea.** A renovated building sells for what other renovated buildings near it sold for. So find buildings like this one that were bought, fixed and resold, and take the middle resale price.

**Data.** Every recorded sale of a 2-6 unit apartment building (Assessor class 2-11) in the City of Chicago, from the Cook County Assessor's open sales file (Dec 1 2024 to Oct 28 2026: 6,137 market sales, 501 flips of which 470 renovated). For each parcel we add the Assessor's unit count, living area and year built, and its community area, ZIP and map position.

**Market sales.** A sale counts as a comparable only if it is a warranty or trustee deed (a normal sale), is not a special warranty deed (often a bank, fund or developer selling), is not flagged by the Assessor as an outlier, covers one parcel, is $50,000 or more, and the building has 2, 3 or 4 units. The window is the last 24 months.

**Flips.** The same parcel sold twice, 3 to 24 months apart, with the second price at least 35% and $60,000 higher, and the second sale a market sale. The first price must be at least $10,000 (lower ones are transfers, not purchases). A flip that resold in the bottom quarter of its neighborhood's prices is treated as a wholesale flip (bought low, sold as-is) and left out, because it says nothing about renovated value; in a neighborhood with fewer than 5 recorded sales there is no quarter to measure, so every flip there counts as renovated.

**The rule.**
1. Take buildings with the same unit count within 1 mile. Before anything else, adjust each sale price twice:
   - **Time.** Move it to the date the data was built at 7.5% a year. That is the price trend measured in these same market sales (a straight line through log price over time, fitted inside each community-area-and-unit-count group so a change in which areas are selling cannot fake a trend).
   - **Size.** Scale it part of the way to the subject's size: price × (subject sq ft ÷ comp sq ft, held between 0.67 and 1.5) ^ 0.25. A building 10% bigger counts 2.4% higher, one 50% bigger 11% higher. Both sizes are the Assessor's living area, so the subject and the comps are measured the same way.
2. If 3 or more of them are renovated flips, use the middle adjusted resale price. If not, use the price where the top quarter of adjusted sales starts (renovated buildings sell at the top of a neighborhood).
3. Do the same for the whole community area.
4. The answer is the average of the two, rounded to the nearest $1,000. If only one exists, use it. The report also prints what the number would be without the two adjustments.

**Why only part of the way on size.** A plain price per square foot was tested and is worse than doing nothing: typical miss 15.0% on the tuning flips and 14.9% on the held-out flips, against 13.3% and 12.9% for the old unit-count rule. Two-flats in one neighborhood sell in a narrow band whatever their size, so a full size adjustment overshoots. The power 0.25 was picked on the 200 flips resold from 2025-06-01 to 2026-02-28 and then scored once on the 153 resold after that.

**Year built.** Using only comps from the subject's era (built before or after 2005) was tested. On the tuning flips it tied (11.2% vs 11.3%). On the held-out flips the typical miss was lower (10.5% vs 11.2%) but fewer landed within 25% (80% vs 82%). It is not in the number: adopting a rule because of its held-out score would be tuning on the test set. Instead the comp list tags any comp built in the last 30 years as NEWER BUILDING when the subject is older, and any comp outside 0.67-1.5 times the subject's size as SIZE: weigh those less by eye. Worth re-testing on fresh flips after the next data refresh.

**Every rule tried**, each flip predicted from earlier sales only (`python3 scripts/backtest.py --experiments`):

| Rule | Tuning flips: typical miss | Held-out: typical miss | Within 15% | Within 25% | Lean |
|---|---:|---:|---:|---:|---:|
| Unit count only (old rule) | 13.3% | 12.9% | 56% | 78% | -6.7% |
| + price trend | 13.2% | 12.0% | 59% | 77% | -3.4% |
| + size step 0.25 | 11.7% | 11.9% | 59% | 78% | -8.6% |
| + trend + size step 0.25 (kept) | 11.3% | 11.2% | 63% | 82% | -4.9% |
| + trend + full price per sq ft (size step 1.0) | 15.0% | 14.9% | 50% | 75% | -4.3% |
| + trend + size step 0.25 + same-era comps only | 11.2% | 10.5% | 63% | 80% | -4.5% |
| + trend + size step 0.25 + `--drop-comps newer` applied to every building | 11.5% | 11.0% | 64% | 80% | -4.9% |

**The range.** The report shows plus or minus 15%. That is not a guarantee; see accuracy.

**Accuracy.** Two tests, both in `scripts/backtest.py`.

*Held-out test (the honest one).* The 153 renovated flips resold on or after 2026-03-01 are the test set. Each is predicted only from sales recorded before its own resale date, with the price trend measured only on sales before 2026-03-01 (4.9% a year at that point). The size step was tuned on earlier flips and never on these.

| Rule | Flips | Typical miss | Within 15% | Within 25% | Lean |
|---|---:|---:|---:|---:|---:|
| Before: unit count only | 153 | 12.9% | 56% | 78% | -6.7% |
| After: + price trend + size step (used by `check`) | 153 | 11.2% | 63% | 82% | -4.9% |
| After, community area only (used by `run`, `comps` and the web page) | 153 | 10.9% | 62% | 80% | -4.4% |

By what the building really resold for (before → after):

| Resale price | Flips | Miss before | Lean before | Miss after | Lean after |
|---|---:|---:|---:|---:|---:|
| Cheapest quarter ($168,540 to $402,000) | 38 | 11.1% | +5.3% | 10.6% | +7.1% |
| Second quarter ($405,000 to $492,500) | 38 | 8.6% | -3.7% | 6.8% | -3.0% |
| Third quarter ($495,000 to $615,000) | 38 | 10.4% | -10.2% | 8.4% | -7.0% |
| Most expensive quarter ($620,000 to $3,125,000) | 39 | 24.1% | -21.2% | 23.6% | -21.6% |

*Leave-one-out (kept so old and new reports can be compared).* Hide each of the 468 renovated flips and predict it from all the other sales, earlier or later.

| Rule | Flips | Typical miss | Within 15% | Within 25% | Lean |
|---|---:|---:|---:|---:|---:|
| Old rule, average of 1 mile and area | 468 | 12.1% | 59% | 79% | -0.9% |
| Current rule, average of 1 mile and area | 468 | 11.4% | 63% | 82% | -0.5% |
| Current rule, 1 mile only | 468 | 11.5% | 62% | 81% | -1.1% |
| Current rule, community area only | 468 | 10.9% | 63% | 82% | -0.5% |

**The floor.** The most expensive quarter of resales is still predicted about 22% low and the cheapest about 7% high, before and after the upgrade. Nothing in public data separates a top-finish renovation on the best block from an average one two blocks over: finish level, layout, parking and block are not recorded. Lean is negative overall on the held-out set (-4.9%) partly because prices kept rising after the trend was measured. What would beat this floor is not public: interior photos, the contractor's scope, and MLS fields (finish, condition, days on market).

**When the two sets of sales disagree (added Dec 12, 2026).** The worth number averages the sales within 1 mile and the sales in the community area. When those two differ by 20% or more of their average, the report says so, shows both, and says "less sure than usual" instead of the plus or minus 15% range. Tested by hiding each of the renovated flips in turn (`scripts/backtest.py split`): on the 23 where the two disagreed this much, the average missed by a typical 23% (57% within 25%), against 11.2% (83%) on the 440 where they agree. In those 23 the community-area number alone came closer (typical miss 15.8%) than the 1-mile number alone (35.5%), but 23 flips is too few to switch the rule, so the report shows both and the user decides. It came from 4452 S Shields Ave (Fuller Park, a 2-flat with an appraisal of $480,000 after repairs): 1 mile said about $490,000, the 11 sales in Fuller Park about $316,000, and the average, $403,000, missed the appraisal by 16%. An appraisal is an opinion for a lender, not a sale: the test above is against real resales.

**Tested and left out (Dec 12, 2026): a building sold with its side lot.** The county records a building sold together with its side lot or garage parcel as one sale of two parcels, and the sales file leaves every multi-parcel sale out. One was an appraiser's comp: 243 W Swann St, $529,000 on Oct 31, 2025, recorded on PIN 20044450630000 (the building, class 2-11) and PIN 20044450620000 (the lot, class 2-41). Counting these sales was tried once, scoring the same test flips with and without them: it made no measurable difference, so they stay out. That run's sales file was not kept, so its numbers are not repeated here; to repeat the test, keep two-parcel sales whose other parcel is land or a garage in `scripts/refresh_data.py` and compare `scripts/backtest.py` before and after.

**What the number cannot see.** Finish level, layout, block-by-block differences, basement or attic units, garages, and whether the unit count is legal. Always open the 3 to 5 closest sales in the output and compare them by eye.

**Second opinion built in.** The income cross-check divides yearly income after costs by a cap rate. If rent supports much less than the comps, the comps are being set by owner-occupants or a hotter pocket, and a buyer who only cares about rent will pay less.

## 1b. How big is the building, and how many units

The Assessor's living area is used for the math because every comp has it. But it is often wrong on old buildings, so the lookup lays every source side by side:

- **County record**: units, living area (above ground), stories ("1 Story", "1.5 Story", "2 Story", "3 Story +"), basement, attic.
- **City building footprint** (the roof outline, data set `syp8-uezg`): matched by street number, else by the parcel's map point. Living area is estimated as footprint × stories × 0.89. The 0.89 is measured: on 118 renovated flips, county living area ÷ (footprint × county stories) had a middle of 0.89 (8 in 10 between 0.74 and 1.23). `scripts/studies.py footprints` re-runs it.
- **Stories from three places**: the county record, the words in city permits ("BASEMENT & 3 STORIES", "2 STORY/4 UNIT"), and the city footprint file's own field. Permit text about a porch, stairs or garage is skipped.
- **Units**: the county record, permit text, and the zoning district at the parcel (what the district allows, not what this building is licensed for).

Flags are raised when the story counts disagree, when the county living area falls outside the usual share of footprint × stories, or when the size estimates are more than 25% apart. The report then shows the deal at each size. The tool never picks the bigger size on its own: the county figure is used unless `--sf` is passed, and an entered size is tagged Unverified.

**Limit.** The footprint is a roof outline from aerial photos; it includes wall thickness, enclosed porches and sometimes a neighbor's attached wall. It is a cross-check, not a measurement. Using footprint × stories as the size measure for every comp could not be tested: the city portal answers these map queries too slowly without an account for 6,000 buildings.

## 1b-2. The story count leans the worth number

The worth rule compares a building with others of the same unit count nearby. It does not know that a one-story building with a second unit in the basement sells for less than a two-story two-flat, or that a three-story three-flat sells for more than a two-story one. Measured, not assumed: `scripts/studies.py stories` estimates every renovated flip from the sales recorded before it (the backtest's own test) and groups the miss by the county's story count.

| County record | Flips | Tool vs real resale (middle) | Typical miss |
|---|---:|---:|---:|
| 2 units, under 2 stories | 19 | 8.0% high | 11.5% |
| 2 units, 2 stories | 325 | 2.4% low | 11.3% |
| 3 units, 2 stories | 49 | 1.0% high | 8.9% |
| 3 units, 3 stories or more | 28 | 13.8% low | 16.7% |

Groups with fewer than 15 flips (2 units at 3 stories: 8; 4 units: 12) are not used. When a building falls in a group that leans 5% or more, the report prints a **Story count** line with the lean and what the worth would be at that lean, adds it to the Unverified list, and `check.story_lean` carries it in the JSON. The worth number itself is **not** changed: 19 and 28 buildings are too few to correct by, and the same flips are the test set. It is a reason to walk the closest comps, said out loud.

## 1c. Open violations as rehab line items

Each open building-code violation is grouped into a job (porch, masonry, chimney, roof, stairs, electrical, plumbing, heating, foundation, interior and so on) and priced once per job, in this order:

1. **The building's own permit** issued after the violation whose text matches the job, at its reported cost. Tagged Verified. If the violation is still open after the permit, the report says the work is unfinished or was never re-inspected.
2. **The city-wide price for that job**: the middle reported cost on City of Chicago express permits (Jan 2024 to Dec 2026, 49,807 permits; express permits are single-job permits with a fixed description). Tagged Estimate, with the middle half as the range. A roof is priced per square foot of footprint (middle $13.00 per sq ft on 2,388 permits).
3. **A labeled allowance** where permits carry no usable price: foundation $15,000, plumbing $5,000, electrical repair $3,000, interior $3,000, gutters $1,500, doors $1,000, clean-up and detectors $500 (the plumbing and electrical ones are used only when the permit file has no price for that job). Tagged Estimate (allowance): replace with a bid.

| Job | Permits | Low quarter | Middle | High quarter |
|---|---:|---:|---:|---:|
| Rebuild a porch | 670 | $11,700 | $18,100 | $29,700 |
| Repair a porch | 394 | $2,500 | $4,000 | $8,000 |
| Stairs | 201 | $4,500 | $8,650 | $15,000 |
| Tuckpointing and masonry | 4,954 | $6,800 | $15,000 | $31,600 |
| Chimney | 240 | $4,000 | $8,150 | $17,000 |
| Parapet rebuild | 153 | $8,500 | $17,440 | $35,800 |
| Roof replacement | 2,546 | $14,855 | $25,000 | $50,000 |
| Windows | 886 | $5,000 | $10,000 | $24,000 |
| New frame garage | 2,050 | $20,000 | $26,000 | $31,532 |
| Fence | 2,401 | $3,000 | $5,000 | $8,200 |
| Electrical repair | 2,891 | $1,458 | $3,000 | $8,500 |
| Plumbing fixtures | 2,022 | $2,500 | $5,228 | $13,400 |
| Furnace or boiler | 219 | $4,800 | $8,000 | $16,000 |

The total is added to the rehab when the rehab is figured per square foot. With `--rehab-total` (a bid or a budget) the violations are listed but not added, because a real scope should already include them. Owners report permit costs themselves and they tend to run low: treat every line as a floor.

## 1d. Four more records: the seller, hearing fines, the scofflaw list, the historic rating

Every live lookup also reads four small public records. None of them changes a number. They answer "why is it cheap" and "who am I dealing with" from records instead of from a guess.

| Record | Data set | What the report says | What it cannot say |
|---|---|---|---|
| Who the tax bill goes to | County parcel addresses (`3723-97qp`), newest year | The kind of taxpayer (a person, a company, a bank or loan servicer, a trust, an estate, a public body) and whether the bill goes to the building or to another town | The mailing file lags a sale by months. A person's name is never kept or printed; an organization's is |
| City hearing cases | Ordinance violations filed with the Department of Administrative Hearings (`6br9-quuz`), by street number, direction, name and type | How many cases, how many from the Department of Buildings, the years, how many were decided against the respondent, and the fines imposed | Whether a fine was paid, and whether a judgment was recorded against the building: that is a title search. Circuit Court cases are not in this data set |
| Scofflaw list | Building Code Scofflaw List (`crg5-4zyp`), every twice-a-year list since September 2021 | On the newest list, or on an earlier one and since dropped, with the Circuit Court case number | Court cases that never reached the list |
| Historic rating | Chicago Historic Resources Survey, Orange and Red buildings (`2u8t-236p`) | Orange or Red: a demolition permit is held for up to 90 days of review; renovation permits are not held | The city says this data set does not hold the whole survey, so "not rated" is not printed |

Rules built in:
- **A fine is counted once per case.** The city's file has one row per violation and carries the case's fine on every row. Checked on the Department of Buildings cases heard May 20 to 23, 2019 that carried a fine: 30 cases, 24 of them with two or more rows, and all 24 had one amount on every row (one 28-row case had $13,000 on each). Adding the rows overstates it several times over: on 6913 S Wabash the rows add to $133,300 and the three cases to $17,700. The tool takes one fine per docket number (`tests/more_records.py`).
- **Fines are not added to the rehab or to all in.** They are owed by whoever was named in the case. What a buyer needs is a judgment and lien search, so the fines go to the Unverified list, and to the warnings at $10,000 or more.
- **The street type must match.** A case on 71st St is not a case on 71st Pl.
- **No person's name.** The kind of owner is read from the mailing name by pattern (LLC, INC, SAVINGS, TRUST, ESTATE OF and so on). The name itself is kept only for an organization, and only when it holds a word no person is called. Loan, Na, Co, Church and Bank are people's names too, so a name with only those reads as a person and is never printed (`tests/more_records.py`).
- **The ZIP decides the state.** The county's file marks a Texas ZIP as IL on 6237 S Ada. A city name the county cut at 12 letters is left out rather than printed wrong.
- **The scofflaw list gives address ranges** ("7945-7955 S DREXEL AVE"). A building matches when its number is inside the range on the same side of the street.

Run on the 16 listings that got the full check on Dec 10, 2026 (`examples/extra-credit/also-on-record.json`, read Dec 11): the tax bill goes to 3 a company, 4 a bank or loan servicer, 9 a person (4 of them at the building). 7 of the 16 have City hearing fines on record, $38,400 in all; the largest is $17,700 at 6913 S Wabash Ave (3 cases, latest 2019). 0 are rated in the historic survey and 0 are on the scofflaw list.

What silence means: in a full live report, no scofflaw line or no historic line means that lookup ran and found nothing. (The screen's quick pass and a report built from an old saved lookup do not run these four at all and print none of them.) A lookup that fails, or hits its row limit (1,000 violation rows at one address, 3,000 survey rows or 2,000 scofflaw rows on one street), prints "lookup failed" tagged Unverified (not checked). The same goes for the other two.

Limits: the owner kind is a pattern match on a name, so a person whose name looks like a company's word can be misread; the mailing file can still show the last owner; a building with no hearing cases can still have a Circuit Court case; a company named after a person ("JOHN SMITH LLC") prints, because it is the company's name; the county cuts mailing names at 22 letters.

## 1e. A side lot or a garage on its own parcel number

A building and its side lot or garage can sit on two parcel numbers (PINs). A listing, a contract or an auction notice that names one covers only that one. After the tax-bill lookup the tool reads every parcel on the same block (the first 7 digits of the PIN) from the county's parcel address file, keeps those billed to the same name at the same mailing address, and looks up their class. It prints a line only when the class is land or a garage (100 vacant land, 190 minor improvement on vacant land, 200 residential land, 201 garage, 241 vacant land held with the house next door). Another apartment building owned by the same person on the block is not listed, and neither is a condo unit. The name is compared and never kept or printed.

Measured Dec 11, 2026: it found the side lot on 3 of 3 two-flats picked because the county shows a class 241 parcel beside them (1840 N Mobile Ave, 5604 W Wabansia Ave, 5304 W Bloomingdale Ave), and nothing at 3527 W Jackson Blvd. Limits: it misses a lot billed to a different name or mailing address (a spouse, an LLC), and a lot on the next block. No line means none was found on these terms, not that there is none. A failed lookup prints "lookup failed". Reports built from a lookup saved before Dec 11, 2026 do not have this check and print nothing.

When the PIN typed in is itself land or a garage, a note at the top of the report says the county classes it as that and not as a building. If no unit count and size are typed, the tool stops and says so: "Assessor class 241: vacant land held with the house next door, not a building".

## 1f. The lead list (`deal.py leads`): what the points mean and how they were measured

`deal.py leads` lists every 2 to 6 unit apartment building in a ZIP (two-flats up to six-flats; Assessor class 2-11) and gives points for records that came before a sale more often than usual. It is a list of where to look first. Nobody on it has offered to sell.

**The test** (`python3 scripts/studies.py leads`, saved in `data/studies.json` under `leads`, run Dec 11, 2026). 25,371 buildings in six ZIP codes on the West and South Side (60624, 60644, 60651, 60623, 60612, 60619). The records were read as they stood on Dec 31, 2024: violations and vacant-building reports dated 2023 and 2024, and who got the tax bill at the end of 2024. Then each building was checked for a recorded sale of $10,000 or more from 2025-01-01 to 2026-11-30. 1,839 had one: 7.2%.

| Reason on record at the end of 2024 | Buildings | Sold in the next 23 months | Times the usual rate | Points |
|---|---:|---:|---:|---:|
| The tax bill goes to a lender | 73 | 46.6% | 6.43 | 3 |
| A vacant-building report to the City | 281 | 28.5% | 3.93 | 3 |
| The tax bill is mailed out of state | 463 | 19.7% | 2.71 | 2 |
| A building violation cited | 846 | 12.5% | 1.73 | 1 |
| The tax bill goes to a company | 2,044 | 10.5% | 1.45 | 1 |
| The tax bill has no mailing name | 25 | 56% | 7.73 | 0 (too few buildings) |
| The tax bill is mailed to another address in Illinois | 8,413 | 8.4% | 1.16 | 0 |

The rule: 3 points at 3 times the usual rate or more, 2 at 2 times, 1 at 1.25 times, and none for a reason seen on fewer than 50 buildings. `tests/leads.py` fails if the points in the tool stop matching the study.

Points add up. Sale rate by total points: 0 points 6.4% of 22,072; 1 point 9.2% of 2,380; 2 points 16.2% of 427; 3 points 25.3% of 383; 4 points 32% of 75; 5+ points 50% of 34. The points were set on these same buildings, so that row alone proves little. The fairer count scores each ZIP with points set on the other five, so no building is scored by points it helped set. The points came out the same in all 6 runs, so the count does not change. It is a ranking, not a probability for one building.

**Three things the test showed that changed the tool:**

- **Which year's mailing file to read.** The county's mailing file for a year keeps taking in new owners until the end of the next year. Among buildings with one sale since 2021, the mailing name or address differs between the 2022 and 2023 files for 82.6% of those sold in 2024, 9% of those sold in 2025, 6.7% of those sold in 2026 and 4.7% of those not sold. So the 2023 file is the one that shows the end of 2024, and the test uses it. The gap between the 2025 and 2026 figures is about 15 buildings: a few early-2025 sales may already be in the file. A first run used the 2024 file, which already reflects 2025 sales: in ZIP 60624, 112 of the 126 buildings whose only sale since 2021 was in 2025 have a different mailing name or address in the 2024 file than in the 2023 file, against 145 of 2,587 with no sale since 2021 (class 2-11 buildings, sales of $10,000 or more; run once on Dec 11, 2026, not part of the saved study). Its strongest reason was a blank mailing name (about 60% sold), and that was the sale itself showing up in the file. It was thrown out.
- **A building that just changed hands is not a lead.** 2,128 buildings had a sale in 2023 or 2024. 12.9% sold again, at a middle price 2.2 times what was paid, which usually means a rehab being resold at full price. The tool gives these no reasons at all, unless the tax bill goes to a lender (a lender that took a building back sells it).
- **Long-time owners sell a little less often, not more.** Buildings with no recorded sale in 20+ years sold at 0.87 times the usual rate (6.3% of 11,699). They earn no points. The list marks them, and `--long-held` shows only them (with or without points, `--top N` at a time), because an owner who has held for decades may have little or no mortgage left, and that is who could agree to seller terms (section 2a-1). The mortgage is not in these records.

**Limits.**
- A "sale" is any recorded sale of $10,000 or more, to anyone, at any price. The test says the building changed hands. It does not say it sold cheap, or that the owner would have sold to you.
- Six ZIP codes, one period (sales in 2025 and 2026). Other parts of the city and other years are not tested. The reasons and the 3, 2 and 1.25 cutoffs were chosen on this same data.
- The buildings tested are the ones the county classes 2-11 today. A building that was sold in 2025 and then reclassed (turned into condos, say) is not in the test.
- City records are matched to a building by its street address. The county writes about 60 of these addresses without a direction or in a form the City does not use, and those buildings can miss a violation or vacant-building report.
- The live list reads the newest mailing file, which can still show the last owner for some months after a sale. The "changed hands" rule reads the sales file. On Dec 11, 2026 its newest sale was dated 2026-11-30, so a sale in the last few weeks is not in it yet.
- Violations and vacant-building reports are matched by street address (number, direction, street name, street type). A corner building or one with several street numbers can miss a record filed under its other address. A vacant-building report is a neighbor's call to 311, not a finding.
- What the owner owes, unpaid taxes and foreclosure filings are not in open data. Search the PIN at the Cook County Clerk and Treasurer, and the court docket.
- A building with no points has nothing on these records. That is not the same as an owner who will not sell.
- Before anyone writes to an owner, read "Before contacting an owner" in `references/deal-sources.md`.

## 2. Kept each month

All inputs have defaults in `data/facts.json`, each with its source in `references/sources.md`.

**Money in**
- Purchase price.
- Buy closing costs: a percent of price.
- Rehab: living area × dollars per square foot for the level (light, medium, full, gut), plus a cushion percent, plus priced open violations. Or a total you enter.
- Holding costs for the months until the refinance (default 6, the wait lenders require before lending on the new value): interest on purchase plus rehab at the short-term loan rate, today's property tax, insurance, and $250 a month of utilities.
- All in = the sum.

**Rent**
- Section 8 basis: HUD's Fair Market Rent for the Chicago metro by bedroom count. The housing authority pays 90-110% of it, subject to its own reasonable-rent test.
- Market basis: Zillow's typical rent for the area, treated as a 2-bedroom and scaled to other sizes by HUD's bedroom ratios.
- Or the rents you enter.

**Running costs, per year**
- Empty units: percent of full rent.
- Management: percent of collected rent.
- Repairs and a big-ticket reserve: each a percent of full rent.
- **Property tax, two steps.**
  - *Today's bill* = assessed value × 3.03 (state equalizer) × 6.853% (Chicago composite rate), no exemptions. It is used for the holding months and shown as "until the reassessment". Tagged Estimate: the real bill is at the Treasurer by PIN.
  - *After the next citywide reassessment* (2027, on the bill paid in 2028) = worth × 10% × 0.955 × 3.03 × 6.853% = 1.98% of worth. This is the number in the monthly table and the one the refinance loan is sized on.
  - Why 0.955: 3,705 Chicago 2-6 unit apartment buildings (Assessor class 2-11) that sold at arm's length in 2023 were valued by the Assessor in the 2024 reassessment, after appeals, at a middle 95.5% of their sale price (middle half 86% to 107%). The year before, the same buildings were assessed at 70% of that price.
  - Why the bill does not jump when the rehab is finished: 288 renovated flips resold Dec 2024 to Dec 2025 were assessed at a middle 50% of their resale price in 2024 and still 52% in 2026; only 9% had been raised more than 10%. The catch-up comes with the reassessment, not before. (A permit can trigger an earlier change on a single building; that is not predictable from open data.)
  - Per-tax-code rates were looked for and are not published in open data past 2013, so the citywide composite rate is used. A single building's rate differs a little.
- Insurance: $1.00 per square foot a year, $2,000 minimum, unless a figure is entered. A rule of thumb with a wide range; see sources.
- Water, sewer and garbage: gallons per unit × the city's combined rate, plus the per-unit garbage fee. The owner pays these in Chicago.
- Common electric and other.
- Income after costs = rent collected minus all of the above.

**Refinance**
- Loan = the smaller of (a) loan-to-value percent × worth and (b) the biggest loan whose payment, plus taxes and insurance, still fits under rent ÷ the lender's minimum coverage ratio.
- Mortgage payment: standard fixed-rate formula for the rate and years.
- Cash at refinance = loan minus refinance costs minus all in. Positive means cash comes back out. Negative means that much stays in the deal.
- **Kept each month = (income after costs − mortgage payments) ÷ 12.**

**What-if table.** The same math with rents 10% lower, the rate 1 point higher, the worth 10% lower, vacancy at 10%, and the first three together, with value created beside each. A lower worth shrinks the loan, so the monthly number can go up while more cash stays stuck and the value created disappears. That is why all three columns are shown.

**Price guides.**
- "Most we could pay and still get every dollar back" solves the all-in equation for the purchase price that makes cash at refinance zero.
- The 70% rule is the common flipper screen: 70% of worth after rehab minus the rehab.
- Price at which value created is 15% of worth.
- Return on the cash left in = yearly kept ÷ cash left in.

## 2a-1. Three more ways to read the same deal

The sell-it view and seller terms never change the check result: each is the same building and the same costs, ended or paid for another way. The private lender fee is off unless typed or saved, and when it is on it does change the result, because it is a real cost that goes into all in.

**If it is sold when the work is done.** Left after the sale = worth after rehab, less selling costs, less all in, less 2 more months of holding (the monthly holding cost from "Money in", for the time it is listed and closed; when a private lender fee is set with `--pts`, that percent is added on these two months too, and the row says so). Selling costs default to 7% of the sale price (`--sell N` or `deal.py team set sell N`): an allowance for about 5% agent commission, which is negotiable, 0.45% in seller transfer taxes (Illinois $0.50, Cook County $0.25 and the seller's $1.50 part of Chicago's tax, each per $500 of price; read Dec 11, 2026 from 35 ILCS 200/31-10, 55 ILCS 5/5-1031 and the City of Chicago's Real Property Transfer Tax page), and the rest title and attorney. It is before income tax. It leans on the worth number more than keeping does, and the worth number's tested miss is 11.2%.

**Seller terms** (`--carry PCT --carry-years N`, optional `--carry-rate N` and `--loan N`). The seller is paid part of the price at closing and the rest N years later.
- Paid at closing = price × (100 − PCT)%. Paid later = price × PCT%, grown at the yearly rate if there is one (compounded once a year).
- Loan at closing: the dollars typed with `--loan`. Without it, the lender's percent (`--ltv`) of the lower of the price and the worth, and never more than the loan the rent carries. It is a default, not a quote.
- Cash left at closing = loan, less loan costs (`--rc`), less everything in "All in" except the part paid later. Below zero it is cash needed.
- Kept each month = income after costs, less the payment on that loan at `--rate` over `--term` years.
- Set aside each month = the later part ÷ the months until it is due, with no interest earned on the savings.
- Owed when it is due = what is left on the loan after N years of payments, plus the later part. Worth needed to refinance all of it = that ÷ the lender's percent.
- Example with no other costs: price $200,000 with 40% later. $120,000 is paid at closing and $80,000 in year 5. With a $130,000 loan, $10,000 is left before costs, and $210,000 is owed on day one, 105% of the price.

Flags print when cash is needed at closing, the rent does not cover the loan, the rent covers the loan but not the savings, more is owed on day one than the worth, or the lender's income test fails at that loan size. When the rehab is under 5% of the worth, a line says the worth number assumes a renovated building. "Could this seller wait" reads the record: who the tax bill goes to, and the years since the last recorded sale (under 7 is called recent). What the seller still owes is not in open data. Whether a lender allows a second debt to the seller, and how that debt is secured, are legal questions the tool only lists.

**A private lender's flat fee** (`--pts N`). The tool already charges the short-term rate (`--hm`) on the price and the rehab for the months held. `--pts` adds N% of the buying and holding costs, the part that loan does not cover, as a fee. The percent is set and is not a yearly rate. The dollars still move with the months, because holding costs are part of what it is charged on: at 3% the fee was $625 at 5 months and $1,311 at 12 on a made-up case (`run --zip 60624 --units 2 --sf 2400 --price 150000 --pts 3`, with `--hold 5` and `--hold 12`). It goes into all in, so it changes value created and the cash at the refinance. Off unless typed or saved as a team number.

Tested in `tests/terms.py` against sums done by hand.

## 2b. Leaving comps out (`--drop-comps`)

Someone will object to a comp. The answer is a re-run, not an argument. `--drop-comps newer` leaves out renovated resales built in the last 30 years when the subject is older; an address (or part of one) or a PIN leaves out that one sale. The same sales are also left out of the top-quarter line. The report then prints what was left out, the worth number with every comp in and with those out, and a warning when fewer than 3 renovated resales are left on either side, because that side then falls back to the top-quarter line of all sales, a weaker basis.

Tested as a rule (`python3 scripts/backtest.py --experiments`, last row): applying `--drop-comps newer` to every one of the 153 held-out resales gives a typical miss of 11.0% against 11.2%, 64% against 63% within 15%, and 80% against 82% within 25%; on the 200 tuning flips it is slightly worse (11.5% against 11.3%). That is inside the noise, so it is not the default: it is a judgment call per building. (A stricter look-alike rule, comps from the subject's own era only, scores 10.5% on the held-out set and is in the same table; it is not what the flag does.)

On 3527 W Jackson Blvd (3 units, 3,600 sq ft) leaving out the two 2004 buildings on Lexington moves the worth number from $629,000 to $647,000, and the check result stays Thin. Leaving out only one of them moves it to $680,000 and the result to "Works on paper, but loses money each month if rents, rate and worth all go wrong together", but only because the community-area side is left with 2 renovated resales and switches to the top-quarter line. The report prints the weaker-basis warning for that reason: a result that got better only because comps were removed is a what-if, not the answer.

## 2c. The team's own numbers (`deal.py team`)

Public defaults are a starting point. A team that buys these buildings knows its own rehab cost per square foot, its lender's terms and its vacancy. `deal.py team set NAME VALUE --who "..."` saves one to `data/team.json`; from then on every run uses it in place of the public default, and the report tags the line `Estimate (team number: who, date)` and lists the team numbers in effect above the money table. A flag typed on the command line still wins for that run. `deal.py team clear NAME` goes back to the public default. `deal.py team names` lists every number that can be set.

A team number is still an Estimate, not Verified: it is the team's experience, not a record for this building. A team rehab rate is still "not a bid for this building". The worth number does not change with team numbers; only costs, rents and loan terms do. `tests/team_numbers.py` checks all of this.

## 2d. Screening a list of listings (`deal.py screen`)

The screen runs the same check on every line of a listings file (`address | zip | price`). First a county-records pass on all of them (no city data, so it takes a few seconds a listing), then the full check on the best `--top`, ranked by value created as a share of worth. Every row uses the same guesses: the asking price, a medium rehab on the county's size, a bedroom mix guessed from the county's bedroom count. Progress is saved after every row, so an interrupted screen picks up where it stopped; saved rows are reused for up to 7 days and are keyed by address, zip and price, so a repriced listing is run fresh. The table says when the records were read.

Two measurements say how far to trust a row.

- **On real flips the defaults mostly pass.** `python3 tests/run_addresses.py offline` runs every renovated flip in the data at the price the flipper paid: of 465 the check can run on, 364 pass (193 work, 62 are fragile, 109 need a smaller loan), 42 are thin and 59 do not work. So 78% of buildings that investors really bought, renovated and resold pass at their real purchase price, and 22% do not: the defaults are not the flipper's numbers.
- **On asking prices most rows fail, and the top rows are the least reliable.** On Dec 10, 2026 all 373 Chicago multi-family listings at $400,000 or less were screened (`examples/extra-credit/`): 82 could not be checked (65 have no unit count in the county record), 196 do not work, 40 are thin, 55 pass. The 16 best got the full check and a read of the listing. All 16 were priced under 40% of the worth number, and 14 had a stated reason in the listing or the city's records that rules them out or weakens the numbers: needs a gut, open citations, a court order, a building at the rear of the lot, a zoning certificate for fewer units, or already renovated and still unsold. One had no stated reason and failed on monthly cash; one was cheap for condition alone. After re-running the survivors with the listing's facts, one passed at a full rehab (with a smaller loan) and two passed only at a medium rehab.

That is why the screen prints "not an answer and not a recommendation" and why its flags exist: priced under 40% of the worth number, comps a very different size, the story-count lean (section 1b-2), interior renovation permits since the last sale (it may already be renovated, and then the asking price is the evidence of worth), cited as vacant or dangerous, open violations, and the "same, at a gut rehab" column. A screen finds the buildings worth reading about. It cannot find the reason a building is cheap.

Known gap: a listing whose county record has no unit count (65 of 373 here) is skipped by the screen. Run those one at a time with `check --units N` from the listing.

## 3. Known limits
- City of Chicago only. 2-4 units; 5-6 unit buildings borrow the 4-unit sales.
- Recorded sales lag by one to two months.
- Rehab dollars per square foot are placeholders until a contractor prices the job. This is the biggest swing in every deal.
- Section 8 rents are the metro table, not the housing authority's own payment standard for the address.
- Lender terms change weekly. Use a real quote.
- The worth rule compares by unit count, place, date and size. It does not know whether a building is a front two-flat or a rear cottage, how many stories it has, or whether it is already renovated. The report flags the story count and renovation permits from records (sections 1b-2 and 2d); the rest is for whoever reads the listing.
- Never in open data: the legal unit count, the real tax bill and unpaid taxes or liens, interior condition, the finish level of the comps, tenants and leases.
- Not an appraisal. Not financial, legal or tax advice.
