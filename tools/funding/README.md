# ASTRO-USA · Stage 26 funding and delivery

[Open the funding plan](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#costs/funding)

The proposed Zucrow location is hypothetical, unconfirmed and unsecured. This review uses the current single-level ZR7 M23 concept with three 22-bay wings. It assumes no verified funding transferable to this scope. The record does not establish any organization's account balance, consent to use a site, supplier commitment or approval to build or occupy the habitat.

## What to decide first

Use the 12-inch folder for the reference case. Each folder describes a complete alternative on the same plot. Never add the three folders. Dollar amounts use the source planning prices. No land purchase, major off-site service changes, financing, unpriced remediation or inflation is included.

* Start with First-90-days.csv. Assign each decision and collect its evidence. Use the current Zucrow scope even where the original team tasks refer to broader studies.
* Authorize feasibility and an inert fit trial independently. The study uses 340 professional hours at $145 and a 50% reserve. It is already counted in the Stage 24 budget. The trial adds $19,597.34 of work and $9,798.67 of risk. Only the sheet and tape prices carry forward from the preliminary mockup. This is a full-scale fit and removal exercise for one two-berth layout and connector, without pressurization or structural testing.
* At day 90 record whether to proceed, revise or pause. Check the evidence column and the fallback for every later release. Funding does not resolve the two south ramp conflicts, soil, shell, overhead panel and pressure cases, site rights or other open reviews.

## Using the worksheets

1. Items.csv assigns each source line or split to a package. Use position within a cover case as its unique key. Lookup source in Capital-sources.csv for C24. O25 uses the Stage 25 reference mission and price data, and F26 lists the incremental trial. Quantities, unit rates, role hours, total paid labor and the estimate date are included. Direct already includes labor. Renewal is the annual reserve. Paid equals direct plus hold plus renewal. WithStudents subtracts eligible preparation savings net of paid supervision once. Keep all three dollar columns separate.
2. Work from Quotes.csv. Request matching installed scope, unit counts, inclusions and omissions. Check taxes, freight, support period, delivery and validity. Record a reference and evidence before changing any allowance. Leave unquoted fields blank. Q01 and Q02 show study work already split from professional lines. Q03 is incremental. Q39 is an internal hold and Q52 is a replacement provision. Sum only counted amounts to recover the reference budget. The 30 applicable records exclude historical indoor-only work. Lead months are planning allowances included in durations. Record a vendor's actual lead time separately.
3. Record proposed support in Sponsors.csv and verify permitted costs, availability date, restrictions, matching obligations, asset custody, expiration and approval. Use additional rows for multiple sponsors and avoid duplicating target amounts. No unverified support counts. Do not publish filled records with private names, terms or evidence. The worksheets are blank working copies. Editing a CSV does not change the site.
4. Select a package on the live schedule to apply a scenario. Equipment reduces tagged Stage 24 purchases up to that package's ceiling. Restricted cash applies next to the same package. Flexible build cash follows earliest start, breaking ties in the order of the source plan. It cannot cover Y. Excess support stays unassigned. Enter only funds available by release. A $10,000 restricted trial contribution reduces the opening gap from $103,346.01 to $93,346.01. An extra six-month wait for H moves handover from month 60 to 66. Export Scenario CSV for a local record before reloading.
5. Packages.csv lists predecessors, month ranges, proposed owners, evidence and stop decisions. Months start at 1 in CSV. JSON start is zero-based and end is exclusive. Full packages need approval at release. Monthly.csv and Quarterly.csv show the same funds when paid or held. Never add approval and payment totals. Construction allows 20% at start, 70% uniformly during work and 10% at completion. Other payments are uniform. Hold risk at release and accrue annual replacements evenly. The annual budget assumes one 90-day mission for six crew with two staffed control seats during missions.

## Timing and reproducibility

Earliest start follows predecessor completion plus any entered wait. Latest starts use the minimum available successor start less that successor's wait and the current duration. Zero float identifies work that controls handover. P tracks design through verification with fixed total hours. Y spans 12 months after handover plus any entered wait. A delay moves dates without changing prices or productivity. Reprice extended oversight, idle time and escalation before relying on a changed schedule.

From the extracted review archive, run `node -e "const {M}=require('./tools/funding/model.cjs'); console.log(M.run({depth:12,delay:{H:6}}).handover)"` to check the schedule. The JavaScript model and its inputs are included. The reference PDFs and CSVs are static.

From the full repository root, rebuild in this order with Node and Python 3, ReportLab and the fonts listed in report.py.

```sh
node tools/funding/model.cjs
python -B tools/funding/report.py
python -B tools/funding/package.py
node tools/funding/check.cjs
```

Review Methods.csv and the linked Stage 24 and Stage 25 material for source limits. Package times, payment profiles, the work split and the added trial are project assumptions. Schedule and cost reference guides do not validate the estimate.
