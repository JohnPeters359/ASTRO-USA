# Stage 18 · Batteries and independent power

This concept study uses the six-person ZR7 P09 layout with 66 farm bays. Zucrow is a hypothetical preferred plot that SEARCH would like to secure and build on. It has not been confirmed or secured. No grid service, battery installation, reserve performance or crew safety rating is assumed to have been approved.

## Reading the results

At Purdue under 12 in of cover, test a 28 MWh working bank with a 1,500 kW bidirectional converter. Preserve two 5.75 MWh protected banks, each with a 75 kW converter, and a separate 3.75 MWh, 350 kW farm shutdown bank. They total 43.25 MWh installed. The working bank alone provides 16.128 MWh of accessible stored energy or about 14.87 MWh delivered. Using 36 in changes emergency sizing and reduces the total to 41.50 MWh. These options retain the two fields and the 1,530 upper panels.

The synthetic base year has no hourly gaps after storage. December draws down the working bank from 13.552 to 5.257 MWh. A dim December needs 55.17 MWh of supplemental energy during December and another 2.42 MWh in January. A 150 kW source leaves 28.38 MWh unmet across that record. The 500 kW trial covers the modeled residual load if continuously available, with no allowance for outages of that source. Compare a utility intertie, a dedicated island-capable source and staged isolation. The team still needs site permissions, a sustained energy supply, transfer and protection studies, heat removal and integrated tests. Keep emergency power independent.

## Reproduction

Run from the repository root with the Stage 16 thermal and electrical code, Stage 17 hourly files and the same Python, NumPy, C++ compiler, ReportLab and font dependencies. The browser and tests use vanilla JavaScript. The review ZIP includes the tables, PDF and this method. Hourly ZIPs download separately. Source is in the project repository.

```sh
python -B tools/battery/emergency.py
python -B tools/battery/study.py
python -B tools/battery/check.py
python -B tools/battery/sheets.py
python -B tools/battery/package.py
node tools/battery/check.cjs
```

## Inputs and units

- One record spans 8,760 hours on Earth, 8,505 on the Moon or 16,488 on Mars. Each row represents one Earth hour. Hour zero is the first sample. Period numbers start at one. The last 744 hours on Earth are December. The 12 off-world periods follow Stage 17. Do not annualize or combine the three clocks.
- Reuse the released Stage 17 PV17 ZIPs at their original four-decimal kW resolution. Demand is the full Stage 16 AC source input. Use the issued fixed ground array off Earth and both ground fields at Purdue. Only the covered Purdue cases carry upper panels. Panel rating is 440 W DC. See the Stage 17 method for synthetic weather and yield. The largest cyclic deficit can cross the record boundary. A base year that closes is only one modeled weather sequence.
- Adverse uses the issued dim December, the lunar 10° horizon with dust or the Mars day 300 storm and recovery. Snow sets every panel to zero on December 18–20. One field removes half the ground output all year. No upper PV retains the covered load. Stress changes only the load. Stress + adverse changes both. Stage 17 severe reproduces the earlier combined stress test with Earth PV scaled to 18% over hours 312–383, zero lunar PV or the Mars storm. Core only removes all PV and tests extended isolated loads against the working bank only. It does not spend the emergency reserves.
- In the lunar trial add the fewest whole rows of 104 identical panels that permit positive net energy at 85% in the reference case. Scale hourly output linearly and assume proportionate electrical equipment. No new structural or pad fit is implied. Extra + adverse uses the same addition with the adverse resource. Sizing options elsewhere keep the issued arrays.

## Dispatch and sizing

Let q be demand and p solar at the AC bus. Direct supply equals min(p,q). Define S = max(p − q, 0) and R = max(q − p, 0). Use one-way efficiency e = √0.85. Let P be the symmetric AC converter limit and B the accessible energy between the charge limits. At the start of each hour with energy b, AC charge C = min(S, P, (B − b)/e) and delivery D = min(R, P, b e). End energy is b + e C − D/e. Curtailment is S − C. After storage, a hypothetical external source rated G supplies min(G, R − D) directly to demand. Any balance is unmet. Emergency banks are unavailable to this dispatch. A positive annual sum does not rule out a shortage.

For the unlimited-energy test compute the step e min(S, P) − R/e. A negative total or any R above P rules out a finite PV-only cyclic solution at that power. Otherwise the largest cumulative drop over two copies gives the least usable energy required. Compare the first unrestricted 90% result against Stage 17. Starting at 120% of the severe peak rounded up to a 250 kW increment, raise P in 250 kW steps until the floor is within 0.01 kWh of the 85% unrestricted result. This choice conserves usable capacity. It does not optimize capital cost.

