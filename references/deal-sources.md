# Where deals come from in Chicago: the lists, what each one sells, and how to work them

A popular claim online is that counties list seized houses for about $20,000 and that an AI can watch every list. This file is the checked version for one market: small apartment buildings (2 to 6 units) in the City of Chicago. Every source was tried on December 11, 2026. **Confirmed** means it was read on the source's own page that day. **Not confirmed** means it was not read on the source's own page that day, because the page blocked an automated reader or did not say. Open it yourself before relying on it.

The short answer: in Chicago almost nothing sells for the back taxes. The lists that do exist are useful in two ways. Some sell a building, with hard terms. The rest tell you which owners may want out, and those are leads, not listings.

## 1. The list this tool builds: `deal.py leads`

```bash
python3 scripts/deal.py leads --zip 60624            # every 2 to 6 unit building in the ZIP with a reason the owner might sell
python3 scripts/deal.py leads --zip 60624 --long-held   # only buildings with no recorded sale in 20+ years
python3 scripts/deal.py leads --pins my-list.txt     # any list of parcel numbers you were given or bought
```

It reads five live Cook County and City of Chicago records (the parcel file, who the tax bill goes to, recorded sales, building violations and 311 vacant-building reports) for every 2 to 6 unit apartment building in the ZIP, and sorts the buildings by reasons that were measured against real sales. In the test, 7.2% of 25,371 buildings had a recorded sale in the next 23 months. With a vacant-building report it was 28.5%, with the tax bill going to a lender 46.6%, with the bill mailed out of state 19.7%. The full table is in `references/method.md` section 1f and is printed under every list. It does not read the sites the online claim names. What it shares with that claim is the idea that a program can read public records for you, every week if you like. What comes back is where to look first. Nobody on it has offered to sell.

- `--long-held` shows only buildings with no recorded sale in 20+ years, with or without points, 25 at a time (`--top N` for more). It is where to look first for seller terms: an owner who has held for decades may have little or no mortgage left, and that is who could agree to be paid part of the price later. The mortgage is not in these records. Ask, or have the title searched. Long-time owners sell a little less often than other owners, so this is not a list of who is likely to sell.
- `--pins` takes any file of parcel numbers: a tax sale list, a list from a bank, a list a wholesaler sent. It keeps the 2 to 6 unit apartment buildings in Chicago and shows what the records say about each.

## 2. Lists that sell the building

| Source | What the buyer gets | Terms read on the source | Lists the parcel number? |
|---|---|---|---|
| Mortgage foreclosure sales, The Judicial Sales Corporation (tjsc.com, "Upcoming Sales") | A sale certificate, then a deed after the court approves the sale | Confirmed: most rows ask 25% down, a few 10% or 100%. Most opening bids read "TBD" until close to the sale. The page does not say when the balance is due: call before bidding | No. Address only, no property type |
| Mortgage foreclosure sales, Cook County Sheriff (foreclosure.ccsheriff.org) | Same | Confirmed: 10% deposit at the sale, the balance by certified or cashier's check within 24 hours. Its list showed 10 rows on Dec 11, 2026: 9 properties (one appears twice, with its old and new sale date), 2 of them cancelled | No. Address only |
| Bank-owned after the auction: HUD Home Store, Fannie Mae HomePath, Freddie Mac HomeSteps, VA homes (vrmproperties.com) | A deed from the agency or lender, sold as-is (no repairs and no promises about condition) through an agent | Confirmed: HUD bids go through a HUD-registered broker. Not confirmed: how long owner-occupants bid first, and how many Chicago 2-4 flats each had that day | Usually not on the listing |
| Online auction sites (Auction.com, Hubzu, Xome) | Depends on the sale: a foreclosure sale or a bank-owned deed | Confirmed from their own terms: an occupied building comes with its occupants, the buyer handles possession, and there is often no look inside. Bank sales carry a reserve and need the seller's acceptance | Varies |
| Cook County Land Bank Authority (cookcountylandbank.org) | A deed, with conditions | Confirmed: the site says its inventory changes daily and asks buyers to apply for a property. Not confirmed: rehab deadlines and how many 2-4 flats it held that day | On the listing |

