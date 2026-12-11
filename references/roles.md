# The seats in a small investing company, and what each one asks this tool

A company that buys, fixes, rents and sells small buildings has a few jobs. People move between them. The same check answers a different question from each seat. Read the part for the seat the user is in today.

## Acquisitions: find it, price it, make the offer
- **Decides:** which buildings to chase, what to offer, and a rehab budget in mind before a contractor has walked it (often from a few photos).
- **Gets asked:** What is it worth fixed up? What does it need? What is the most we can pay? Why is it cheap? Who is the seller?
- **In this tool:** `deal.py check` (the check result, "Price guides", "This price vs what investors paid for the comps"), `deal.py screen` for a whole list, the seller lines under "The building" (who the tax bill goes to, hearing fines, a second parcel number next door), and "Seller terms" when the offer is part now and part later (`--carry PCT --carry-years N`).
- **Finding them:** `deal.py leads --zip ZIP` ranks every 2 to 6 unit building in a ZIP by reasons the owner might sell, each measured against real later sales. `references/deal-sources.md` lists the auctions and bank-owned sites and what each one really sells.
- **Not in any record:** the inside of the building, the legal unit count, what the seller owes, and why they are selling. A visit and a title search answer those.

## Construction: scope it, price it, finish on time
- **Decides:** the scope, the budget, the permit path and how many months it takes.
- **Gets asked:** Is the rehab number real? What do the open violations cost? How long until it can be rented?
- **In this tool:** the rehab level and "Rehab for scale" (where the budget sits among real city permits), "Open violations, priced", permits on record, `--hold N` for the months. Every month added shows up in holding costs.
- **Not in any record:** a contractor's bid. `--rehab-total N` puts a real bid in.

## Finance and capital: where the money comes from and what it costs
- **Decides:** which lender, on what terms, and how much cash the deal ties up.
- **Gets asked:** How much comes back at the refinance? Does the rent carry the loan? What does the short-term money cost?
- **In this tool:** "Money in", "Refinance" (`--ltv`, `--rate`, `--term`, `--dmin`), the short-term rate (`--hm`), a private lender's flat fee (`--pts`), "What if we are wrong?", and "Seller terms" for a purchase where the seller is paid part later.
- **Not in any record:** a lender's real quote. Every loan number is a default until one is typed in or saved with `deal.py team set`.

## Dispositions: sell it, or decide to keep it
- **Decides:** sell when the work is done, or rent and hold.
- **Gets asked:** What will it sell for? What is left after selling costs? Is keeping it better?
- **In this tool:** "If it is sold when the work is done, not kept" next to "Each month, once rented", and "Sales behind the worth number" for the comps a buyer's agent will bring.
- **Not in any record:** how long it sits on the market. The sell-it view assumes 2 more months of holding.

## Management: rent it and keep it running
- **Decides:** the rent, who lives there, what repairs cost.
- **Gets asked:** What rent will the housing authority approve? What does it cost to run? What is the tax bill after reassessment?
- **In this tool:** "Each month, once rented" (`--beds`, `--basis`, `--rents`, `--vac`, `--mgmt`, `--mnt`, `--capex`, `--tax-now`), and section 5 and 6 of `chicago-playbook.md`.

## Moving between seats
The check result is the same from every seat. What changes is which line gets pushed on. When the user says which seat they are in, lead with that seat's lines and name the one number another seat would challenge. Numbers a seat's lead gives ("our rehab is $70 a foot", "the lender gives 75%") are saved once with `deal.py team set` and then used in every run.
