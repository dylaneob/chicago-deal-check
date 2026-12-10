# How the two numbers are calculated

Read this before defending a number. Everything here is what `scripts/deal.py` does; nothing is hidden.

## 1. Worth after rehab

**Idea.** A renovated building sells for what other renovated buildings near it sold for. So find buildings like this one that were bought, fixed and resold, and take the middle resale price.

**Data.** Every recorded sale of a 2-6 unit apartment building (Assessor class 2-11) in the City of Chicago, from the Cook County Assessor's open sales file. For each parcel we add the Assessor's unit count and building size, and its community area, ZIP and map position.

**Market sales.** A sale counts as a comparable only if it is a warranty or trustee deed (a normal sale), is not a special warranty deed (often a bank, fund or developer selling), is not flagged by the Assessor as an outlier, covers one parcel, is $50,000 or more, and the building has 2, 3 or 4 units. The window is the last 24 months.

**Flips.** The same parcel sold twice, 3 to 24 months apart, with the second price at least 35% and $60,000 higher, and the second sale a market sale. A flip that resold in the bottom quarter of its neighborhood's prices is treated as a wholesale flip (bought low, sold as-is) and left out, because it says nothing about renovated value.

**The rule.**
1. Take buildings with the same unit count within 1 mile. If 3 or more are renovated flips, use their middle resale price. If not, use the price where the top quarter of sales starts (renovated buildings sell at the top of a neighborhood).
2. Do the same for the whole community area.
3. The answer is the average of the two, rounded to the nearest $1,000. If only one exists, use it.

**The range.** The report shows plus or minus 15%. That is not a guarantee; see accuracy.

**Accuracy.** `scripts/backtest.py` hides each renovated flip, predicts its resale price from the others, and compares. On the December 2026 data:

| Method | Flips tested | Typical miss | Within 15% | Within 25% |
|---|---:|---:|---:|---:|
| Average of 1 mile and area (used by `check`) | 468 | 12.1% | 59% | 79% |
| 1 mile only | 468 | 13.0% | 57% | 78% |
| Community area only (used by `run`, `comps` and the web page) | 468 | 11.8% | 60% | 78% |

So about 6 in 10 real resales land inside the range shown, and 1 in 5 misses by more than 25%. The method has almost no overall lean (0.9% low). By what the building really resold for: it ran about 17% high on the cheapest quarter (resold under $375,000) and about 12% low on the most expensive quarter (resold above $580,000), and within about 9% on the middle half. So trust it least at the two ends: a rough block where renovated buildings still sell cheap, and a large or high-finish building on the best block. `backtest.py` prints this table. Rerun the test after refreshing the data: `python3 scripts/backtest.py`.

**What the number cannot see.** Finish level, layout, block-by-block differences, basement or attic units, garages, and whether the unit count is legal. The Assessor's building size is often wrong for old buildings. Always open the 3 to 5 closest sales in the output and compare them by eye.

**Second opinion built in.** The income cross-check divides yearly income after costs by a cap rate. If rent supports much less than the comps, the comps are being set by owner-occupants or a hotter pocket, and a buyer who only cares about rent will pay less.

## 2. Kept each month

All inputs have defaults in `data/facts.json`, each with its source in `references/sources.md`.

**Money in**
- Purchase price.
- Buy closing costs: a percent of price.
- Rehab: building square feet × dollars per square foot for the level (light, medium, full, gut), plus a cushion percent. Or a total you enter.
- Holding costs for the months until the refinance (default 6, the wait lenders require before lending on the new value): interest on purchase plus rehab at the short-term loan rate, property tax on the purchase price, insurance, and $250 a month of utilities.
- All in = the sum.

**Rent**
- Section 8 basis: HUD's Fair Market Rent for the Chicago metro by bedroom count. The housing authority pays 90-110% of it, subject to its own reasonable-rent test.
- Market basis: Zillow's typical rent for the area, treated as a 2-bedroom and scaled to other sizes by HUD's bedroom ratios.
- Or the rents you enter.

**Running costs, per year**
- Empty units: percent of full rent.
- Management: percent of collected rent.
- Repairs and a big-ticket reserve: each a percent of full rent.
- Property tax: percent of the after-rehab worth. This is on purpose: a sale and a rehab both lead to a higher assessment.
- Insurance: dollars per year.
- Water, sewer and garbage: gallons per unit × the city's combined rate, plus the per-unit garbage fee. The owner pays these in Chicago.
- Common electric and other.
- Income after costs = rent collected minus all of the above.

**Refinance**
- Loan = the smaller of (a) loan-to-value percent × worth and (b) the biggest loan whose payment, plus taxes and insurance, still fits under rent ÷ the lender's minimum coverage ratio.
- Mortgage payment: standard fixed-rate formula for the rate and years.
- Cash at refinance = loan minus refinance costs minus all in. Positive means cash comes back out. Negative means that much stays in the deal.
- **Kept each month = (income after costs − mortgage payments) ÷ 12.**

**What-if table.** The same math with rents 10% lower, the rate 1 point higher, the worth 10% lower, vacancy at 10%, and the first three together. A lower worth shrinks the loan, so the monthly number can go up while more cash stays stuck. That is why both columns are shown.

**Price guides.**
- "Most we could pay and still get every dollar back" solves the all-in equation for the purchase price that makes cash at refinance zero.
- The 70% rule is the common flipper screen: 70% of worth after rehab minus the rehab.
- Return on the cash left in = yearly kept ÷ cash left in.

## 3. Known limits
- City of Chicago only. 2-4 units; 5-6 unit buildings borrow the 4-unit sales.
- Recorded sales lag by one to two months.
- Rehab dollars per square foot are placeholders until a contractor prices the job. This is the biggest swing in every deal.
- Section 8 rents are the metro table, not the housing authority's own payment standard for the address.
- Lender terms change weekly. Use a real quote.
- Not an appraisal. Not financial, legal or tax advice.
