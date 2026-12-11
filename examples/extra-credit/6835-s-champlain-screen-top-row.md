> Command: `python3 scripts/deal.py check "6835 S Champlain Ave" 60637 --price 139900 --beds 3,3` (run Dec 10, 2026)

# Deal check: 6835 S Champlain Ave, Woodlawn

**Check result: Works on paper.** Worth after rehab about $471,000, all in $278,982: the work creates $192,018 of value (41% of worth). Kept each month after the mortgage: $382, with $44,124 coming back out at the refinance.

**WARNING: city permits show interior renovation work since the last sale (2020-09-29: REPLACE DRYWALL ON CEILING WALLS,REPLACE DOORS,FLOORING & TILE,SKIM COAT,TRIM,PAINT.REPLACE (4)PLUMBING FIXTUR; reported cost $7,500). It may already be renovated, or part way through. Look at the listing photos: if it is renovated, the asking price and the days on the market are the evidence of what it is worth as it stands, and the worth number here (what renovated buildings like the comps resell for) is only upside if this building can be made like them. Ask why it has not sold at this price.**

**WARNING: city inspectors have cited this as a vacant or dangerous building (2013-07-29 REPAIR/WRECK DANGER RESID PREM; 2013-07-29 WATCHMAN; 2013-07-29 VACANT BUILDING - REGISTER; and 1 more). That usually means a gut rehab and often a demolition case in court. The rehab level used here is too light until someone has been inside: run it with --rehab gut. Ask for the court case number and the latest order before anything else.**

| What decides it | Number | Basis |
|---|---:|---|
| Value created (worth after rehab − all in) | $192,018 | Estimate (worth − all in) |
| Worth needed to get all cash back at the refinance | $406,679 (14% below the estimate) | Estimate |
| This price vs what investors paid for the comps | $139,900 ($78/sq ft) vs $135,500, $61/sq ft: the middle purchase price of the 30 renovated flips within 1 mile (they paid $66,000 to $357,900). This price is 1.0x theirs | Verified (county sales) |
| Worth after rehab | $471,000 (likely $400,000 to $542,000) | Estimate (county sales, method below) |
| Kept each month after the mortgage | $382 | Estimate |
| Cash back out at the refinance | $44,124 | Estimate |

Basis: **Verified** = read from a public record (named). **Estimate** = the tool's arithmetic on records, or a sourced default. **Unverified** = typed in, or not in any public record: check it before relying on it.

## How the worth number was built
Average of: $418,175 = middle resale price of 30 renovated-and-resold buildings within 1 mile; and $524,776 = middle resale price of 10 renovated-and-resold buildings in the community area. Before those sums: each sale moved to 2026-12 prices at 7.5% a year (the trend measured in these sales); each sale scaled part of the way to this building's 1,785 sq ft of county living area (a building 10% bigger counts 2.4% higher). Without them the number would be $487,000.

Accuracy, tested on 153 real flips resold after 2026-03-01 using only sales recorded before each one: typical miss 11.2%, 63% landed within 15%, 82% within 25%. It runs about 22% low on the most expensive quarter of resales and about 7% high on the cheapest. A starting point, not an appraisal.

**Story count:** the county records this as a 1 Story building. On the 19 renovated 2-unit flips the county records at under 2 stories, this method ran a middle 8% high (typical miss 11.5%); on the 325 recorded at 2 stories it ran 2.4% low. Read the worth number as more likely high than low: at that lean it is about $436,000. 19 buildings is a small sample, so the number itself is not changed. Estimate (measured: scripts/studies.py stories)

Income cross-check: yearly income after costs $32,254 at a 7.5% cap rate = $430,049 (agrees with the comps). Estimate

