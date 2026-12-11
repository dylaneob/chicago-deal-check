# How the numbers are calculated

Read this before defending a number. Everything here is what `scripts/deal.py` does; nothing is hidden. Every figure on this page can be re-run: `scripts/backtest.py` (accuracy), `scripts/studies.py` (property tax and building size), `scripts/refresh_data.py --repairs-only` (repair prices).

## 0. The three questions, in order

1. **Value created = worth after rehab − all in.** All in is price + buy closing costs + rehab + holding costs. If this is zero or negative, nothing else matters: the work costs more than it adds.
2. **Worth after rehab.** Section 1.
3. **Kept each month**, and the cash left in the deal after the refinance. Section 2.

The report opens with a one-line check result built from these, in this order of tests:

| Result | When |
|---|---|
| Does not work | worth after rehab ≤ the purchase price; or value created ≤ 0; or kept each month < 0 |
| Thin | value created is under 15% of worth (about the usual miss in the worth number, so it could be zero) |
| Works on paper, but fragile | passes the above, but loses money monthly when rents are 10% lower, the rate 1 point higher and worth 10% lower together |
| Works on paper | passes all of it |

Three more lines sit beside it:
- **Worth needed to get all cash back at the refinance** = all in ÷ (loan percent × (1 − refinance cost percent)). If the lender's income test would cap the loan first, the report says no worth is enough and why.
- **This price vs what investors paid for the comps.** The comps are buildings somebody bought, renovated and resold. The report shows the middle price those investors paid (and per square foot) next to this price.
- **Price at which value created is 15% of worth.**

