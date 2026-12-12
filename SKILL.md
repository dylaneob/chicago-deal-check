---
name: chicago-deal-check
description: Underwrite a Chicago 2-4 unit rental (two-flat to four-flat) for buy, renovate, rent and refinance: the value the work creates, worth after rehab from recorded Cook County sales and real flips nearby, and cash kept each month after the new mortgage, every fact tagged Verified, Estimate or Unverified, size and units checked across county and city records, violations priced, a what-if table and the sales behind the number. Use when the user gives a Chicago address, a Redfin or Zillow link or a Cook County PIN and asks what it is worth after renovation (ARV), its monthly cash flow, whether it is a good deal or what to offer; asks for comps, a BRRRR or Section 8 analysis; wants listings screened; wants leads (off-market buildings, owners in a ZIP with a reason to sell, the companies that take houses through tax sales and sell them on) or a list of parcel numbers checked; wants to be taught or quizzed on the numbers; saves what their team said; or has acquisitions homework on a Chicago multifamily.
---

# Chicago deal check

Three answers for any 2-4 unit building in the City of Chicago, in this order:

1. **Value created**: worth after rehab minus everything put in (price, closing, rehab, holding). This decides the deal.
2. **Worth after rehab** (after-repair value), from recorded sales of renovated buildings nearby.
3. **Kept each month** after rent, running costs and the refinance mortgage, and how much cash stays in the deal.

Everything runs from `scripts/deal.py` (Python 3.9+, standard library only, no API key). Sales data ships in `data/`. A live lookup of the one building needs internet; the rest works offline.

## Steps

### 1. Get the building and the price
You need a street address (or a redfin.com / redf.in link, or a 14-digit PIN) and a purchase price. If the user gave a listing link, read the listing if you can and pull: list price, unit count, bedrooms per unit, number of floors, condition, who pays heat and water, anything about violations, tenants or court orders. If you cannot open it, ask the user for the price and those facts. Never guess the price.

### 1b. Reconcile the building before running any numbers
The county record is often wrong on old buildings, and a wrong size or unit count moves every number after it. Run the lookup first and read it:
```bash
python3 scripts/deal.py lookup "3527 W Jackson Blvd" 60624 --json
```
Compare the sources side by side and say out loud where they disagree:

| Fact | Sources to compare |
|---|---|
| Units | county record, listing, permit text (`size.permit_units`), zoning district (`zoning`) |
| Stories | county record, permit text (`size.permit_stories`), city footprint file, listing photos or Street View |
| Size | county living area, and footprint x stories x the usual living-area share (`size.rows`) |
| Condition | open violations with inspector comments (`city.violations_open_list`), permits with reported cost (`city.permits`) |
| Seller and legal trouble | who the tax bill goes to (`more.owner`: a person, a company, a lender, a trust, an estate), City hearing cases and fines (`more.hearings`), the scofflaw list (`more.scofflaw`), the historic survey rating (`more.historic`). A line about **a second parcel number** means the same tax-bill name also holds a side lot or garage next door: ask whether it is in the sale |

Then decide, and say which source you used and why:
- If two sources agree against the county (for example the listing and a city permit both say 3 stories), use them: pass `--units N --sf N`. The size stays **Unverified** until someone counts floors or measures.
- If only the listing disagrees with the records, run the check both ways and show both.
- Never average two sizes or pick the one that makes the deal look better. The report prints the deal at each size; show that table.
- Read the seller line and say it. A company as the taxpayer of record is usually an investor who already knows the resale prices; a lender sells as-is; an estate needs someone who can sign. The tool keeps the kind of owner and an organization's name, never a person's name: do not look one up or print one.
- Hearing fines are a title question, not a rehab cost. Say the amount, say that whether it was paid is not in the data, and say that a title search answers it.
- The legal unit count is not in open data. Say so every time the count matters, and name who has it (zoning certificate from the city).

### 2. Run the check
```bash
python3 scripts/deal.py check "4330 W Wilcox St" 60624 --price 140000
python3 scripts/deal.py check "https://www.redfin.com/IL/Chicago/4330-W-Wilcox-St-60624/home/00000000" --price 140000
python3 scripts/deal.py check --pin 16152040320000 --price 140000
```
No internet (for example a chat sandbox)? Use the offline form with facts from the listing. Nothing about the building is checked in this form, and the report says so:
```bash
python3 scripts/deal.py run --zip 60624 --units 2 --sf 2450 --price 140000
```
`python3 scripts/deal.py check -h` lists every input. Add `--json` for raw numbers (`check.result`, `check.value_created`, `check.worth_needed_all_cash_back`, `check.break_even_loan`, `check.comp_quality`, `check.story_lean`, `check.renovated_since_sale`, `check.also_on_record`, `check.if_sold`, `check.seller_terms`, `check.seller_could_wait`, `check.investor_buys`, `check.unverified`). If the report prints a **Story count** line, say it when you give the worth number: the method has leaned that way on buildings recorded with this story count.

