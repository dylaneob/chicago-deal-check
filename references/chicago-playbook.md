# Chicago playbook: buy, rehab, rent, refinance a 2-4 flat

How the business actually works in Chicago, with the numbers that move a deal. Read the section that matches the question.

Researched December 9, 2026. Every source in the list at the end was opened that day. Tags like [S5] point to that list. "NOT VERIFIED" means no opened source confirmed it, so treat it as a question to ask. "(calc)" means arithmetic from sourced inputs. Laws, fees and lender terms change: check the date on anything you rely on.

Contents: 0 Where cheap buildings really come from · 1 Buying costs · 2 Rehab cost · 3 Permits and timeline · 4 Foreclosure buying · 5 Section 8 with the Chicago Housing Authority · 6 Landlord rules that change the money · 7 Property tax · 8 Insurance · 9 Second checks on value · 10 Rules of thumb and the refinance · 11 Free lookups · 12 Questions a sharp analyst asks

## 0. Where cheap buildings really come from

- Cook County's tax sales sell a **lien**, not the building. Investors bid on the right to pay the overdue taxes. [T1]
- The owner of a 1-6 unit residential building then has **3 years** to pay it off (certificates issued on or after July 10, 2026, under Public Act 104-553; 2.5 years before). Vacant land, 7+ unit and commercial property get 1 year. Only if nobody pays can the lien buyer ask a court for a deed. [T2]
- The 2026 law also routes tax deeds through a public auction, with any surplus above the tax debt going back to the former owner. So "buy a house for the back taxes" is not how it works here. [T2]
- The annual sale for tax year 2023 runs December 15-18, 2026, with a re-offer day December 21. The scavenger sale is now optional; the last one ended March 2, 2022. [T1][T3]
- In the county sales file, of about 21,400 recorded sales of Chicago 2-6 flats since June 2022, 3 are coded as tax deeds, 1,720 are special warranty deeds (often a bank, fund or developer selling; the county file does not name the seller) and 253 are foreclosure auction sales. Of 501 flips, 146 started as one of those two (138 of them renovated), at a middle buy price of $135,500 against $165,800 for the other 355. So those channels are cheaper, but most flips start as an ordinary purchase. (calc from `data/comps.json`, December 2026)
- Other real lists: the Cook County Land Bank inventory, The Judicial Sales Corporation and Intercounty Judicial Sales auction calendars, the Sheriff's foreclosure sales, HUD Home Store. Links are in `references/sources.md`.
- Each of those lists, what it really sells, its terms and a weekly routine are in `references/deal-sources.md`. For buildings nobody has listed, `deal.py leads --zip ZIP` ranks every 2 to 6 unit building in a ZIP by reasons the owner might sell.

## 1. Buying costs

