---
name: chicago-deal-check
description: Underwrite a Chicago 2-4 unit rental building (two-flat, three-flat, four-flat) for a buy, renovate, rent and refinance plan. Gives the value the work creates (worth after rehab minus everything put in), what the building is worth after the rehab (from recorded Cook County sales and real flips nearby) and how much cash is kept each month after rent, costs and the new mortgage, with every fact tagged Verified, Estimate or Unverified, the building's size and unit count checked across county and city records, open violations priced, a what-if table and the sales behind the number. Use when the user gives a Chicago address, a Redfin or Zillow link, or a Cook County PIN and asks what it is worth after renovation (ARV), what it will cash flow or net per month, whether it is a good deal, what to offer, or asks for comps, a BRRRR or Section 8 analysis, or help with acquisitions homework on a Chicago multifamily.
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

Then decide, and say which source you used and why:
- If two sources agree against the county (for example the listing and a city permit both say 3 stories), use them: pass `--units N --sf N`. The size stays **Unverified** until someone counts floors or measures.
- If only the listing disagrees with the records, run the check both ways and show both.
- Never average two sizes or pick the one that makes the deal look better. The report prints the deal at each size; show that table.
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
`python3 scripts/deal.py check -h` lists every input. Add `--json` for raw numbers (`check.result`, `check.value_created`, `check.worth_needed_all_cash_back`, `check.unverified`).

### 3. Fix the inputs before trusting the output
The first run uses defaults. Change the ones that matter, then run again:

- **Units and size.** From step 1b: `--units N --sf N`.
- **Rehab level.** `--rehab light|medium|full|gut`, or `--rehab-psf N`, or `--rehab-total N` when there is a contractor bid. Light = paint and floors. Medium = plus kitchens and baths. Full = plus new mechanicals, roof, windows. Gut = everything new behind the walls. Pick from evidence (photos, listing remarks, open violations, year built, vacant or occupied) and say why. A court order, structural violations, fire or a vacant shell mean gut.
- **Open violations.** The check prices each open violation from city permits and adds the total to a per-square-foot rehab. With `--rehab-total` they are listed but not added (a bid should already cover them): check that it does. `--no-violation-costs` leaves them out.
- **Months held.** Default 6, because lenders use the new appraised value only after 6 months of ownership. A full or gut job with a plan-review permit runs 9 to 12 months: `--hold 9` to `--hold 12`.
- **Bedrooms and rent.** `--beds 3,3,2` sets Section 8 rents from HUD's table. `--basis mkt` uses Zillow area rent. `--rents 1900,1900,1500` overrides both with real numbers. If tenants pay heat or electric, the voucher rent to the owner is lower than the table.
- **Property tax.** The check figures today's bill from the assessed value and the bill after the next citywide reassessment from the worth. `--tax-now N` if the user has the real bill; `--tax N` changes the percent of worth.
- **Insurance.** Default is $1 per square foot a year. `--ins N` with a quote.
- **Refinance.** `--ltv`, `--rate`, `--dmin` from the user's lender. `--arv N` if they have their own worth number.

### 4. Read the result like an underwriter
- **Value created.** Is it bigger than the usual miss in the worth number (about 15% of worth)? If not, the deal is thin no matter what the monthly cash says.
- **Worth needed to get all cash back.** How far above the estimate is it? Above the top of the range means the cash stays in.
- **Price vs what investors paid for the comps.** The comps' resale prices were reached by people who bought much lower. If this price is well above theirs, the spread has already been paid to the seller.
- **Monthly cash with cash left in.** Positive monthly cash on a deal that creates no value is cash parked in a building, not a deal that works. The report says so; repeat it.
- Does the income cross-check roughly agree with the comps? If rent supports far less, the comps are probably owner-occupant or luxury sales.
- Did the lender's income test cut the loan?
- Read the what-if table. Lead with the bad cases if they flip the answer.
- Open the 3 to 5 closest sales and check they are truly renovated and similar in size. Comps tagged NEWER BUILDING or SIZE are weaker.
- Read the "Unverified" list at the bottom. Those are the open questions.

### 5. Answer
The first sentence is the check result, copied from the report's "Check result" line: works, thin, or does not work, and why. The second is value created with worth and all in. Then monthly cash and cash left in. After that: how the worth number was built and how accurate the method is, where the building's records disagree, the money table, the what-if table, the biggest risks for this building, and what to verify next. Keep each number's tag (Verified with its source, Estimate, Unverified). Plain words, no jargon the reader has to look up. The layout is in `references/deliverable.md`.

