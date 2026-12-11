# Updating from the first version

The skill was upgraded on Dec 11, 2026. If your Claude still has the version from Dec 9 or 10, do one of these. It takes two minutes.

## Claude app (you uploaded a ZIP)

1. Download the new **[chicago-deal-check.zip](https://github.com/dylaneob/chicago-deal-check/releases/latest/download/chicago-deal-check.zip)**. Same link as before; the file is new.
2. In Claude, open Plugins (or Customize > Skills), remove the old "chicago-deal-check", then upload the new ZIP the same way as the first time.
3. Start a new chat. Old chats keep the old version in their memory.

## Claude Code (the skill is a folder on your computer)

Paste this to Claude Code:

> Update the chicago-deal-check skill. It is a git clone at `~/.claude/skills/chicago-deal-check` (if it is somewhere else, find it). First copy my `MEETING-NOTES.md` and `data/team.json` (if it exists) to a safe place. Then run `git pull` in that folder. If the pull stops because I edited `MEETING-NOTES.md`, keep both: the new file from GitHub, with my own notes pasted back in under the right headings. Put `data/team.json` back. Then run `python3 tests/more_records.py` and tell me it says "all pass". Then read `SKILL.md` again and tell me in five lines what is new.

## How to tell which version you have

Ask Claude: "Does the chicago-deal-check skill folder have a file called `UPDATE.md`?" If yes, it is the new one. A new report also has a line under "The building" that starts "Tax bill (2026) goes to".

## What is new, in plain words

- **The first line of every report is now a check result** (works on paper, thin, or does not work), and it leads with the value the work creates, not with the worth number.
- **The worth number is a little more accurate** (typical miss 12.9% to 11.2% on resales it had never seen) and it now says when the comps are not like the building: size, story count, already renovated.
- **Screen a list.** Give Claude a list of listings (address, zip, price) and it ranks them and checks the best in full.
- **Who is selling and what is on record:** who the tax bill goes to (a person, a company, a bank), City hearing fines, the scofflaw list, the historic rating.
- **Save what the team teaches you.** When the team gives you their own number (a rehab cost, a rent, a loan term), tell Claude and it saves it with `deal.py team set`. Every later check uses it and says where it came from. Notes go in `MEETING-NOTES.md`.
- **Learn it, don't just run it.** Say "teach me this deal" or "quiz me before my review" and Claude walks you through it and plays the reviewer (`HOMEWORK.md`, `references/teach.md`). There is an extra-credit write-up in `examples/extra-credit/`.
- **What to connect Claude to** is in `CONNECT.md`.

The numbers for 3527 W Jackson changed with the upgrade. Use the ones in `examples/3527-w-jackson/README.md`, not the ones from the first version.