- City of Chicago transfer tax: $5.25 per $500 of price. Buyer pays $3.75 (0.75%). Seller pays $1.50, the CTA part (0.30%). [S1][S4]
- Illinois: $0.50 per $500 (0.10%). Cook County: $0.25 per $500 (0.05%). The Clerk lists the seller as the party liable for both. [S2][S3]
- Title company closing fee (Chicago Title metro rate card, effective 2026-01-01): $1,950 up to $150K, $2,050 to $200K, $2,100 to $250K, $2,150 to $300K. Owner's policy: $2,250 up to $200K, $2,350 at $250K, $2,450 at $300K. Lender's policy $595. Closing protection letter $25. Commitment update $175. Wire $60. [S5]
- Recording a deed or a mortgage: $107 each. [S6]
- Who pays the owner's policy and how the closing fee is split on cash deals: NOT VERIFIED (custom, set by contract).
- Buyer attorney: about $500-$750 flat in search results. NOT VERIFIED on an opened page.
- Buyer closing cost % (calc, buyer pays the full closing fee, no owner's policy): $150K cash is about $4,000-$4,200 (2.7%). $300K cash is about $5,300-$5,550 (1.8%). A purchase loan adds about $900-$1,300 plus lender points. Planning number: 2-3% cash, 3-3.5% plus points with a loan.
- Whether city transfer tax is owed on a judicial-sale deed: NOT VERIFIED.

## 2. Rehab cost

Per finished square foot:

| Level | Range | Includes | Source |
|---|---|---|---|
| Cosmetic | $25-$45 | Paint, flooring, hardware, cleanup, minor repairs. Usually no permit. | [S7] Jan 2024 |
| Light / medium | $45-$65 | Cosmetic plus kitchen and bath updates, some doors and trim. Excludes mechanical, electrical, plumbing. | [S7] |
| Full rehab | $70-$100 (poster); $90-$110 (contractor reply, North Side, excludes exterior) | New systems, roof, windows, some reframing. Permits and a general contractor. | [S7] |
| Gut, studs-out | $130-$160 (poster); $100-$200 (contractor guide) | Everything new behind the walls. | [S7][S8] |

- Cross-check (calc from city permit data): 170 plan-based permits issued in 2026 for interior remodel or gut of 2-3 unit buildings. Median reported cost $120,000 per building. Middle half $80,000-$180,000. Found by keyword filter; costs are owner-reported. [S9]
- The tool's defaults sit inside these ranges: light $35, medium $60, full $90, gut $130 per square foot, plus a 10% cushion. They are placeholders until a contractor prices the job.
- The forum ranges are from January 2024. No dated 2025-2026 investor-grade $/sf survey was found.

Big-ticket items. Permit figures are 2026 Express permits, all building types, owner-reported cost (calc) [S9]:

- Roof: permit median $25,000 (lower quartile $14,000). A 2020 forum quote was about $10K for a 1,350 sq ft flat roof tear-off. [S13]
- Boiler: most Chicago replacements $3,000-$7,000. Complex steam jobs can pass $12,000. [S12] Separate furnaces per unit: NOT VERIFIED.
- New electrical service: permit median $5,000 (middle half $2,500-$9,500). Full rewire: NOT VERIFIED.
- Porch: permit median $12,900 (middle half $5,500-$25,000). Permit is not needed only for in-kind replacement of a porch no more than 6 ft above ground with a landing of 50 sq ft or less. If the building has a porch violation, the notice sets the permit. [S14] Design-load and drawing rules: NOT VERIFIED (city page blocked).
- Lead service line: city officials put the average at about $31,000. Chicago has 400,000+ lead lines. [S10] Partial replacement is banned since January 2023. A break or leak must be reported to 311 and the city replaces the line free. The permit-fee waiver does not apply when the work is part of a renovation. Houses and two-flats built before 1986 likely have lead. [S11]
- Masonry (includes tuckpointing): permit median $16,000 (middle half $7,500-$38,240). Per-sq-ft price: NOT VERIFIED.
- Windows and doors: permit median $10,000 (middle half $5,000-$29,933). Per-window price: NOT VERIFIED.

## 3. Permits and timeline

- No permit: painting, tile, carpet, cabinets and countertops without plumbing or electrical connections. Replacing up to 1,000 sq ft of drywall. In buildings up to 4 stories: in-kind windows, doors, siding, boiler, furnace, water heater. [S14]
- Permit needed: new or moved plumbing, electrical or HVAC, wall or structural changes, more than 1,000 sq ft of drywall. [S14]
- Express Permit Program replaced Easy Permit on 2023-11-06. Online. Covers repairs, reroofing, electrical, plumbing, HVAC, masonry, porch repair, nonstructural interior work. [S15]
- Standard Plan Review: any job that needs architect drawings. Zoning approval comes first. [S16]
- Days from application start to permit issue, permits issued in 2026 (calc) [S9]: Express median 3 (90% within 21). Self-certified renovation median 29. Standard Plan Review renovation median 105 (middle half 60-170, one in ten over 280). Includes the applicant's own delays.
- Construction time: NOT VERIFIED.
- Holding time (an estimate, not sourced): permit wait, plus construction, plus about 7 weeks of CHA lease-up [S28], and at least 6 months of ownership before a cash-out refinance on the new value (section 10). Plan 9-12 months for a gut job. In the tool: `--hold 9` to `--hold 12`.

## 4. Foreclosure buying

- Illinois foreclosure is judicial. The owner's redemption period ends at the later of 7 months after service or 3 months after judgment. [S17]
- The court must confirm the sale. It refuses only for bad notice, unconscionable terms, fraud, or "justice was otherwise not done". [S18]
- The buyer gets possession 30 days after the confirmation order. [S19]
- Special 30-day redemption after confirmation applies only when the lender bought the property for less than the redemption amount. [S20]
- Occupants not named in the case: file a supplemental petition within 90 days of confirmation, or a new eviction case. Tenants with a bona fide lease get the rest of the lease or 90 days' written notice. [S19][S21]
- Chicago Keep Chicago Renting Ordinance: the new owner of a foreclosed rental must give notice within 21 days, then offer a new lease or pay $10,600 relocation per qualified tenant. The tenant may refuse the lease and still take the $10,600. [S25]
- The Judicial Sales Corporation: register certified funds. Most sales are 25% down, balance by 2 PM next business day. Some are 10% or 100%. You get a certificate of sale, not a deed. Missing the balance can forfeit the deposit. Confirmation takes "weeks and sometimes months". Evicting occupants is the bidder's job and cost. No title guarantee. [S22]
- A 2026 notice of sale reads: "AS IS", no representation on title, not open for inspection, subject to court confirmation. [S23]
- Sheriff sales: 10% down, balance within 24 hours. [S24]
- Intercounty Judicial Sales: its site shows no bidding terms. A 2023 notice in search results said 10% down, balance in 24 hours, no refunds, no inspection. NOT VERIFIED on an opened page.
- Bank-owned (REO): inspection allowed, still sold as-is, special warranty deed (the bank warrants only its own ownership period), normal title search and closing, slower negotiation. [S26]

### The three stages, and where a buyer can step in
How working investors describe it. The legal rules are the sourced bullets above; this is the order of events, not legal advice.

1. **Before the auction.** People say "in foreclosure". It is really before foreclosure. After missed payments the lender files its lawsuit and records a notice against the building (a lis pendens). That filing is public, so it is when investors first hear of it and the owner starts getting letters, calls and knocks. Until the auction the owner can catch up, agree new terms with the lender, or sell. If more is owed than the building is worth, a sale needs the lender to accept less (a short sale), which is slow because the lender has to be shown both the value and that the owner cannot pay the gap. A buyer deals with the owner here. It costs the least to try, the owner can still be dealt with directly, and the building can be seen inside and bought with normal title work.
2. **The auction.** The lender opens the bidding at about what it is owed and others bid up from there. It is cash, fast, usually with no look inside, and the buyer takes the title as it is. Two things a public record can catch first. One: look up the parcel number in the notice. A parcel can be a garage, a side lot or a condo parking space, and the building can sit on a second parcel that is not in the notice (the lookup prints a second parcel when the same tax-bill name and mailing address also hold land or a garage on the block: see `references/method.md` section 1e). Two: other debts and liens, which a title company's search finds before the sale. Go to one auction and only watch before bidding at any.
3. **After the auction.** If nobody outbids the lender, the lender owns it (bank-owned, REO) and sells through an agent, an online auction or its own offer system. It is slower and as-is, but it can be inspected and the title work is normal.

Guessing the opening bid before it is published: the mortgage's date and amount are public (Clerk recordings). Work out what is left on a 30-year loan from that date at a rate typical for that year, then add the missed payments, often about a year of them, and costs. It is a guess. The lender's real number is in the notice of sale.

### Seller terms: part of the price now, part later
A seller who owns a building free and clear, or nearly, can agree to be paid part of the price at closing and the rest years later, with or without interest. The buyer then needs less cash, or none, and owes two debts: the loan taken at closing and the later part to the seller. `deal.py check ... --carry PCT --carry-years N` shows the cash at closing, what is kept each month, what is owed when the later part comes due and the worth it would take to refinance it. The record shows who could say yes: a person, a trust or an estate that has owned a long time, not a lender and rarely an investor. Three things are outside any record and decide whether it is sound: whether the first lender allows a second debt behind its loan, how the later part is secured, and what pays it when it is due. An attorney writes the terms. Paired with a bank loan (the Morby Method, named for Pace Morby: an institutional first loan plus a seller-held second for the down payment): investors on one forum thread report that some DSCR lenders allow a seller-held second behind their loan and some do not, that those that do often still want 5 to 10% of the buyer's own money, and replies put the combined limit at about 80 to 90% of value ([BiggerPockets, Oct 2026](https://www.biggerpockets.com/posts/7279555); forum reports, not a lender's written rule). Get the lender's answer in writing before the offer.

