# ASTRO-USA · Stage 27 · Zucrow builder handover

**For coordination only.** Zucrow is the preferred hypothetical plot. The team has no confirmed or secured parcel in this study. Do not use these files for staking, construction, procurement, pressure tests or occupancy. Obtain written permission before field work.

Start with `ASTRO-USA_Handover27.pdf` and the interactive [Zucrow handover](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#site/handover). The ZIP contains the report, three editable DXFs, the review worksheets and selected project inputs in `basis/`. Use `CAD-downloads.csv` to fetch the original model archives separately. Check each extracted member against `STEP-register.csv`. The checksums in `SHA256SUMS` cover the other files in this ZIP.

## Drawing coordination

| Drawing | What to check |
| --- | --- |
| C-2701 | Inspect the study trace, ten allocated zones, both ground arrays, ground brush limits, rover track, crew yard, Mission Control and gaps between access strips. |
| A-2702 | Match 16 core rooms and 22 farm bays in each of three wings to the 363 route segments. Check both separate ports at the common north lock. Resolve the two southern intersections marked X1 and X2 before assigning a clear exit route. |
| C-2703 | Compare the continuous level cover footprint and top, the upper array, its moving brush envelopes and the five air points. Select one cover depth. |

DXF and worksheet coordinates are meters relative to the hub with +Y toward study north. Add (91, 231) to XY for the plot grid. The boundary uses seven points from an image. Distances to that trace are plan separations. A zero gap only indicates touching edges. A survey must establish actual limits, elevations, easements and setbacks.

Load the three **All** STEP members once, at their native millimeter origins. Add the three matching **12** or **36** members only for a covered case. Multiply hub coordinates by 1,000 to work in millimeters. The **Detail** control building duplicates the one in ZC01. Place it at (+147, −46, 0) m for comparison only. The cover is an open surface, with no solid fill, retaining structure or 0.92 m trial deck. The two ramp overlaps of 19.36 m² each apply to the proposed folded reservations. All 14 discharge routes remain open for review.

## Calculation boundaries

- The model check reads each STEP through Open Cascade and records the member hash, solid and face counts and precise axis-aligned bounds. Plan checks compare A-2301, A-2302 and C-1701 with issued allocations, placement schedules, routes, room envelopes and table limits. They do not certify connections, turning clearances or physical access.
- `Deck-check.csv` recomputes four independent deck cases over 10,603.07 m². Use the 6,962.64 m² direct-cover frame projection separately. Loads on the two alternative supports must never be summed. Side slopes, footings, drainage, restraints, penetrations, local bending and actual load combinations need design review.
- The check reads the 73 frame cases, eight flow cases and 1,452 combined structural screening records. `Shell-screen.csv` groups Earth, site and vacuum rows and retains governing case IDs. Negative reactions flag 60 Earth and site cases across the three cover states. `Pressure-pairs.csv` uses absolute pressures and outward force on the 2.52 m² opening. It includes 0.5 and 1 atm inside against vacuum. These are calculations from existing models. No new full FEA, CFD or physical pressure tests were performed.
- `Winter-check.csv` uses kWh for energy, kW for power and one-based hours from December 1. Each case has a 90-day crew mission in an 8,760-hour cyclic year. The load includes camera changes, night watch, gas processing and weekly brush operation. Dim conditions multiply December PV by 0.71. The 1,500 kW converter acts in both directions. Working storage has a usable fraction of 0.576 and one-way efficiency of √0.85. Protected reserves are excluded. `Winter-days.csv` provides daily mission totals and state of charge.
- To test storage alone, take the greatest cumulative draw from a previous high point across two repeats of the year, including conversion losses and charge clipping. Check the second year after initializing the first at capacity. Repeating with 1 kWh less usable energy must create a deficit. This idealized lower bound assumes the same weather and converter, with no contingency, degradation allowance beyond the existing derating, outages or procurement recommendation. Confirm metered demand, weather variability, utility capacity and backup transfer.
- `Resource-check.csv` compares scheduled harvest and the loss of the west farm. Menu energy assumes mature crops and food in stock. Oxygen after losses, water, nitrogen, gas feed, imported supplements, waste and inventory changes require separate accounting. The oxygen deficit is a make-up requirement and can include nonbiological supply. A modeled calorie surplus alone cannot establish independence.

## Decision records

Use a private copy of `Evidence-register.csv` to record actual assignments, due dates, drawing revisions, decision records, reviewers and retests. Z01–Z08 address site decisions, Z09–Z14 design release, Z15–Z19 commissioning, Z20–Z21 crew operations and Z22–Z24 self-sufficiency. The named roles are proposals. `Open-materials.csv` maps 31 unresolved M23 lines to these records. All 24 reviews remain open. `Review-references.csv` lists starting points for the reviewers. Confirm jurisdiction and current requirements with the responsible authorities.

## Rebuild from the project repository

Use Python 3 with NumPy, cadquery-ocp, ezdxf and ReportLab, the Inter, Space Grotesk and DM Mono fonts referenced in `report.py`, and Node.js. Run from the repository root with the existing model archives and stage inputs available.

```sh
python -B tools/handover/cad.py
python -B tools/handover/build.py
python -B tools/handover/drawings.py
python -B tools/handover/report.py
python -B tools/handover/package.py
node tools/handover/check.cjs
```

Recheck the geometry and all published findings after any source change. The site reads `website/handover-data.js` and `website/handover-files.js`. Retain superseded material in the private repository under `Old/` with its former path.
