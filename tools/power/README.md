# Stage 16 · ZR7 P08 electrical loads and distribution

## Using the review

Open ASTRO-USA_Power16.pdf and use E-1603.dxf and E-1604.dxf for the two editable functional single lines. The DXFs use diagram coordinates without a physical scale. This is a demand study. It does not approve a connection, voltage, cable, breaker, life-support system, occupancy test or flight design. The demand runs assign zero credit to PV, storage or external sources. The solar comparison is separate. The 4.4 kWp Mini-Hab concept is separate.

At Purdue with 12 in above the central hub, the full schedule uses 7,778.6 kWh/day at the three inputs. The peak is 358.4 kW, increasing to 437.9 kW in the defined stress case. Losing lamp scheduling under those same stress assumptions gives a 663.7 kW separate fault screen. Rapid cold startup can dominate either result. See Warm-up.csv before considering service size. The cap is a reference case, not a selected construction depth.

The review ZIP includes both PDFs, three DXFs, methods and summary CSVs. Download the three STEP archives separately from the drawings page. The 27 larger hourly ZIPs are separate. Choose a destination, hub cover, and mode on the Power tab to download one. Each contains a CSV named for the selection, such as Earth-12in-Full.csv. All files sit under `primary-habitat/power/` in the repository. Relative links in Power-sources.csv apply from there. The stage uses data from prior public releases. Keep the previous annual thermal results for comparison.

## P08 access and P04 site

Open ASTRO-USA_Site16.pdf and C-1601.dxf together. The plan uses hub-relative metres. Place the ZR7 P08 and ZC01 P04 STEP assemblies at the same origin in millimetres and choose at most one open-bottom P08 cover surface. Study north is +Y. P08 closes the ends of the second core gallery. The 12 in and 3 ft surfaces each have a 10,603.07 m² top, 110.4 m² larger than before. Neither surface has an enclosed cut. CAB, room, farm and rover positions are unchanged.

The 14 remaining thresholds comprise two core and four per farm. Each bay has two routes using different doors and separate gallery junctions to different local thresholds. Tests omit other rooms from transit and block one segment of the shortest route at a time. Loss of a segment off that path leaves it available. The maximum core distance rises from 18.5 to 52.0 m normally and from 31.0 to 64.5 m under one blocked segment. The farm maximum stays at 53.0 m under blockage. Review the entire escape path, including travel limits, smoke, assisted egress, stair or ramp geometry, the north gaps and shared corner discharges. No room or landing is cleared for occupancy. The site pad leaves as little as 0.5 m outside the mound. The STEP skin does not define retaining walls or service clearances. CAM-07 and CAM-08 now reference W-X3A and E-X3B in the virtual panel. All channels remain inhibited at launch. The P08 station register has 2,958 reference points.

## Two ground fields with a clear crest

Use PV-tables.csv for the 240 rack envelopes. Coordinates are the southwest ends of the panel centre planes in the local site frame. Subtract (91, 231) m to get the hub frame. One 440 W module envelope measures 1.134 × 1.762 × 0.030 m. A table is 26 panels with 20 mm gaps. Four tables in each of 30 rows on each field yield 3,120 modules per plot, or 1,372.8 kWp. Rows face study south at 34° with 4.30 m pitch and a wider central aisle. The site STEP shows each table as one solid. Support posts are symbolic. Check true azimuth, wiring, string limits, row shade, service lanes, winter snow and equipment pads before procurement. The P04 layout replaces the earlier land-density estimate for this comparison.

The full-service 12 in case uses 2,839.17 MWh per year. At 1,406 kWh per kWp, PV1 alone yields 1,930.16 MWh. Rounding modules up requires 4,590 overall or at least 1,470 in PV2 on annual energy alone. The two full plots yield 3,860.31 MWh before project-specific adjustments. Summing rounded monthly yields differs slightly from the annual estimate. Monthly totals are short in January and December. Monthly averages cannot establish hourly reliability.

December compares 7,638.54 kWh/day at the input against 2,745.6 kWp × 2.27 kWh/kWp/day. Closing the 1,406.03 kWh/day gap at that yield would take 1,408 additional 440 W modules. An independent off-grid rule of 0.52 kWp per daily outlet kWh gives 5,280 kWh/day against 7,387.37 kWh/day at the end loads, equivalent to 2,491 additional modules. The latter uses end loads to avoid double counting conversion losses. Do not add the deficits. Both are preliminary estimates using the climate reference in Power-sources.csv. Neither allocates more panels. Compare winter tilt, ground space, service backup and storage in Stages 17–18.