Not confirmed: Intercounty Judicial Sales, the other firm that runs Cook County foreclosure sales (its site did not load).

How to work them: these lists give an address and sometimes an opening bid. Put them in a file, one per line as `address | zip | opening bid`, and run `python3 scripts/deal.py screen FILE`. It ranks them with the same numbers as a full check. A foreclosure-sale buyer usually cannot see inside, pays in days, and takes the title as it stands, so the title search comes before the bid (see `chicago-playbook.md` section 4).

## 3. Lists that do not sell the building

- **Cook County annual tax sale** (Treasurer; December 15 to 18, 2026, with a re-offer day December 21). Confirmed: it sells certificates of purchase for unpaid tax year 2023 taxes. That is a lien (a claim against the property for money owed), not the building. Bidders register and store bids online at cooktaxsale.com, but the Treasurer's page says final bids can only be placed from computers in its sale room at 118 N. Clark St. Sales are as-is and final, bidders had to register and post collateral by December 4, 2026, and the full list costs $250. The owner can still pay the taxes off afterwards (how long they have is in `chicago-playbook.md` section 0). A count published by Chicago Cityscape (chicagocityscape.com/features/annualtaxsale.php) from the Treasurer's list as of December 4, 2026, a secondary source that was not checked against the list itself: 7,472 properties, 3,974 of them in Chicago, 764 two-to-six flats countywide, and half owing under $2,557.
- **Who ends up with the house:** when a debt from the tax sale is never paid back, the buyer of the debt gets a tax deed, and most of those buyers are companies; close to half of what they take is sold again within a year. Section 6 lists them.
- **What it is good for:** it is a list of owners behind on taxes. Any parcel number can be checked free on the Treasurer's site. A list you have can go through `deal.py leads --pins`.
- **Scavenger sale** (the county's separate sale for properties with years of unpaid taxes). Confirmed on the Treasurer's page: a 2023 law made it optional, held only when the County Board orders one. None was found scheduled.
- **The federal sites the claim names.** Confirmed on irsauctions.gov: its sale notice says the property was "seized for nonpayment of internal revenue taxes". Those are federal taxes, not property taxes. On December 11, 2026 the real estate it listed was in Virginia and Pennsylvania. Confirmed on treasury.gov (its real-property auction pages): Treasury auctions sell property forfeited for breaking federal laws that Treasury enforces, and none of the properties shown on the page were in Illinois (read once; the page changes). Confirmed on realestatesales.gov (GSA): the first of its two pages of listings showed none in Illinois. The second page was not read. Not confirmed: U.S. Marshals and GovDeals (their pages block automated readers).
- **City of Chicago.** Not confirmed: the city's land sale program appears to sell vacant lots, not buildings. No city program was found that sells 2-4 flats to investors from a list.

## 4. A weekly routine

1. Run `deal.py leads` for the team's ZIP codes. Save the output with the date in the name, in your own notes and not inside this skill's folder. Next week, look for addresses that are new.
2. Open the two foreclosure-sale lists. Copy the Chicago rows that show an opening bid into a file and run `deal.py screen`.
3. Search the bank-owned sites for Chicago multi-family and add those to the same file.
4. Once a month, run `taxdeeds.py --since <this year>` (section 6) and call the companies that took tax deeds recently: ask what they have coming.
5. For anything worth a look: see it from the street, run the full check, and ask for a title search before any offer.

Claude with Chrome connected can do steps 1 to 3 (see `CONNECT.md`). A person registers, bids and signs. Claude does not.

## 5. Before contacting an owner

Illinois has a law about buying from owners in trouble, the Mortgage Rescue Fraud Act (765 ILCS 940). Its definitions (section 5, read December 11, 2026) say this:

- A home of one to six units is "distressed property" when it is in foreclosure, at risk of loss for unpaid taxes, or its owner is more than 30 days late on a loan secured by it.
- A person who solicits the owner of such a property and takes title is a "distressed property purchaser". Buying at a short sale is left out, as long as the owner is not promised a way to buy the property back.
- A person paid by the owner for a promise to stop a foreclosure or a tax sale, or to repair the owner's credit, is a "distressed property consultant".

What the Act then requires is for the team's attorney. If a letter to an owner is ever drafted, keep it a plain offer to buy, promise nothing about stopping a foreclosure or a tax sale, and have the attorney read it first. This is not legal advice.

## 6. Who takes houses through tax sales, and sells them on: `taxdeeds.py`

When a Chicago owner stops paying property tax, the county sells the debt at the tax sale (section 3). If the owner never pays it back, the buyer of the debt asks a court for a tax deed and the County Clerk signs the property over. Most of these deeds that do not go to the County Land Bank go to companies. Of the 2,730 properties companies took on or before June 26, 2025 (a year before the newest Chicago tax deed found, so each had a full year), 1,277 (47%) were sold again within 12 months and 1,964 (72%) at some point so far, counting only recorded sales. The companies are the people to call and ask "what do you have coming?"

```bash
python3 scripts/taxdeeds.py                      # Chicago: every company with 2 or more tax-deed properties, most first
python3 scripts/taxdeeds.py --zip 60624          # counts for one ZIP only
python3 scripts/taxdeeds.py --type 2-6 --since 2025   # companies with 2 to 6 unit buildings, active since 2025
python3 scripts/taxdeeds.py --name "seem group"  # one company, property by property: tax deed, resale date, price, buyer
python3 scripts/taxdeeds.py --all-cook           # the suburbs too
```

What it read on Dec 12, 2026 (City of Chicago): 6,669 tax deeds. 2,882 went to the Land Bank, the City or a town; 3,064 to companies; 644 to people (counted, never named; a retirement account a company holds for one person, "custodian FBO" or "IRA", counts as a person); 64 to land trusts. 2,440 were sold again, a median 8 months after the deed, at a middle price of about $71,000. 581 of those were 2 to 6 unit buildings. The output gives each company's tax deeds (and how many since 2021), its last one, how many it sold after a tax deed, the months from deed to sale, its typical price, and its recorded sales anywhere in Cook County since 2023 (who is still active). It takes about 2 minutes.

Where the numbers come from, and what they miss:
- **Tax deeds from 2021 on** come from the County Clerk's recordings index, saved in `data/taxdeeds-clerk.json` (7,388 deeds, searched through Nov 30, 2026). Only companies and public bodies are named in that file; a person is kept as `A PERSON`. 44 deeds from the Circuit Court Clerk (8 in 2025, 36 in 2026) are left out too, because whether they are tax deeds is not confirmed; they went to the Land Bank, towns and a few companies.
- **Older tax deeds and every resale** come from the Assessor's sales file, read live. It holds only sales filed with the state's transfer form, so it is a floor: a company can have sold more than shown.
- **From May 2026 the Clerk's index shows only 0 to 3 tax deeds a month**, against 100 to 180 a month before (54 in March, 47 in April). Whether they are now recorded another way (the Circuit Court Clerk's deeds above start at the same time) or fewer are being issued is not known. The 2026 counts are low for that reason. Re-read the index every few months (below) and see if it picks up.
- **Checked by hand:** for 12 properties (8 from the Assessor's sales file, 4 from the Clerk's index in 2024 and 2025), the Clerk's own documents show the County Clerk's deed to the company and then the company's deed to the next buyer, on the dates the tool gives.
- Spellings of one company are joined (the Clerk shortens words, and old records cut names at 25 letters). A company that uses two different names counts as two.

