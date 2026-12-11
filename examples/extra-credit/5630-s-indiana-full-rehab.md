> Command: `python3 scripts/deal.py check "5630 S Indiana Ave" 60637 --price 180000 --beds 2,2 --rehab full --hold 9` (run Dec 10, 2026)

# Deal check: 5630 S Indiana Ave, Washington Park

**Check result: Works on paper only with a smaller loan: the full refinance loan loses money every month.** Worth after rehab about $563,000, all in $416,768: the work creates $146,232 of value (26% of worth). Kept each month after the mortgage: -$1,065, with $30,550 of cash left in the deal.

At the full loan of $394,100 the building loses $1,065 a month. The biggest loan the rent carries at break-even is about $242,000 (43% of worth). With that loan $179,764 of cash stays in the deal and the monthly cash is zero. Estimate.

| What decides it | Number | Basis |
|---|---:|---|
| Value created (worth after rehab − all in) | $146,232 | Estimate (worth − all in) |
| Worth needed to get all cash back at the refinance | none: the lender's income test caps the loan near $408,015 at these rents | Estimate |
| This price vs what investors paid for the comps | $180,000 ($91/sq ft) vs $195,000, $69/sq ft: the middle purchase price of the 5 renovated flips within 1 mile (they paid $70,000 to $230,000). This price is 0.9x theirs | Verified (county sales) |
| Worth after rehab | $563,000 (likely $479,000 to $647,000) | Estimate (county sales, method below) |
| Kept each month after the mortgage | -$1,065 | Estimate |
| Cash left in the deal after the refinance | $30,550 | Estimate |

Basis: **Verified** = read from a public record (named). **Estimate** = the tool's arithmetic on records, or a sourced default. **Unverified** = typed in, or not in any public record: check it before relying on it.

## How the worth number was built
Average of: $512,160 = middle resale price of 5 renovated-and-resold buildings within 1 mile; and $614,824 = top-quarter line of 10 recorded sales in the community area. Before those sums: each sale moved to 2026-12 prices at 7.5% a year (the trend measured in these sales); each sale scaled part of the way to this building's 1,974 sq ft of county living area (a building 10% bigger counts 2.4% higher). Without them the number would be $536,000.

Accuracy, tested on 153 real flips resold after 2026-03-01 using only sales recorded before each one: typical miss 11.2%, 63% landed within 15%, 82% within 25%. It runs about 22% low on the most expensive quarter of resales and about 7% high on the cheapest. A starting point, not an appraisal.

Income cross-check: yearly income after costs $20,292 at a 7.5% cap rate = $270,558 (rent supports less than the comps: a buyer who only cares about rent would pay less). Estimate

## The building
- 5630 S Indiana Ave, 60637 · Washington Park · PIN 20151090470000 · Verified (county address file)
- County record: 2 units, 1,974 sq ft, 2 Story, built 1898, Frame exterior, 4 bedrooms total, basement: Full (Unfinished) · Verified (Cook County Assessor, 2026 record)
- Zoning: RM-5 (multi-unit residential; the lot size sets how many units) · Verified (City of Chicago zoning map). The legal unit count for THIS building is on its zoning certificate: Unverified (not in open data)
- Assessor's market value (2026, certified): $259,100 (assessed value $25,910) · Verified (Cook County Assessor)
- Sold 2001-08-01 for $101,900 (regular sale) · Verified (county sales)
- City building violations on record: 0 (0 open) · Verified (City of Chicago)
- City permits on record: 0 · Verified (City of Chicago)

## How big is it? Every source
| Source | Living area | Basis |
|---|---:|---|
| Cook County Assessor record | 1,974 sq ft | Verified: living area above ground, recorded as "2 Story" |
| City footprint 1,313 sq ft x 2 stories (county record and city footprint file) | 2,340 sq ft | Estimate: roof outline x stories x 0.89 (the usual share that is living area) |
| City footprint file, building sq ft field | 1,974 sq ft | Verified: an older city figure, often copied from the county |
| **Used in this check** | **1,974 sq ft** | Verified (Cook County Assessor record) |

| If the living area is | Worth after rehab | Rehab at this level | Value created | Kept / month |
|---:|---:|---:|---:|---:|
| 1,974 sq ft (used) | $563,000 | $195,426 | $146,232 | -$1,065 |
| 2,340 sq ft | $577,000 | $231,660 | $121,026 | -$1,185 |