Crest-reserve.csv sets aside 4,320 m² across the three level farm surfaces. The map can show these dashed boundaries when covered. The base proposal puts zero panels, mounts or energy production there. Check shell loading with all pressure cases, anchorage, settlement, snow, wind, waterproofing, air intakes, fire access, fall protection and drainage before considering that option.

## Time and scope

Each case uses ZR7 P08. The flat mound is either absent, 0.3048 m above the 6.09 m hub crown or 0.9144 m above it. The lower wings therefore have more cover. P08 replaces the two former interior pockets with closed ends. The power model keeps the P07 zones, ventilation and weather. It reassigns 5.04 m² from open interface to gallery wall flux in the core. This is a first-order estimate. It cannot resolve the local heat flow through the new ends. A common 22 °C setpoint allows comparison. Earth uses a constructed Purdue year of 8,760 hours. The lunar trace uses 8,505 Earth hours across roughly twelve day/night cycles. Mars uses 16,488 Earth hours. Zero-based hour h represents the interval starting at h. Loads follow a 24 Earth-hour crew clock on all three worlds. The galley repeats every 168 hours. Solar alignment must preserve that timing.

Use the Full series for nominal generation studies and time-align it with the environment. Peak and Critical use the severe boundary files. An 8,760 h annual equivalent is mean kW × 8.76 MWh. Mean daily energy is 24 times mean kW. True period energy uses every hourly row. Load-cases.csv also identifies the maximum complete contiguous 6, 24, 72 and 354 h windows within each run, with no wrap. The 354 h window is a comparison duration, not a simulated solar deficit. Periods.csv uses calendar months at Purdue and twelve nearly equal intervals on other worlds.

## Power boundaries

- Normal N supplies FW, FE and FS for the farms, HW, HE and HS for wing thermal equipment, HC for crew and research, WT for process water and nonessential waste, YD for the rover and yard and MC for the detached ground room on Earth only. The layout leaves the escape cuts, risers, rover approach and utility corridors unassigned. No physical feeder route is approved.
- EA and EB are separate protected paths. Each includes a local controller, alarms, essential lighting, gas handling, reserve water, critical waste functions, cold storage, crew communications and core heating and cooling. Each can shed its wing fan branch separately. Normal service splits shared duties. Each live side also carries its own fixed trace, control, alarm and emergency-light allowance. The loss test gives all core duties to the survivor. The wet transition requires a separate alternate N path for wing thermal loads.
- Input kW = sum of normal load kW / 0.97 + EA load kW / 0.94 + EB load kW / 0.94. The source boundaries are immediately before the assumed conditioning and conversion paths. Losses are outside the occupied envelope. These are design assumptions, not manufacturer efficiencies. Efficiency.csv repeats the accounting at 0.99/0.97 and 0.93/0.88. Stage 17 and 18 must add only losses upstream of this boundary. Avoid applying the same inverter loss twice.
- Panel-schedule.csv reports separate panel maxima, the first such hour, load at the combined input peak, mean daily energy and source-side equivalents. Approximate apparent power uses kW / 0.92 for screening. No phase, starting waveform, reactive compensation or conductor rating is inferred. The proposed groups in Circuit-schedule.csv can each require multiple physical circuits. Add only co-temporal rows. Panel maxima generally do not coincide.
- Feeder-map.csv maps the diagram IDs, meter points and load group numbers. On each protected panel, TH, TC and TT mean local trim, compression and transport. Branch 10 is interruptible wing ventilation. The four CO₂ units are arranged as two complete pairs, one on either side, as in Stage 14. No protection, transfer or independent energy source is proven by the diagram.

## Which numbers to add

Each hourly ZIP gives 22 power columns in kW after the hour. Values are rounded to 0.001 kW for transport. Totals and maxima use unrounded values. Coincident-peak.csv uses the combined source peak hour for each case.

| Field | Meaning |
| --- | --- |
| farm | Staggered LED input, 660 tower pumps and bay controls |
| wingFans | Wing circulation and drying fans |
| life | Core generator, scrubbers, trace and gas management, water feed and core fans |
| other | Core galley, lighting, displays, process, essential supports and remaining services |
| ground, yard | Detached Mission Control facility and the yard with charger |
| trim, cool, pump | Electric trim heat, cooling and dehumidification compressor, external thermal transport |
| load | Sum of the preceding nine end uses |
| loss | Input minus load |
| normal, A, B | Three supply inputs, each already grossed up for conversion |
| source | Normal + A + B, also load + loss |
| galley, fan, lifeHeat, oxygen, scrub, coreThermal, reject | Detail or thermal outputs only. Do not add these again. |

