# Updating from the first version

The version on GitHub was replaced on Dec 11, 2026. If your Claude has a copy from before that, do one of these. It takes two minutes.

## Claude app (you uploaded a ZIP)

1. Download the new **[chicago-deal-check.zip](https://github.com/dylaneob/chicago-deal-check/releases/latest/download/chicago-deal-check.zip)**. Same link as before; the file is new.
2. **Keep your own notes first.** If you gave the old version team numbers or meeting notes, open the chat where you did it and ask: "Show me the team numbers and the meeting notes you saved for the deal check." Copy what it shows somewhere safe. If you never did, skip this.
3. In Claude, open Plugins (or Customize > Skills), remove the old "chicago-deal-check", then upload the new ZIP the same way as the first time.
4. Start a new chat. Old chats keep the old version in their memory. If you copied notes in step 2, paste them in and say: "Sort these meeting notes into MEETING-NOTES.md and save any numbers as team numbers."

## Claude Code (the skill is a folder on your computer)

Paste this to Claude Code:

> Update my Chicago deal check skill from https://github.com/dylaneob/chicago-deal-check. Do every step yourself and only stop to ask me if something fails.
>
> 1. The skill is the folder `~/.claude/skills/chicago-deal-check` (if it is somewhere else, find it). If there is no such folder, run `git clone https://github.com/dylaneob/chicago-deal-check ~/.claude/skills/chicago-deal-check` and go to step 4.
> 2. Save my own work first. Make the folder `~/chicago-deal-check-my-notes` (outside the skills folder) and copy `MEETING-NOTES.md` and `data/team.json` into it. Skip a file that does not exist.
> 3. Update the folder. If it is a git clone: run `git stash`, then `git pull`, then `git stash pop` (skip the pop if the stash said there was nothing to save). If the pop reports a conflict in `MEETING-NOTES.md`, keep the new file from GitHub and add back every line I wrote, word for word, from my saved copy. A dated meeting entry goes under "Meeting log". If you are not sure where a line belongs, put it under "Meeting log": never drop one. If the folder is not a git clone, or git fails: move it to `~/chicago-deal-check-old` (outside the skills folder, so two copies never load), clone fresh as in step 1, and put my notes and `data/team.json` back from my saved copies. Then check that `data/team.json` is the same as my saved copy and that all my notes are in `MEETING-NOTES.md`.
> 4. In the skill folder run `python3 tests/more_records.py`, `python3 tests/terms.py`, `python3 tests/leads.py` `python3 tests/taxdeeds.py` and `python3 tests/team_lists.py`. Each should end with "all pass". Never run `deal.py team clear`: that deletes my team numbers.
> 5. Read `SKILL.md`, then "What is new" in `UPDATE.md`. Tell me in five plain lines what is new.

## How to tell which version you have

Ask Claude: "Does the chicago-deal-check skill folder have a file called `UPDATE.md`?" If yes, it is the new one. A new live report also has a line under "The building" about who the tax bill goes to. The newest copy (later on Dec 11, 2026) also has a section called "If it is sold when the work is done, not kept" in every report, and a file `references/roles.md`. The copy from the evening of Dec 11, 2026 also has `references/deal-sources.md`. The copy from Dec 12, 2026 also has `scripts/taxdeeds.py`; the one from that evening also has `scripts/lenders.py`.

## What is new, in plain words

- **The first line of every report is now a check result** ("Works on paper", "Thin as entered" or "Does not work as entered"), and it leads with the value the work creates, not with the worth number.
- **The worth number is a little more accurate** (typical miss 12.9% to 11.2% on resales it had never seen) and it now says when the comps are not like the building: size, story count, already renovated.
- **Screen a list.** Give Claude a list of listings (address, zip, price) and it ranks them and checks the best in full.
- **Who is selling and what is on record:** who the tax bill goes to (a person, a company, a bank), City hearing fines, the scofflaw list, the historic rating.
- **Save what the team teaches you.** When the team gives you their own number (a rehab cost per square foot, a loan term, a vacancy rate), tell Claude and it saves it with `deal.py team set`. Every later check uses it and says where it came from. Notes go in `MEETING-NOTES.md`.
- **Learn it, don't just run it.** Say "teach me this deal" or "quiz me before my review" and Claude walks you through it and plays the reviewer (`HOMEWORK.md`, `references/teach.md`). There is an extra-credit write-up in `examples/extra-credit/`.
- **Other ways to do the same deal** (added later on Dec 11, 2026). Every report now shows what is left if the building is sold when the work is done. Add `--carry PCT --carry-years N` and it shows the deal on seller terms, where the seller is paid part of the price at closing and the rest years later: cash at closing, what is kept each month, what is owed when the later part comes due. `--pts N` adds a private lender's flat fee. All three can be saved as team numbers.
- **A side lot or garage on its own parcel number** is now flagged, because a listing or an auction notice that names one parcel number covers only that one.
- **Which job is asking.** `references/roles.md` says what acquisitions, construction, finance, dispositions and management each ask of the numbers.
- **Find buildings nobody has listed** (added Dec 11, 2026, evening). Ask "find me leads in 60624". Claude reads the county and city records for every 2 to 6 unit building in the ZIP and ranks them by reasons the owner might sell: a vacant-building report, a lender holding it, a tax bill mailed out of state, recent violations. Each reason was tested against real later sales and the result is printed under the list. It also takes a file of parcel numbers. `references/deal-sources.md` explains the auctions and "houses for the back taxes" claims for Chicago.
- **A warning when the worth number is less sure** (added Dec 12, 2026). When the sales within 1 mile and the sales in the community area disagree by 20% or more, the report now says so and shows both numbers. On real flips, the worth number missed by a typical 23% in those cases, against 11.2% otherwise. Section 1 of `references/method.md` has the test.
- **Who to call for houses before they are listed** (added Dec 12, 2026). Ask "who sells tax-deed houses in 60624?". When an owner never pays back the tax debt sold at the county's tax sale, the County Clerk deeds the property to whoever bought the debt, usually a company, and close to half of what those companies take is sold again within a year. `scripts/taxdeeds.py` lists them from the county's own records (6,600+ tax deeds in Chicago): how many each took, how many it sold, how fast, at what price, and whether it is still buying and selling. Companies only: no person's name and no phone numbers. Section 6 of `references/deal-sources.md` explains it, and section 7 the other lead lists the team named.
- **Wholesalers, lenders and contractors** (added Dec 12, 2026, evening). Three more lists from public records, companies only: `scripts/wholesalers.py` (93 companies bought a Chicago 2 to 6 flat and sold it again within 90 days since Jan 2024, 21 of them more than once), `scripts/lenders.py` (who lent on 239 Chicago flips, read at the County Clerk: 61 private lenders and funds, their loan sizes against the price, and 3 loans the seller made) and `scripts/contractors.py` (the contractors named on City permits for 182 flips that resold: 131 general contractors). The tax-deed list on the page also says which companies sell what they take and which keep it. Section 7 of `references/deal-sources.md` explains each. Run `python3 tests/team_lists.py`: it should end with "all pass".
- **Call first** (added Dec 12, 2026, evening). Ask "who should I call first for tax-deed houses?". `python3 scripts/taxdeeds.py --call-first` lists the companies that took at least 5 Chicago properties by tax deed, sold at least half of them again, and are still active in 2025 or 2026, ranked by their sales since 2024. `--csv call-first.csv` writes the file to upload to a skip-trace tool. Section 6 of `references/deal-sources.md` says what it takes to get the person and the phone for each one, what it costs, and the rules for calling.
- **What to connect Claude to** is in `CONNECT.md`.

The numbers for 3527 W Jackson changed with the upgrade. Use the ones in `examples/3527-w-jackson/README.md`, not the ones from the first version.