## 5. Section 8 with CHA (owner side)

- Steps: briefing, market the unit, Request for Tenancy Approval (RTA) packet, owner screening, rent offer, inspection, lease and HAP contract, payment. [S27]
- CHA's estimate is about 7 weeks from RTA to signed contract. [S28] The rent offer typically comes within 5 days of owner screening. Inspection scheduling starts about 5 days after you accept. [S27]
- No payment until the HAP contract is signed. CHA back-pays at most 60 days. [S27]
- Inspection standard: CHA's own HQS-based standards (HUD form 52580). Some NSPIRE items apply since 2026-04-01 (smoke and CO alarms, tub and shower parts, walls, security). Full NSPIRE starts February 2027. [S27][S29]
- Initial inspection: fail once and you have 14 days to fix. Fail twice and the RTA is cancelled. Regular inspections every two years, yearly with a child under 6. [S27][S29]
- Top fail items: dead lights and miswired outlets, peeling paint in pre-1978 units with a child under 6, missing smoke or CO alarms, broken windows, exposed wiring, bad door locks, sharp edges, flue gaps or gas off, pests, holes over a quarter inch. [S29]
- Rent reasonableness: unassisted comparable units within 1 mile, leased within one year. [S28] CHA can offer less than you ask.
- Payment standards: 90-110% of HUD Fair Market Rent. [S27] Mobility Areas: up to 150%, still capped by rent reasonableness. CHA does not use Small Area FMRs. [S30] An owner who leases in a Mobility Area gets a one-time payment equal to one month's contract rent. [S27]
- Utility allowance: asking rent plus the allowance for tenant-paid utilities is tested against the payment standard. In CHA's example a $1,500 unit works with an $87 allowance and fails with $300. [S27] Tenant-paid heat lowers the rent CHA will approve.
- Rent increases: at most once a year, never mid-lease. Ask 60 days ahead (tenant under 3 years) or 120 days (over 3 years). The request triggers a new rent study and rent can go down. [S27]
- Source of income: protected under the Illinois Human Rights Act since January 2023. Vouchers are covered. "No Section 8" ads are illegal. An income minimum may count only the tenant's share. [S32] Chicago and Cook County ordinances: NOT VERIFIED here.
- HUD's FY2027 Fair Market Rents for the Chicago metro, in effect October 1, 2026: studio $1,678, 1-bed $1,780, 2-bed $2,011, 3-bed $2,586, 4-bed $2,954. [T4] So 90-110% is $1,810-$2,212 for a 2-bed and $2,327-$2,845 for a 3-bed (calc).
- CHA's own dollar table by bedroom: NOT VERIFIED (not posted on the pages opened). Ask CHA or a landlord who leased this year.

