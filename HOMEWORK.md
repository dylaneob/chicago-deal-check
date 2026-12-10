# Yana: start here

This repo is built for your acquisitions trial run with Arpan. It will be deleted when you are done, so download the ZIP if you want to keep it.

## What Arpan asked for

He picked a Chicago multifamily on Redfin, roughly $200,000 to $300,000, and texted you the address. For that building, say:

1. **What it is worth after renovation.**
2. **How much we keep each month after renting it.**

Any tool is allowed. He wants to see **how you think**, not a perfect number. The review is Friday or Saturday. The real due date is next Wednesday, December 16.

Anyone on his team will talk to you. They just cannot give you the answer.

## The five steps

**1. Get the tool.** Fastest: open the calculator at https://dylaneob.github.io/chicago-deal-check/ . Better: give the skill to your Claude (a few clicks, steps in the [README](README.md)), so Claude runs the numbers and looks up the county and city records for you.

**2. Give Claude the building.** Paste this, with your details filled in:

> Use the Chicago deal check skill on [ADDRESS, ZIP]. Redfin link: [LINK]. List price $[PRICE]. The listing says: [units, bedrooms per unit, condition, heat, anything about tenants or violations]. Tell me what it is worth after rehab and what we keep each month. Show me the closest renovated sales, what worries you about this building, and what I should ask the team.

**3. Fix the inputs that move the answer.** The first run uses defaults. Get real ones:

Ask Steven or Griselda (acquisitions):
- What rehab cost per square foot do our GCs actually come in at on a 2-flat: cosmetic, medium, full, gut?
- Do we underwrite rents to the CHA voucher amount or to market? How many bedrooms per unit after rehab?
- What loan-to-value and rate is our lender giving on the refinance today, what minimum DSCR, and how long must we own it before they lend on the new value?
- What vacancy and management numbers does Arpan use, since he manages at cost?
- Do we pay water and heat, or do tenants?

Then tell Claude the answers and have it run again.

**4. Check the sales yourself.** The report lists the closest renovated buildings that resold. Open three to five on Redfin. Are they really renovated? Same size? Same kind of block? If yours is smaller or rougher, pull the worth number down and say why.

**5. Write one page.** Layout is in [`references/deliverable.md`](references/deliverable.md). Answer first, then why, then what could be wrong, then what you would check next. A full worked example on a real listing is in [`examples/3527-w-jackson`](examples/3527-w-jackson/README.md). Copy its shape.

## What Arpan will probably push on

- **Why this worth number?** Name the 3 to 5 sales. Say the method was tested on 468 real flips: typical miss 12%, 6 in 10 within 15%.
- **Taxes after the rehab.** A renovated building gets reassessed higher. The tool already figures tax on the after-rehab worth: 2.08% a year.
- **What if rents are 10% low or the rate is a point higher?** Read him the table in the report under "What if we are wrong?".
- **Do we get our money back at the refinance, or does cash stay in?** This is usually the real answer. Give the price at which all the cash comes back.
- **How long until the refinance?** Lenders use the new value only after 6 months of ownership. A gut job with permits is 9 to 12 months.

## Things worth knowing going in

- The Instagram post Arpan sent (https://www.instagram.com/p/Dfn3rSFkbWB/) says to buy at county tax-deed auctions for about $18,000. That barely exists in Chicago: Cook County sells tax liens, the owner then gets 3 years to pay it off (2.5 years for liens sold before July 2026), and of about 21,400 recorded sales of Chicago 2-6 flats since mid-2022 only 3 are coded as tax deeds. What the county file does show: 146 of the 501 flips started on a special warranty deed (often a bank, fund or developer selling) or at a foreclosure auction, at a middle buy price of $135,500 against $165,800 for the rest. Cheaper, but most flips still start as an ordinary purchase. The calculator page lists all 146 (138 of them renovated). Saying this to Arpan shows you checked his source.
- Arpan said he pays a private lender 9 to 10% while rehabbing. The tool uses 10%.
- The three things that kill these deals: rehab costs more than planned, the unit count is not legal, and cash stays stuck after the refinance. Look for all three.
- Section 8 rent is not automatic. The Chicago Housing Authority must find the rent reasonable against nearby units, and tenant-paid heat lowers what they approve.

## Words you will hear

- **ARV**: after-repair value. What the building is worth once renovated. The first answer.
- **GC**: general contractor. The company that runs the rehab.
- **CHA**: Chicago Housing Authority. It runs Section 8 vouchers in the city and decides the rent it will pay.
- **DSCR**: debt service coverage ratio. Rent divided by the monthly mortgage payment with taxes and insurance. Lenders want 1.0 or more; 1.25 is comfortable. The report calls it the lender coverage ratio.
- **LTV**: loan to value. The loan as a percent of what the building is worth. 70% of $500,000 is a $350,000 loan.
- **Refinance (cash-out)**: after the rehab, a new long-term loan on the higher value pays back the cash put in.
- **Cap rate**: yearly income after costs divided by value. A second way to check the worth number.
- **Tax lien**: a claim for unpaid property taxes. Buying one is not buying the building.
- **Special warranty deed**: a deed where the seller only vouches for its own time as owner. Banks, funds and developers use it.

More depth when you need it: [`references/chicago-playbook.md`](references/chicago-playbook.md) (how buying, rehab, Section 8, taxes and refinancing work in Chicago) and [`references/method.md`](references/method.md) (how both numbers are calculated).
