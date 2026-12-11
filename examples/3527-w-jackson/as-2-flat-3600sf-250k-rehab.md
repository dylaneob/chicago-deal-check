> Command: `python3 scripts/deal.py check "3527 W Jackson Blvd" 60624 --price 270000 --beds 4,4 --sf 3600 --rehab-total 250000 --hold 9`

# Deal check: 3527 W Jackson Blvd, East Garfield Park

**Check result: Thin as entered: the value created is smaller than the usual miss in the worth number, so it could just as easily be zero.** Worth after rehab about $577,000, all in $575,788: the work creates $1,212 of value (0% of worth). Kept each month after the mortgage: $96, with $179,966 of cash left in the deal.

The monthly number looks fine only because $179,966 of cash stays in the building. That cash is the price of the monthly income: it earns 0.6% a year and cannot be pulled out to do the next deal.

| What decides it | Number | Basis |
|---|---:|---|
| Value created (worth after rehab − all in) | $1,212 | Estimate (worth − all in) |
| Worth needed to get all cash back at the refinance | $839,341 (45% above the estimate) | Estimate |
| This price vs what investors paid for the comps | $270,000 ($75/sq ft) vs $159,000, $75/sq ft: the middle purchase price of the 23 renovated flips within 1 mile (they paid $58,000 to $333,000). This price is 1.7x theirs | Verified (county sales) |
| Worth after rehab | $577,000 (likely $490,000 to $664,000) | Estimate (county sales, method below) |
| Kept each month after the mortgage | $96 | Estimate |
| Cash left in the deal after the refinance | $179,966 | Estimate |

Basis: **Verified** = read from a public record (named). **Estimate** = the tool's arithmetic on records, or a sourced default. **Unverified** = typed in, or not in any public record: check it before relying on it.

## How the worth number was built
Average of: $548,073 = middle resale price of 23 renovated-and-resold buildings within 1 mile; and $605,280 = middle resale price of 10 renovated-and-resold buildings in the community area. Before those sums: each sale moved to 2026-12 prices at 7.5% a year (the trend measured in these sales); each sale scaled part of the way to this building's 3,600 sq ft of county living area (a building 10% bigger counts 2.4% higher). Without them the number would be $488,000.

Accuracy, tested on 153 real flips resold after 2026-03-01 using only sales recorded before each one: typical miss 11.2%, 63% landed within 15%, 82% within 25%. It runs about 22% low on the most expensive quarter of resales and about 7% high on the cheapest. A starting point, not an appraisal.

Income cross-check: yearly income after costs $35,045 at a 7.5% cap rate = $467,262 (rent supports less than the comps: a buyer who only cares about rent would pay less). Estimate

## The building
- 3527 W Jackson Blvd, 60624 · East Garfield Park · PIN 16142140080000 · Verified (county address file)
- County record: 2 units, 2,462 sq ft, 2 Story, built 1889, Masonry exterior, 5 bedrooms total, basement: Full (Unfinished) · Verified (Cook County Assessor, 2026 record)
- Zoning: RM-5 (multi-unit residential; the lot size sets how many units) · Verified (City of Chicago zoning map). The legal unit count for THIS building is on its zoning certificate: Unverified (not in open data)
- Assessor's market value (2026, certified): $240,000 (assessed value $24,000) · Verified (Cook County Assessor)
- Sold 2018-09-04 for $1 (other) · Verified (county sales)
- City building violations on record: 4 (4 open) · Verified (City of Chicago)
- City permits on record: 1 · Verified (City of Chicago)
    - 2024-10-25 PERMIT - RENOVATION/ALTERATION, reported cost $32,050: SPR 2019 CBRC: EXTERIOR REPAIRS TO FRONT PORCH AND REPLACEMENT OF REAR PORCH AND RETAINING WALL AT EXISTING MULTI-FAMILY (BASEMENT & 3 STORIES) ATTACHED RESIDENCE (OCCUPANCY GROUP R-2, TYPE VA CONSTRUCTION)
