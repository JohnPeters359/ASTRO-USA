# Stage 24 · Earth capital estimate

[Budget](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#costs) · [Cover](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#costs/cover) · [Priced bill](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#costs/ledger) · [Basis](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#costs/basis)

Prepared December 31, 2026 for a freestanding six-person research analog. Zucrow is a hypothetical preferred plot that has not been confirmed or secured. Use the estimates to prioritize supplier inquiries. There are no binding quotes, committed in-kind contributions or new permissions for fabrication, pressure testing, burial or occupancy.

## Reproduce

Run from the project root. The build uses standard Python, Node, ReportLab and the same Inter, DM Mono and Space Grotesk fonts as the preceding report. The site works as static files.

```sh
python -B tools/capital/build.py
node tools/capital/calculate.cjs
python -B tools/capital/report.py
python -B tools/capital/package.py
node tools/capital/check.cjs
node tools/website/check.cjs
```

The source for judgment-based prices, unit labor and scope mapping is build.py. The web calculator and report share website/capital-model.js. Recheck the report narrative, defaults and tests after changing assumptions. The report and review archive use base rates. Browser edits persist while navigating within the page and clear on reload. Save a scenario as JSON or download the current depth’s complete calculation lines from Cost details.

## Read the package

* Capital-basis.json contains the 443-line audit, 353 cost extensions across alternatives, references, rate defaults, reserves and engineering inputs. Look up a bill identifier under audit and follow rows to ledger. A Reference, Option, included subitem or Stage 25 transfer adds no duplicate purchase. The inverter scope is bundled into PV. All other open scopes use allowances. All original cost requests remain unpriced.
* Capital-cases.json holds the three depth totals, package, risk and quotation rollups, sensitivity results and two pairwise storage crossovers. Thresholds follow the linear model with other inputs fixed. The 12 vs. 36 inch crossover exceeds the offered input range and has no market implication.
* Inside the review ZIP, the three itemized ledgers are mutually exclusive. Use the file matching your chosen depth. Annual HVAC and inspection differences stay out of capital. Source schedules are provided under primary-habitat. Review quantities, price sources and specialist exclusions before replacing assumptions.

## Ledger fields and units

All costs are in mixed source-year USD. No inflation normalization, financing, land purchase, external upgrades, remediation, taxes beyond those embedded in sources or subsidies have been added. No operating staff, launch, future replacements, or research contingencies outside the stated scope are included. Treat dedicated 24-hour watch backup and complete crop-loss stores as separate options.

* id identifies one work line. bom links to the M23 bill. quote links to a freestanding request Q22–Q38. Q39 is reserve plus price uplift, shown separately. group and scope control rollups. Each case selects All, its depth, and Covered only for nonzero depth.
* n × rate gives purchases. A bundled rate includes vendor work. Other equipment prices use separate trade, pro and prep hours per unit. Each H suffix means extended hours. Shop hours per net tonne replace the shell line's default trade factor when edited. Additional labor equals each set of hours times its assumed loaded rate. Direct cost is purchases plus that labor. Spares enter once through the M23 total.
* Reserve equals direct cost times 20% for market comparisons, 35% for custom scope and 50% for open allowances, scaled by the reserve control. Known quantities can still have highly uncertain prices. Gross equals direct plus reserve plus the escalation fraction of both. The risk percentages are planning assumptions. They do not represent confidence bounds.
* The gift ceiling is the sum of marked equipment purchases, net of rack cuts. Credit the lesser of this ceiling and the documented gift at project level. Do not count a gift twice. Paid cash equals gross less gift. Student cash also deducts eligible preparation hours × donation share × preparation rate, then adds the qualified supervision rate times incremental mentor hours. Oversight defaults to 10 h per 100 donated hours. Keep all engineering, contracted labor and reserves. This models equal preparation productivity. A volunteer shortfall shifts remaining work to paid preparation.
* Reported amounts retain unrounded model values until display. Each exported ledger uses USD and indicates pre-gift totals. Credit only comparable delivered goods and document donor, terms and date separately.

## Highest-impact assumptions

1. P11 net skin, hoop, thickened course and closure masses sum to 3,106,399 kg. The stock scenario uses 1.15 kg ordered per net kg, $8 per ordered kg, $1.50 per net kg for consumables plus 60 shop hours per net tonne. The ingot benchmark is a reasonableness check only. Passage spools are additional. Q25 should replace material, fabrication and acceptance assumptions separately.
2. Count 8,512 ground modules in all cases and an additional 1,530 modules when covered. Installed PV includes normal rack hardware, posts, electrical balance and installation. Brushes, upper support premium, site services and separate converters are explicit. B18 includes two protected banks and their converters plus the transition bank and conversion. The NREL cost fit covers 1–10 hours. Working banks alone are 18.7 to 85.3 hours at nameplate. Check long-duration technology, usable state of charge, grounding, fire access, interconnection, final loads and storage footprint. The default dispatch is inherited from B18.
3. A separate load-bearing deck with edge retention is a budget assumption. Add 25% to the flat prism for edge grading only. Do not infer direct burial cost or use this volume as a full void-fill quantity. The shell stays unchanged. No new analysis validates a structural load path or gap performance. T15 Earth thermal differences are a screening comparison and cannot establish utility savings. The combined annual increment uses HVAC MWh difference × 1,000 × electricity rate plus added inspection hours × professional rate. Do not add the annual increment twice in Stage 25.
4. Costing carries a separate feed allowance. The current oxygen feeds still share PW-01. No independent service credit follows. All 14 exit discharges and two conflicts remain open. The revised fit-out has no new FEA or CFD certification. Camera installation uses 107 views plus five upper-field views with cover, and one loose spare in all cases.
5. Three 90-day procurement quantities transfer to operations. Track recurring water, N₂ and CO₂ separately from the opening inventory. Annual consumables, tariffs, replacements, staffing and recurrent inspection schedules belong in Stage 25. The original indoor and research comparisons remain available under Purdue projects and Quote requests.