**Tags.** Every line in the report carries one: **Verified** (read from a named public record), **Estimate** (the tool's arithmetic on records, or a sourced default), **Unverified** (typed in, or not in any public record). The report ends with the list of Unverified items.

## 1. Worth after rehab

**Idea.** A renovated building sells for what other renovated buildings near it sold for. So find buildings like this one that were bought, fixed and resold, and take the middle resale price.

**Data.** Every recorded sale of a 2-6 unit apartment building (Assessor class 2-11) in the City of Chicago, from the Cook County Assessor's open sales file (Dec 1 2024 to Oct 28 2026: 6,137 market sales, 501 flips of which 470 renovated). For each parcel we add the Assessor's unit count, living area and year built, and its community area, ZIP and map position.

**Market sales.** A sale counts as a comparable only if it is a warranty or trustee deed (a normal sale), is not a special warranty deed (often a bank, fund or developer selling), is not flagged by the Assessor as an outlier, covers one parcel, is $50,000 or more, and the building has 2, 3 or 4 units. The window is the last 24 months.

**Flips.** The same parcel sold twice, 3 to 24 months apart, with the second price at least 35% and $60,000 higher, and the second sale a market sale. A flip that resold in the bottom quarter of its neighborhood's prices is treated as a wholesale flip (bought low, sold as-is) and left out, because it says nothing about renovated value.

**The rule.**
1. Take buildings with the same unit count within 1 mile. Before anything else, adjust each sale price twice:
   - **Time.** Move it to the date the data was built at 7.5% a year. That is the price trend measured in these same market sales (a straight line through log price over time, fitted inside each community-area-and-unit-count group so a change in which areas are selling cannot fake a trend).
   - **Size.** Scale it part of the way to the subject's size: price × (subject sq ft ÷ comp sq ft, held between 0.67 and 1.5) ^ 0.25. A building 10% bigger counts 2.4% higher, one 50% bigger 11% higher. Both sizes are the Assessor's living area, so the subject and the comps are measured the same way.
2. If 3 or more of them are renovated flips, use the middle adjusted resale price. If not, use the price where the top quarter of adjusted sales starts (renovated buildings sell at the top of a neighborhood).
3. Do the same for the whole community area.
4. The answer is the average of the two, rounded to the nearest $1,000. If only one exists, use it. The report also prints what the number would be without the two adjustments.

**Why only part of the way on size.** A plain price per square foot was tested and is worse than doing nothing: typical miss 15.0% on the tuning flips and 14.9% on the held-out flips, against 13.3% and 12.9% for the old unit-count rule. Two-flats in one neighborhood sell in a narrow band whatever their size, so a full size adjustment overshoots. The power 0.25 was picked on flips resold before 2026-03-01 and then scored once on the flips after it.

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

**What the number cannot see.** Finish level, layout, block-by-block differences, basement or attic units, garages, and whether the unit count is legal. Always open the 3 to 5 closest sales in the output and compare them by eye.

**Second opinion built in.** The income cross-check divides yearly income after costs by a cap rate. If rent supports much less than the comps, the comps are being set by owner-occupants or a hotter pocket, and a buyer who only cares about rent will pay less.

## 1b. How big is the building, and how many units

The Assessor's living area is used for the math because every comp has it. But it is often wrong on old buildings, so the lookup lays every source side by side:

- **County record**: units, living area (above ground), stories ("1 Story", "1.5 Story", "2 Story", "3 Story +"), basement, attic.
- **City building footprint** (the roof outline, data set `syp8-uezg`): matched by street number, else by the parcel's map point. Living area is estimated as footprint × stories × 0.92. The 0.92 is measured: on 87 renovated flips, county living area ÷ (footprint × county stories) had a middle of 0.92 (8 in 10 between 0.71 and 1.28). `scripts/studies.py footprints` re-runs it.
- **Stories from three places**: the county record, the words in city permits ("BASEMENT & 3 STORIES", "2 STORY/4 UNIT"), and the city footprint file's own field. Permit text about a porch, stairs or garage is skipped.
- **Units**: the county record, permit text, and the zoning district at the parcel (what the district allows, not what this building is licensed for).

Flags are raised when the story counts disagree, when the county living area falls outside the usual share of footprint × stories, or when the size estimates are more than 25% apart. The report then shows the deal at each size. The tool never picks the bigger size on its own: the county figure is used unless `--sf` is passed, and an entered size is tagged Unverified.

**Limit.** The footprint is a roof outline from aerial photos; it includes wall thickness, enclosed porches and sometimes a neighbor's attached wall. It is a cross-check, not a measurement. Using footprint × stories as the size measure for every comp could not be tested: the city portal answers these map queries too slowly without an account for 6,000 buildings.

## 1c. Open violations as rehab line items

Each open building-code violation is grouped into a job (porch, masonry, chimney, roof, stairs, electrical, plumbing, heating, foundation, interior and so on) and priced once per job, in this order:

1. **The building's own permit** issued after the violation whose text matches the job, at its reported cost. Tagged Verified. If the violation is still open after the permit, the report says the work is unfinished or was never re-inspected.
2. **The city-wide price for that job**: the middle reported cost on City of Chicago express permits (Jan 2024 to Dec 2026, 49,807 permits; express permits are single-job permits with a fixed description). Tagged Estimate, with the middle half as the range. A roof is priced per square foot of footprint (middle $13.00 per sq ft on 2,388 permits).
3. **A labeled allowance** where permits carry no usable price: foundation $15,000, interior $3,000, gutters $1,500, doors $1,000. Tagged Estimate (allowance): replace with a bid.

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

## 3. Known limits
- City of Chicago only. 2-4 units; 5-6 unit buildings borrow the 4-unit sales.
- Recorded sales lag by one to two months.
- Rehab dollars per square foot are placeholders until a contractor prices the job. This is the biggest swing in every deal.
- Section 8 rents are the metro table, not the housing authority's own payment standard for the address.
- Lender terms change weekly. Use a real quote.
- Never in open data: the legal unit count, the real tax bill and unpaid taxes or liens, interior condition, the finish level of the comps, tenants and leases.
- Not an appraisal. Not financial, legal or tax advice.