## Money in
| | | Basis |
|---|---:|---|
| Purchase price | $180,000 | Unverified (entered: the asking or offer price) |
| Buy closing costs (3%) | $5,400 | Estimate (sourced default) |
| Rehab (full: $90/sq ft × 1,974 sq ft + 10% cushion) | $195,426 | Estimate (placeholder until a contractor walks it) |
| Holding costs (9 months: 10% short-term loan, today's tax $5,380/yr, insurance, utilities) | $35,942 | Estimate |
| **All in** | **$416,768** | Estimate |

Rehab for scale: on 786 city permits since 2025 for interior renovation of a 2 or 3 unit building, owners reported a middle cost of $125,000 (middle half $80,000 to $200,000; 1 in 10 above $350,000). The $195,426 used here is above the middle of them. Owners report these figures themselves and they tend to run low, and a permit can cover part of a building: a yardstick, not a price. Estimate (City of Chicago permits: scripts/studies.py rehab)

## Refinance
| | | Basis |
|---|---:|---|
| New loan (70% of worth) | $394,100 | Estimate (lender terms are defaults: get a quote) |
| Refinance costs (2%) | $7,882 | Estimate (sourced default) |
| Cash left in the deal | $30,550 | Estimate |
| Lender coverage ratio (rent ÷ loan payment + taxes + insurance; lender wants 1+) | 1.04 | Estimate |

## Each month, once rented
| | | Basis |
|---|---:|---|
| Rent (2-bed $2,011, 2-bed $2,011) | $4,022 | Verified (HUD FY2027 Fair Market Rent); the rent CHA will approve for this address is Unverified |
| Empty units (6%) | -$241 | Estimate (sourced default) |
| Management (8%) | -$302 | Estimate (sourced default) |
| Repairs (8%) + big-ticket reserve (5%) | -$523 | Estimate (sourced default) |
| Property tax after the next reassessment (1.98% of worth = $11,147 a year) | -$929 | Estimate (assessment level measured on county sales) |
| Insurance ($2,000 a year) | -$167 | Estimate ($1 per sq ft a year, $2,000 minimum: get a quote) |
| Water, sewer, garbage (owner pays) | -$119 | Estimate (city rates × default use) |
| Common electric and other | -$50 | Estimate (default) |
| **Income after costs** | **$1,691** | Estimate |
| Mortgage (7.5%, 30 years) | -$2,756 | Estimate (default rate: get a quote) |
| **Kept each month** | **-$1,065** | Estimate |

Rents come from: HUD Fair Market Rent for the Chicago metro (what a CHA voucher is built on).

Property tax, two steps. Today's bill is about $5,380 a year (assessed value $25,910 (2026) × 3.03 state equalizer × 6.853% Chicago rate; Estimate (no exemptions counted): check the real bill by PIN at cookcountytreasurer.com). The assessment follows the sale and the rehab at the next citywide reassessment (2027, on the bill paid in 2028); in county data, Chicago 2-6 unit buildings sold in 2023 were then assessed at a middle 95.5% of their sale price, and renovated flips resold in 2025 were still assessed at about 52% of their resale price in 2026. So until the reassessment reaches the bill, kept each month is about -$584; after it, the -$1,065 above.

## What if we are wrong?
| Case | Kept / month | Cash at refinance | Value created |
|---|---:|---:|---:|
| As entered | -$1,065 | $30,550 left in | $146,232 |
| Rents 10% lower | -$1,129 | $62,985 left in | $146,232 |
| Rate 1 point higher | -$1,235 | $43,793 left in | $146,232 |
| Worth 10% less | -$696 | $69,172 left in | $89,932 |
| Vacancy 10% | -$1,213 | $30,550 left in | $146,232 |
| All three bad | -$1,129 | $83,215 left in | $89,932 |

## Price guides
- Most we could pay and still get every dollar back at the refinance: $152,353 · Estimate
- 70% rule (70% of worth minus rehab): $198,674 · Estimate
- Price at which the value created is 15% of worth (the usual miss in the worth number): $235,911 · Estimate

## Sales behind the worth number · Verified (Cook County Assessor sales, Dec 1 2024 to Oct 28 2026)
Renovated and resold nearby (same unit count):
  - 5626 S Wells St (0.55 mi): bought 2024-08 for $95,000 = $41/sq ft (regular sale), resold 2025-05 for $475,000, 2,300 sq ft, built 1883
  - 5849 S Princeton Ave (0.65 mi): bought 2023-07 for $70,000 = $31/sq ft (regular sale), resold 2025-04 for $465,000, 2,230 sq ft, built 1878
  - 6139 S Saint Lawrence Ave (0.84 mi): bought 2025-08 for $230,000 = $79/sq ft (regular sale), resold 2026-06 for $558,900, 2,928 sq ft, built 1908
  - 6143 S Champlain Ave (0.88 mi): bought 2024-07 for $195,000 = $73/sq ft (regular sale), resold 2025-05 for $458,000, 2,676 sq ft, built 1908
  - 6336 S Eberhart Ave (0.97 mi): bought 2024-12 for $205,000 = $69/sq ft (regular sale), resold 2026-06 for $559,000, 2,973 sq ft, built 1925 (SIZE: 1.5x this building)
Top-quarter sales nearby ($557,925 and up; most likely renovated):
  - 5300 S Wabash Ave (0.45 mi): sold 2025-01 for $635,000, 2,584 sq ft, built 1903
  - 6032 S Michigan Ave (0.51 mi): sold 2025-04 for $640,000, 5,850 sq ft, built 1963 (SIZE: 3.0x this building)
  - 5169 S Michigan Ave (0.55 mi): sold 2026-07 for $688,776, 2,660 sq ft, built 1898
  - 5035 S Indiana Ave (0.75 mi): sold 2025-03 for $642,000, 3,706 sq ft, built 1888 (SIZE: 1.9x this building)
  - 5029 S Indiana Ave (0.76 mi): sold 2026-09 for $735,000, 2,420 sq ft, built 2026 (NEWER BUILDING: not a rehab of an old one, weigh it less)
  - 5027 S Indiana Ave (0.77 mi): sold 2026-08 for $720,000, 2,420 sq ft, built 2026 (NEWER BUILDING: not a rehab of an old one, weigh it less)

## Unverified: check these before relying on the result
- Rehab cost: $90/sq ft is a placeholder until a contractor walks it. It is the weakest input in every deal.
- Finish level of the comps: the worth assumes this rehab matches the renovated buildings nearby. Open the 3 to 5 closest and compare.
- Rent: CHA must approve each rent as "reasonable" for the address, and it drops if tenants pay utilities.
- Unpaid taxes, liens and the real tax bill: search the PIN at the Treasurer and the Clerk (links in the lookup).

Sales data: Cook County Assessor, Dec 1 2024 to Oct 28 2026. Every default and its source: references/sources.md. Not an appraisal; not financial, legal or tax advice.
