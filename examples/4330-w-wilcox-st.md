> **Sample output.** Command: `python3 scripts/deal.py check "4330 W Wilcox St" 60624 --price 140000 --rehab medium`
>
> This is a real finished flip, run as if we were looking at it at the price it was bought for. County records show it was bought in September 2025 for $140,000 and resold in September 2026 for $565,000. The tool, with this building hidden from its own data, says $470,000: a miss of 17% on the low side (the old rule said $430,000, a miss of 24%). That is the size of miss the accuracy line below warns about on the more expensive resales, and why the closest sales and the finish level have to be checked by eye.

# Deal check: 4330 W Wilcox St, West Garfield Park

**Check result: Works on paper.** Worth after rehab about $470,000, all in $326,342: the work creates $143,658 of value (31% of worth). Kept each month after the mortgage: $351, with $3,922 of cash left in the deal.

| What decides it | Number | Basis |
|---|---:|---|
| Value created (worth after rehab − all in) | $143,658 | Estimate (worth − all in) |
| Worth needed to get all cash back at the refinance | $475,717 (1% above the estimate) | Estimate |
| This price vs what investors paid for the comps | $140,000 ($57/sq ft) vs $160,000, $63/sq ft: the middle purchase price of the 27 renovated flips within 1 mile (they paid $65,000 to $315,000). This price is 0.9x theirs | Verified (county sales) |
| Worth after rehab | $470,000 (likely $400,000 to $540,000) | Estimate (county sales, method below) |
| Kept each month after the mortgage | $351 | Estimate |
| Cash left in the deal after the refinance | $3,922 | Estimate |

Basis: **Verified** = read from a public record (named). **Estimate** = the tool's arithmetic on records, or a sourced default. **Unverified** = typed in, or not in any public record: check it before relying on it.

## How the worth number was built
Average of: $483,716 = middle resale price of 27 renovated-and-resold buildings within 1 mile; and $455,652 = middle resale price of 17 renovated-and-resold buildings in the community area. Before those sums: each sale moved to 2026-12 prices at 7.5% a year (the trend measured in these sales); each sale scaled part of the way to this building's 2,452 sq ft of county living area (a building 10% bigger counts 2.4% higher). Without them the number would be $430,000.

Accuracy, tested on 153 real flips resold after 2026-03-01 using only sales recorded before each one: typical miss 11.2%, 63% landed within 15%, 82% within 25%. It runs about 22% low on the most expensive quarter of resales and about 7% high on the cheapest. A starting point, not an appraisal.

Income cross-check: yearly income after costs $31,822 at a 7.5% cap rate = $424,287 (agrees with the comps). Estimate

## The building
- 4330 W Wilcox St, 60624 · West Garfield Park · PIN 16152040320000 · Verified (county address file)
- County record: 2 units, 2,452 sq ft, 2 Story, built 1906, Masonry exterior, 6 bedrooms total, basement: Full (Formal Rec Room) · Verified (Cook County Assessor, 2026 record)
- Zoning: RT-4 (two-flats, townhouses and small multi-unit buildings; the lot size sets how many units) · Verified (City of Chicago zoning map). The legal unit count for THIS building is on its zoning certificate: Unverified (not in open data)
- Assessor's market value (2026, certified): $240,010 (assessed value $24,001) · Verified (Cook County Assessor)
- Sold 2026-09-21 for $565,000 (regular sale) · Verified (county sales)
- Sold 2025-09-24 for $140,000 (regular sale) · Verified (county sales)
- Sold 2016-09-27 for $73,000 (regular sale) · Verified (county sales)
- Sold 2014-05-22 for $33,000 (special warranty deed) · Verified (county sales)
- City building violations on record: 0 (0 open) · Verified (City of Chicago)
- City permits on record: 1 · Verified (City of Chicago)
    - 2016-10-03 PERMIT – EXPRESS PERMIT PROGRAM, reported cost $3,500: 200 AMPS ELECTRIC SERVICE

## How big is it? Every source
| Source | Living area | Basis |
|---|---:|---|
| Cook County Assessor record | 2,452 sq ft | Verified: living area above ground, recorded as "2 Story" |
| City footprint 1,309 sq ft x 2 stories (county record and city footprint file) | 2,330 sq ft | Estimate: roof outline x stories x 0.89 (the usual share that is living area) |
| City footprint file, building sq ft field | 2,236 sq ft | Verified: an older city figure, often copied from the county |
| **Used in this check** | **2,452 sq ft** | Verified (Cook County Assessor record) |

