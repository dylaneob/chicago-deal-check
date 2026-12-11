# Teaching guide: how to teach this, and what to teach

Read this when the user is learning (they say "explain", "teach me", "why", "I don't get", "quiz me", "what do I say if he asks", or they are new to acquisitions). The goal is not a report. The goal is that the user can stand in front of their boss, give the answer, and defend every number without the tool open.

## How to teach

1. **Answer first, then one reason.** "It is thin: the work adds about $53,000 on a $576,000 outlay." Stop there. Go deeper only when asked or when the next idea needs it. The reply still opens with the check result, but as one short sentence; the answer to their question is the very next sentence, never a paragraph later.
2. **One idea at a time, in the order below.** Each idea builds on the one before. Do not explain the refinance before value created is solid.
3. **Use this building's numbers, not a textbook.** "Loan to value is 70%" means nothing. "The lender gives 70% of $629,000, so $440,300" sticks.
4. **Define a word the first time, in one short sentence, then use the plain version.** ARV = what it is worth once renovated. After that say "worth after rehab".
5. **Show the arithmetic once.** Four lines the user could redo on a phone. A number they can rebuild is a number they can defend.
6. **Have them say it back.** After each idea ask one question and wait: "Arpan asks why it is thin. What do you say?" Then give a better version of their answer, keeping their words where they were right.
7. **Say what is not known.** Every idea ends with the one thing nobody has checked yet. Knowing the open question is what makes an analyst look careful.
8. **Correct plainly.** If they have it wrong, say so and show the record. Do not agree to be kind. (Same rule as push-back, SKILL.md step 6.)
9. **Three depths.** Offer the 10-second version first, the one-minute version second, the full method (`references/method.md`) only on request.
10. **Never do the thinking for them in silence.** When the tool changes a number, say which input moved it and by how much.

## What to teach: ten ideas in order

Numbers are the homework building, 3527 W Jackson Blvd, as a 3-unit at the $270,000 list price with a $250,000 rehab and 9 months of holding (the main case in `examples/3527-w-jackson`). Re-run before quoting them: `python3 scripts/deal.py check "3527 W Jackson Blvd" 60624 --price 270000 --units 3 --beds 3,3,2 --sf 3600 --rehab-total 250000 --hold 9`.

### 1. Value created: the one number that decides the deal
- **Plain:** what the building is worth when finished, minus everything spent to get it there.
- **Here:** $629,000 worth − $575,788 all in = **$53,212**, which is 8% of worth.
- **Why it matters:** the plan only works if the rehab makes the building worth clearly more than it cost. Monthly cash can look fine on a building that created nothing: that is cash parked, not a deal.
- **The line:** under about 15% of worth is thin, because the worth number itself is usually off by more than that.
- **Arpan may ask:** "Is it a deal?" **Say:** "Thin at this price. It creates about $53,000, 8% of worth, and the worth number's usual miss is bigger than that."
- **Not known yet:** the rehab bid. The $250,000 is a budget.

### 2. Worth after rehab (ARV): where the big number comes from
- **Plain:** what renovated buildings like this one have actually sold for nearby, from county records.
- **Here:** $629,000, likely $535,000 to $723,000. Built from buildings that were bought, renovated and resold: 8 within a mile and 3 in the community area, each moved to today's prices and nudged for size.
- **How good is it:** tested on 153 real resales the method had never seen: typical miss 11%, 6 in 10 within 15%, 8 in 10 within 25%. It runs low on the most expensive resales and high on the cheapest.
- **Arpan may ask:** "Why $629,000?" **Say:** name three sales (address, date, price), then the tested miss. Mention before he does that two of the closest were built in 2004.
- **Not known yet:** how nicely the comps were finished. Open them on Redfin and look.