## The building
- 6835 S Champlain Ave, 60637 · Woodlawn · PIN 20224110150000 · Verified (county address file)
- County record: 2 units, 1,785 sq ft, 1 Story, built 1878, Frame exterior, 6 bedrooms total, basement: Full (Apartment) · Verified (Cook County Assessor, 2026 record)
- Zoning: RS-3 (houses and two-flats: a third unit is legal only if it was legally there before the zoning) · Verified (City of Chicago zoning map). The legal unit count for THIS building is on its zoning certificate: Unverified (not in open data)
- Assessor's market value (2026, certified): $162,730 (assessed value $16,273) · Verified (Cook County Assessor)
- Sold 2020-09-25 for $65,000 (limited warranty deed) · Verified (county sales)
- Sold 2020-01-17 for $58,400 (special warranty deed) · Verified (county sales)
- Sold 2019-09-11 for $1 (other) · Verified (county sales)
- Sold 2015-12-03 for $140,000 (regular sale) · Verified (county sales)
- Sold 2014-09-24 for $6,000 (special warranty deed) · Verified (county sales)
- City building violations on record: 6 (6 open) · Verified (City of Chicago)
- City permits on record: 2 · Verified (City of Chicago)
    - 2020-09-29 PERMIT - EASY PERMIT PROCESS, reported cost $7,500: REPLACE DRYWALL ON CEILING WALLS,REPLACE DOORS,FLOORING & TILE,SKIM COAT,TRIM,PAINT.REPLACE (4)PLUMBING FIXTURES ONLY.
    - 2020-09-29 PERMIT – EXPRESS PERMIT PROGRAM, reported cost $2,000: REPLACE FIXTURES OUTLETS GFCI'S AND WIRING

## How big is it? Every source
| Source | Living area | Basis |
|---|---:|---|
| Cook County Assessor record | 1,785 sq ft | Verified: living area above ground, recorded as "1 Story" |
| City footprint 1,076 sq ft x 1 stories (county record) | 960 sq ft | Estimate: roof outline x stories x 0.89 (the usual share that is living area) |
| City footprint 1,076 sq ft x 2 stories (city footprint file) | 1,920 sq ft | Estimate: roof outline x stories x 0.89 (the usual share that is living area) |
| City footprint file, building sq ft field | 996 sq ft | Verified: an older city figure, often copied from the county |
| **Used in this check** | **1,785 sq ft** | Verified (Cook County Assessor record) |

**SIZE FLAG: Sources disagree on the number of stories: county record says 1, city footprint file says 2. Count the floors in the listing photos or on Street View before trusting any size.**

**SIZE FLAG: The county's 1,785 sq ft is 1.66 of footprint x county stories; 8 in 10 buildings fall between 0.74 and 1.23. The county size or story count is probably off.**

**SIZE FLAG: Size estimates run from 960 to 1,920 sq ft (100% apart). Rehab cost and worth both move with size: run the check at both.**

| If the living area is | Worth after rehab | Rehab at this level | Value created | Kept / month |
|---:|---:|---:|---:|---:|
| 960 sq ft | $466,000 | $63,360 | $244,190 | $415 |
| 1,785 sq ft (used) | $471,000 | $117,810 | $192,018 | $382 |
| 1,920 sq ft | $478,000 | $126,720 | $189,662 | $337 |

## Open violations, priced (6 open)
| Work | Cost | Basis |
|---|---:|---|
| Not priced: read the violation: 2013-07-29 OBTAIN OR POST PERMIT; 2013-07-29 MAINTAN BLDG IN SAFE CONDITION; 2013-07-29 REPAIR/WRECK DANGER RESID PREM; 2013-07-29 WATCHMAN | $0 | Unverified: not priced: read the violation and get a bid |
| Paperwork or access (no repair cost by itself): 2013-07-29 VACANT BUILDING - REGISTER; 2013-07-29 POST OWNER INFO ON ABDN BLDG | $0 | Verified: no repair cost by itself; it means an inspection, a permit or access is outstanding |
| **Total** | **$0** | nothing here has a public price, so the rehab below does NOT include this work: get a bid |

Permit costs are what owners reported to the city, which tends to run low. Treat these as floors until a contractor bids.

