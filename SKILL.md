---
name: chicago-deal-check
description: Underwrite a Chicago 2-4 unit rental building (two-flat, three-flat, four-flat) for a buy, renovate, rent and refinance plan. Gives what the building is worth after the rehab (from recorded Cook County sales and real flips nearby) and how much cash is kept each month after rent, costs and the new mortgage, with a what-if table and the sales behind the number. Use when the user gives a Chicago address, a Redfin or Zillow link, or a Cook County PIN and asks what it is worth after renovation (ARV), what it will cash flow or net per month, whether it is a good deal, what to offer, or asks for comps, a BRRRR or Section 8 analysis, or help with acquisitions homework on a Chicago multifamily.
---

# Chicago deal check

Two answers for any 2-4 unit building in the City of Chicago:

1. **Worth after rehab** (after-repair value).
2. **Kept each month** after rent, running costs and the refinance mortgage.

Everything runs from `scripts/deal.py` (Python 3.9+, standard library only, no API key). Sales data ships in `data/`. A live lookup of the one building needs internet; the rest works offline.

## Steps

### 1. Get the building and the price
You need a street address (or a redfin.com / redf.in link, or a 14-digit PIN) and a purchase price. If the user gave a listing link, read the listing if you can and pull: list price, legal unit count, bedrooms per unit, condition, who pays heat and water, anything about violations, tenants or court orders. If you cannot open it, ask the user for the price and those facts. Never guess the price.

### 2. Run the check
```bash
python3 scripts/deal.py check "4330 W Wilcox St" 60624 --price 140000
python3 scripts/deal.py check "https://www.redfin.com/IL/Chicago/4330-W-Wilcox-St-60624/home/00000000" --price 140000
python3 scripts/deal.py check --pin 16152040320000 --price 140000
```
No internet (for example a chat sandbox)? Use the offline form with facts from the listing:
```bash
python3 scripts/deal.py run --zip 60624 --units 2 --sf 2450 --price 140000
```
`python3 scripts/deal.py check -h` lists every input. Add `--json` for raw numbers.

### 3. Fix the inputs before trusting the output
The first run uses defaults. Change the ones that matter, then run again:

- **Units and size.** The county record can be wrong or out of date. If the listing and the county disagree, say so, pick the legal unit count, and pass `--units N --sf N`.
- **Rehab level.** `--rehab light|medium|full|gut`, or `--rehab-psf N`, or `--rehab-total N` when there is a contractor bid. Light = paint and floors. Medium = plus kitchens and baths. Full = plus new mechanicals, roof, windows. Gut = everything new behind the walls. Pick from evidence (photos, listing remarks, open violations, year built, vacant or occupied) and say why. A court order, structural violations, fire or a vacant shell mean gut.
- **Months held.** Default 6, because lenders use the new appraised value only after 6 months of ownership. A full or gut job with a plan-review permit runs 9 to 12 months: pass `--hold 9` to `--hold 12`.
- **Bedrooms and rent.** `--beds 3,3,2` sets Section 8 rents from HUD's table. `--basis mkt` uses Zillow area rent. `--rents 1900,1900,1500` overrides both with real numbers. If tenants pay heat or electric, the voucher rent to the owner is lower than the table.
- **Refinance.** `--ltv`, `--rate`, `--dmin` from the user's lender. `--arv N` if they have their own worth number.

### 4. Read the result like an underwriter
- Does the income cross-check roughly agree with the comps? If rent supports far less than the comps, the comps are probably owner-occupant or luxury sales.
- Did the lender's income test cut the loan ("cut down by the lender's income test")?
- Is cash left in the deal, and what does that cash earn?
- Look at the "what if we are wrong" table. Lead with the bad cases if they flip the answer.
- Open the 3 to 5 closest sales in the output and check they are truly renovated and similar in size.

### 5. Answer
Lead with the two numbers in one sentence each. Then: how the worth number was built and how accurate the method is, the money table, the what-if table, the biggest risks for this building, and what to verify next. Plain words, no jargon the reader has to look up. State every placeholder as a placeholder. The layout is in `references/deliverable.md`.

## Rules
- City of Chicago, 2-4 units only. For 5-6 units the tool borrows 4-unit sales and says so. Outside Chicago, say the data does not cover it.
- The worth number is a starting estimate from public sales, not an appraisal. Always give the range and the tested accuracy that the report prints.
- Never invent a rent, rehab cost, rate or price. Use the tool's sourced default and label it, or ask.
- Rehab cost per square foot is the weakest input. Say so every time.
- This is a planning tool, not financial, legal or tax advice.

## Files
- `scripts/deal.py`: the tool. `check`, `lookup`, `run`, `comps`, `areas`.
- `scripts/refresh_data.py`: rebuilds `data/comps.json` from Cook County open data (about 5 minutes). Run it if the sales window printed in the report is more than two months old.
- `scripts/backtest.py`: tests the worth method on every real flip in the data.
- `scripts/build_page.py`: builds the web calculator `docs/index.html`.
- `data/facts.json`: every default with its source. Edit here, not in code.
- `references/method.md`: how both numbers are calculated and how accurate they are. Read before defending a number.
- `references/chicago-playbook.md`: how buying, rehabbing, renting and refinancing works in Chicago: tax sales, foreclosures, Section 8, lenders, taxes, permits, tenant rules, due-diligence lookups. Read when the question goes beyond the two numbers.
- `references/sources.md`: every number, where it came from, and its date.
- `references/deliverable.md`: how to lay out the answer for a boss or investor.
- `examples/`: finished reports. `3527-w-jackson/` is the write-up on the homework building, 3527 W Jackson Blvd; `4330-w-wilcox-st.md` is a finished flip with the tool's miss shown.
- `HOMEWORK.md`: the trial-run task this repo was built for, with the steps and the questions to ask.

Web version of the calculator: https://dylaneob.github.io/chicago-deal-check/