## 6. Landlord rules that change the money

- Chicago RLTO covers most rentals. Exempt: owner-occupied buildings of 6 units or fewer. [S34]
- Security deposit: receipt, separate insured interest-bearing Illinois account, name the bank within 14 days, yearly interest, itemized damages within 30 days, refund within 45 days. A violation costs two times the deposit plus interest. [S27]
- Late fee cap: $10 a month on the first $500 of rent plus 5% of the rest. [S27]
- Non-payment: 5-day notice. The tenant can pay in full and stay, once, before an order. [S27]
- Cook County RTLO (since 2021-06-01) covers suburban Cook: late fee $10 on the first $1,000 plus 5% above, deposit cap 1.5 months, refund in 30 days. [S35]
- Eviction: the clerk's fee schedule (dated 2019-07-16, may be stale) shows $287 for possession only and $379 for a joint action up to $15,000. [S40] After the first hearing the case is usually continued 28 days. [S37] Trial is normally 14-30 days after mediation ends; mid-2026 it was 6-7 weeks. [S38] Sheriff filing fee $60.50. [S36] Total time is "a few weeks to many months". [S39] Typical total months, attorney cost and sheriff wait: NOT VERIFIED.
- Lead paint: for pre-1978 housing give the EPA pamphlet and disclose known hazards before a lease or sale. Buyers get 10 days to inspect. Foreclosure sales are exempt from the disclosure rule, so auction buyers get no lead history. [S41] Renovation must follow lead-safe practices and may need a city filing. [S14]
- Pilsen and 606 areas: demolition surcharge of $20,000 per unit, $60,000 per building minimum, through 2029-12-31. [S42]
- Northwest Side tenant right of first refusal: covers rentals between Addison, the river and Western, Division and Hirsch, Kostner and Pulaski. Enforcement set for 2025-03-01. Sunset 2029-12-31. [S42][S43] Notice periods by building size: NOT VERIFIED.
- Woodlawn right of first refusal applies only to buildings with 10 or more units. [S44]

## 7. Property tax