## Money in
| | | Basis |
|---|---:|---|
| Purchase price | $139,900 | Unverified (entered: the asking or offer price) |
| Buy closing costs (3%) | $4,197 | Estimate (sourced default) |
| Rehab (medium: $60/sq ft × 1,785 sq ft + 10% cushion) | $117,810 | Estimate (placeholder until a contractor walks it) |
| Holding costs (6 months: 10% short-term loan, today's tax $3,379/yr, insurance, utilities) | $17,075 | Estimate |
| **All in** | **$278,982** | Estimate |

Rehab for scale: on 786 city permits since 2025 for interior renovation of a 2 or 3 unit building, owners reported a middle cost of $125,000 (middle half $80,000 to $200,000; 1 in 10 above $350,000). The $117,810 used here is below the middle of them. Owners report these figures themselves and they tend to run low, and a permit can cover part of a building: a yardstick, not a price. Estimate (City of Chicago permits: scripts/studies.py rehab)

## Refinance
| | | Basis |
|---|---:|---|
| New loan (70% of worth) | $329,700 | Estimate (lender terms are defaults: get a quote) |
| Refinance costs (2%) | $6,594 | Estimate (sourced default) |
| Cash back out | $44,124 | Estimate |
| Lender coverage ratio (rent ÷ loan payment + taxes + insurance; lender wants 1+) | 1.59 | Estimate |

## Each month, once rented
| | | Basis |
|---|---:|---|
| Rent (3-bed $2,586, 3-bed $2,586) | $5,172 | Verified (HUD FY2027 Fair Market Rent); the rent CHA will approve for this address is Unverified |
| Empty units (6%) | -$310 | Estimate (sourced default) |
| Management (8%) | -$389 | Estimate (sourced default) |
| Repairs (8%) + big-ticket reserve (5%) | -$672 | Estimate (sourced default) |
| Property tax after the next reassessment (1.98% of worth = $9,326 a year) | -$777 | Estimate (assessment level measured on county sales) |
| Insurance ($2,000 a year) | -$167 | Estimate ($1 per sq ft a year, $2,000 minimum: get a quote) |
| Water, sewer, garbage (owner pays) | -$119 | Estimate (city rates × default use) |
| Common electric and other | -$50 | Estimate (default) |
| **Income after costs** | **$2,688** | Estimate |
| Mortgage (7.5%, 30 years) | -$2,305 | Estimate (default rate: get a quote) |
| **Kept each month** | **$382** | Estimate |

Rents come from: HUD Fair Market Rent for the Chicago metro (what a CHA voucher is built on).

Property tax, two steps. Today's bill is about $3,379 a year (assessed value $16,273 (2026) × 3.03 state equalizer × 6.853% Chicago rate; Estimate (no exemptions counted): check the real bill by PIN at cookcountytreasurer.com). The assessment follows the sale and the rehab at the next citywide reassessment (2027, on the bill paid in 2028); in county data, Chicago 2-6 unit buildings sold in 2023 were then assessed at a middle 95.5% of their sale price, and renovated flips resold in 2025 were still assessed at about 52% of their resale price in 2026. So until the reassessment reaches the bill, kept each month is about $878; after it, the $382 above.

## What if we are wrong?
| Case | Kept / month | Cash at refinance | Value created |
|---|---:|---:|---:|
| As entered | $382 | $44,124 out | $192,018 |
| Rents 10% lower | $2 | $44,124 out | $192,018 |
| Rate 1 point higher | $153 | $44,124 out | $192,018 |
| Worth 10% less | $691 | $11,813 out | $144,918 |
| Vacancy 10% | $192 | $44,124 out | $192,018 |
| All three bad | $104 | $11,813 out | $144,918 |

## Price guides
- Most we could pay and still get every dollar back at the refinance: $180,756 · Estimate
- 70% rule (70% of worth minus rehab): $211,890 · Estimate
- Price at which the value created is 15% of worth (the usual miss in the worth number): $252,278 · Estimate

## Sales behind the worth number · Verified (Cook County Assessor sales, Dec 1 2024 to Oct 28 2026)
Renovated and resold nearby (same unit count):
  - 7018 S Rhodes Ave (0.27 mi): bought 2025-04 for $66,000 = $28/sq ft (special warranty deed), resold 2026-09 for $450,000, 2,384 sq ft, built 1903
  - 7019 S Eberhart Ave (0.29 mi): bought 2023-07 for $92,000 = $41/sq ft (regular sale), resold 2025-05 for $430,000, 2,266 sq ft, built 1903
  - 7123 S Rhodes Ave (0.37 mi): bought 2025-04 for $170,000 = $102/sq ft (special warranty deed), resold 2026-01 for $323,000, 1,672 sq ft, built 1905
  - 6623 S Vernon Ave (0.37 mi): bought 2025-07 for $217,000 = $109/sq ft (regular sale), resold 2026-07 for $450,000, 1,984 sq ft, built 1928
  - 7049 S Vernon Ave (0.37 mi): bought 2025-01 for $85,000 = $37/sq ft (foreclosure auction), resold 2026-10 for $492,500, 2,284 sq ft, built 1908
  - 6613 S Vernon Ave (0.39 mi): bought 2023-11 for $217,000 = $95/sq ft (regular sale), resold 2025-04 for $450,000, 2,295 sq ft, built 1898
Top-quarter sales nearby ($419,000 and up; most likely renovated):
  - PIN 20224110370000 (0.03 mi): sold 2025-08 for $569,000, 2,400 sq ft, built 2025 (NEWER BUILDING: not a rehab of an old one, weigh it less)
  - PIN 20224110350000 (0.03 mi): sold 2026-05 for $569,000, 2,400 sq ft, built 2025 (NEWER BUILDING: not a rehab of an old one, weigh it less)
  - 6968 S Anthony Ave (0.22 mi): sold 2025-05 for $435,000, 2,490 sq ft, built 1888
  - PIN 20222300140000 (0.25 mi): sold 2026-06 for $649,500, 2,028 sq ft, built 2025 (NEWER BUILDING: not a rehab of an old one, weigh it less)
  - 7018 S Rhodes Ave (0.27 mi): sold 2026-09 for $450,000, 2,384 sq ft, built 1903
  - PIN 20222310150000 (0.27 mi): sold 2026-10 for $680,000, 1,976 sq ft, built 2026 (NEWER BUILDING: not a rehab of an old one, weigh it less)

## Unverified: check these before relying on the result
- Size: Sources disagree on the number of stories: county record says 1, city footprint file says 2. Count the floors in the listing photos or on Street View before trusting any size.
- Size: The county's 1,785 sq ft is 1.66 of footprint x county stories; 8 in 10 buildings fall between 0.74 and 1.23. The county size or story count is probably off.
- Size: Size estimates run from 960 to 1,920 sq ft (100% apart). Rehab cost and worth both move with size: run the check at both.
- 6 open building-code violations: ask for the inspection report, whether there is a court case, and proof of any work already done.
- Story count: the county records this as a 1 Story building. On the 19 renovated 2-unit flips the county records at under 2 stories, this method ran a middle 8% high (typical miss 11.5%); on the 325 recorded at 2 stories it ran 2.4% low. The worth number may be high for that reason: walk the closest comps.
- Rehab cost: $60/sq ft is a placeholder until a contractor walks it. It is the weakest input in every deal.
- Finish level of the comps: the worth assumes this rehab matches the renovated buildings nearby. Open the 3 to 5 closest and compare.
- Rent: CHA must approve each rent as "reasonable" for the address, and it drops if tenants pay utilities.
- Unpaid taxes, liens and the real tax bill: search the PIN at the Treasurer and the Clerk (links in the lookup).

Sales data: Cook County Assessor, Dec 1 2024 to Oct 28 2026. Every default and its source: references/sources.md. Not an appraisal; not financial, legal or tax advice.