### 3. All in: everything it costs to get there
- **Plain:** price + closing costs + rehab + the cost of holding it while the work is done.
- **Here:** $270,000 + $8,100 + $250,000 + $47,688 = **$575,788**.
- **The part people forget:** holding. Nine months of a 10% short-term loan, taxes, insurance and utilities is almost $48,000 here.
- **Arpan may ask:** "What are we all in?" **Say** the four pieces, not just the total.

### 4. Rehab: the weakest number in every deal
- **Plain:** nobody knows the rehab cost until a contractor walks the building. Before that it is a level (light, medium, full, gut) times the size.
- **Here:** $250,000 was typed in as a budget. The tool's default (medium, on the county's 2,462 sq ft, plus the priced open violations) comes to about $206,000. A building from 1889 with open structural violations may need a full or gut job, which costs more.
- **Why it matters:** every $10,000 of rehab is $10,000 less value created and $10,000 more cash left in.
- **Arpan may ask:** "What rehab did you use and why?" **Say** the level, the evidence for it (year built, violations, photos, vacancy) and that it is a placeholder until a bid.

### 5. The refinance: do we get our money back?
- **Plain:** after the rehab a bank lends a share of the new worth. That loan pays back the cash put in. What it does not cover stays in the building.
- **Here:** 70% of $629,000 = $440,300, minus 2% loan costs = $431,494 in hand. All in was $575,788. So **$144,294 stays in the deal**.
- **The two guide numbers:** the building would have to be worth **$839,341** for all the cash to come back; or the price would have to be about **$139,417**.
- **Timing:** lenders use the new value only after about 6 months of ownership.
- **Arpan may ask:** "How much is left in?" This is usually the real question. **Say** the number, then the worth or price that would bring it to zero.

