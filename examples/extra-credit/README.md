# Extra credit: is there a better building than 3527 W Jackson?

Read on Dec 10, 2026. A screen on public records and listing pages, before anyone has walked a building. Not an appraisal and not financial, legal or tax advice. Every number below comes from `scripts/deal.py`; the tags (Verified, Estimate, Unverified) are in the full reports in this folder.

## The answer in four lines

1. **Nothing on the market is a clean pass.** 373 multi-family listings under $400,000 were screened. The 16 that looked best on paper were read one by one against the listing and the city's records. Fourteen have a stated reason that rules them out or weakens the numbers: a gut job, vacant-building citations and open violations, a legal problem, or a building unlike the comps. One, 2003 S Racine, has no such reason on record and drops out on monthly cash. The one left, 5630 S Indiana, is cheap for condition alone, which is what a rehab budget is for.
2. **One is worth a call: 5630 S Indiana Ave (60637), asking $180,000.** At a full rehab the work creates about **$146,000** of value (26% of worth). The homework building creates about $53,000 (8%) at its $250,000 budget, and at the tool's own full-rehab rate it is about $108,000 under water.
3. **Its weakness is rent, the reverse of Jackson's.** Two 2-bedroom units do not carry a 70% loan: at the full loan it loses about $1,065 a month, and at the loan the rent does carry (about $242,000) roughly $180,000 of cash stays in the deal.
4. **So the question for Arpan is which he weighs more:** value created, or cash back out and monthly cash. Jackson is weak on the first. Indiana is weak on the second.

## How it was done

| Step | What | Result |
|---|---|---|
| 1 | Every Redfin multi-family listing in Chicago at $400,000 or less (`listings-2026-12-10.txt`) | 373 listings |
| 2 | `deal.py screen`: a county-records pass on each, at the asking price, a medium rehab on the county's size, a guessed bedroom mix | 82 could not be checked (65 have no unit count in the county record), 196 do not work, 40 thin, 55 pass |
| 3 | The full check (city violations, permits, size sources) on the 16 best | 14 still pass on the defaults, 2 thin (`screen-2026-12-10.md`) |
| 4 | Read each of the 16 listings; re-run the survivors with the listing's real facts at medium, full and gut rehab | 1 passes at a full rehab with a smaller loan, 2 pass at a medium rehab but are fragile, 13 fall away |

Step 2 is not a verdict on 196 buildings: it is the defaults. Step 4 is where the real work is, and it is the part a spreadsheet does not do.

## Same yardstick: the homework building and the one worth a call

Both at the asking price, a 9-month hold, the tool's rehab levels (cost per sq ft on the county or listing size, plus a 10% cushion and the open violations priced). Jackson is run as listed (`--units 3 --beds 3,3,2 --sf 3600 --hold 9`), Indiana on the county's size with the listing's four bedrooms (`--beds 2,2 --hold 9`).