- Tax bill (2026) goes to a company (EQUITY ONE INVEST FUND...) in Sugar Grove, IL. The seller is likely an investor, who knows what renovated buildings resell for. · Verified (Cook County Assessor mailing file; it can lag a sale)
- City hearing cases at this address: none on record. · Verified (City of Chicago, Department of Administrative Hearings)
- Rated Orange in the Chicago Historic Resources Survey: a demolition permit is held for up to 90 days of review. Renovation permits are not held. · Verified (City of Chicago)

## How big is it? Every source
| Source | Living area | Basis |
|---|---:|---|
| Cook County Assessor record | 2,462 sq ft | Verified: living area above ground, recorded as "2 Story" |
| City footprint 1,329 sq ft x 2 stories (county record) | 2,370 sq ft | Estimate: roof outline x stories x 0.89 (the usual share that is living area) |
| City footprint 1,329 sq ft x 3 stories (city permit 2024-10-25) | 3,550 sq ft | Estimate: roof outline x stories x 0.89 (the usual share that is living area) |
| **Used in this check** | **3,600 sq ft** | Unverified (entered; the county records 2,462) |

Permit text (2024-10-25): "...TING MULTI-FAMILY (BASEMENT & 3 STORIES) ATTACHED RESIDENCE (OCCUPANC..."

**SIZE FLAG: Sources disagree on the number of stories: county record says 2, city permit 2024-10-25 says 3. Count the floors in the listing photos or on Street View before trusting any size.**

**SIZE FLAG: Size estimates run from 2,370 to 3,550 sq ft (50% apart). Rehab cost and worth both move with size: run the check at both.**

| If the living area is | Worth after rehab | Rehab at this level | Value created | Kept / month |
|---:|---:|---:|---:|---:|
| 2,370 sq ft | $539,000 | $250,000 | -$35,866 | $447 |
| 3,600 sq ft (used) | $577,000 | $250,000 | $1,212 | $96 |

## Open violations, priced (4 open)
| Work | Cost | Basis |
|---|---:|---|
| Foundation or retaining wall: 2023-06-26 REPAIR DEFECTIVE FOUNDATION | $32,050 | Verified: city permit 101059820 issued 2024-10-25 for this work, reported cost $32,050. The violation is still open in city records, so the work is unfinished or was never re-inspected |
| Rebuild or tuckpoint the chimney: 2023-06-26 CHIMNEY | $8,150 (likely $4,000 to $17,000) | Estimate: middle reported cost of 240 city permits for this job Jan 2024 to Dec 2026 (middle half $4,000 to $17,000) |
| Interior walls, ceilings, paint, floors: 2023-06-26 FLAKY INTERIOR PAINT | $3,000 | Estimate: allowance: no public price for this work, replace with a bid |
| Rebuild the porch: 2023-06-26 REPLACE D&H PORCH | $0 | Verified: city permit 101059820 issued 2024-10-25 for this work, reported cost $32,050 (counted once, on the line above). The violation is still open in city records, so the work is unfinished or was never re-inspected |
| **Total** | **$43,200** | NOT added: a total rehab budget was entered, so make sure it covers these |
- Inspector, foundation or retaining wall: REAR PORCH RETAINING WALL - FRACTURES ,LOOSE AND BULGING OUT STONES/CONCRETE.PLANS AND PERMITS ARE REQUIRED FOR FOUNDATION/RETAINING WALL REPLACEMENT REQUIRED . ALL WORK IS SUBJECT TO FIELD INSPECTION AND APPROVAL
- Inspector, rebuild or tuckpoint the chimney: EAST ELEVATION CHIMNEYS - LOOSE ,FRACTURES AND ERODED MORTAR WITH MISSING CAPS.
- Inspector, interior walls, ceilings, paint, floors: NORTH ELEVATION - PEELING PAINT .
- Inspector, rebuild the porch: REAR PORCH SYSTEM - LOOSE TREADS, HANDRAILS AND DECK BOARDS. POSTS ARE SHIFTED AND GAURDRAILS ARE LEANING . MISSING FOOTINGS. BROKEN AND CRACKED TREADS. MISSING HANDRAIL AT BASEMENT STAIRS.FRONT PORCH SYSTEM - LEANING / ERODED MASONRY COLUMNS, ROTTED DECK BOARDS, JOISTS, TREADS WITH HOLES. SHIFTED A

