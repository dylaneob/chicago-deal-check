# 3527 W Jackson Blvd: Arpan's homework building

Words like ARV, DSCR, CHA (the Chicago Housing Authority, which runs Section 8 vouchers) and PIN (the county's parcel number) are explained in [HOMEWORK.md](../../HOMEWORK.md#words-you-will-hear).

Listing: https://www.redfin.com/IL/Chicago/3527-W-Jackson-Blvd-60624/home/13257457 · MLS 12806535 · listed Nov 29, 2026 at **$270,000** · records pulled Dec 9, 2026.

This is the building Arpan picked. Below is a full first pass with the skill, laid out the way `references/deliverable.md` says. Use it as your starting point, not your final answer: change any input you get a better number for (rehab bids, the team's lender terms, a walkthrough) and rerun.

Reports behind it (rerun Dec 10, 2026 with the upgraded tool: value created first, size checked against every record, violations priced, two-step property tax):
- [3-flat at the likely real size (3,600 sq ft), $250,000 rehab, 9 months](as-3-flat-3600sf-250k-rehab.md). The main case.
- [3-flat at the county's size (2,462 sq ft), $170,000 rehab](as-3-flat-2462sf-170k-rehab.md)
- [Only 2 legal units, at the county's size](as-2-flat-2462sf-170k-rehab.md)
- [Only 2 legal units, at 3,600 sq ft](as-2-flat-3600sf-250k-rehab.md)

Every number below is tagged the way the tool tags it: **Verified** (a named public record), **Estimate** (the tool's arithmetic or a sourced default), **Unverified** (from the listing or typed in, not yet confirmed).

## The answer

- **Check result: thin at $270,000.** The value the work creates is smaller than the usual miss in the worth number, so it could just as easily be zero.
- **Value created: about $53,000.** Worth after rehab about $629,000 (likely range $535,000 to $723,000; Estimate) against about $576,000 all in (purchase, closing, a $250,000 rehab and 9 months of holding; the rehab is Unverified). That is 8% of the worth. The method's typical miss is 11%.
- **Kept each month: about $630** after the new mortgage, all running costs and reserves, at Section 8 rents (two 3-beds and a 2-bed), once the property tax catches up with the new value. Until the 2027 reassessment reaches the bill it is about $1,260.
- **About $144,000 of our cash stays in the deal**, earning about 5% a year. The monthly number looks fine only because that cash is parked in the building.
- **To get all the cash back at the refinance the building would have to appraise at about $839,000**, a third above the estimate and above the top of the range. Or the price would have to be about $139,000. Or the rehab would have to come in under about $116,000.
- **The price is above what investors paid for every one of the comps.** The 8 renovated 3-flats within a mile that set the worth number were bought for $110,000 to $250,000 (middle $227,600, $61 a sq ft; Verified, county sales). This one is $270,000, $75 a sq ft.
- **The honest pitch:** a long-term hold that pays about 5% on the cash left in, not a deal that returns the cash. It becomes a real deal near $230,000 or below (where the value created reaches 15% of worth), or with a rehab bid near $210,000 or less.

## The swing factor: how big is the building, and how many units?

The records disagree, and the tool now shows every source:

| Source | Stories | Units | Living area | Tag |
|---|---|---|---|---|
| Cook County Assessor record | 2 | 2 | 2,462 sq ft | Verified (county record) |
| City permit, Oct 25, 2024 | "basement & 3 stories" | "multi-family" | | Verified (city permit text) |
| City building footprint (roof outline 1,329 sq ft) × 2 stories × 0.89 | | | about 2,370 sq ft | Estimate |
| City building footprint × 3 stories × 0.89 | | | about 3,550 sq ft | Estimate |
| Listing | 3 floors of apartments | 3 (3, 3 and 2 bedrooms) | not given | Unverified |
| Zoning | | RM-5, a multi-unit district | | Verified (city zoning map) |

Two sources (the listing and the city's own permit) say three stories against the county's two, and the roof outline times three stories lands at about 3,550 sq ft. So the main case uses 3 units and 3,600 sq ft. Both stay **Unverified** until someone counts the floors and the city confirms the legal unit count. The injunction in the listing says the building must go back "to its original use as a 3-flat", which points the same way.

### If the size or the unit count is wrong

| Case | Check result | Worth | Rehab | Value created | Kept a month | Cash left in |
|---|---|---:|---:|---:|---:|---:|
| 3 units, 3,600 sq ft (main case) | Thin | $629,000 | $250,000 | $53,212 | $633 | $144,294 |
| 3 units, 2,462 sq ft | Thin | $575,000 | $170,000 | $86,066 | $1,082 * | $94,484 |
| Only 2 legal units, 3,600 sq ft (4 and 4 bedrooms) | Thin | $577,000 | $250,000 | $1,212 | $96 | $179,966 |
| Only 2 legal units, 2,462 sq ft (3 and 2 bedrooms) | Does not work | $544,000 | $170,000 | $55,066 | -$556 | $115,750 |

\* Do not quote this one on its own. It counts three full Section 8 rents in 2,462 sq ft; three units with 8 bedrooms in that space would be small, and CHA may not approve full rents for them. The worth is also less sure here: every renovated 3-flat nearby is much bigger, and the tool only scales a sale part of the way to the subject's size.

The pattern: losing the third legal unit wipes out the monthly cash, and no case at $270,000 gets the cash back.

## Why $629,000

The tool averages two numbers: 8 renovated 3-flats within a mile ($604,000) and the 3 in East Garfield Park ($654,000). Before taking the middle, each sale is moved to December 2026 prices at 7.5% a year (the trend measured in these sales) and scaled part of the way to 3,600 sq ft. Without those two steps the number would be $585,000. The closest 6 of the 8 (Verified, county sales):

| Nearby renovated 3-flat | Distance | Bought | Resold | Size | Built |
|---|---|---|---|---|---|
| 3628 W Lexington St | 0.36 mi | $234,000 (May 2024) | $560,000 (Oct 2025) | 3,694 sq ft | 2004 (newer building) |
| 3630 W Lexington St | 0.36 mi | $234,000 (Jun 2024) | $599,900 (Jun 2025) | 3,694 sq ft | 2004 (newer building) |
| 3169 W Monroe St | 0.50 mi | $230,161 at foreclosure auction (Mar 2025) | $635,000 (Oct 2026) | 3,360 sq ft | 1898 |
| 3824 W Arthington St | 0.58 mi | $150,000 (Jun 2024) | $615,000 (Mar 2026) | 4,050 sq ft | 1900 |
| 924 S Springfield Ave | 0.70 mi | $147,000 (Mar 2024) | $520,000 (Jul 2025) | 2,919 sq ft | 1909 |
| 1220 S Avers Ave | 0.87 mi | $110,000 (Feb 2025) | $580,000 (Dec 2025) | 4,053 sq ft | 1900 |

Two things to say about these before Arpan does:
- The two closest were built in 2004. They are not rehabs of a 130-year-old building, so weigh them less. The four old ones resold for $520,000 to $635,000.
- Every one was bought for less than $270,000.

Two more checks:
- **Rent check:** income after costs of about $44,500 a year at a 7.5% cap rate is about $594,000. It agrees with the comps.
- **Same street:** 3158 W Jackson Blvd sold for $675,000 in Feb 2025 at 4,496 sq ft.

And the "before" price: Redfin's estimate for the building as it stands is $267,793, from 6 nearby unrenovated sales between $180,000 and $315,000 (Unverified, from the listing page). So $270,000 is in line with as-is asking prices, but it is more than the investors behind the comps paid.

How good is the method? Tested on the 153 real Chicago flips that resold from March 2026 on, each predicted only from sales recorded before it: typical miss 11.2%, 63% within 15%, 82% within 25%. It runs about 22% low on the most expensive quarter of resales (above $620,000) and about 7% high on the cheapest. This building's estimate sits right at that upper line, so a high-finish rehab could beat it; that is not something public data can tell us.

## The money (main case: 3,600 sq ft, $250,000 rehab, 9 months, Section 8 rents)

| | | Tag |
|---|---:|---|
| Purchase | $270,000 | Unverified (list price) |
| Buy closing costs (3%) | $8,100 | Estimate |
| Rehab (a budget, not a bid) | $250,000 | Unverified |
| Holding costs, 9 months | $47,688 | Estimate |
| **All in** | **$575,788** | Estimate |
| Worth after rehab | $629,000 | Estimate |
| **Value created** | **$53,212** | Estimate |
| New loan (70% of $629,000) | $440,300 | Estimate |
| **Cash left in the deal** (after 2% refinance costs) | **$144,294** | Estimate |
| Rent: two 3-beds at $2,586, one 2-bed at $2,011 | $7,183 a month | Verified (HUD table); CHA's approved rent is Unverified |
| Income after costs | $3,712 a month | Estimate |
| Mortgage (7.5%, 30 years) | $3,079 a month | Estimate |
| **Kept each month** | **$633** | Estimate |

The lender coverage ratio (rent ÷ mortgage, taxes and insurance) is 1.63. Lenders want 1.0 or more, so the refinance qualifies on income.

**Property tax, two steps.** Today's bill is about $4,984 a year (assessed value $24,000 × 3.03 state equalizer × 6.853% Chicago rate; Estimate, check the real bill at the Treasurer). After the 2027 citywide reassessment (bill paid in 2028) the tool uses $12,454 a year, 1.98% of the worth. In county data, Chicago 2-6 unit buildings that sold in 2023 were assessed the next year at a middle 95.5% of their sale price, and renovated flips were still assessed at about half their resale price until then. That is why the monthly cash is about $1,260 for the first year or two and about $630 after.

**Insurance** is $3,600 a year ($1 per sq ft, a rule of thumb; get a quote).

## Open violations, priced

Four violations from June 26, 2023 are still open in city records (Verified). The tool prices them from city permits:

| Work | Cost | Basis |
|---|---:|---|
| Rear retaining wall (foundation) and porches | $32,050 | Verified: the building's own permit, Oct 25, 2024. Still open, so the work is unfinished or was never re-inspected |
| Chimneys (loose, eroded mortar, missing caps) | $8,150 | Estimate: middle of 240 city chimney permits since 2024 (middle half $4,000 to $17,000) |
| Peeling paint | $3,000 | Estimate: allowance |
| **Total** | **$43,200** | A floor, not a bid: owners report permit costs themselves |

These are listed but not added on top of the $250,000, because a real rehab budget should already cover them. Check that the contractor's scope does.

## Rehab is the biggest unknown, so here is the range

Nobody has priced this rehab yet. City permits for interior remodels of 2-3 unit buildings in 2026 came in at a middle of $120,000, with the middle half at $80,000 to $180,000.

| Rehab budget | Months | All in | Value created | Check result | Cash left in | Kept a month |
|---|---:|---:|---:|---|---:|---:|
| $150,000 | 6 | $454,892 | $174,108 | Works on paper | $23,398 | $633 |
| $200,000 | 9 | $522,038 | $106,962 | Works on paper | $90,544 | $633 |
| $250,000 | 9 | $575,788 | $53,212 | Thin | $144,294 | $633 |
| $350,000 | 9 | $683,288 | -$54,288 | Does not work | $251,794 | $633 |

Kept each month does not change, because the loan is set by the worth (70% of $629,000), not by what we spent. What changes is the value created and how much cash is stuck. **At $270,000 the value created reaches 15% of worth only with a rehab under about $212,000 (9 months) or $226,000 (6 months), and all our cash comes back only under about $116,000 (9 months) or $128,000 (6 months).**

## What if we are wrong

From the main case:

| Case | Kept a month | Cash left in | Value created |
|---|---:|---:|---:|
| As entered | $633 | $144,294 | $53,212 |
| Rents 10% lower | $106 | $144,294 | $53,212 |
| Rate 1 point higher | $327 | $144,294 | $53,212 |
| Worth 10% less | $1,045 | $187,443 | -$9,688 |
| Vacancy 10% | $369 | $144,294 | $53,212 |
| All three bad | $241 | $187,443 | -$9,688 |
| Insurance $8,000 a year instead of $3,600 | $267 | $147,594 | $49,912 |
| Market rents instead of Section 8 | $1,362 | $144,294 | $53,212 |
| Basement duplexed: 4, 4 and 2 bedrooms (extra rehab not priced) | $1,174 | $144,294 | $53,212 |

Why does "worth 10% less" raise the monthly number? A lower worth means a smaller loan, so a smaller mortgage payment, and the property tax falls too. But more of our cash stays stuck ($187,443) and the value created turns negative. It is not good news.

As a legal 3-flat every case still makes money each month. The risk in this deal is that the work creates little or no value at this price, and that is set by the rehab cost, the real size and the price.

## What to check before presenting

1. **Real square footage and the third floor.** Ask the listing agent for floor plans or measure on a walkthrough. Redfin showed the next tour slot as Thursday, December 10 (as of December 9).
2. **The court order.** The listing says the building "has been permanently injuncted due to building code violations". Get the case number from the agent and find out what the order requires and when.
3. **Open violations from June 26, 2023:** defective foundation (the rear retaining wall: "fractures, loose and bulging"), chimneys (loose, eroded mortar, missing caps), rear porch (posts shifted, missing footings), flaking paint. The 2024 permit covers the porch and retaining wall. Was the work done?
4. **Heat.** The listing says electric heat; the county says hot water steam. If tenants pay for electric heat, CHA approves a lower rent. If it needs new heat, that is rehab cost.
5. **Legal unit count.** The county lists 2 units, but the permit, the injunction and the RM-5 zoning (a multi-unit residential district) all point to a legal 3-flat. Confirm in the city building records: webapps1.chicago.gov/buildingrecords. If it is only a legal 2-flat, the deal does not work at this price (see the size table).
6. **Unpaid taxes and liens** by PIN 16-14-214-008-0000 at the Cook County Treasurer and Clerk. The last transfer was for $1 in 2018, so the county has no market price for it.
7. **The building next door.** The listing pitches 3527 with its neighbor 3525 W Jackson Blvd (PIN 16-14-214-009-0000). It came to the same owner the same day in 2018 for $1, and it has open city violations including a 2018 stop-work order and life-safety items (exit signs, stair doors, heating-plant enclosure). Arpan may ask about buying both.
8. **Our lender's terms:** loan to value, rate, minimum coverage, and how many months we must own it first.
9. **Who is selling, and the historic rating (added Dec 11).** The county mails the tax bill to a company, EQUITY ONE INVEST FUND (the county cuts names at 22 letters), in Sugar Grove, so the seller is likely an investor, not an owner living there (the mailing file can lag a sale). The building is rated Orange in the city's historic survey: a demolition permit would be held for up to 90 days of review; renovation permits are not held. No City hearing cases or fines are on record at this address. A Circuit Court case, such as the injunction in item 2, does not show in that data.

## Assumptions

Main case: 3 units and 3,600 sq ft (likely, not confirmed). Rehab $250,000 (a budget, not a bid). 9 months from purchase to refinance. 3% to close. 10% interest on the short-term loan while rehabbing. Section 8 rents at HUD's 2027 table. 6% vacancy, 8% management, 8% repairs, 5% reserve. Property tax: today's bill from the assessed value while holding, then 1.98% of the after-rehab worth. Insurance $1 per sq ft. Owner pays water. Refinance at 70% of worth, 7.5%, 30 years, 2% costs. Every default and its source is in `references/sources.md`; how each number is calculated is in `references/method.md`.