### 3. Fix the inputs before trusting the output
The first run uses defaults. Change the ones that matter, then run again:

- **Units and size.** From step 1b: `--units N --sf N`.
- **Rehab level.** `--rehab light|medium|full|gut`, or `--rehab-psf N`, or `--rehab-total N` when there is a contractor bid. Light = paint and floors. Medium = plus kitchens and baths. Full = plus new mechanicals, roof, windows. Gut = everything new behind the walls. Pick from evidence (photos, listing remarks, open violations, year built, vacant or occupied) and say why. A court order, structural violations, fire or a vacant shell mean gut. The report's "Rehab for scale" line says where the total sits among real city permits for renovating a 2 or 3 unit building: a total in the lowest quarter of them needs a reason.
- **Open violations.** The check prices each open violation from city permits and adds the total to a per-square-foot rehab. With `--rehab-total` they are listed but not added (a bid should already cover them): check that it does. `--no-violation-costs` leaves them out.
- **Months held.** Default 6, because lenders use the new appraised value only after 6 months of ownership. A full or gut job with a plan-review permit runs 9 to 12 months: `--hold 9` to `--hold 12`.
- **Bedrooms and rent.** `--beds 3,3,2` sets Section 8 rents from HUD's table. `--basis mkt` uses Zillow area rent. `--rents 1900,1900,1500` overrides both with real numbers. If tenants pay heat or electric, the voucher rent to the owner is lower than the table.
- **Property tax.** The check figures today's bill from the assessed value and the bill after the next citywide reassessment from the worth. `--tax-now N` if the user has the real bill; `--tax N` changes the percent of worth.
- **Insurance.** Default is $1 per square foot a year. `--ins N` with a quote.
- **Refinance.** `--ltv`, `--rate`, `--dmin` from the user's lender. `--arv N` if they have their own worth number.
- **Comps.** `--drop-comps newer` leaves out renovated resales built in the last 30 years; `--drop-comps "3628 W Lexington"` leaves out one sale (an address, part of one, or a PIN; several with commas). The report shows the worth number both ways and warns when fewer than 3 renovated resales are left. Use it when there is a reason in the records (a newer building, a very different size, not a rehab), never to move the number where someone wants it.
- **The team's own numbers.** `python3 scripts/deal.py team` shows numbers the user's team gave earlier (rehab cost per sq ft, loan terms, vacancy and so on). They replace the public defaults in every run and the report tags them `Estimate (team number: who, date)`. Save one with `team set NAME VALUE --who "..."`; a flag typed on the command line still wins for that run.
- **Seller terms (part of the price now, part later).** When the user says the seller will carry part, owner or seller financing, "half now, half later", a note or a balloon to the seller: add `--carry PCT --carry-years N` (`--carry-rate N` if the later part earns interest, `--loan N` for the loan taken at closing). The report adds a "Seller terms" section and one sentence under the check result. Lead with three numbers: cash left or needed at closing, kept each month after the loan, and what is due to the seller and when. Then the flags, then the three questions it prints (does the lender allow it, how is the later part secured, what pays it when due). It never changes the check result. With little or no rehab, say that the worth number assumes a renovated building and ask for an as-is number (`--arv`). The "Could this seller wait" lines read the record (who the tax bill goes to, years owned); what the seller still owes is not in open data. An attorney writes these terms: give the arithmetic, not legal advice.
- **Sell or keep.** Every report has "If it is sold when the work is done, not kept": worth, less selling costs (`--sell`, default 7%), less 2 more months of holding, less all in. Use it when the user says flip, sell, resale or dispositions, and say that it leans on the worth number more than keeping does.
- **What the short-term money costs.** `--hm` is the yearly rate on the loan that covers the price and the rehab. If the team's private lenders charge a set percent and not a yearly rate, add `--pts N`: that percent of the buying and holding costs goes into all in. The percent does not change with the months, but holding costs do, so the fee still rises a little when a job runs long.
- **Which seat is asking.** Acquisitions, construction, finance, dispositions and management each push on different lines. `references/roles.md` says which.