Permit costs are what owners reported to the city, which tends to run low. Treat these as floors until a contractor bids.

## Money in
| | | Basis |
|---|---:|---|
| Purchase price | $270,000 | Unverified (entered: the asking or offer price) |
| Buy closing costs (3%) | $8,100 | Estimate (sourced default) |
| Rehab (entered) | $250,000 | Unverified (a budget, not a bid) |
| Holding costs (9 months: 10% short-term loan, today's tax $4,984/yr, insurance, utilities) | $47,688 | Estimate |
| **All in** | **$575,788** | Estimate |

Rehab for scale: on 786 city permits since 2025 for interior renovation of a 2 or 3 unit building, owners reported a middle cost of $125,000 (middle half $80,000 to $200,000; 1 in 10 above $350,000). The $250,000 used here is in the top quarter of them. Owners report these figures themselves and they tend to run low, and a permit can cover part of a building: a yardstick, not a price. Estimate (City of Chicago permits: scripts/studies.py rehab)

## Refinance
| | | Basis |
|---|---:|---|
| New loan (70% of worth) | $403,900 | Estimate (lender terms are defaults: get a quote) |
| Refinance costs (2%) | $8,078 | Estimate (sourced default) |
| Cash left in the deal | $179,966 | Estimate |
| Lender coverage ratio (rent ÷ loan payment + taxes + insurance; lender wants 1+) | 1.45 | Estimate |

## Each month, once rented
| | | Basis |
|---|---:|---|
| Rent (4-bed $2,954, 4-bed $2,954) | $5,908 | Verified (HUD FY2027 Fair Market Rent); the rent CHA will approve for this address is Unverified |
| Empty units (6%) | -$354 | Estimate (sourced default) |
| Management (8%) | -$444 | Estimate (sourced default) |
| Repairs (8%) + big-ticket reserve (5%) | -$768 | Estimate (sourced default) |
| Property tax after the next reassessment (1.98% of worth = $11,425 a year) | -$952 | Estimate (assessment level measured on county sales) |
| Insurance ($3,600 a year) | -$300 | Estimate ($1 per sq ft a year, $2,000 minimum: get a quote) |
| Water, sewer, garbage (owner pays) | -$119 | Estimate (city rates × default use) |
| Common electric and other | -$50 | Estimate (default) |
| **Income after costs** | **$2,920** | Estimate |
| Mortgage (7.5%, 30 years) | -$2,824 | Estimate (default rate: get a quote) |
| **Kept each month** | **$96** | Estimate |

Rents come from: HUD Fair Market Rent for the Chicago metro (what a CHA voucher is built on).

Property tax, two steps. Today's bill is about $4,984 a year (assessed value $24,000 (2026) × 3.03 state equalizer × 6.853% Chicago rate; Estimate (no exemptions counted): check the real bill by PIN at cookcountytreasurer.com). The assessment follows the sale and the rehab at the next citywide reassessment (2027, on the bill paid in 2028); in county data, Chicago 2-6 unit buildings sold in 2023 were then assessed at a middle 95.5% of their sale price, and renovated flips resold in 2025 were still assessed at about 52% of their resale price in 2026. So until the reassessment reaches the bill, kept each month is about $633; after it, the $96 above.

## What if we are wrong?
| Case | Kept / month | Cash at refinance | Value created |
|---|---:|---:|---:|
| As entered | $96 | $179,966 left in | $1,212 |
| Rents 10% lower | -$338 | $179,966 left in | $1,212 |
| Rate 1 point higher | -$185 | $179,966 left in | $1,212 |
| Worth 10% less | $474 | $219,548 left in | -$56,488 |
| Vacancy 10% | -$121 | $179,966 left in | $1,212 |
| All three bad | -$214 | $219,548 left in | -$56,488 |

## Price guides
- Most we could pay and still get every dollar back at the refinance: $107,135 · Estimate
- 70% rule (70% of worth minus rehab): $153,900 · Estimate
- Price at which the value created is 15% of worth (the usual miss in the worth number): $192,771 · Estimate
- Return on the cash left in: 0.6% a year · Estimate

## If it is sold when the work is done, not kept
| | | Basis |
|---|---:|---|
| Sale price (the worth after rehab) | $577,000 | Estimate (county sales, method below) |
| Selling costs (7%: agent, transfer taxes, title, attorney) | $40,390 | Estimate (an allowance: set yours with --sell) |
| 2 more months of holding while it is listed and closed | $10,597 | Estimate |
| All in (from Money in) | $575,788 | Estimate |
| **Lost on the sale** | **$49,775** | Estimate |

That is a loss of 8% of everything spent. It leans on the worth number more than keeping does: a sale has to reach that price with a real buyer, and the worth number has the miss shown under "How the worth number was built".

## Sales behind the worth number · Verified (Cook County Assessor sales, Dec 1 2024 to Oct 28 2026)
Renovated and resold nearby (same unit count):
  - 3516 W Polk St (0.40 mi): bought 2025-07 for $180,000 = $88/sq ft (regular sale), resold 2026-06 for $499,000, 2,052 sq ft, built 1909 (SIZE: 0.6x this building)
  - 3445 W Walnut St (0.58 mi): bought 2025-04 for $135,000 = $94/sq ft (regular sale), resold 2026-02 for $527,000, 1,440 sq ft, built 1888 (SIZE: 0.4x this building)
  - 3107 W Flournoy St (0.63 mi): bought 2025-04 for $180,000 = $76/sq ft (special warranty deed), resold 2026-03 for $575,000, 2,360 sq ft, built 1914 (SIZE: 0.7x this building)
  - 25 S Albany Ave (0.65 mi): bought 2023-05 for $122,500 = $75/sq ft (special warranty deed), resold 2025-05 for $435,000, 1,624 sq ft, built 1878 (SIZE: 0.5x this building)
  - 4047 W Adams St (0.66 mi): bought 2024-02 for $138,000 = $59/sq ft (quit claim), resold 2025-09 for $410,000, 2,320 sq ft, built 1908 (SIZE: 0.6x this building)
  - 1141 S Saint Louis Ave (0.70 mi): bought 2026-01 for $202,000 = $91/sq ft (special warranty deed), resold 2026-06 for $430,000, 2,222 sq ft, built 1900 (SIZE: 0.6x this building)
Top-quarter sales nearby ($440,000 and up; most likely renovated):
  - 3530 W Van Buren St (0.09 mi): sold 2026-05 for $610,000, 1,952 sq ft, built 1891 (SIZE: 0.5x this building)
  - 3516 W Polk St (0.40 mi): sold 2026-06 for $499,000, 2,052 sq ft, built 1909 (SIZE: 0.6x this building)
  - 3923 W Van Buren St (0.50 mi): sold 2024-12 for $490,000, 2,454 sq ft, built 1912
  - 3916 W Wilcox St (0.50 mi): sold 2025-11 for $469,900, 2,422 sq ft, built 1908
  - 3220 W Polk St (0.56 mi): sold 2025-06 for $490,000, 3,268 sq ft, built 1903
  - 3218 W Polk St (0.57 mi): sold 2025-12 for $630,000, 3,268 sq ft, built 1903

## Unverified: check these before relying on the result
- Size: you entered 3,600 sq ft, the county records 2,462. See the size table.
- Size: Sources disagree on the number of stories: county record says 2, city permit 2024-10-25 says 3. Count the floors in the listing photos or on Street View before trusting any size.
- Size: Size estimates run from 2,370 to 3,550 sq ft (50% apart). Rehab cost and worth both move with size: run the check at both.
- 4 open building-code violations: ask for the inspection report, whether there is a court case, and proof of any work already done.
- The last recorded transfer was for almost nothing: a transfer between related parties, not a market sale.
- Rehab cost: the total was entered. It is a budget until a contractor bids it.
- Finish level of the comps: the worth assumes this rehab matches the renovated buildings nearby. Open the 3 to 5 closest and compare.
- Rent: CHA must approve each rent as "reasonable" for the address, and it drops if tenants pay utilities.
- Unpaid taxes, liens and the real tax bill: search the PIN at the Treasurer and the Clerk (links in the lookup).

Sales data: Cook County Assessor, Dec 1 2024 to Oct 28 2026. Every default and its source: references/sources.md. Not an appraisal; not financial, legal or tax advice.