To refresh the Clerk file (it is not open data, so it is read from the Clerk's search page; Claude with Chrome can do it, see `CONNECT.md`):
1. Open https://crs.cookcountyclerkil.gov/Search/Additional. Grantor name `COOK COUNTY CLERK`, document type `DEED`, recorded dates two weeks at a time (each search shows at most 1,000 rows, 100 a page).
2. Save every row as `{doc, rec, exe, type, from, to, pin, win}`: document number, recorded and executed dates as shown, document type, first grantor, first grantee, the "PIN address, CITY" cell, and the first day of that search's window.
3. `python3 scripts/taxdeeds.py --import-clerk rows.json` rebuilds `data/taxdeeds-clerk.json`, drops people's names and the Circuit Court Clerk's deeds (above), and records how far it was searched.

### Call first: the operators who sell what they take (Dec 12, 2026)

```bash
python3 scripts/taxdeeds.py --call-first                          # the list, ranked (about 2 minutes)
python3 scripts/taxdeeds.py --call-first --csv call-first.csv     # and the file for a skip-trace upload
python3 scripts/taxdeeds.py --call-first --zip 60628              # counts in one ZIP only
```

The team's ask: a list of who sells properties that came through a tax sale, and who to call. The rule: a company that took at least 5 properties by tax deed, sold at least 5 of those again itself and at least half of all it took, and bought or sold anything in 2025 or later. Ranked by those sales since 2024. On Dec 12, 2026 that was 49 companies (7 of them also on the wholesaler list in section 7). The CSV has one row per company: its counts, its main ZIP codes, a property it still holds as far as the records show (address, city, state, ZIP, parcel number: what a skip-trace tool takes), a link to that property's documents at the County Clerk, the Secretary of State's search, and two blank columns for the manager's name and address from step 1. 11 have sold every property they took, so their row has no property; look those up by name. Checked by hand: the held property for the top two (9217 S Perry Ave, 12215 S Wentworth Ave) is the last document recorded on its parcel, the County Clerk's deed to that company.

What it takes to get the person and the phone (prices read Dec 12, 2026; check before buying):
1. **Who runs it: no charge, about 2 hours for the whole list.** The Illinois Secretary of State's business search (https://apps.ilsos.gov/businessentitysearch/) searches by name, registered agent or manager and shows the registered agent and the managers an LLC filed. The site says it is for individual searches only, not bulk copying, so it is done by hand, one company at a time. Some list only a law firm or an agent service. The state's $25 abstract lists members or managers ([14 Ill. Adm. Code 178.40](https://www.law.cornell.edu/regulations/illinois/Ill-Admin-Code-tit-14-SS-178.40)).
2. **Their phone: one month of one skip-trace tool, about $100 to $120, plus a few dollars of lookups.** Fill in the CSV's two manager columns from step 1, then upload it: every one of these tools traces a person by name and address. The property address alone finds the company, and only some tools go on to the person behind it. PropStream: $99 a month plus 12 cents per contact found ([pricing](https://www.propstream.com/news/how-much-does-propstream-cost)); whether it returns the person behind an LLC is not confirmed. DealMachine: from $119 a month ([pricing](https://dealmachine.com/pricing)); its blog describes an "LLC owner match" that links a person to a company-owned property ([blog](https://www.dealmachine.com/blog/mastering-corporate-skip-tracing-in-real-estate-investing)), and its per-lookup price is not published. BatchData: charges only for matches and says it finds people for company-owned property through the owner's mailing address ([skip tracing](https://batchdata.io/skip-tracing)); small-volume prices are not published. Vendors report a phone for 70 to 90% of owners; expect fewer for companies.
3. **Before calling.** Dial by hand: autodialed or prerecorded calls and texts to a cell phone need the person's prior written consent under the federal TCPA rules. Illinois bars sales calls between 9 p.m. and 8 a.m., and a caller must give their name, business and purpose and stop calling anyone who asks ([815 ILCS 413/15](https://ilga.gov/Documents/legislation/ilcs/documents/081504130K15.htm)). Ask a lawyer how these apply to a call offering to buy. Not legal advice.

Before calling: the companies are businesses, and a business can be called. Claude never looks up or gives a person's name or phone number, the owners behind a company included: the user does steps 1 and 2 in their own accounts and keeps the results in their own private sheet. To see who runs a company, search its name on the Illinois Secretary of State's business search (https://apps.ilsos.gov/businessentitysearch/). Any property can be checked on the Clerk's site by its parcel number: https://crs.cookcountyclerkil.gov/Search/ResultByPin?id1=PIN.

## 7. More lead lists the team has named (Dec 12, 2026), and what each needs

The team's three systems are deals, money and labor: many ways to hear about a building, many lenders, and a pipeline of contractors. Three lists now come from public records; the fourth (expired listings) needs the MLS.

- **Wholesalers: `scripts/wholesalers.py`.** A wholesaler who closes twice leaves two recorded sales on the same building: the company buys it, then sells it days or weeks later. The Assessor's sales file has both. Since Jan 2024, 14,678 recorded sales of Chicago 2 to 6 unit buildings; 150 were sold again within 90 days by the company that had just bought them, 93 companies in all, 21 of them 2 or more times (13 people did it too: counted, never named). It is a floor: a wholesaler who assigns the contract never appears on title. Checked by hand: 3 companies, one building each, match the sales file line for line.
- **Private lenders: `scripts/lenders.py`.** Every renovated flip in `data/comps.json` was opened at the County Clerk (470 parcels), and the first mortgage recorded between the purchase and the resale (or within a year of the purchase) was read: borrower, lender, amount. 239 flips had one. Left out: 36 home buyers' own mortgages (a person borrowing through a home-loan company). Of the rest, 162 came from private lenders, funds and mortgage companies (61 of them named), 4 from banks and credit unions, 14 from a person and 3 from a person's retirement account (counted, never named), and 3 were made by the seller (seller financing). The loan is often larger than the price paid, because it funds the rehab too: the list shows each lender's loans against the price. Sizes are what was recorded, not the terms; ask for rate and points.
  - How it was read (once, Dec 12, 2026): for each flip's parcel number, `https://crs.cookcountyclerkil.gov/Search/ResultByPin?id1=PIN` lists its documents; the first `MORTGAGE` recorded in the window opens to a page with the grantors (borrower), grantees (lender) and the consideration amount. Rows were saved as `{pin: {buy, loan: {no, rec, amount, grantors, grantees}}}` outside this folder (they hold people's names), one request every 1.2 seconds, then `python3 scripts/lenders.py --import-clerk RAW.json` keeps organization names only and writes `data/lenders-clerk.json`.
- **Contractors who just finished a rehab: `scripts/contractors.py`.** Every renovated 2 to 4 unit flip that resold (470, Dec 2024 to Oct 2026) is matched to the City's building permits (data.cityofchicago.org, `ydr8-5enu`) issued while the flipper owned it, by parcel number and, where a permit has none, by street address. 182 had one; their permits name 284 companies: 131 general contractors and 153 more in electrical, plumbing, heating and cooling, or masonry (208 contractors registered under a person's own name are counted, never named). The owner's declared amount on those permits is a middle $26 a square foot (middle half $5 to $51): owners declare it themselves and it runs low, so it is a floor. The team's way to use the list: call, ask what that rehab cost, and invite them to bid. Checked by hand: 3 flips (two by the same general contractor) match the City permit and the county sales.
- **Expired listings** (a month after a listing is pulled, offer the listing agent part now and part later). Needs MLS access, which is not public. The tool cannot read the MLS. With a login, the team exports the list and `deal.py screen` ranks it. Email to agents is commercial email under the federal CAN-SPAM Act, which makes no exception for business-to-business mail: name the sender, include a postal address and a working way to opt out, and honor it within 10 business days ([FTC compliance guide](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)). Not legal advice.
- **Who bought the tax debt, before any deed.** The county's open data names the buyer of every parcel's taxes at the annual and scavenger tax sales ("Treasurer - Annual Tax Sale", `55ju-2fs9`; "Treasurer - Scavenger Tax Sale", `ydgz-vkrp`), but both stop at the 2014 annual and 2015 scavenger sales (last updated Dec 2016). Today's tax buyer for a parcel is on the Clerk's delinquent tax search and the Treasurer's sold-tax search, one parcel at a time. So section 6 follows the deed instead: who took the property and who sold it.