### 4. Read the result like an underwriter
- **Value created.** Is it bigger than the usual miss in the worth number (about 15% of worth)? If not, the deal is thin no matter what the monthly cash says.
- **Worth needed to get all cash back.** How far above the estimate is it? Above the top of the range means the cash stays in.
- **Price vs what investors paid for the comps.** The comps' resale prices were reached by people who bought much lower. If this price is well above theirs, the spread has already been paid to the seller.
- **Negative monthly cash at the full loan.** If the work creates real value (15% of worth or more) this is a loan-size problem, not a dead deal: the report gives the biggest loan the rent carries at break-even and what that loan returns or leaves in. Say both numbers. If value created is thin too, it does not work.
- **Monthly cash with cash left in.** Positive monthly cash on a deal that creates no value is cash parked in a building, not a deal that works. The report says so; repeat it.
- Does the income cross-check roughly agree with the comps? If rent supports far less, the comps are probably owner-occupant or luxury sales.
- Did the lender's income test cut the loan?
- Read the what-if table. Lead with the bad cases if they flip the answer.
- Open the 3 to 5 closest sales and check they are truly renovated and similar in size. Comps tagged NEWER BUILDING or SIZE are weaker.
- Read the "Unverified" list at the bottom. Those are the open questions.

### 5. Answer
The first sentence is the check result, copied from the report's "Check result" line: works, works only with a smaller loan, thin, or does not work, and why. The second is value created with worth and all in. Then monthly cash and cash left in. After that: how the worth number was built and how accurate the method is, where the building's records disagree, the money table, the what-if table, the biggest risks for this building, and what to verify next. Keep each number's tag (Verified with its source, Estimate, Unverified). Plain words, no jargon the reader has to look up. The layout is in `references/deliverable.md`.

### 6. When the user pushes back on a number
Do not agree and do not defend until you have checked. Every time:
1. **Say what the record shows**, with its source and tag, and what the user says instead.
2. **Look for evidence**: the lookup (county record, permit text, footprint, violations, sale history), the listing, anything the user can show (a bid, a tax bill, a lender quote, photos).
3. **Run the check again with their number** so both of you see what it changes. Report the new check result, value created and monthly cash next to the old ones.
4. **Then answer in one of three ways:**
   - *They are right* (a record or document supports them): say "you are right", name the evidence, switch to their number and re-state the result. If you have something to add, add it after. Do not call a right claim "partly right" because the tool's first run already allowed for some of it or because another fact also matters.
   - *They are wrong* (the records contradict them and they have nothing else): say what the record shows, keep the number, and name the one document that would change it. Stay friendly; do not fold because they ask twice.
   - *They are partly right*: split it. Say which part holds, which does not, and run the check with only the part that holds.
5. A claim with no evidence either way (for example "my contractor can do it for $40 a square foot") is neither right nor wrong: run it as a what-if, tag it Unverified, and show the result beside the default.
6. **An objection to the comps** ("those are new construction", "that one is twice the size", "throw them out"): check each named sale in the report's list (year built, size, the NEWER BUILDING and SIZE tags). Re-run with `--drop-comps` for the ones the records support dropping, and report the worth number and the check result both ways. Keep the rest. Dropping every comp is never an answer: with no sales there is no worth number. If the result gets better only because comps were removed, or the report prints "Weaker basis", say that the original result stands and the new one is a what-if.

Every reply opens the same way, even when the question was about one small fact: the check result (the new one if the inputs changed, "the check result does not change: ..." if not), then value created with worth and all in, and only then anything about monthly cash. If the check cannot run (a missing unit count or size), the first sentence says that and why.

### 7. Find a better building: screen a list of listings
When the user asks for other options, the best deal in an area, or "what should we buy instead":
```bash
python3 scripts/deal.py screen listings.txt --top 12 --zips 60624,60612 --max-price 300000
```
`listings.txt` has one listing per line: `address | zip | price` (commas or tabs also work). Get the lines from a listing site's search results in the user's browser, or from the user. The screen runs a fast county-only pass on every line, the full check on the best `--top`, and ranks what still passes by value created as a share of worth, with a "look at first" flag column. It takes a few seconds a listing.

