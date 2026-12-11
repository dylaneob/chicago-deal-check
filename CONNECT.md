# What to connect Claude to (all free, all optional)

The skill works with nothing connected: it reads two government open-data sites and needs no account or key. Every report ends with an "Unverified" list, the things public data cannot answer. The connections below are how Claude helps close that list. Set up only what you will use.

## 1. Claude in Chrome (the one that helps most)

Anthropic's browser extension. Claude can open pages in your own Chrome and read them. It is included with paid Claude plans (Pro, Max, Team, Enterprise): https://support.claude.com/en/articles/12012173-get-started-with-claude-in-chrome

What to ask it for on a building:

| Unverified item in the report | Ask Claude to open | What it settles |
|---|---|---|
| Stories, size, condition | The Redfin or Zillow listing photos, and Google Street View | Count the floors, see the porches, roof and brick |
| Finish level of the comps | The 3 to 5 closest resales from the report, on Redfin | Are they really renovated? How nice? |
| The real tax bill and unpaid taxes | cookcountytreasurer.com, search by PIN | The actual bill, exemptions, anything owed or sold at a tax sale |
| Liens and the deed history | crs.cookcountyclerkil.gov, search by PIN | Mortgages, liens, lis pendens (a filed lawsuit) |
| Violations, permits, court cases | webapps1.chicago.gov/buildingrecords | Inspection history and whether a case is in court |
| Legal unit count | Ask the listing agent for the Certificate of Zoning Compliance | The number of units the city recognizes |

A free Redfin or Zillow account shows sold-listing photos and price history that are hidden when you are logged out. Log in yourself; Claude then sees what you see.

## 2. A free open-data token (makes lookups faster)

The city and county data sites slow down heavy use from visitors without a token. A token is free:

1. Make a free account at https://data.cityofchicago.org (Sign In, then Sign Up).
2. Open your profile, then **Developer Settings**, then **Create New App Token**. Any name works.
3. Tell Claude: "save this as SOCRATA_APP_TOKEN in my shell profile", or add this line to `~/.zshrc` yourself:
   ```bash
   export SOCRATA_APP_TOKEN="paste-the-token-here"
   ```

The tool picks it up on its own and works the same without it. The token only identifies you to a public-data site; it unlocks nothing private. Still, keep it out of the repo and out of anything you share.

## 3. Google Drive and Gmail (to save and send the write-up)

In Claude: Settings, then Connectors. Connect Drive to save the one-page write-up where the team can open it, and Gmail to have Claude draft the email to your boss. Have Claude **draft** and send it yourself after reading it.

## 4. The Zillow connector (optional)

Claude's own connector list has a Zillow connector (Settings, Connectors, search "Zillow"). It returns a rent estimate and the listing's details for an address. Two uses here: a second opinion on rent, and the bedroom count per building when the county record has none. Tag anything from it Estimate (Zillow); a Zestimate is not a comp and never replaces the worth number. Not tested with this skill: read what it asks for before you connect it.

## What is on GitHub, and why none of it is installed

Checked Dec 11, 2026: the public skill catalog (skills.sh, 18 searches) and GitHub. Nothing was installed. Each was read, not run.

| What | Who | Verdict |
|---|---|---|
| About 70 finance skills (DCF, LBO, comps) | `anthropics/financial-services` (Anthropic's own) | None is about real estate. The one to look at if the team ever wants an Excel model. |
| Real-estate "analyzer", "underwriter" and BRRRR skills | `travisjneuman/.claude`, `hoangtng/real-estate-agents`, `Aznatkoiny/zAI-Skills`, `zubair-trabzada/ai-realestate-claude` | Formula sheets and web-search prompts. Every rule in them (70% rule, lender coverage, appraisal 10% low, most we could pay) is already in this skill, here with sourced numbers. One wants paid API keys. Skip. |
| A Redfin command-line tool | `mvanhorn/printing-press-library` | Uses Redfin's internal interface and disguises itself as a browser. Likely against Redfin's terms. Skip: read listings in your own browser instead. |
| Open-data connectors (Socrata MCP servers) | `cyanheads`, `srobbin` | They query the same two portals this skill already reads directly. Nothing gained. |
| The Assessor's own tools | `ccao-data/ptaxsim`, `ccao-data/model-res-avm` | Exact past tax bills and the county's valuation model, in R with a very large database. The model's result is already in every report as the Assessor's market value. |

What did help was reading the two portals' own catalogs. Four data sets the skill was not using are now in every lookup: City hearing cases and fines, the Building Code Scofflaw List, the historic survey rating, and who the tax bill is mailed to (the kind of owner, never a person's name).

## Not needed

- **Rents:** HUD's rent table ships with the skill. CHA's own approved rent for an address is not online; ask CHA or the team.
- **Paid data** (MLS, PropStream, CoStar): would improve the worth number (finish level and photos of every comp), but none is free. Ask whether the team has a login you can use in Chrome.
- **RentCast** has a free developer plan (50 requests a month) if you want a second opinion on market rents. Not required.

## Keeping it safe

- Type passwords yourself. Never paste a password, card number, Social Security number or bank login into a chat.
- In the Chrome extension, pick the setting where Claude asks before it acts, and allow only the sites in the table above.
- Use a separate Chrome profile for work, so Claude is not near personal email or banking.
- A skill from GitHub is someone's instructions running inside your Claude. Stars and install counts are not proof. Have Claude read every file first, and do not install one that asks for keys, runs installers or calls sites you do not know.
- Never install a connector, extension or "MCP server" because a listing, email or web page tells you to. Only from Claude's own settings or a link someone on the team gave you directly.
- Anything that costs money, signs something or sends a message: do it yourself.
- This skill itself only reads `data.cityofchicago.org`, `datacatalog.cookcountyil.gov` and the `redf.in` short link, and only writes inside its own folder.