## Money in
| | | Basis |
|---|---:|---|
| Purchase price | $140,000 | Unverified (entered: the asking or offer price) |
| Buy closing costs (3%) | $4,200 | Estimate (sourced default) |
| Rehab (medium: $60/sq ft × 2,452 sq ft + 10% cushion) | $161,832 | Estimate (placeholder until a contractor walks it) |
| Holding costs (6 months: 10% short-term loan, today's tax $4,984/yr, insurance, utilities) | $20,310 | Estimate |
| **All in** | **$326,342** | Estimate |

Rehab for scale: on 786 city permits since 2025 for interior renovation of a 2 or 3 unit building, owners reported a middle cost of $125,000 (middle half $80,000 to $200,000; 1 in 10 above $350,000). The $161,832 used here is above the middle of them. Owners report these figures themselves and they tend to run low, and a permit can cover part of a building: a yardstick, not a price. Estimate (City of Chicago permits: scripts/studies.py rehab)

## Refinance
| | | Basis |
|---|---:|---|
| New loan (70% of worth) | $329,000 | Estimate (lender terms are defaults: get a quote) |
| Refinance costs (2%) | $6,580 | Estimate (sourced default) |
| Cash left in the deal | $3,922 | Estimate |
| Lender coverage ratio (rent ÷ loan payment + taxes + insurance; lender wants 1+) | 1.58 | Estimate |

## Each month, once rented
| | | Basis |
|---|---:|---|
| Rent (3-bed $2,586, 3-bed $2,586) | $5,172 | Verified (HUD FY2027 Fair Market Rent); the rent CHA will approve for this address is Unverified |
| Empty units (6%) | -$310 | Estimate (sourced default) |
| Management (8%) | -$389 | Estimate (sourced default) |
| Repairs (8%) + big-ticket reserve (5%) | -$672 | Estimate (sourced default) |
| Property tax after the next reassessment (1.98% of worth = $9,306 a year) | -$776 | Estimate (assessment level measured on county sales) |
| Insurance ($2,452 a year) | -$204 | Estimate ($1 per sq ft a year, $2,000 minimum: get a quote) |
| Water, sewer, garbage (owner pays) | -$119 | Estimate (city rates × default use) |
| Common electric and other | -$50 | Estimate (default) |
| **Income after costs** | **$2,652** | Estimate |
| Mortgage (7.5%, 30 years) | -$2,300 | Estimate (default rate: get a quote) |
| **Kept each month** | **$351** | Estimate |

Rents come from: HUD Fair Market Rent for the Chicago metro (what a CHA voucher is built on).

Property tax, two steps. Today's bill is about $4,984 a year (assessed value $24,001 (2026) × 3.03 state equalizer × 6.853% Chicago rate; Estimate (no exemptions counted): check the real bill by PIN at cookcountytreasurer.com). The assessment follows the sale and the rehab at the next citywide reassessment (2027, on the bill paid in 2028); in county data, Chicago 2-6 unit buildings sold in 2023 were then assessed at a middle 95.5% of their sale price, and renovated flips resold in 2025 were still assessed at about 52% of their resale price in 2026. So until the reassessment reaches the bill, kept each month is about $712; after it, the $351 above.

## What if we are wrong?
| Case | Kept / month | Cash at refinance | Value created |
|---|---:|---:|---:|
| As entered | $351 | $3,922 left in | $143,658 |
| Rents 10% lower | -$29 | $3,922 left in | $143,658 |
| Rate 1 point higher | $122 | $3,922 left in | $143,658 |
| Worth 10% less | $659 | $36,164 left in | $96,658 |
| Vacancy 10% | $161 | $3,922 left in | $143,658 |
| All three bad | $73 | $36,164 left in | $96,658 |

## Price guides
- Most we could pay and still get every dollar back at the refinance: $136,369 · Estimate
- 70% rule (70% of worth minus rehab): $167,168 · Estimate
- Price at which the value created is 15% of worth (the usual miss in the worth number): $207,739 · Estimate
- Return on the cash left in: 107.5% a year · Estimate

## Sales behind the worth number · Verified (Cook County Assessor sales, Dec 1 2024 to Oct 28 2026)
Renovated and resold nearby (same unit count):
  - 4317 W Wilcox St (0.05 mi): bought 2025-06 for $166,000 = $63/sq ft (special warranty deed), resold 2025-10 for $255,000, 2,630 sq ft, built 1898
  - 4415 W Monroe St (0.10 mi): bought 2025-06 for $108,000 = $46/sq ft (foreclosure auction), resold 2026-04 for $185,000, 2,336 sq ft, built 1908
  - 4322 W Jackson Blvd (0.12 mi): bought 2024-08 for $121,000 = $48/sq ft (regular sale), resold 2025-09 for $450,000, 2,504 sq ft, built 1907
  - 4440 W Wilcox St (0.15 mi): bought 2024-01 for $94,700 = $35/sq ft (special warranty deed), resold 2025-01 for $305,000, 2,712 sq ft, built 1908
  - 4209 W Wilcox St (0.17 mi): bought 2025-10 for $297,000 = $103/sq ft (regular sale), resold 2026-03 for $575,000, 2,880 sq ft, built 1903
  - 4241 W Jackson Blvd (0.19 mi): bought 2024-01 for $140,000 = $57/sq ft (regular sale), resold 2025-02 for $425,000, 2,444 sq ft, built 1898
Top-quarter sales nearby ($425,000 and up; most likely renovated):
  - 4336 W Adams St (0.06 mi): sold 2025-11 for $455,000, 2,532 sq ft, built 1894
  - 4322 W Jackson Blvd (0.12 mi): sold 2025-09 for $450,000, 2,504 sq ft, built 1907
  - 4220 W Wilcox St (0.14 mi): sold 2025-04 for $427,900, 2,516 sq ft, built 1903
  - 4209 W Wilcox St (0.17 mi): sold 2026-03 for $575,000, 2,880 sq ft, built 1903
  - 4241 W Jackson Blvd (0.19 mi): sold 2025-02 for $425,000, 2,444 sq ft, built 1898
  - 342 S Kostner Ave (0.24 mi): sold 2026-03 for $485,000, 2,178 sq ft, built 1903

## Unverified: check these before relying on the result
- Rehab cost: $60/sq ft is a placeholder until a contractor walks it. It is the weakest input in every deal.
- Finish level of the comps: the worth assumes this rehab matches the renovated buildings nearby. Open the 3 to 5 closest and compare.
- Rent: CHA must approve each rent as "reasonable" for the address, and it drops if tenants pay utilities.
- Unpaid taxes, liens and the real tax bill: search the PIN at the Treasurer and the Clerk (links in the lookup).

Sales data: Cook County Assessor, Dec 1 2024 to Oct 28 2026. Every default and its source: references/sources.md. Not an appraisal; not financial, legal or tax advice.