Nameplate capacity uses 80% accessible charge window (10–90%), 80% end-of-life retention and a temperature factor of 90%. Thus B = 0.576 × nameplate. Add 15% to the usable floor, divide by 0.576 and round up to whole MWh. Share the larger working size and converter across the two cover depths for each world. Compare retention, thermal and converter derating, 80% and 90% efficiency, half converter and 5 kW auxiliary scenarios separately. Equivalent cycles divide discharged stored energy by B. These allowances are assumptions. No cell chemistry, operating temperature curve, service life, standby draw, heater, auxiliary duty or extreme environment performance is established.

For cyclic dispatch, integrate power-limited charge and discharge with state clipped to [0,B]. The terminal state map is a translated, clipped interval. For nonnegative total increments start full, otherwise empty. The first pass gives a fixed point. Replay from it, check the closing balance and report that pass. Restart.csv instead checks four initial states without a year-end reset. Minimum-hour refill counts hours from the first observed minimum to the next full state including wrap. Blank means no full state is reached. The firm-source screen uses 110% of severe input rounded up to 50 kW, common to both covered options. It is independent of lamp-control failure and cold restart heat. Those two different stresses are separate tests and may exceed the source.

## Outage and recovery

Recompute both Stage 16 paths at every start, wrapping the record. Check the non-wrapping maxima against Stage 16 before using the extended results. A surviving protected train carries either 72 isolated hours or six wet hours on the protected feed followed by 66 isolated hours. Each of A and B covers the larger single-train energy. A separate N source carries normal-bus humidity removal for the first six hours. Lighting drops out. The greatest combined window need not coincide with either branch maximum. For each bank use 1.15 × worst branch AC kWh / (0.576 e), rounded up to 250 kWh. Apply 120% to branch peak kW and round up to 25 kW. The minimum initial percentages refer to accessible charge above the 10% lower limit, before any contingency margin. Start with reserves full. No solar credit is taken.

The proposed N source cannot help if the normal circuit itself is unavailable. A failed N path requires a separately validated immediate isolation response. Common-mode loss of controls, cooling, switching or the connection to both protected trains remains unresolved. The power model cannot confirm breathable air or food survival following farm shutdown.

Recharge.csv reports one depleted surviving train plus N, sequentially, at the branch converters’ assumed charge ratings or at the residual headroom above severe demand, whichever is lower. Replacing delivered energy needs AC kWh divided by round-trip efficiency. A completely depleted working window needs B/e. Separate recharge clocks must not use the same spare kW at once. A continuously available outside source is hypothetical. Empty-start simulation concerns energy balance only. Grid-forming capability, startup auxiliaries, dead-bus energization, synchronization, inrush, grounding, fault isolation and load transfer require separate qualified design and tests.

## Data dictionary

Bank-options.csv lists each working selection, converter and reserved nameplate. Issued AC margin uses unrestricted charge power. Converter.csv includes the power sweep and blank infeasible floors. Dispatch.csv is the closed-record calculation. Periods.csv carries charge between months. Alternate.csv compares no supply, 150 kW and a case-specific rating. The forecast of unmet demand is a requirement for an available source. It does not model fuel or a signed utility agreement. Sensitivity.csv fixes the sizing-trial array while changing one or more clearly identified factors. Protection.csv and Outage-traces.csv separate emergency branches. Each B18 ZIP contains issued, adverse and sizing-option runs. Charges, discharges, curtailment and need are AC kW. End state is accessible stored kWh. The off-world totals use unequal record lengths. Tables in the study round only for display.

For budget sensitivity multiply installed kWh by an assumed energy-only unit price and add converter, islanding, redundancy, cooling, fire protection, civil works, labor, replacement and source costs separately. At 43,250 kWh, each $100/kWh change shifts the energy-only subtotal by $4.325 million. This slope is independent of a vendor quote. Collect actual scopes in Stages 23–25 and avoid double-counting bundled equipment.

## References and next reviews

- [NLR Annual Technology Baseline, commercial battery storage](https://atb.nlr.gov/electricity/2024/commercial_battery_storage) supplies the representative 85% comparison. Applying the same factor off Earth is an exploratory assumption.
- [NLR System Advisor Model, battery life](https://samrepo.nlr.gov/help/battery_life.html) describes cycling and calendar degradation. Obtain operating curves before selecting retention and temperature allowances.
- [DOE, An Introduction to Microgrids and Energy Storage](https://www.energy.gov/sites/default/files/2022-08/3_Stan-Atcitty_Microgrids-and-Energy-Storage.pdf#page=11) gives context on island service and black start.
- [UL Solutions, energy storage fire testing](https://www.ul.com/thecodeauthority/knowledge/understanding-UL-9540A-NFPA-855) gives context for the site-specific fire review. Require qualified engineering, relevant equipment test data and local authority review before specifying a layout.

Stage 19 addresses finite element analysis (FEA) of the structure. Revise openings, clearances, supports and routes as needed. Stage 20 uses that revision for computational fluid dynamics (CFD). Flag any geometry changes from CFD for structural recheck. Reserve equipment space and identify heat sources once selected. Do not put assumed battery mass on the habitat or infer a load rating from this study.
