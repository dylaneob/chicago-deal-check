# Yana: start here

This repo is built for your acquisitions trial run with Arpan. It will be deleted when you are done, so download the ZIP if you want to keep it.

## What Arpan asked for

He picked a Chicago multifamily on Redfin: **3527 W Jackson Blvd, 60624, listed at $270,000** ([Redfin](https://www.redfin.com/IL/Chicago/3527-W-Jackson-Blvd-60624/home/13257457)). For that building, say:

1. **What it is worth after renovation.**
2. **How much we keep each month after renting it.**

Any tool is allowed. He wants to see **how you think**, not a perfect number. The review is Friday or Saturday. The real due date is next Wednesday, December 16.

Anyone on his team will talk to you. They just cannot give you the answer.

## The five steps

**1. Get the tool.** Fastest: open the calculator at https://dylaneob.github.io/chicago-deal-check/ . Better: give the skill to your Claude (a few clicks, steps in the [README](README.md)), so Claude runs the numbers and looks up the county and city records for you.

**2. Give Claude the building.** Paste this, with your details filled in:

> Use the Chicago deal check skill on 3527 W Jackson Blvd, 60624. Redfin link: https://www.redfin.com/IL/Chicago/3527-W-Jackson-Blvd-60624/home/13257457. List price $270,000. The listing says: 3 units (3, 3 and 2 bedrooms), 5 baths, electric heat, full unfinished basement, a court order for code violations, last used as transitional housing. Tell me what it is worth after rehab and what we keep each month. Compare with examples/3527-w-jackson in the skill. Show me the closest renovated sales, what worries you about this building, and what I should ask the team.

**3. Fix the inputs that move the answer.** The first run uses defaults. Get real ones:

Ask Steven or Griselda (acquisitions):
- What rehab cost per square foot do our GCs actually come in at on a 2-flat: cosmetic, medium, full, gut?
- Do we underwrite rents to the CHA voucher amount or to market? How many bedrooms per unit after rehab?
- What loan-to-value and rate is our lender giving on the refinance today, what minimum DSCR, and how long must we own it before they lend on the new value?
- What vacancy and management numbers does Arpan use, since he manages at cost?
- Do we pay water and heat, or do tenants?

Then tell Claude the answers and have it run again.

**4. Check the sales yourself.** The report lists the closest renovated buildings that resold. Open three to five on Redfin. Are they really renovated? Same size? Same kind of block? If yours is smaller or rougher, pull the worth number down and say why.

**5. Write one page.** Layout is in [`references/deliverable.md`](references/deliverable.md). Answer first, then why, then what could be wrong, then what you would check next. A first pass on Arpan's building is already done in [`examples/3527-w-jackson`](examples/3527-w-jackson/README.md): read it, check it, change what you learn, and make it yours.

## Learn it, don't just run it

Arpan wants to see how you think, so you need to be able to say every number without the tool open. Two things to tell your Claude:

> Teach me this deal one idea at a time, using 3527 W Jackson. After each idea, ask me a question and wait for my answer.

> Be Arpan and quiz me on my write-up. One question at a time. Tell me what I missed.

Claude follows [`references/teach.md`](references/teach.md): ten ideas in order (value created, worth after rehab, all in, rehab, the refinance, monthly cash, taxes, what is verified, what-ifs, what to offer), each with this building's numbers and the question Arpan is likely to ask.

## After every meeting

Arpan and the team will keep teaching you their numbers and rules. Paste your notes to Claude and say:

> Sort these meeting notes into MEETING-NOTES.md and save any numbers as team numbers. Then run 3527 W Jackson again and show me before and after.

From then on every check uses his rehab costs, his lender's terms and his rents instead of the public defaults, and the report names who gave each one. [`MEETING-NOTES.md`](MEETING-NOTES.md) has the list of numbers still to get and a place for his buy box.

## The three things that decide this building

- **Does the work create value at this price?** At $270,000 with a $250,000 rehab the building is worth about $629,000 against about $576,000 all in: about $53,000 of value created, 8% of worth. The tool calls that thin, because its own typical miss is 11%. Lead with this, not with the monthly cash.
- **Its real size and unit count.** The county says 2 stories, 2 units, 2,462 sq ft. The listing and the city's 2024 permit say 3 floors plus a basement, and the city's roof outline times 3 floors is about 3,550 sq ft. If it is only a legal 2-flat, the deal does not work at this price.
- **The rehab cost.** At $270,000 all our cash comes back only if the rehab is under about $116,000. At $250,000 of rehab about $144,000 stays in the deal, while the building keeps about $630 a month (about $1,260 until the 2027 reassessment raises the tax bill).

## What Arpan will probably push on

- **Why this worth number?** Name the 3 to 5 sales. Say the method was tested on 153 real flips it had never seen (resold after March 2026): typical miss 11%, 6 in 10 within 15%, and it runs low on the most expensive resales. Two of the closest comps were built in 2004; say so before he does.
- **Taxes after the rehab.** Today's bill follows the old assessed value (about $5,000 a year here). The tool figures the bill after the 2027 citywide reassessment at 1.98% of the after-rehab worth (about $12,500), and shows the monthly cash both ways.
- **What if rents are 10% low or the rate is a point higher?** Read him the table in the report under "What if we are wrong?".
- **Do we get our money back at the refinance, or does cash stay in?** This is usually the real answer. Give the price at which all the cash comes back, and the worth the building would have to appraise at.
- **"Your number is wrong."** Do not agree or argue. Ask what he is looking at, check it against the records, run the tool again with his number, and say what changes. The skill does this for you if you tell Claude what he said.
- **How long until the refinance?** Lenders use the new value only after 6 months of ownership. A gut job with permits is 9 to 12 months.

## Extra credit: "is there something better to buy?"

He did not ask for this. It shows you can use the same thinking on the whole market, and it sets up a good question.

On Dec 10, 2026 all 373 multi-family listings under $400,000 were screened and the 16 best on paper were read one by one. The write-up is [`examples/extra-credit/README.md`](examples/extra-credit/README.md). Three things to take from it:

- **Nothing is a clean pass.** Of the 16 that looked best, 14 have a stated reason in the listing or the city's records that rules them out or weakens the numbers (a gut, open citations, a court order, a building at the back of a lot, a zoning certificate for one unit, already renovated and still not selling). One has no stated reason and fails on monthly cash. One is cheap for condition alone.
- **One is worth a call: 5630 S Indiana Ave, asking $180,000.** At a full rehab the work creates about $146,000 of value (26% of worth). Jackson creates about $53,000 (8%) at its $250,000 budget and loses money at the tool's full-rehab rate. Its weakness is the reverse of Jackson's: two 2-bedroom units do not carry the full loan, so about $180,000 stays in.
- **The question it sets up:** "Do you weigh value created or cash back out more?" His answer is the start of his buy box, and it goes in `MEETING-NOTES.md`.

Say "the strongest on my screen, on public records, before anyone has walked it". Never "the best buy". To run it again on a new day: get the listing lines (address, zip, price) into a file and ask Claude to "screen these listings and verify the top five".

## Things worth knowing going in

- **Who is selling the homework building.** The county mails the tax bill for 3527 W Jackson to a company, an investment fund in Sugar Grove, not to a person at the building. So the seller is likely an investor who already knows what renovated three-flats resell for, which fits the price being 1.2x what investors paid for the comps. The report prints this line for every building (Verified, county mailing file).
- **It is rated Orange in the city's historic survey.** That only matters if anyone talks about tearing it down: a demolition permit is held for up to 90 days of review. Renovation permits are not held.
- **No City hearing cases or fines are on record at the address.** The four open violations have not gone to a hearing that shows in the data. A court case would not show there; ask.
- The Instagram post Arpan sent (https://www.instagram.com/p/Dfn3rSFkbWB/) says to buy at county tax-deed auctions for about $18,000. That barely exists in Chicago: Cook County sells tax liens, the owner then gets 3 years to pay it off (2.5 years for liens sold before July 2026), and of about 21,400 recorded sales of Chicago 2-6 flats since mid-2022 only 3 are coded as tax deeds. What the county file does show: 146 of the 501 flips started on a special warranty deed (often a bank, fund or developer selling) or at a foreclosure auction, at a middle buy price of $135,500 against $165,800 for the rest. Cheaper, but most flips still start as an ordinary purchase. The calculator page lists all 146 (138 of them renovated). Saying this to Arpan shows you checked his source.
- The same post says an AI can watch every government list for you. The tool does not read the sites the post names. What it does now: `deal.py leads --zip 60624` reads five county and city records for every 2 to 6 unit building in a ZIP and ranks the buildings by reasons the owner might sell. The reasons were tested on 25,371 buildings: 7.2% had a recorded sale in the next 23 months, against 28.8% of those with a vacant-building report and 46.6% of those whose tax bill goes to a lender. `references/deal-sources.md` goes through each site the post names and what it really sells in Chicago.
- Arpan said he pays a private lender 9 to 10% while rehabbing. The tool uses 10%.
- The three things that kill these deals: rehab costs more than planned, the unit count is not legal, and cash stays stuck after the refinance. Look for all three.
- The homework is one way to do a deal: buy, renovate, rent, refinance. The same check also shows the building sold when the work is done ("If it is sold"), and bought on seller terms, where the seller is paid part of the price at closing and the rest years later (`--carry PCT --carry-years N`). Ask which of these the team does most. [`references/roles.md`](references/roles.md) says what each job in the company asks of these numbers.
- Section 8 rent is not automatic. The Chicago Housing Authority must find the rent reasonable against nearby units, and tenant-paid heat lowers what they approve.

## Words you will hear

- **ARV**: after-repair value. What the building is worth once renovated. The first answer.
- **GC**: general contractor. The company that runs the rehab.
- **CHA**: Chicago Housing Authority. It runs Section 8 vouchers in the city and decides the rent it will pay.
- **Section 8**: the federal Housing Choice Voucher program. The tenant pays about 30% of income and CHA pays the rest of the rent to the owner.
- **PIN**: the county's 14-digit parcel number. Use it to look up taxes, sales and liens.
- **DSCR**: debt service coverage ratio. Rent divided by the monthly mortgage payment with taxes and insurance. Lenders want 1.0 or more; 1.25 is comfortable. The report calls it the lender coverage ratio.
- **LTV**: loan to value. The loan as a percent of what the building is worth. 70% of $500,000 is a $350,000 loan.
- **Refinance (cash-out)**: after the rehab, a new long-term loan on the higher value pays back the cash put in.
- **Cap rate**: yearly income after costs divided by value. A second way to check the worth number.
- **Tax lien**: a claim for unpaid property taxes. Buying one is not buying the building.
- **Special warranty deed**: a deed where the seller only vouches for its own time as owner. Banks, funds and developers use it.

More depth when you need it: [`references/chicago-playbook.md`](references/chicago-playbook.md) (how buying, rehab, Section 8, taxes and refinancing work in Chicago) and [`references/method.md`](references/method.md) (how both numbers are calculated).