### 6. When the user pushes back on a number
Do not agree and do not defend until you have checked. Every time:
1. **Say what the record shows**, with its source and tag, and what the user says instead.
2. **Look for evidence**: the lookup (county record, permit text, footprint, violations, sale history), the listing, anything the user can show (a bid, a tax bill, a lender quote, photos).
3. **Run the check again with their number** so both of you see what it changes. Report the new check result, value created and monthly cash next to the old ones.
4. **Then answer in one of three ways:**
   - *They are right* (a record or document supports them): say so, name the evidence, switch to their number and re-state the result.
   - *They are wrong* (the records contradict them and they have nothing else): say what the record shows, keep the number, and name the one document that would change it. Stay friendly; do not fold because they ask twice.
   - *They are partly right*: split it. Say which part holds, which does not, and run the check with only the part that holds.
5. A claim with no evidence either way (for example "my contractor can do it for $40 a square foot") is neither right nor wrong: run it as a what-if, tag it Unverified, and show the result beside the default.

The first sentence of the reply is still the check result (the new one if the inputs changed, "the check result does not change" if not).

## Rules
- City of Chicago, 2-4 units only. For 5-6 units the tool borrows 4-unit sales and says so. Outside Chicago, say the data does not cover it.
- First sentence = the check result. Lead with value created, then worth, then monthly cash. Never lead with monthly cash alone.
- Every number carries where it came from. Keep the report's tags: **Verified** (a named public record), **Estimate** (the tool's arithmetic or a sourced default), **Unverified** (typed in, or not in any public record). Never upgrade a tag without new evidence.
- Never agree with a correction, and never reject one, without evidence. Check the records and re-run first (step 6).
- If a fact is not in the records, say "not in the records I can read", say who has it, and show the deal both ways if it matters. Never fill the gap with a guess. Legal unit count, the real tax bill, liens, interior condition, the finish level of the comps and the rent CHA will approve are never in open data.
- The worth number is a starting estimate from public sales, not an appraisal. Always give the range and the tested accuracy the report prints. It runs low on the most expensive resales and high on the cheapest.
- Never invent a rent, rehab cost, rate or price. Use the tool's sourced default and label it, or ask.
- Rehab cost per square foot is the weakest input. Say so every time. Priced violations are floors, not bids.
- Do not round a thin deal up to a good one. If value created is under about 15% of worth, call it thin.
- This is a planning tool, not financial, legal or tax advice.

## Files
- `scripts/deal.py`: the tool. `check`, `lookup`, `run`, `comps`, `areas`.
- `scripts/refresh_data.py`: rebuilds `data/comps.json` from Cook County open data and `data/repair_costs.json` from city permits (about 5 minutes). Run it if the sales window printed in the report is more than two months old.
- `scripts/backtest.py`: tests the worth method on real flips: a held-out test by date, and leave-one-out.
- `scripts/studies.py`: the measurements behind the property-tax and building-size defaults.
- `scripts/build_page.py`: builds the web calculator `docs/index.html`.
- `data/facts.json`: every default with its source. Edit here, not in code.
- `references/method.md`: how every number is calculated and how accurate it is. Read before defending a number.
- `references/chicago-playbook.md`: how buying, rehabbing, renting and refinancing works in Chicago: tax sales, foreclosures, Section 8, lenders, taxes, permits, tenant rules, due-diligence lookups. Read when the question goes beyond the numbers.
- `references/sources.md`: every number, where it came from, and its date.
- `references/deliverable.md`: how to lay out the answer for a boss or investor.
- `CONNECT.md`: free, safe things to connect Claude to that close the "Unverified" gaps (listing photos, tax bills, liens).
- `tests/`: the baseline before the upgrade, the behavior evals and the 100-address run.
- `examples/`: finished reports. `3527-w-jackson/` is the write-up on the homework building, 3527 W Jackson Blvd; `4330-w-wilcox-st.md` is a finished flip with the tool's miss shown.
- `HOMEWORK.md`: the trial-run task this repo was built for, with the steps and the questions to ask.

Web version of the calculator: https://dylaneob.github.io/chicago-deal-check/