| | 3527 W Jackson Blvd (homework) | 5630 S Indiana Ave |
|---|---:|---:|
| Asking price | $270,000 | $180,000 |
| Units, size used | 3 units, 3,600 sq ft (listing; county says 2 units, 2,462) | 2 units, 1,974 sq ft (county) |
| Worth after rehab | $629,000 | $563,000 ($512,000 from the resales within 1 mile alone) |
| **Value created, medium rehab** | **$20,102 (3%)** Thin | **$216,260 (38%)** |
| **Value created, full rehab** | **−$107,608** Does not work | **$146,232 (26%)** |
| **Value created, gut rehab** | **−$277,888** Does not work | **$52,862 (9%)** Does not work |
| Homework run ($250,000 rehab, under the tool's medium level of $280,800 for this building) | $53,212 (8%) Thin | |
| Rent used (HUD rents, Unverified until CHA approves) | $7,183 a month (3-bed, 3-bed, 2-bed) | $4,022 a month (2-bed, 2-bed) |
| Kept each month at the full 70% loan | $633 | −$1,065 |
| Cash left in at the full loan (full rehab for Indiana, $250,000 for Jackson) | $144,294 | $30,550 |
| Loan the rent carries at break-even | the full loan | about $242,000 (43% of worth): $179,764 stays in, monthly cash zero |
| Open city violations | 4 open ($43,200 priced) | none on record |
| Asking price vs what investors paid for the renovated comps | 1.2x their middle price ($227,580) | 0.9x their middle price ($195,000) |
| Check result | Thin | Works on paper only with a smaller loan |

Full report: `5630-s-indiana-full-rehab.md`.

### What has to be true for 5630 S Indiana

- **The worth.** $563,000 is the average of two numbers: $512,000 from 5 renovated resales 0.55 to 0.97 miles away (resold $458,000 to $559,000, all bigger than this building at 2,230 to 2,973 sq ft), and $615,000 from the top quarter of sales in the community area. None is on this block. An agent's three closest renovated two-flat sales settle it. Estimate.
- **The rehab.** The listing says "in need of extensive repairs and updates throughout". The photos show an occupied, lived-in unit, so full ($195,426) is the planning case, not gut. A contractor walk settles it. Unverified.
- **The rent plan.** Two 2-bedroom units at $2,011 each is $4,022 a month, which carries about a $242,000 loan. To take the full loan it needs more rent: the listing says the basement has an unfinished second bathroom and "potential for additional living space", and the zoning is RM-5 (multi-unit), but a legal third unit is on the zoning certificate, not in open data. Unverified.
- **The building.** The county records a frame exterior; the listing photo shows a stone front. Owner since 2001 ($101,900), no permits on record: expect old systems. Unverified.

### What would kill it

- A gut-level rehab: at $282,000 the value created falls to 9% and the check result is "does not work".
- A worth under about $490,000 at a full rehab (value created under 15% of worth).
- A rule that all cash must come back out at the refinance. It does not here: the most one could pay and get every dollar back is far below the asking price, because the rent caps the loan.

## Two more that pass only at a medium rehab

| Listing | Asking | Medium rehab | Full rehab | What the records show |
|---|---:|---|---|---|
| 6237 S Ada St (60636), brick two-flat, 1,902 sq ft | $129,900 | Works, fragile: $73,408 created (19%), keeps $61 a month, $49,366 left in | Thin: $5,935 (2%) | 9 open violations ($31,150 priced): no heat on the first floor (2017), rear porch (2023). Asking 1.4x what investors paid nearby |
| 4808 S Throop St (60609), two-flat, 1,280 sq ft | $149,900 | Works, fragile: $77,185 created (20%), keeps $126 a month | Thin: $31,777 (8%) | Cited as vacant or dangerous in 2014, 12 open violations ($38,828 priced). 7 of the 9 comps are a very different size |

8626 S Carpenter St ($149,900) creates $137,192 (31%) at a medium rehab but loses $319 a month at the full loan, and at a full rehab it does not work; the city cited it as vacant in 2019.

How these three were run: the tool's full check at the asking price, the county's unit count and size, a 9-month hold, and two 2-bedroom units (`--beds 2,2`), for example `deal.py check "8626 S Carpenter St" 60620 --price 149900 --beds 2,2 --rehab medium --hold 9`. The mix comes from the bedroom total on each Redfin listing, split evenly: Ada and Carpenter list 4 bedrooms; Throop lists 5 and was run at the lower mix (as a 3-bedroom and a 2-bedroom it keeps $549 a month instead of $126). The tool's own guess when no mix is given is two 3-bedroom units, which reads better than the listings support: at that mix Carpenter would keep $526 a month. Nobody has counted the bedrooms in each unit.

## Why the top of the screen was not real

The screen ranks by value created at the asking price. A listing agent knows what renovated buildings resell for too, so a building priced far below that number is cheap for a reason. All 16 carried the flag "priced under 40% of the worth number" (the asking price is less than 40% of what the tool says the building is worth renovated). What the listings and the city's records say about each, and where nothing was found:

| Listing | Asking | Value created on the screen (share of worth) | What the listing and records show |
|---|---:|---:|---|
| 4333 S Ellis Ave | $335,000 | 49% | A 3-unit stopped part way through conversion to a single-family house. No renovated resales nearby: worth is from the top-quarter line |
| 2270 N Monitor Ave | $199,500 | 47% | A 984 sq ft building at the rear of a lot needing "a complete gut rehab". All 9 comps are a very different size |
| 2003 S Racine Ave | $300,000 | 41% | No stated reason was noted in the listing or the city's records. It drops out on the numbers: it loses about $1,540 a month at the full loan |
| **6835 S Champlain Ave** | $139,900 | 41% | **Already renovated** (2020 permits, new floors and kitchen in the photos) and still unsold after 71 days and a $35,000 price cut. One story with the second unit in the basement, not a two-story two-flat like the comps. Six 2013 vacant-building citations still open |
| 6835 S Green St | $69,900 | 35% | Cited as vacant or dangerous, 14 open violations. Negative at a gut |
| 2832 W 21st Pl | $175,000 | 30% | A building at the back of the lot; tenants will not allow showings; cash or hard money only |
| 7340 S Maryland Ave | $104,700 | 30% | The city's zoning certificate says 1 dwelling unit; it is built as a two-flat |
| 1251 W 101st Pl | $79,900 | 29% | Built 1864, "extensive updates". Negative at a gut |
| 8705 S Marquette Ave | $99,900 | 24% | 9 open violations ($31,700 priced). Negative at a gut |
| 5658 S Loomis Blvd | $99,900 | 21% | Three apartments plus an office: not comparable to two-flats. Cited as vacant or dangerous |
| 6913 S Wabash Ave | $99,900 | 13% | "Full gut renovation", 52 open violations ($113,578 priced). Does not work at a full rehab |
| 4815 S Winchester Ave | $144,000 | 11% | Sold subject to a City of Chicago permanent injunction order |
| 5630 S Indiana Ave | $180,000 | 40% | The listing says it needs "extensive repairs and updates throughout". Condition is the one reason here a rehab budget covers, so it is judged at a full and a gut rehab above, not at the screen's medium |

6835 S Champlain is the lesson worth remembering: the tool said "works on paper, $192,000 of value created". The asking price of an already-renovated building that has not sold is better evidence of its worth than any comp. The tool now warns when permits show interior work since the last sale, and prints a story-count line (on 19 one-story two-units it ran 8% high). Its report is kept as `6835-s-champlain-screen-top-row.md`.

## What four more public records show

Read Dec 11, 2026, a day after the screen, for the same 16 buildings: who the county mails the tax bill to, City hearing cases and fines, the Building Code Scofflaw List and the historic survey. None of it changes a number. The tool now prints these lines in every report (`references/method.md` section 1d). A person's name is never shown; an organization's is, as the county has it (the county cuts names at 22 letters, shown here with three dots).

| Address | Tax bill goes to | City hearing cases |
|---|---|---|
| 4333 S Ellis Ave | A person, at the building | 1 (2023), $1,000 in fines |
| 2270 N Monitor Ave | A person, at the building | None |
| 6913 S Wabash Ave | A person, in Bellwood, IL | 3 (2016 to 2019), $17,700 in fines |
| 2003 S Racine Ave | A person, in Chicago, IL | None |
| 6835 S Champlain Ave | A bank or loan servicer (WILMINGTON SAVINGS FUN...), out of state (TX) | None |
| 5630 S Indiana Ave | A person, at the building | None |
| 6835 S Green St | A person, in Chicago, IL | 1 (2012), $400 in fines |
| 8705 S Marquette Ave | A company (VAV PROPERTY LLC), out of state (AZ) | 2 (2014 to 2015), $2,700 in fines |
| 4808 S Throop St | A company (AG EQUITY GROUP LLC), in Elmhurst, IL | None |
| 8626 S Carpenter St | A company (1878 INC), in Chicago, IL | None |
| 7340 S Maryland Ave | A person, in Northbrook, IL | 1 (2010), $500 in fines |
| 5658 S Loomis Blvd | A bank or loan servicer (WILMINGTON SAVINGS FUN...), out of state (CA) | 2 (2012 to 2021), $4,500 in fines |
| 2832 W 21st Pl | A person, at the building | None |
| 6237 S Ada St | A bank or loan servicer (CITIBANK NA NOT IN ITS...), out of state | None |
| 4815 S Winchester Ave | A person, in Elmhurst, IL | 2 (2008 to 2018), $11,600 in fines |
| 1251 W 101st Pl | A bank or loan servicer (US BANK NATIONAL AS TR...), out of state (SC) | None |

None of the 16 is on the scofflaw list, and none is rated Orange or Red in the historic survey.

- **6835 S Champlain:** the tax bill goes to a bank or loan servicer, so the seller is most likely a lender (ask the agent to confirm). That would fit a renovated building that sits unsold while the price is cut: a lender sells as-is and on its own schedule.
- **6913 S Wabash:** 3 Department of Buildings cases, 2016 to 2019, 3 of 3 decided against the respondent, $17,700 in fines. A title search question on top of the 52 open violations.
- **4815 S Winchester:** 2 cases, $11,600 in fines, the latest in 2018. The listing also discloses a City injunction; the data does not link the two.
- **5630 S Indiana, the one worth a call:** the bill goes to a person at the building and there are no hearing cases. So the seller is likely an owner who lives there or runs it from there, not an investor or a lender. Ask whether anyone lives in it now: an owner or tenants in place change the timeline.
- **3 more go to a bank or loan servicer:** 5658 S Loomis Blvd, 6237 S Ada St, 1251 W 101st Pl. Same question for the agent: is the lender the seller?

A hearing fine is owed by whoever was named in the case. Whether it was paid, and whether a judgment sits on the building, is a title search. The mailing file can lag a sale.

## What Yana can say

> "I checked whether anything on the market beats it. I screened all 373 multi-family listings under $400,000 and read the 16 that looked best. Every one was cheap for a reason: a gut, a court order, a rear building, a zoning certificate for one unit, or already renovated and not selling.
>
> The one I would look at is 5630 S Indiana at $180,000. At a full rehab it creates about $146,000 of value. Jackson creates about $53,000 at its $250,000 budget and loses money at a full rehab. Indiana has no violations on record. But it is two 2-bedroom units, so the rent only carries about a $242,000 loan and roughly $180,000 stays in.
>
> So my question is: do you weigh value created or cash back out more? That tells me which of these two is closer to what you buy."

## Not verified

- No building here has been walked, and no contractor has priced one. Every rehab figure is the tool's cost per square foot.
- Rents are HUD Fair Market Rents; the rent CHA approves for each address is not known.
- The bedroom mix of 6237 S Ada, 4808 S Throop and 8626 S Carpenter is the listing's bedroom total split evenly, not a count of each unit.
- Legal unit counts (zoning certificates), court cases, liens and unpaid taxes are not in open data.
- Listings change daily. These were read on Dec 10, 2026; a listing may be under contract or repriced by the time it is called.
- 82 of the 373 listings could not be screened (65 because the county record has no unit count). A good building could be among them.