The fan detail includes core and wing fans. lifeHeat is the core process heat allowance before thermal control. coreThermal includes trim, compressor and thermal transport. reject includes heat delivered to external sinks plus the transport allowance. Construction, science payloads beyond the explicit allowances, solar support, storage temperature control and full ECLSS hardware performance need separate review.

## Loads and heat feedback

Read Farm-branches.csv as three functional groups for each bay, giving 198 rows. These replace the LED, pump and control summaries when working at bay level. Each of 66 bays has ten 33 W pumps from the existing C5 benchmark plus 40 W of control power within the prior 370 W allowance. Their combined 24.42 kW is already counted. Full-bays.csv supplies each local LED start and photoperiod. The total agrees with Full-power.csv every hour. The wings draw 1,754.236, 1,702.217 and 1,727.088 kWh/day, respectively. All lights together imply 362.14 kW at the farms, compared with 227.54 kW scheduled. The all-lamp electrical test holds crop vapor fixed.

The Stage 15 solver is rerun in a temporary working folder so earlier files are not rewritten. Reconciliation.csv compares its baseline peak and annual electricity with the previously released calculation file, then gives revised load and input values. The prior 5.5 + 0.4 kW continuous allowance and 2.1 kW daytime adder are removed. The schedule rebuilds cooking, waste, air, fans and equipment from their own rows. The aggregate 2,964 instrument tags include passive points, spare paths and rack references. They are not treated as 2,964 identical powered endpoints. Meter the control groups and refine the split before procurement.

The following values are explicit trial assumptions unless linked to a previous table. See loads.py for each hourly expression. An interval ending at hour h excludes that hour.

- Full core lighting draws 0.16 kW plus 1.12 kW from 06–22. Terminals and displays draw 0.08 plus 0.38 kW during those hours. Research outlets use 1.8 kW from 08–18. The network uses 0.32 kW plus 15 camera allowances of 15 W. A power allowance does not enable recording. Water heat uses 2.5 kW from 06–07 and 17–19. Lock service takes 0.35 kW at Purdue or 2.5 kW off Earth for an hour at noon. Kitchen input and evaporation follow the Stage 15 calendar.
- Treatment is 0.65 kW plus 0.6 kW from 07–15. Nutrient transfer adds 0.48 kW, distinct from tower pumps. Crop gas transfer adds 1 kW. The six Stage 13 utility rows preserve their original powers and duties, four on protection and two on WT. The rover adds 3.6 kW from 17–21 at the charger input. Yard loads use 0.18 plus 0.42 kW in that interval. The separate 48 m² Earth room has two desks, four displays, lighting, services and a room HVAC allowance of 0.18 kW plus 0.09 kW per degree below 18 °C or 0.10 per degree above 22 °C. Confirm all equipment and schedules.
- Each active protected leg includes 0.32 kW trace and regulation, 0.28 kW safety and voice, 0.18 kW local control and 0.24 kW emergency lights. Feed pumps use 0.18 kW combined and cold/medical service 0.65 kW. Core and wing fans come from Stage 15. Heat from devices is allocated once to their own zone. The ground room, rover, upstream conversion losses and external thermal pumps are outside the habitat.
- Per-zone sensible demand equals internal gains plus signed envelope and ventilation exchange minus internal vapor heat. Latent demand adds internal vapor heat and humidity exchange. Evaporation is valued at 2,450 kJ/kg. Gross heating and cooling sum negative magnitudes and positive terms separately. Full recovers min(heating, 0.75 × cooling) within each zone. This replaces the earlier ideal shared recovery and avoids depending on another zone. Compression = cooling / COP. Reject = cooling + compression − recovered heat. External transport = 0.025 × (reject + trim) + 0.12 kW per active zone. A direct comparison with Stage 15 also reflects new loads, scope, recovery and conversion boundaries.

## Cases, failures and limitations

Full keeps staggered crops, a 22 °C cabin, normal weather, COP 3 and the seven-day menu. Zucrow uses nominal outside air, no routine electrolysis and 0.12 kW scrubber standby. Moon and Mars use the Stage 14 Lunar A comparison with 0.1% daily leakage, 95% lock recovery, one cycle, 99% gas delivery and 90-day mean makeup, plus a 0.55 kW cleanup allowance. Mars gas selection remains open. Assumed buffering spreads generation over the day. Neither statement is an atmosphere recommendation.

