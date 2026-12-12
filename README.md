# Chicago deal check

**Yana: start with [HOMEWORK.md](HOMEWORK.md).** First pass on Arpan's building, 3527 W Jackson Blvd: [examples/3527-w-jackson](examples/3527-w-jackson/README.md).

A Claude skill, a command-line tool and a web calculator that answer three questions about any 2-4 unit building in Chicago:

1. **Does the work create value?** Worth after rehab minus everything put in. The report opens with this.
2. **What is it worth after the rehab?** From recorded Cook County sales and real flips near the building.
3. **How much do we keep each month?** After rent, vacancy, management, repairs, property tax, insurance, water and the refinance mortgage.

It also shows the sales behind the worth number, a what-if table, the most you could pay and still get all your cash back at the refinance, and what the county and city have on file for the building (sale history, assessed value, zoning, permits, open code violations priced as repair jobs, who the tax bill goes to, City hearing fines, the scofflaw list and the historic rating). It checks the building's size and unit count across the county record, city permits and the city's building footprint, and tags every line Verified, Estimate or Unverified. Every report also shows what is left if the building is sold when the work is done. Add `--carry PCT --carry-years N` and it shows the deal on seller terms, where the seller is paid part of the price at closing and the rest years later. A side lot or garage that sits on its own parcel number next door is flagged.

Built for people learning acquisitions on buy, rehab, rent, refinance deals. No sign-up, no API key.

**Web calculator: https://dylaneob.github.io/chicago-deal-check/**

**Have a copy from before Dec 11, 2026? The skill was upgraded. [How to update](UPDATE.md). What changed and how it was tested: [UPGRADE-REPORT.md](UPGRADE-REPORT.md).**

## Use it with Claude

