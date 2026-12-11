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
- **What it is good for:** it is a list of owners behind on taxes. Any parcel number can be checked free on the Treasurer's site. A list you have can go through `deal.py leads --pins`.
- **Scavenger sale** (the county's separate sale for properties with years of unpaid taxes). Confirmed on the Treasurer's page: a 2023 law made it optional, held only when the County Board orders one. None was found scheduled.
- **The federal sites the claim names.** Confirmed on irsauctions.gov: its sale notice says the property was "seized for nonpayment of internal revenue taxes". Those are federal taxes, not property taxes. On December 11, 2026 the real estate it listed was in Virginia and Pennsylvania. Confirmed on treasury.gov (its real-property auction pages): Treasury auctions sell property forfeited for breaking federal laws that Treasury enforces, and none of the properties shown on the page were in Illinois (read once; the page changes). Confirmed on realestatesales.gov (GSA): the first of its two pages of listings showed none in Illinois. The second page was not read. Not confirmed: U.S. Marshals and GovDeals (their pages block automated readers).
- **City of Chicago.** Not confirmed: the city's land sale program appears to sell vacant lots, not buildings. No city program was found that sells 2-4 flats to investors from a list.

## 4. A weekly routine

1. Run `deal.py leads` for the team's ZIP codes. Save the output with the date in the name, in your own notes and not inside this skill's folder. Next week, look for addresses that are new.
2. Open the two foreclosure-sale lists. Copy the Chicago rows that show an opening bid into a file and run `deal.py screen`.
3. Search the bank-owned sites for Chicago multi-family and add those to the same file.
4. For anything worth a look: see it from the street, run the full check, and ask for a title search before any offer.

Claude with Chrome connected can do steps 1 to 3 (see `CONNECT.md`). A person registers, bids and signs. Claude does not.

## 5. Before contacting an owner

Illinois has a law about buying from owners in trouble, the Mortgage Rescue Fraud Act (765 ILCS 940). Its definitions (section 5, read December 11, 2026) say this:

- A home of one to six units is "distressed property" when it is in foreclosure, at risk of loss for unpaid taxes, or its owner is more than 30 days late on a loan secured by it.
- A person who solicits the owner of such a property and takes title is a "distressed property purchaser". Buying at a short sale is left out, as long as the owner is not promised a way to buy the property back.
- A person paid by the owner for a promise to stop a foreclosure or a tax sale, or to repair the owner's credit, is a "distressed property consultant".

What the Act then requires is for the team's attorney. If a letter to an owner is ever drafted, keep it a plain offer to buy, promise nothing about stopping a foreclosure or a tax sale, and have the attorney read it first. This is not legal advice.
