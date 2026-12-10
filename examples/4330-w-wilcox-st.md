> **Sample output.** Command: `python3 scripts/deal.py check "4330 W Wilcox St" 60624 --price 140000 --rehab medium`
>
> This is a real finished flip, run as if we were looking at it on the day it was bought. County records show it was bought in September 2025 for $140,000 and resold in September 2026 for $565,000. The tool, with this building hidden from its own data, says $430,000: a miss of 24% on the low side. That is the size of miss the accuracy line below warns about, and why the closest sales and the finish level have to be checked by eye.

# Deal check: 4330 W Wilcox St, West Garfield Park

**Worth after rehab: about $430,000** (likely range $366,000 to $494,000)
**Kept each month after the mortgage: $532** ($30,600 of our cash stays in the deal)

How the worth number was built: Average of: $436,000 = middle resale price of 27 renovated-and-resold buildings within 1 mile; and $425,000 = middle resale price of 17 renovated-and-resold buildings in the community area.
Accuracy of this method, tested on 468 real Chicago flips: typical miss 12.1%, 59% landed within 15%, 79% within 25%. Treat it as a starting point and check the closest sales.
Income cross-check: yearly income after costs $31,636 at a 7.5% cap rate = $421,807.

## The building
- 4330 W Wilcox St, 60624 · West Garfield Park · PIN 16152040320000
- County record: 2 units, 2,452 sq ft, built 1906, Masonry exterior, 6 bedrooms total
- Assessor's market value (2026): $240,010
- Sold 2026-09-21 for $565,000 (regular sale)
- Sold 2025-09-24 for $140,000 (regular sale)
- Sold 2016-09-27 for $73,000 (regular sale)
- Sold 2014-05-22 for $33,000 (special warranty deed)
- City building violations on record: 0 (0 open)
- City permits on record: 1
    - 2016-10-03 PERMIT – EXPRESS PERMIT PROGRAM: 200 AMPS ELECTRIC SERVICE

## Money in
| | |
|---|---:|
| Purchase price | $140,000 |
| Buy closing costs (3%) | $4,200 |
| Rehab (medium: $60/sq ft × 2,452 sq ft + 10% cushion) | $161,832 |
| Holding costs (6 months: 10% short-term loan, taxes, insurance, utilities) | $19,548 |
| **All in** | **$325,580** |

## Refinance
| | |
|---|---:|
| New loan (70% of worth) | $301,000 |
| Refinance costs (2%) | $6,020 |
| Cash left in the deal | $30,600 |
| Lender coverage ratio (rent ÷ loan payment + taxes + insurance; lender wants 1+) | 1.67 |

## Each month, once rented
| | |
|---|---:|
| Rent (3-bed $2,586, 3-bed $2,586) | $5,172 |
| Empty units (6%) | -$310 |
| Management (8%) | -$389 |
| Repairs (8%) + big-ticket reserve (5%) | -$672 |
| Property tax (2.08% of worth a year) | -$745 |
| Insurance | -$250 |
| Water, sewer, garbage (owner pays) | -$119 |
| Common electric and other | -$50 |
| **Income after costs** | **$2,636** |
| Mortgage (7.5%, 30 years) | -$2,105 |
| **Kept each month** | **$532** |

Rents come from: HUD Fair Market Rent for the Chicago metro (what a CHA voucher is built on).

## What if we are wrong?
| Case | Kept / month | Cash at refinance |
|---|---:|---:|
| As entered | $532 | $30,600 left in |
| Rents 10% lower | $152 | $30,600 left in |
| Rate 1 point higher | $322 | $30,600 left in |
| Worth 10% less | $817 | $60,098 left in |
| Vacancy 10% | $341 | $30,600 left in |
| All three bad | $248 | $60,098 left in |

## Price guides
- Most we could pay and still get every dollar back at the refinance: $111,937
- 70% rule (70% of worth minus rehab): $139,168
- Return on the cash left in: 20.8% a year

## Sales behind the worth number
Renovated and resold nearby (same unit count):
  - 4317 W Wilcox St (0.05 mi): bought 2025-06 for $166,000 (special warranty deed), resold 2025-10 for $255,000, 2,630 sq ft
  - 4415 W Monroe St (0.10 mi): bought 2025-06 for $108,000 (foreclosure auction), resold 2026-04 for $185,000, 2,336 sq ft
  - 4322 W Jackson Blvd (0.12 mi): bought 2024-08 for $121,000 (regular sale), resold 2025-09 for $450,000, 2,504 sq ft
  - 4440 W Wilcox St (0.15 mi): bought 2024-01 for $94,700 (special warranty deed), resold 2025-01 for $305,000, 2,712 sq ft
  - 4209 W Wilcox St (0.17 mi): bought 2025-10 for $297,000 (regular sale), resold 2026-03 for $575,000, 2,880 sq ft
  - 4241 W Jackson Blvd (0.19 mi): bought 2024-01 for $140,000 (regular sale), resold 2025-02 for $425,000, 2,444 sq ft
Top-quarter sales nearby ($425,000 and up; most likely renovated):
  - 4336 W Adams St (0.06 mi): sold 2025-11 for $455,000, 2,532 sq ft
  - 4322 W Jackson Blvd (0.12 mi): sold 2025-09 for $450,000, 2,504 sq ft
  - 4220 W Wilcox St (0.14 mi): sold 2025-04 for $427,900, 2,516 sq ft
  - 4209 W Wilcox St (0.17 mi): sold 2026-03 for $575,000, 2,880 sq ft
  - 4241 W Jackson Blvd (0.19 mi): sold 2025-02 for $425,000, 2,444 sq ft
  - 342 S Kostner Ave (0.24 mi): sold 2026-03 for $485,000, 2,178 sq ft

## Before trusting this
- The worth number assumes the rehab matches the renovated buildings nearby. Open the 3 to 5 closest ones and compare finish and size.
- Rehab cost is the least certain input: $60/sq ft is a placeholder until a contractor walks it.
- Section 8 rent must pass the housing authority's "reasonable rent" test and drops if tenants pay utilities.
- Property tax here is figured on the after-rehab worth. Check the real bill and unpaid taxes by PIN.
- Sales data: Cook County Assessor, Dec 1 2024 to Oct 28 2026. Every default and its source: references/sources.md.