### Claude app (claude.ai, desktop or phone)
1. Download **[chicago-deal-check.zip](https://github.com/dylaneob/chicago-deal-check/releases/latest/download/chicago-deal-check.zip)**.
2. In Claude, turn on code execution: Settings > Capabilities > Code execution and file creation.
3. Click **Plugins** in the sidebar (or go to claude.ai/plugins), click **Add**, then **Upload plugin**, and pick the ZIP. If your sidebar still says Customize: Customize > Skills > **+** > Create skill > Upload a skill.
4. Start a chat and say something like:
   > Use the Chicago deal check on 4330 W Wilcox St, 60624. Price $140,000. It is a 2-flat with 3 bedrooms in each unit that needs a medium rehab. What is it worth after rehab and what do we keep each month?

The skill carries its sales data with it, so the numbers work without internet. The live county lookup for one address (sale history, violations, permits) needs Claude to reach `datacatalog.cookcountyil.gov` and `data.cityofchicago.org`. If your Claude cannot reach them, give it the unit count and building size from the listing and it uses the offline mode.

### Claude Code
```bash
git clone https://github.com/dylaneob/chicago-deal-check ~/.claude/skills/chicago-deal-check
```
Then ask Claude Code about any Chicago 2-4 flat, or paste a Redfin link with the price.

## Use it without Claude
Python 3.9 or newer. Nothing to install.
```bash
git clone https://github.com/dylaneob/chicago-deal-check
cd chicago-deal-check

# live lookup + full numbers (address, Redfin link, or 14-digit PIN)
python3 scripts/deal.py check "4330 W Wilcox St" 60624 --price 140000 --beds 3,3 --rehab medium

# offline, from what the listing says
python3 scripts/deal.py run --zip 60624 --units 2 --sf 2450 --price 140000 --rehab medium

# sales and flips in an area
python3 scripts/deal.py comps --area "West Garfield Park" --units 2

# rank a list of listings (address | zip | price per line): fast pass on all, full check on the best
python3 scripts/deal.py screen examples/extra-credit/listings-2026-12-10.txt --top 12 --max-price 300000

# which owners in a ZIP have a reason to sell (not listings; about 2 minutes)
python3 scripts/deal.py leads --zip 60624 --top 25

# the companies that take Chicago houses through tax sales and sell them on (who to call; about 2 minutes)
python3 scripts/taxdeeds.py --zip 60624 --since 2025
python3 scripts/taxdeeds.py --call-first --csv call-first.csv   # the ones to call first, and a file for a skip-trace tool

# wholesalers, lenders and contractors on Chicago flips (who to call for deals, money and bids)
python3 scripts/wholesalers.py --zip 60624
python3 scripts/lenders.py
python3 scripts/contractors.py --trade all

# save a number your team gave you; every run uses it from then on and the report names who gave it
python3 scripts/deal.py team set rehab_full 85 --who "Arpan" --note "his GC's average on 2-flats"

# leave weak comps out of the worth number and see it both ways
python3 scripts/deal.py check "3527 W Jackson Blvd" 60624 --price 270000 --drop-comps newer

# every input
python3 scripts/deal.py check -h
```
A full sample report is in [`examples/`](examples/). It is a real finished flip, shown with the tool's miss: the tool said $430,000 and the building resold for $565,000.

## What is inside
| | |
|---|---|
| `HOMEWORK.md` | The trial-run task, the five steps, what to ask and what to expect |
| `SKILL.md` | Instructions Claude follows |
| `scripts/deal.py` | The tool: `check`, `lookup`, `run`, `comps`, `areas`, `screen` (rank many listings), `leads` (which owners might sell), `team` (your team's numbers) |
| `scripts/taxdeeds.py` | The companies that take Chicago property by tax deed and sell it on: how many, how fast, at what price, still active or not |
| `scripts/wholesalers.py` | Companies that bought a Chicago 2-6 flat and sold it again within 90 days: how often, how fast, how much they added |
| `scripts/lenders.py` | Who lent on Chicago flips (County Clerk recordings): private lenders and funds, banks, loan size against the price paid |
| `scripts/contractors.py` | The contractors on City permits for flips that resold, by trade, with what the owner declared the work at |
| `scripts/refresh_data.py` | Rebuilds the sales data from Cook County open data (about 5 minutes) |
| `scripts/backtest.py` | Tests the worth method on real flips: held-out by date, and leave-one-out |
| `scripts/studies.py` | The measurements behind the property-tax and building-size defaults, and how the worth number leans by story count |
| `scripts/build_page.py` | Builds the web calculator |
| `data/comps.json` | 6,000+ recorded sales and 500 flips of Chicago 2-4 flats |
| `data/taxdeeds-clerk.json` | 7,388 tax deeds the County Clerk recorded from 2021 to Nov 2026 (companies and public bodies named; people never) |
| `data/lenders-clerk.json` | The first mortgage on 470 renovated flips, read at the County Clerk Dec 12, 2026 (lenders that are organizations named; people never) |
| `data/facts.json` | Every default (rents, rates, taxes, costs) with its source |
| `data/repair_costs.json` | What common repair jobs cost on City of Chicago permits since 2024 |
| `CONNECT.md` | Free, safe things to connect Claude to (Chrome, a data token) |
| `tests/` | Baseline before the upgrade, behavior evals, the 100-address run |
| `UPGRADE-REPORT.md` | What the December 2026 upgrade changed, measured |
| `references/method.md` | How every number is calculated, and every rule that was tried |
| `references/chicago-playbook.md` | How buying, rehabbing, renting and refinancing works in Chicago |
| `references/sources.md` | Every number, where it came from, and its date |
| `references/deliverable.md` | How to present a deal to a boss or investor |
| `references/teach.md` | How Claude teaches the ten ideas behind the numbers, and runs a mock review |
| `references/roles.md` | What acquisitions, construction, finance, dispositions and management each ask of the numbers |
| `references/deal-sources.md` | Where deals come from in Chicago: the lead list, foreclosure sales, bank-owned sites, the tax sale, who takes and sells tax-deed houses, and what each one really sells |
| `MEETING-NOTES.md` | What the team has taught so far, the numbers still to get, and the buy box |
| `examples/extra-credit/` | A screen of current listings and the strongest alternative to the homework building |
| `docs/index.html` | The web calculator, one self-contained file |

## How accurate is it?
The worth-after-rehab method is scored on real renovated flips it has never seen: the 153 that resold from March 2026 on, each predicted only from sales recorded before it. Typical miss 11.2% (it was 12.9% before the December 2026 upgrade), 63% within 15% and 82% within 25%. It still runs about 22% low on the most expensive quarter of resales and about 7% high on the cheapest: finish level is not in public data, and that is the floor. It is a starting point: the closest 3 to 5 sales and a contractor's price for the rehab decide the rest. `python3 scripts/backtest.py` prints the tables; [`references/method.md`](references/method.md) has every rule that was tried, including the ones that did not help.

## Keep the data fresh
```bash
python3 scripts/refresh_data.py   # pulls the last 24 months of sales from Cook County
python3 scripts/build_page.py     # rebuilds the web calculator
```
Rents, tax rates, water rates and lender terms live in `data/facts.json` with their sources. Update them there when they change (HUD publishes new rents each October; Cook County publishes tax rates each fall).

## Where the data comes from
- Sales, building size, unit count, location: [Cook County Assessor open data](https://datacatalog.cookcountyil.gov/). Buyer and seller names are never downloaded with the sales. The live lookup reads the name the tax bill is mailed to only to tell a person from a company or a bank; a person's name is never kept, saved or printed.
- Building violations, permits, building footprints, zoning, hearing cases and fines, the Building Code Scofflaw List and the historic survey: [City of Chicago data portal](https://data.cityofchicago.org/).
- Voucher rents: HUD Fair Market Rents. Market rents: Zillow Observed Rent Index (Zillow Research).
- Land Bank buildings: Cook County Land Bank Authority public inventory.
- Everything else: see [`references/sources.md`](references/sources.md).

## Limits
City of Chicago only. 2-4 unit buildings (5-6 units borrow 4-unit sales). Recorded sales lag one to two months. Rehab cost per square foot is a placeholder until a contractor prices the job. Lender terms change weekly.

This is a planning tool. It is not an appraisal and not financial, legal or tax advice. Check every number against the real building before money moves.

## License
MIT. See [LICENSE](LICENSE).