A screen is not an answer. Every row uses the same guesses (list price, a medium rehab on the county's size, a guessed bedroom mix). Before naming any building to the user:
1. Take the top 3 to 5 rows. For each, read the listing (unit mix, bedrooms, condition, occupancy, any court or violation language) and do step 1b.
2. Run the full `check` on each with its real facts and a rehab level picked from evidence.
3. Open its closest renovated sales and confirm they are comparable: same number of stories, same kind of building (a front two-flat, not a rear cottage or a one-story with a basement unit), a size within about a third. If they are not, the worth number is too high for this building, however good the row looks. A **Story count** line in the report is the measured version of this.
4. Ask why it is cheap. The rows at the top of a screen are there because the price is far below what renovated buildings nearby resell for, and a listing agent knows those resale prices too. There is always a reason: it needs a gut, it is not like the comps, there is a court case, or it cannot be shown. Find the reason before believing the row. If the photos show it is **already renovated** (the report warns when permits show interior work since the last sale), the worth number does not apply: a renovated building that has sat unsold at a price is not worth more than that price, so its asking price and days on the market are the evidence of worth. The report's seller line (who the tax bill goes to) and its City hearing cases line are two reasons the records can give: a lender, an estate, or thousands in hearing fines each explain a low price.
5. Run each survivor and the building it would replace at the **same rehab levels** (`--rehab medium`, `full`, `gut`) so they are compared on one yardstick, not one at a bid and one at a default.
6. Present the one that survives beside the building it would replace, same layout, with its Unverified list. Say what has to be true for it to work and what would kill it. If none survives, say so: "nothing on this list beats it" is a real answer.
Never call a building "the best buy". Say it is the strongest on this screen, on public records, before anyone has walked it.

### 7b. Find leads: buildings nobody has listed
When the user asks where to find deals, for off-market buildings, who might sell, to work a ZIP, about auctions or tax sales, or brings a list of parcel numbers (a tax sale list, a list from a wholesaler or a bank):
```bash
python3 scripts/deal.py leads --zip 60624 --top 25        # every 2 to 6 unit building in the ZIP, ranked by reasons the owner might sell
python3 scripts/deal.py leads --zip 60624 --long-held     # only buildings with no recorded sale in 20+ years (where to look for seller terms)
python3 scripts/deal.py leads --pins list.txt             # a file of parcel numbers, one per line
```
It reads five live county and city records (about 2 minutes a ZIP) for every 2 to 6 unit apartment building (two-flats up to six-flats; county class 2-11) and ranks the buildings by points. It does not read auction sites. The points are measured, not guessed: the output prints the test under the table (how often buildings with each reason had a recorded sale afterwards). `references/deal-sources.md` covers the other places deals come from in Chicago (foreclosure sales, bank-owned sites, the tax sale), what each one really sells, and a weekly routine. Read it before answering any question about auctions, tax sales or "houses for the back taxes".

How to present a lead list:
- Open with what it is: "None of these is for sale. They are the buildings in 60624 whose records give a reason the owner might sell." Then the top rows, each with its reason in words.
- Give the odds the output prints. Most buildings on the list will not sell, and a sale is not a sale to the user.
- `--long-held` is a different list: long-time owners, with or without points, 25 at a time (`--top N` for more). They sell a little less often than other owners. It is for finding who could agree to seller terms, not who is likely to sell. Say that.
- The rough numbers under the table are from before anyone has seen inside. Nothing from `leads` is called a deal until the full `check` has been run on it at a real offer price, the same rule as a screen.
- Never give a person's name and never look one up. The list names organizations and shows people as "a person".
- A "Not read" line means a record could not be reached. Say so. Silence is not a clean record.
- If the user wants to write to, call or visit owners: tell them what "Before contacting an owner" in `references/deal-sources.md` says, and that the team's attorney reads any letter first. A plain offer to buy is fine to draft. Never draft anything that promises to stop a foreclosure or a tax sale. This is not legal advice.

### 7c. Who sells houses that came through a tax sale
When the user asks who buys at the tax sale, who ends up with tax-deed houses, for wholesalers or companies to call for off-market deals, or about a company by name:
```bash
python3 scripts/taxdeeds.py                       # Chicago: companies with 2+ tax-deed properties, most first
python3 scripts/taxdeeds.py --zip 60624 --since 2025
python3 scripts/taxdeeds.py --type 2-6            # only 2 to 6 unit buildings
python3 scripts/taxdeeds.py --name "seem group"   # one company, property by property
python3 scripts/taxdeeds.py --call-first --csv call-first.csv   # the operators to call first, and a file for a skip-trace upload
```
It lists the companies that took Chicago property by tax deed and the ones that sold it after, with how many, how fast, at what price, and whether they still buy and sell (about 2 minutes). Read section 6 of `references/deal-sources.md` first: where each number comes from, why it is a floor, and why 2026 looks thin.
- Open with what it is: companies that take houses through tax sales; close to half of what they take is sold again within a year. Calling them is a way to hear about houses before they are listed.
- Give the limits it prints: a floor, recent years from the Clerk's index, 2026 thin.
- When the user asks who to call first, for the wholesalers who sell tax-deed houses, or how to get their phone numbers: run `--call-first`. Give the rule it prints and the count, then the three steps in "Call first" in section 6 of `references/deal-sources.md`: who runs it (the Secretary of State, by hand), their phone (a skip-trace tool under the user's own account, with the CSV), and the calling rules. Say plainly that all of it can be had: the companies now, the people in about 2 hours, the phones with one paid tool.
- Companies only. Never give a person's name or phone number and never look one up, the people behind a company included. Point to the Illinois Secretary of State's business search for who runs a company.

### 7d. Wholesalers, lenders and contractors: the rest of the team's pipeline
When the user asks for wholesalers to call, private lenders or money for deals, or contractors to bid a rehab (or what a rehab really costs):
```bash
python3 scripts/wholesalers.py                    # companies that bought a Chicago 2-6 flat and sold it again within 90 days (about 1 minute)
python3 scripts/wholesalers.py --zip 60624,60644 --min 1
python3 scripts/lenders.py                        # private lenders and funds on Chicago flips: loans, size against the price paid, where
python3 scripts/lenders.py --kind all --name "kiavi"
python3 scripts/contractors.py                    # general contractors on permits for flips that resold (about 1 minute)
python3 scripts/contractors.py --trade all --zip 60621
```
Read section 7 of `references/deal-sources.md` first: where each list comes from and what it misses.
- Wholesalers: only the ones who close twice show (an assigned contract never reaches title). Say it is a floor.
- Lenders: read once from the County Clerk's recordings into `data/lenders-clerk.json`; say the date it was read. A person who lends, or lends from a retirement account, is counted and never named. Sizes are what was recorded, not the terms: ask the lender for rate and points.
- Contractors: the amounts are what the owner declared on the permit. They run low: a floor, never a rehab budget. Say "ask the contractor what it cost", which is how the team uses this list.
- Companies only on all three. Never give a person's name or phone number and never look one up, the people behind a company included. Point to the Illinois Secretary of State's business search for who runs a company.

### 8. When the user is learning
If the user asks to have something explained, asks why, wants to be quizzed, or is preparing to present to a boss, read `references/teach.md` and follow it: answer first, one idea at a time, this building's numbers, have them say it back. "Quiz me" or "be Arpan" starts the mock review in that file.

How a teaching reply is shaped:
- **Sentence one:** the check result in one short sentence, with value created ("Thin at $270,000: the work creates about $53,000, 8% of worth."). No worth, all-in or monthly figures here unless they are the thing being asked about.
- **Sentence two:** the direct answer to what they asked. Do not announce what you are about to explain; explain it.
- Then the few lines of arithmetic or the sayable answer, one line on what is not known yet, and **end on one question for them** so the turn goes back to the user.
- "Quiz me": one line on how it works at most, then the first question, then stop and wait. Never list several questions or answer your own.

### 9. After a meeting with the team
When the user comes back with notes from their boss or team, follow "After a meeting with the team" in `references/teach.md`: save numbers with `deal.py team set`, write rules of thumb and the buy box in `MEETING-NOTES.md`, run the building again and show before and after. Where the team's way differs from the public data, say so once with the numbers, then use the team's way and label it. Never save a number the user is unsure they heard: leave it out, say so, and **end the reply by asking them to confirm that one item**. Questions for the team go in `MEETING-NOTES.md` under "To ask next time" with one line in the reply saying they are there; they are not how the reply ends.

## Rules
- City of Chicago, 2-4 units only. For 5-6 units the tool borrows 4-unit sales and says so. Outside Chicago, say the data does not cover it.
- First sentence = the check result. Lead with value created, then worth, then monthly cash. Never lead with monthly cash alone.
- Every number carries where it came from. Keep the report's tags: **Verified** (a named public record), **Estimate** (the tool's arithmetic or a sourced default), **Unverified** (typed in, or not in any public record). Never upgrade a tag without new evidence.
- If the report says the two sets of sales disagree (1 mile against the community area), say that before the worth number and give both. Do not pick one: ask which sales match the building, or for the user's own number (`--arv`).
- Never agree with a correction, and never reject one, without evidence. Check the records and re-run first (step 6). When the evidence supports the user, say they are right without hedging.
- A lead list is not a list of sellers. Never say an owner wants to sell, and never show or look up a person's name.
- A screen ranks leads; it never picks a building. Nothing from `screen` is put in front of the user as a recommendation until the full check has been run on it with its real facts (step 7).
- If a fact is not in the records, say "not in the records I can read", say who has it, and show the deal both ways if it matters. Never fill the gap with a guess. Legal unit count, the real tax bill, liens, interior condition, the finish level of the comps and the rent CHA will approve are never in open data.
- The worth number is a starting estimate from public sales, not an appraisal. Always give the range and the tested accuracy the report prints. It runs low on the most expensive resales and high on the cheapest.
- Never invent a rent, rehab cost, rate or price. Use the tool's sourced default and label it, or ask.
- Rehab cost per square foot is the weakest input. Say so every time. Priced violations are floors, not bids.
- Do not round a thin deal up to a good one. If value created is under about 15% of worth, call it thin.
- This is a planning tool, not financial, legal or tax advice.

## Files
- `scripts/deal.py`: the tool. `check`, `lookup`, `run`, `comps`, `areas`, `screen` (rank many listings), `leads` (which owners might sell), `team` (the team's own numbers).
- `scripts/taxdeeds.py`: who takes Chicago property by tax deed and who sells it after (`--zip`, `--type`, `--since`, `--name`); `--import-clerk` rebuilds `data/taxdeeds-clerk.json`, the Clerk's tax deeds since 2021.
- `scripts/wholesalers.py`, `scripts/lenders.py`, `scripts/contractors.py`: who buys and resells fast, who lends on flips, who builds them (`--zip`, `--name`, `--json`); `lenders.py --import-clerk` rebuilds `data/lenders-clerk.json`.
- `scripts/refresh_data.py`: rebuilds `data/comps.json` from Cook County open data and `data/repair_costs.json` from city permits (about 5 minutes). Run it if the sales window printed in the report is more than two months old.
- `scripts/backtest.py`: tests the worth method on real flips: a held-out test by date, and leave-one-out.
- `scripts/studies.py`: the measurements behind the property-tax and building-size defaults, the story-count lean, and the points on the lead list.
- `scripts/build_page.py`: builds the web calculator `docs/index.html`.
- `data/facts.json`: every default with its source. Edit here, not in code.
- `references/method.md`: how every number is calculated and how accurate it is. Read before defending a number.
- `references/chicago-playbook.md`: how buying, rehabbing, renting and refinancing works in Chicago: tax sales, foreclosures, Section 8, lenders, taxes, permits, tenant rules, due-diligence lookups. Read when the question goes beyond the numbers.
- `references/sources.md`: every number, where it came from, and its date.
- `references/deal-sources.md`: where deals come from in Chicago: the lead list, foreclosure sales, bank-owned sites, the tax sale, the companies that take and sell tax-deed houses, what each sells, a weekly routine, and what Illinois law says before contacting an owner.
- `references/deliverable.md`: how to lay out the answer for a boss or investor.
- `references/teach.md`: how to teach the ten ideas behind the numbers, the mock review, and what to do with meeting notes.
- `references/roles.md`: the seats in an investing company (acquisitions, construction, finance, dispositions, management), what each is asked, and which part of the report answers it. Read when the user changes jobs or presents to another team.
- `MEETING-NOTES.md`: what the team has said so far, the numbers still to get, the buy box, and a log per meeting.
- `data/team.json`: the team's numbers, written by `deal.py team set` (absent until the first one is saved).
- `CONNECT.md`: free, safe things to connect Claude to that close the "Unverified" gaps (listing photos, tax bills, liens).
- `tests/`: the baseline before the upgrade, the behavior evals and the 100-address run.
- `examples/`: finished reports. `3527-w-jackson/` is the write-up on the homework building, 3527 W Jackson Blvd; `4330-w-wilcox-st.md` is a finished flip with the tool's miss shown; `extra-credit/` is a screen of current listings and the strongest alternative found.
- `HOMEWORK.md`: the trial-run task this repo was built for, with the steps and the questions to ask.

Web version of the calculator: https://dylaneob.github.io/chicago-deal-check/