- Triennial cycle. Chicago was reassessed for tax year 2024. Next is tax year 2027, paid in 2028. [S46][S50]
- Between cycles a Chicago property is reassessed only for division work, permit applications or special circumstances. A rehab permit can do it. [S45]
- Formula: market value x 10% x state equalizer x local rate, minus exemptions. [S47] Equalizer: 3.0355 (2024), 3.0300 (2025). [S49][S50] Chicago composite rate: 6.853% for tax year 2025 (Clerk's 2025 tax rate report: https://www.cookcountyclerkil.gov/sites/default/files/pdfs/2025-tax-rate-report_2.pdf). For an investor with no exemptions that is 10% x 3.03 x 6.853% = 2.08% of market value a year (calc). A single PIN can differ a little: read the real bill.
- 2024 reassessment: Chicago assessments rose 10.2%. Average residential bills rose 10-16% by region. [S49] In 2025 Chicago rates rose about 3.5%. [S50]
- Bills are paid a year behind. First installment is due early March and is exactly 55% of last year's total. The second carries every change. [S47] Second installment dates: 2025-12-15 for tax year 2024, 2026-10-01 for tax year 2025. [S49][S50]
- Why a rehabbed building jumps: the permit triggers a new value, the prior owner's exemptions drop off (a homeowner exemption can be worth up to 10,000 of taxable value), and the 2027 reassessment follows. [S45][S49] The jump lands on a second installment, often after the refinance.
- Appeal: about 30 days after the notice, first at the Assessor, then the Board of Review. [S45][S48]

## 8. Insurance

- No dated dataset for DP-3 on Chicago 2-4 flats was found.
- Reported real bills, North Side, 2024-2025: 4-flats $3,347 to $4,809. A non-owner-occupied 3-flat $7,872 to $8,092. A 6-flat $5,336. Increases of 11-58% in a year. [S51]
- Illinois statewide: median $1,422 (undated) [S52]; $2,262 modeled 2026 estimate [S53]. Illinois duplex: property $1,450-$3,600, bundled $1,900-$4,500. [S54] A 2017 agent rule was $0.40-$0.50 per $100 of building value. [S55]
- Planning range (a judgment from the figures above): $2,500-$5,000 a year. Get two quotes.
- Builder's risk during rehab: 1-5% of project cost. [S65] Vacant-building policy price: NOT VERIFIED.

## 9. Second checks on value

- Appraisers use Form 1025 for 2-4 units. [S57] The income approach is required, but an appraisal cannot rest on it alone. The report must show comparable rents and sales and the gross rent multiplier math. [S56]
- So after-repair value comes from closed sales of similar renovated 2-4 flats. Gross rent multiplier (price / yearly rent) is the cross-check.
- Cap rates for 3-4 unit buildings by community area, 12 months to February 2021, net income assumed at 50% of rent [S58]: North Side about 4.0-4.9% (Lake View 4.15, Logan Square 4.19, Rogers Park 4.90). South and West Side about 5.5-9% (South Shore 5.88, Austin 6.03, Chatham 6.61, Roseland 7.62, Englewood 8.98, West Garfield Park 9.11).
- Implied multiplier (calc, 0.5 / cap rate): about 12 at 4.2%, 8.3 at 6%, 5.6 at 9%. This is 2021 data. Current multipliers: NOT VERIFIED. Build them from three or more recent rented sales.
- Larger apartment buildings averaged about a 6.0% cap rate and $239,500 a unit in the first half of 2026. Different asset class. [S59]
- The lender checked orders a desk review on 2-4 units and uses the lower value if a model value differs by more than 10%. [S60]

## 10. Rules of thumb and the refinance

- 70% rule: max offer = 70% of after-repair value minus repairs. Built for flippers. It breaks if either estimate is wrong, and the percentage moves by market and price point. [S62]
- 1% rule: monthly rent at least 1% of price. A screen only. It ignores taxes, insurance and financing. [S63]
- 50% rule: about half of rent goes to operating costs, including taxes and insurance, before the mortgage. Posters say use real expenses instead. [S63]
- DSCR (debt service coverage ratio): gross rent / monthly principal, interest, taxes, insurance and dues. Lenders call 1.25 healthy and lend 70-75% of value. [S61]
- Published cash-out terms for a 2-4 unit investment property in Illinois [T5]:

| Lender program | Max loan to value | Min DSCR | Min loan | Min score | When the new appraised value counts |
|---|---|---|---|---|---|
| Homebridge DSCR Plus (Oct 2026) | 75% | 1.00 | $125,000 | 700 | After 6 months of ownership. No cash-out before that. |
| Plaza DSCR Investor Solutions 2 (Jan 2026) | 70% | 1.00 | $100,000 | 680 | After 6 months. Before: lesser of appraisal or price plus documented improvements. No first-time investors on cash-out. |
| Easy Street EasyRent (Aug 2025) | 75% | none | $100,000 | 640 | 0-3 months: loan capped at cost. 3-6 months: 70%. 6+ months: appraised value. |

- Not every lender takes Illinois 2-4 units: eLEND's DSCR matrix (Oct 2026) excludes them. [T5]
- **Seasoning is the rule that changes the plan.** The refinance on the new value cannot happen before month 6, so holding costs run at least that long.
- Rates, December 2026: par for a clean purchase file about 7.125-7.25%; advertised "from" rates 6.375-7.125%; Freddie Mac 30-year 7.21%. A 2-4 unit cash-out prices above par. No published average exists; get a quote. [T6]
- Cash-on-cash: yearly cash flow after debt / cash left in the deal. Standard definition, not sourced.
- "All money back out" (calc): 70-75% x after-repair value must cover purchase, buying costs, rehab, holding and refinance costs. Rent must also cover the new payment at 1.00 or better. The tool prints the highest price that still does this. Example: value $300K gives a $225K loan. At an assumed 7.5% for 30 years, principal and interest is about $1,573. Add real taxes and insurance for the rent needed. The rate is an assumption.
- Loan size limit: a building worth under about $167K cannot reach a $125K minimum loan at 75%. (calc) [T5]

## 11. Free lookups

- Assessor (value, class, characteristics, appeals): https://www.cookcountyassessoril.gov/address-search
- Treasurer (bills, unpaid taxes by PIN): https://www.cookcountytreasurer.com/setsearchparameters.aspx
- Property Tax Portal (tax history, exemptions, deeds and liens in one place): https://www.cookcountypropertyinfo.com/
- Clerk recordings (deeds, mortgages, liens, lis pendens): https://crs.cookcountyclerkil.gov/Search
- Clerk delinquent and sold taxes: https://taxdelinquent.cookcountyclerkil.gov/ (returned a server error on 2026-12-09)
- City building permit and inspection records by address: https://webapps1.chicago.gov/buildingrecords/
- Building violations data, 2006 to now: https://data.cityofchicago.org/Buildings/Building-Violations/22u3-xenr
- Building permits data, 2006 to now: https://data.cityofchicago.org/Buildings/Building-Permits/ydr8-5enu
- Building Code Scofflaw List: https://data.cityofchicago.org/Buildings/Building-Code-Scofflaw-List/crg5-4zyp
- Zoning map (legal unit count): https://gisapps.chicago.gov/ZoningMapWeb/
- 311 requests: https://311.chicago.gov/
- CHA Mobility Area map: https://www.thecha.org/mobility
- FEMA flood maps: https://msc.fema.gov/portal/search
- Lead service line lookup: https://sli.chicagowaterquality.org/
- Foreclosure sale lists: https://www.tjsc.com/Sales/UpcomingSales and https://intercountyjudicialsales.com/sales
- Court case search: https://casesearch.cookcountyclerkofcourt.org/ (not confirmed: the site blocked an automated check)

## 12. Questions a sharp analyst asks

1. What are three closed sales of renovated 2-4 flats within half a mile in the last 6 months, and were they rented?
2. Is the unit count legal under zoning and city records, or is there an illegal basement or attic unit?
3. Are there open violations, a court case, a vacant-building registration or a scofflaw listing?
4. What do the last two tax bills show, which exemptions were on them, and what will the bill be after a permit and 2027?
5. Are there unpaid or sold taxes, water debt or other liens? Who clears them?
6. Is anyone living there? On what lease? Does the $10,600-per-tenant relocation rule apply?
7. Is this an auction? What is the deposit, has the redemption period ended, and how long will confirmation take?
8. Is the water service line lead, and will the scope force a full replacement?
9. Who pays heat? One boiler or separate systems? What does that do to the CHA rent offer?
10. Is the rent a CHA rent offer, a payment standard, or a guess? Is the address in a Mobility Area?
11. Which permit path does the scope need, and is the timeline built on a 3-day or a 105-day permit?
12. What are roof, porch, masonry, electrical service and foundation conditions, with photos or bids?
13. Is the insurance number a real quote for a non-owner-occupied building, vacant during rehab?
14. Does the refinance work at 75% of a conservative value, 1.00+ coverage, the 6-month wait and the loan minimum?
15. Is the address inside the 606, Pilsen or Northwest Side zones?

## Not verified (summary)

Buyer attorney fee. Who pays the owner's title policy. Transfer tax on judicial deeds. Intercounty sale terms. Construction duration. Per-unit prices for windows, tuckpointing, rewiring, furnaces. Porch design rules. CHA's dollar payment standards. An average DSCR loan rate. Chicago and Cook source-of-income ordinances. Total eviction time and cost. Northwest Side notice periods. Vacant-building insurance price. Current 2-4 flat rent multipliers. HUD's February 2027 NSPIRE date was confirmed on CHA's page only, not on the Federal Register.

## Sources (all opened 2026-12-09)

- S1 City of Chicago, Real Property Transfer Tax (undated): https://www.chicago.gov/city/en/depts/fin/supp_info/revenue/tax_list/real_property_transfertax.html
- S2 Cook County Clerk, Transfer Fees (undated): https://www.cookcountyclerkil.gov/recordings/transfer-fees
- S3 35 ILCS 200/31-10: https://www.ilga.gov/Documents/legislation/ilcs/documents/003502000K31-10.htm
- S4 Cook County Clerk, Transfer Tax by Municipality (updated October 2025): https://cookcountyclerkil.gov/publication/transfer-tax-municipality
- S5 Chicago Title, residential rate card, metro counties (effective 2026-01-01): https://www.cmetro.ctic.com/CTRSCMetro/media/publications/2026-RATE-CARD-(METRO)-FINAL.pdf
- S6 Cook County Clerk, Recording Fees (undated): https://www.cookcountyclerkil.gov/recordings/recording-fees
- S7 BiggerPockets forum, rehab cost per sq ft by scope, Chicago (2024-01-07): https://www.biggerpockets.com/forums/24/topics/1162944-2023-2024-rehab-cost-price-per-square-foot-by-scope-size-of-project
- S8 Block Renovation, Chicago renovation costs (published 2025-03-19, modified 2026-05-22): https://www.blockrenovation.com/guides/the-ultimate-guide-to-home-renovation-costs-in-chicago-2026
- S9 City of Chicago open data, Building Permits (queried 2026-12-09): https://data.cityofchicago.org/Buildings/Building-Permits/ydr8-5enu (API: https://data.cityofchicago.org/resource/ydr8-5enu.json)
- S10 WBEZ, lead pipe replacement cost (2026-06-30): https://www.wbez.org/environment/2026/06/30/chicago-has-most-lead-pipes-why-is-it-so-expensive-to-replace-them
- S11 City of Chicago, Lead Service Line Replacement (undated): https://www.leadsafechicago.org/lead-service-line-replacement
- S12 Chicago HVAC contractor boiler cost guide (updated 2026): https://brownshvac.net/?p=3675
- S13 BiggerPockets forum, Chicago flat roof cost (2020-05-19): https://www.biggerpockets.com/forums/556/topics/836131-cost-to-replace-a-flat-roof-in-chicago-about-1350sqft
- S14 City of Chicago, work that does not require a building permit, full list (undated): https://www.chicago.gov/city/en/sites/guide-to-building-permits/home/help/faq/DOB/bldg-permit-not-required/all.html
- S15 City of Chicago, Express Permit Program (undated): https://www.chicago.gov/city/en/depts/bldgs/provdrs/permits/svcs/express-permits.html
- S16 City of Chicago, Standard Plan Review (undated): https://www.chicago.gov/city/en/depts/bldgs/provdrs/permits/svcs/SPR-permits.html
- S17 735 ILCS 5/15-1603: https://www.ilga.gov/Documents/legislation/ilcs/documents/073500050K15-1603.htm
- S18 735 ILCS 5/15-1508: https://www.ilga.gov/Documents/legislation/ilcs/documents/073500050K15-1508.htm
- S19 735 ILCS 5/15-1701: https://www.ilga.gov/Documents/legislation/ilcs/documents/073500050K15-1701.htm
- S20 735 ILCS 5/15-1604: https://www.ilga.gov/Documents/legislation/ilcs/documents/073500050K15-1604.htm
- S21 735 ILCS 5/9-207.5: https://www.ilga.gov/Documents/legislation/ilcs/documents/073500050K9-207.5.htm
- S22 The Judicial Sales Corporation, FAQ (undated, site copyright 2026): https://www.tjsc.com/About/FAQ
- S23 Published notice of sale, The Judicial Sales Corporation (April-May 2026): https://www.noticeregistry.com/illinois/notice/foreclosure-chicago-3160019
- S24 Cook County Sheriff, foreclosure property sale FAQ (undated): https://www.cookcountysheriff.org/departments/courts/civil-services/foreclosure-property-sale/
- S25 City of Chicago, Keep Chicago Renting (undated): https://www.chicago.gov/city/en/depts/doh/provdrs/renters/svcs/keep-chicago-renting.html
- S26 Deeds.com, REO deed transfer (2026-10-07): https://www.deeds.com/articles/want-to-buy-a-bank-owned-home-behind-the-scenes-in-an-reo-deed-transfer/
- S27 CHA, HCV Property Owner Guidebook (June 2025), includes the city's RLTO summary: https://www.thecha.org/sites/default/files/2025-05/Property-Owner-Guidebook-05.25_HCV.pdf
- S28 CHA, HCV Participant Pocket Guide (June 2025): https://www.thecha.org/sites/default/files/2025-06/Participant-Pocket-Guide-05.25_HCV.pdf
- S29 CHA, Inspections for Property Owners (undated, cites April 2026 and February 2027): https://www.thecha.org/print/pdf/node/14
- S30 CHA, FY2026 HCV Administrative Plan (October 2025): https://www.thecha.org/sites/default/files/2025-10/2026AdministrativePlan_10.25_BoardApprovedPolicies_0.pdf
- S32 Illinois Department of Human Rights, source of income FAQ (undated): https://dhr.illinois.gov/about-us/idhr-faqs/know-your-rights-faqs/faq-sourceincome.html
- S33 CHA, Mobility Counseling Program (undated): https://www.thecha.org/mobility
- S34 City of Chicago, Residential Landlord and Tenant Ordinance (summary effective 2024-05-01): https://www.chicago.gov/city/en/depts/doh/provdrs/landlords/svcs/residential-landlord-and-tenant-ordinance.html
- S35 Cook County, Residential Tenant Landlord Ordinance (undated): https://www.cookcountyil.gov/rtlo
- S36 Cook County Sheriff, plaintiff's guide to eviction (undated): https://www.cookcountysheriff.org/how-do-i/evictions-guide-plaintiffs-guide-to-eviction-procedure/
- S37 Injustice Watch, how eviction works in Cook County (2022): https://www.injusticewatch.org/civil-courts/housing/2022/explainer-how-eviction-works-in-cook-county/
- S38 Chicago landlord law firm note on trial delays (2026-06-26): https://www.ksnlaw.com/?p=14686
- S39 Illinois Legal Aid Online, how eviction cases work (undated): https://www.illinoislegalaid.org/legal-information/how-eviction-cases-work
- S40 Clerk of the Circuit Court of Cook County, fee schedule CCG-0603 (2019-07-16): https://www.cookcountyclerkofcourt.org/sites/g/files/ywwepo221/files/document/file/2022-04/CCG0603.pdf
- S41 US EPA, real estate disclosures about lead (undated): https://www.epa.gov/lead/real-estate-disclosures-about-potential-lead-hazards
- S42 City of Chicago, Northwest Side Preservation Ordinance (undated): https://www.chicago.gov/city/en/depts/doh/provdrs/developers/svcs/NWSPreservation.html
- S43 DLA Piper, Chicago tenant opportunity to purchase program (2024-12-04): https://www.dlapiper.com/en-us/insights/publications/2024/12/chicago-establishes-tenant-opportunity-to-purchase-program-on-northwest-side
- S44 City of Chicago, Woodlawn Housing Preservation Ordinance (undated): https://www.chicago.gov/city/en/depts/doh/supp_info/woodlawn-housing-ordinance.html
- S45 Cook County Assessor, Assessment and Appeal Calendar (updated 2026-12-09): https://www.cookcountyassessoril.gov/assessment-calendar-and-deadlines
- S46 Cook County Assessor, property tax system (undated): https://www.cookcountyassessoril.gov/cook-county-property-tax-system
- S47 Cook County Assessor, assessment notice and tax bill (undated, older examples): https://www.cookcountyassessoril.gov/your-assessment-notice-and-tax-bill
- S48 Cook County Assessor, appeals (undated): https://www.cookcountyassessoril.gov/appeals
- S49 Cook County Clerk, 2024 tax rates released (2025-12-05): https://www.cookcountyclerkil.gov/news/2024-cook-county-tax-rates-released
- S50 Cook County Clerk, 2025 tax rates released (2026-09-23): https://www.cookcountyclerkil.gov/news/2025-cook-county-tax-rates-released
- S51 InsuranceNewsNet, rising insurance costs in Chicago (2024-12-26): https://insurancenewsnet.com/oarticle/wave-of-rising-insurance-costs-swamp-chicago-homeowners
- S52 Steadily, landlord insurance in Illinois (undated): https://www.steadily.com/rental-property-insurance/illinois
- S53 RentalRealEstate, landlord insurance cost (July 2026): https://rentalrealestate.com/data/landlord-insurance-cost/
- S54 Illinois insurance agency, duplex insurance cost (2026-05-14): https://www.wexfordins.com/post/how-much-does-duplex-property-insurance-cost-in-illinois
- S55 BiggerPockets forum, Chicago landlord insurance (May 2017): https://www.biggerpockets.com/forums/52/topics/443030-chicago---landlord-property-insurance
- S56 Fannie Mae Selling Guide B4-1.3-10 (2025-06-04): https://selling-guide.fanniemae.com/sel/b4-1.3-10/cost-and-income-approach-value
- S57 Fannie Mae Selling Guide B4-1.2-01: https://selling-guide.fanniemae.com/sel/b4-1.2-01/appraisal-report-forms-and-exhibits
- S58 BiggerPockets forum, Chicago cap rates for 3-4 units (2021-02-25): https://www.biggerpockets.com/forums/12/topics/929618-chicago-cap-rates-for-3-to-4-unit-properties
- S59 Northmarq, Chicago multifamily Q2 2026: https://www.northmarq.com/sites/default/files/docs/NMMarketInsights-Q22026-Chicago.pdf
- S60 Homebridge Wholesale, DSCR Plus guidelines (2026-07-01): https://www.homebridgewholesale.com/wp-content/uploads/2026/07/DSCR-Plus-7-1-26.pdf
- T1 Cook County Treasurer, annual tax sale and tax sale general information (read 2026-12-09): https://www.cookcountytreasurer.com/annualtaxsale.aspx and https://www.cookcountytreasurer.com/taxsalegeneralinformation.aspx
- T2 Illinois Public Act 104-0553 (effective 2026-07-10) and 35 ILCS 200/21-350: https://www.ilga.gov/Legislation/publicacts/view/104-0553 and https://www.ilga.gov/Documents/legislation/ilcs/documents/003502000K21-350.htm
- T3 Cook County Treasurer, scavenger sale information for property owners: https://www.cookcountytreasurer.com/scavengersaleinformationforpropertyowners.aspx
- T4 HUD FY2027 Fair Market Rent schedule (Federal Register 2026-09-01, effective 2026-10-01): https://www.huduser.gov/portal/datasets/fmr/fmr2027/FY2027_FMR_Schedule.pdf
- T5 Lender guidelines: Homebridge DSCR Plus (2026-10-07) https://www.homebridgewholesale.com/wp-content/uploads/2026/11/DSCR-Plus-10-7-26.pdf ; Plaza DSCR Investor Solutions 2 (rev. 2026-01-13) https://info.plazahomemortgage.com/hubfs/Program%20Updates/DSCR%20Investor%20Solutions%202%20Program%20Guidelines%20-%20Correspondent%201.13.26.pdf ; Easy Street Capital cash-out guide (2025-08-07) https://easystreetcap.com/dscr-loan-cash-out-refinance-guide ; eLEND DSCR matrix (rev. 2026-10-29) https://www.elend.com/wp-content/uploads/2026/06/eLEND_Program-Matrix_Non-QM-Debt-Service-Coverage-Ratio-DSCR_Wholesale-5.18.26.pdf
- T6 Rates: HomeAbroad DSCR rates (2026-12-08) https://homeabroadinc.com/dscr-loan-interest-rates ; The Mortgage Reports (2026-11-11) https://themortgagereports.com/136050/dscr-loan-rates-requirements ; Freddie Mac PMMS (2026-12-03) https://www.freddiemac.com/pmms
- S61 Kiavi, DSCR loan for BRRRR (2026-05-11): https://www.kiavi.com/blog/dscr-loan-for-brrrr-how-the-refinance-step-works
- S62 BiggerPockets, the 70% rule (2025-01-10): https://www.biggerpockets.com/blog/70-percent-rule
- S63 BiggerPockets forum, when to apply the 50% rule (July 2018): https://www.biggerpockets.com/forums/12/topics/589194-when-to-apply-the-50-rule
- S65 Embroker, builder's risk insurance cost (2026-05-26): https://www.embroker.com/blog/builders-risk-insurance-cost/
