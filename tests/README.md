# Tests

Everything here can be re-run. Python 3.9+, standard library only.

| Folder or file | What it is | Run it |
|---|---|---|
| `baseline/` | The old tool's backtest and its report on 3527 W Jackson Blvd, saved before the upgrade | (saved output) |
| `after/` | The same after the upgrade, plus the saved county and city records for that building and every case in the write-up | (saved output) |
| `run_addresses.py` | Runs the tool on real buildings and logs crashes, missing data, sources that disagree and impossible numbers | `python3 tests/run_addresses.py offline` (every renovated flip, no internet) · `python3 tests/run_addresses.py live 80` (current listings plus 80 flips, full lookup, about 30 minutes) |
| `addresses/` | The listings used (read from Redfin on Dec 10 2026) and the results of both runs | |
| `evals/` | 55 behavior cases for `SKILL.md`: push-back that is right, wrong and partly right, missing facts, and deals with good monthly cash and no value created. See `evals/README.md` | `python3 tests/evals/grade.py` |
| `team_numbers.py` | Checks that a saved team number changes the result, is named in the report, loses to a typed flag, and leaves no trace when cleared | `python3 tests/team_numbers.py` |
| `docs_match_tool.py` | Checks that the figures quoted in `HOMEWORK.md`, `references/teach.md` and the homework write-up are the tool's figures today | `python3 tests/docs_match_tool.py` |
| `more_records.py` | Checks the smaller records (hearing fines, scofflaw list, historic rating, who the tax bill goes to, a side lot or garage on its own parcel number): a fine counted once per case, street type matched, no person's name kept or printed, a failed lookup reported, no number changed | `python3 tests/more_records.py` |
| `terms.py` | Checks seller terms, the sell-it view and the flat private-lender fee against sums done by hand, and that none of them moves a number unless switched on | `python3 tests/terms.py` |
| `leads.py` | Checks the lead list with no internet: only measured reasons earn points, a building that just changed hands earns none unless a lender holds it, addresses match across unit numbers and not across street types, no person's name comes out, a failed record is reported, and the points in the tool are the points the study in `data/studies.json` gives | `python3 tests/leads.py` |
| `team_lists.py` | Checks the wholesaler, lender and contractor lists with no internet: no person's name comes out (a person who lends, a retirement account, a borrower, a contractor under a person's name), a home buyer's mortgage is left out, banks are told from private lenders, a wholesaler is the buyer then the seller, permit contacts are sorted by trade | `python3 tests/team_lists.py` |
| `taxdeeds.py` | Checks the tax-deed list with no internet: no person's name comes out (company, seller, buyer, the saved Clerk file or the call-first file), the call-first rule keeps and drops the right companies, public bodies and land trusts are told apart from companies, one company's spellings are joined and two companies are not, Circuit Court deeds are not counted, a ZIP or type recounts correctly | `python3 tests/taxdeeds.py` |
| `story_note.py` | Checks the story-count note: printed only where the measured lean is 5% or more on 15+ flips, never changes the worth number | `python3 tests/story_note.py` |
| `page_matches_cli.py` (+ `.js`) | Checks that the web calculator and `deal.py` give the same numbers on the page's starting inputs (needs Node; optional) | `python3 tests/page_matches_cli.py` |

The accuracy test of the worth number lives in `scripts/backtest.py` (`python3 scripts/backtest.py`, `--experiments` for every rule tried).
