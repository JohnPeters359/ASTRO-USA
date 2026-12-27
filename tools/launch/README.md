# Stage 04 · Transport study

[Open the six sheets](../../primary-habitat/launch/ASTRO-USA_Launch_Review.pdf) or open index.html and choose **Mission → Launch & deployment**. The browser operates offline. Its input changes stay on that page. The files in [the study folder](../../primary-habitat/launch/) describe the baseline only.

## Decisions and scope

Use R for an initial space claim. Hold the W alternative open until the room mock-up settles the 12 × 8 ft requirement. Model a 3.20 m wide deck in R, the 4.70 m cylinder in W and a bypass around the hub. The two external frames in F consume the gap between adjacent bays. Compare the folded configuration with K before allocating that space. S is one 60° panel and its shipping allowance. It travels flat for the road width check. The launch profile uses the circumscribed circle around the original bounding rectangle plus a uniform radial allowance. Recalculate for a rectangular crate with square corners. E assumes a stowed target without a tested packing ratio.

The transport register reads the P02 bay schedule. Pilot and expanded cases are mutually exclusive. The hub and airlock each get their own row. B3 remains an access void. A bay tag is a geometric allocation. Connectors, deployable structures, utilities, parked rover equipment, separation systems, transportation fixtures, foundations, assembly equipment, spares and tools all need separate mass statements or confirmation of inclusion. The campus Mission Control building stays outside this manifest.

## Assumptions and arithmetic

- Metres and kilograms throughout. One DXF model unit in T-101, T-102 and T-103 is one metre. Set units explicitly before importing into the campus drawings, which use international feet. Drawings for comparison only. Each T-sheet uses a separate diagram origin.
- For a centered cylindrical package, add 0.10 m per side and 0.15 m per end. Add the provisional 0.40 m stack below when measuring top height. The plotted rectangles include the full diameter at each end. The support block is a reserved volume. CAD must still check the actual interface and every protrusion. Stowed-length and restraint controls vary this geometry without changing the baseline mass.
- For a decreasing radius, inspect the top station. Interpolate Starship between the historical tabulated points. Take the minimum New Glenn high-capacity diameter only to 11.43 m. Do not mix in the standard adapter geometry. Beyond either published study boundary return unknown. Where a mass, trajectory or current CAD is missing, do not infer a clearance.
- Multiply the ISS reference mass in pounds by 0.45359237, round to whole kg, then multiply by 1 + kit fraction. The 10% kit is an adjustable scenario across all legs. A real mass budget must replace the fraction with items retained and jettisoned by leg. There is no savings assigned to folding. The comparison uses the same proxy for the bays to isolate the dimensional change. W, E and S are unweighed.
- The web chart uses the selected mass and kit fraction. The comparison limit minus the packed mass gives each delta. Divide the lunar limit by 1 + kit fraction to obtain the maximum bare mass. LEO, injection, landing and offloading require independent evidence. No modeled number qualifies a launch, determines a mission price, or revises the earlier lunar cost workbook.
- The source register links agency and provider references. The older guides describe published configurations. Request current provider keep-in geometry, mass properties, loading and separation requirements before drawing flight conclusions. T-104 shows worked examples. Handover-checks.csv names the review owners and evidence still needed.

## Reproduction

Run from the repository root. Use Python 3.10+, ReportLab, Pillow, ezdxf, PyMuPDF and Node 20+. The drawing script uses the same Inter, Space Grotesk and DM Mono TTF paths as the site drawings. Set the font directory to your licensed local installation if different. The supplied generated files work without rebuilding. Avoid mixing drawing revisions. The scripts regenerate outputs in place.

```sh
python3 tools/launch/model.py
python3 tools/launch/drawings.py
python3 tools/launch/check.py
node tools/launch/check.cjs
python3 tools/site/check.py
node tools/site/check-site.cjs
node tools/website/queue.cjs
node tools/website/check.cjs
node tools/website/check-mission.cjs
sha256sum -c SHA256SUMS --quiet
```

The Python generation order matters. model.py builds the six CSV files and the inputs for the browser. drawings.py builds the PDF, editable CAD, archive and web file sizes. The dimension checks audit the saved DXFs and the physical print scale. The browser checks exercise every option across three destinations and compare its default answers to the Python calculation.
