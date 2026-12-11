# Meeting notes: what the team has taught so far

One place for everything Arpan and the team say. After each meeting, paste your notes to Claude and say: **"Sort these meeting notes into MEETING-NOTES.md and save any numbers as team numbers."** Claude follows `references/teach.md` ("After a meeting with the team").

Numbers the tool can use are saved with one command and then used in every run:

```bash
python3 scripts/deal.py team set rate 7.25 --who "Arpan" --note "his lender, DSCR loan, Dec 2026"
python3 scripts/deal.py team            # see what is saved
python3 scripts/deal.py team names      # every number the tool takes, with its public default
python3 scripts/deal.py team clear rate # go back to the public default
```

## Known before the first review
| What was said | Source | What the tool does with it |
|---|---|---|
| The homework: for 3527 W Jackson Blvd at $270,000, what is it worth after renovation and how much is kept each month. Any tool allowed. He wants to see how you think. | HOMEWORK.md | The write-up is in `examples/3527-w-jackson` |
| He pays a private lender 9 to 10% while rehabbing | HOMEWORK.md | The short-term loan rate is 10% (`hm`). Confirm, then `team set hm N` |
| He manages his own buildings at cost | HOMEWORK.md | Management is still 8% by default. Ask what number he uses, then `team set mgmt N` |

## Numbers to get (ask, then save)
| Ask | Save as | Public default now |
|---|---|---|
| Rehab cost per sq ft on a 2-flat: cosmetic, medium, full, gut | `rehab_light`, `rehab_medium`, `rehab_full`, `rehab_gut` | $35, $60, $90, $130 |
| Which rehab level do you assume before anyone has walked it | `tier` | medium |
| Cushion on top of the rehab budget | `cont` | 10% |
| Months from purchase to rented and refinanced | `hold` | 6 |
| Short-term loan rate during the rehab | `hm` | 10% |
| Refinance: loan as a percent of the new worth | `ltv` | 70% |
| Refinance rate and loan length | `rate`, `term` | 7.5%, 30 years |
| Lender's minimum coverage ratio | `dmin` | 1.0 |
| Vacancy you plan for | `vac` | 6% |
| Management cost you plan for | `mgmt` | 8% |
| Repairs and big-ticket reserve as a share of rent | `mnt`, `capex` | 8%, 5% |
| Rents: Section 8 voucher amounts or market | `basis` (s8 or mkt) | s8 |
| Bedrooms per unit you plan for after rehab | `beds` | 3 |
| Seller terms, if the team buys that way: the share of the price paid later, and in how many years | `carry`, `carry_years` | off |
| Interest on the part paid later | `carry_rate` | 0% |
| Private lenders: a set percent and not a yearly rate? What percent, and of what amount? | `pts` | off |
| Selling costs when a finished building is sold | `sell` | 7% |

## The buy box (fill in as you learn it)
- Which deal type this is for: buy, renovate, rent and refinance; seller terms; or renovate and sell:
- Areas he buys in:
- Areas he avoids, and why:
- Price range:
- Building types (2-flat, 3-flat, 4-flat, brick or frame):
- Minimum value created, or minimum spread, he wants:
- Most cash he will leave in a deal after the refinance:
- Where his deals come from (listings, wholesalers, auctions, direct mail):

Once the areas and price range are known, screen current listings against them:

```bash
python3 scripts/deal.py screen examples/extra-credit/listings-2026-12-10.txt --zips 60624,60612,60623 --max-price 250000
```

## Questions to bring to the first review

- **Value created or cash back out: which do you weigh more?** The homework building keeps about $630 a month but creates only about $53,000 of value at its $250,000 budget. The extra-credit building (5630 S Indiana, `examples/extra-credit/README.md`) creates about $146,000 at a full rehab but leaves about $180,000 in. His answer is the first line of the buy box above.
- **What rehab level do you assume before a contractor walks it?** The tool's medium, full and gut rates are public placeholders. His rate goes in with `deal.py team set rehab_full N --who "Arpan"`.
- **How do you decide a building is "like the comps"?** The screen's best-looking row was a one-story building with a basement unit, compared against two-story two-flats.

- **Do we go after owners who have not listed?** `deal.py leads` can rank every 2 to 6 unit building in a ZIP by reasons the owner might sell. Which ZIP codes? Does the team mail, call or knock, and which attorney reads the letter first?

## Meeting log
Newest first. One block per meeting.

### (date) with (who)
**What he said, in his words:**
-

**Numbers saved** (name, value, the command that was run):
-

**What changed on the homework building** (check result, value created, kept each month: before and after):
-

**Rules of thumb:**
-

**Where his way differs from the public data, and by how much:**
-

**To ask next time:**
-