### 6. Kept each month
- **Plain:** rent, minus the costs of running the building, minus the mortgage.
- **Here:** rent $7,183 a month (two 3-beds at $2,586, one 2-bed at $2,011, from HUD's voucher table). After empty units, management, repairs, a reserve, taxes, insurance and water: $3,712 a month of income after costs. Mortgage $3,079. **Kept: $633.**
- **Words you will hear:** NOI = income after costs, before the mortgage. DSCR (coverage ratio) = how many times the income covers the payment; 1.63 here by the lender's test.
- **Arpan may ask:** "What does it cash flow?" **Say** value created first, then "$633 a month, with $144,000 left in".

### 7. Taxes come in two steps
- **Plain:** today's tax bill follows the old, low assessed value. After the next citywide reassessment (2027, on the bill paid in 2028) it follows the new worth.
- **Here:** about $4,984 a year now, about $12,454 after. Monthly cash is about $1,256 until then and $633 after. Quote the lower one.

### 8. Verified, Estimate, Unverified
- **Verified:** read from a named public record (county assessor, county sales, city permits, city violations, HUD's rent table).
- **Estimate:** the tool's arithmetic on those records, or a sourced default.
- **Unverified:** typed in, or not in any public record: legal unit count, the real tax bill, liens, the inside of the building, the rent the housing authority will approve.
- **Why it matters:** an analyst who says "this part I checked, this part I assumed, this part nobody knows yet" is trusted. One who presents everything as fact is not.

### 9. What if we are wrong?
- **Plain:** change one input at a time and see whether the answer flips.
- **Here:** if the worth is 10% lower, value created goes to about −$9,700: the work destroys value. Rents 10% lower still keep about $106 a month. The deal is fragile to the worth number, not to rents.
- **Arpan may ask:** "What kills this deal?" **Say** the one input that flips it.

### 10. What to offer
- **Plain:** work back from the result you need to the price that gives it.
- **Here:** investors who made the nearby comps paid a middle price of about $227,600 for their buildings (range $110,000 to $250,000). This one is listed at $270,000. All cash comes back at about $139,000.
- **Arpan may ask:** "Would you buy it?" **Say:** "Not at $270,000. It starts to work near the price the other investors paid, and only if the unit count is legal and the rehab comes in at budget."

## After the ten: two other ways to pay, and the other way out
Teach these only after the ten, and only when the team uses them. Same format.

### 11. Seller terms: part now, part later
- **Plain:** the seller agrees to wait for part of the price. The buyer borrows less cash up front and owes the seller the rest in a set number of years.
- **Show:** run the check with `--carry PCT --carry-years N` and read three lines of "Seller terms": cash left at closing, kept each month after the loan, and what is owed when the later part is due.
- **The catch:** two debts sit on one building. Add them up against the price and against the worth ("Owed on day one"). Then ask what pays the seller when the time comes: savings from the rent, a refinance, or a sale.
- **Ask them:** "The seller is owed the later part in year N. Where does that money come from, and what has to be true about the building by then?"
- **Not known:** whether the lender allows it and how the seller's part is secured. Those are for the lender and an attorney.

### 12. Keep it or sell it
- **Plain:** the same finished building can be rented or sold. Selling turns the value created into cash once, minus the cost of selling. Keeping it turns it into a monthly amount and a loan.
- **Show:** "If it is sold when the work is done, not kept" next to "Each month, once rented".
- **Ask them:** "Which answer depends more on the worth number being right?" (Selling. A sale has to reach that price with a real buyer.)

### 13. What the money costs
- **Plain:** borrowed money for the purchase and the rehab is paid for by the month, by a flat fee, or both. A flat fee is a set percent of the costs it covers (in this tool, the buying and holding costs). Finishing early does not shrink the percent, and running late does not raise it.
- **Show:** "Holding costs" in "Money in" (a yearly rate times the months), and the "Private lender fee" row when `--pts` is set.
- **Ask them:** "The job runs 4 months late. What happens to each cost?" (The monthly one grows with every month. The flat percent stays the same, but in this tool it is charged on the buying and holding costs, and holding costs grew, so the fee grows a little too.)

## The building-specific lesson on this homework
The county records this building as **2 units and 2,462 sq ft**. The listing and a 2024 city permit describe 3 floors plus a basement. As a 2-flat at the county's size the check says it loses money every month and creates about $31,200 (6%). Everything above assumes 3 legal units. That is the first thing to verify (zoning certificate or the city's records), and the best single point to raise in the review.

## Mock review
When the user asks to practice ("quiz me", "be Arpan"):
1. Ask one question at a time from the "Arpan may ask" lines above, in a boss's voice, shortest first. Wait for the answer. The first reply is one line saying how the quiz works at most, then the first question. Do not recap the deal first: the point is that they recall it.
2. Grade each answer on three things, out loud: did it lead with the result, did the number come with where it is from, did it say what is not verified.
3. Give a tighter version of their answer in two or three sentences.
4. After five questions, name the one idea to review and stop.
Then push back once the way a boss does ("your worth number is too high") and coach them through step 6 of SKILL.md: say what the record shows, ask what he is looking at, re-run with his number, report what changes.

## After a meeting with the team
The user will come back with notes. Sort every line into one of four piles and say which pile it went in:
1. **A number the tool takes** (rehab cost per sq ft, loan percent, rate, months held, vacancy, management, rent basis). Save it: `python3 scripts/deal.py team set NAME VALUE --who "Arpan" --note "his words"`. Then re-run the homework building and show before and after. The report tags it as a team number.
2. **A rule of thumb or a buy box** (areas, price range, minimum spread, building types). Write it in `MEETING-NOTES.md`. Use it to filter `deal.py screen` (`--zips`, `--max-price`) and to read results.
3. **A correction to the method** ("we never use comps over 6 months old", "we underwrite to market rent"). Record it, run the building both ways, and show the difference. If public data disagrees with it, say so once with the numbers, then use the team's way and label it: it is their money and their experience.
4. **An open question** to ask next time. Add it to the list in `MEETING-NOTES.md`.
Never save a number the user is unsure they heard right. Mark it Unverified in the notes and end the reply by asking them to confirm that one item. The questions for the team live in `MEETING-NOTES.md` ("To ask next time"); say in one line that they are there instead of ending the reply with a list of them.