Peak combines the stress climate, no heat recovery, COP 2, higher core, treatment, charger and yard use, both generators at the power associated with 9.2 kg/day each, and four scrubbers at 1.2 kW each. It preserves staggered lamps. The high kitchen allowance adds dry heat with the usual menu vapor. This is an electrical coincidence test only. It does not specify gas delivery. Severe climate means two three-day weather events at Purdue, continuous shadow on the Moon, or a Martian dust event. Peak energy over a full period is a counterfactual exposure, not the operating forecast. Weather alone in Failure-tests.csv keeps nominal equipment settings.

Critical uses the severe boundary, isolated central zone, no airlock cycle, no outside air, no kitchen and no crop credit. Core vapor and crew heat scale to 115% of the crew baseline. One protected path serves the core with local cooling at COP 2, no recovery and one CO₂ pair at full electrical allowance. Each path is tested as the survivor. Unoccupied wings are unconditioned. This is a calculation boundary, not proof of damage-free shutdown, safe egress, continued food production or crew survival.

Oxygen generation uses an illustrative 7.5 kWh/kg O₂. DOE’s 55 kWh/kg H₂ system comparator divided by approximately eight kg O₂ per kg H₂ is about 6.9 kWh/kg O₂. The allowance is rounded upward for study, not a flight rating. Forty percent is assigned to local heat with the balance outside the occupied zone. A separate run returns 100% locally. The selected generator rating, duty, heat, product disposal, purification and storage require measurements. The 1.2 kW per scrubber is a test allocation. No removal is inferred from electrical power alone.

Reserve-test.csv tracks three gas assumptions. At 0.1% daily leakage in the sealed Zucrow whole-volume case with one lock cycle, one generator falls 0.309 kg/day short before transient checks. The modeled core with no cycle instead needs 6.554 kg/day, leaving 2.646 kg/day nominal margin. Check 24.58 L of three-day high-purity feed for this core case against older crew-only allowances. Stored O₂ without generation still requires independently powered circulation, CO₂ control, heat rejection, sensing, water and waste control. No test assumes stored gas supplies electrical energy.

The wet shutdown removes lamp and irrigation power while retaining the original wing vapor and fans for a sensitivity. Whole dry removes farm vapor and fans while keeping whole-envelope thermal control. Both shut off the nonessential services, keep one protected path and require normal power for wing thermal equipment. The generator is capped at 9.2 kg/day, with a separate reserve obligation for any shortfall. Transition-hours.csv locates the worst combined contiguous six wet hours and 66 isolated hours, rather than adding maxima from different dates. Verify actual decay, drainage, alternate source, thermal lag, room isolation and rescue access. If N has no alternate source, the wet transition is an unresolved gap.

Warm-up.csv uses the previous whole-volume startup heat separately at 97% conversion with no other simultaneous demand. Only the 12 h row uses the Stage 15 integrated hold series. The 24 and 48 h examples hold its peak constant. Starting-sensitivity.csv explores hypothetical pump current multiples. Meter true driver, motor and transformer starts, harmonics, interruption times and short-circuit levels. No equipment rating follows from an hourly average.

## Why annual demand changed

Annual-bridge.csv first replays the Stage 15 whole-plant recovery case. With equipment held fixed, local heat recovery adds 129.25 MWh per year to the exposed Earth estimate and 61.93 MWh to the 12 in case. The remaining columns account for equipment, conditioning, transport, yard loads, conversion and the two P08 closures. Closing the two openings shifts the 12 in result by −0.44 MWh per year. After all changes, the cap reduces annual input by 23.29 MWh in this model. Stage 15 retains the issued P07 results. The cold-start comparison still uses the Stage 15 hold heat. Recheck it with detailed equipment and wall construction.

## Rebuild and evidence

Use Python 3, CadQuery 2.7, NumPy, g++, ReportLab, ezdxf, PyMuPDF, Node.js and the existing drawing fonts. Run from the repository root. Read Evidence.csv for missing service information and Power-sources.csv for project inputs and technical references. Site, safety and professional approvals are separate.

```sh
python -B tools/power/revision.py
python -B tools/power/stations.py
python -B tools/power/study.py
python -B tools/power/bridge.py
python -B tools/power/review.py
python -B tools/power/sheets.py
python -B tools/power/fields.py
python -B tools/power/layout.py
python -B tools/power/package.py
python -B tools/power/geometry_check.py
python -B tools/power/check.py
node tools/power/check.cjs
```
