# Stage 08 · Instrumentation and Zucrow P02

Use the [review set](../../primary-habitat/instruments/ASTRO-USA_Instrumentation.pdf) with the [schedules and five DXFs](../../primary-habitat/instruments/Stage08-Review.zip). The site and habitat share the ZR1 hub origin. STEP uses millimetres. DXF model space and the CSV coordinates use metres. Print the 36 × 24 in review sheets at actual size and check the scale bar. These are coordination drawings for an unoccupied design review. No construction, purchase or crew release is implied.

## Compare P02 with P01

1. Load the [new habitat](../../primary-habitat/instruments/ASTRO-USA_ZR1_P02.zip) with [the Stage 07 site](../../primary-habitat/mockup/ASTRO-USA_ZC01_P02.zip). Do not superimpose a second habitat. The viewer loads zucrow-flex.js. The old zucrow-one.js stays available for the archived checks.
2. Inspect the three highlighted cylinders at (−24.75, +23), (+24.75, +23) and (−24.75, −23) m. The remaining corner already has a bay. Each 8.50 m shell has two end connections, a support, rails and four panel blanks. The role selector labels a proposed use until refresh. It adds no power, water, occupancy, crop or structural allowance. Submit a fit and load review when a role is selected.
3. Compare I-501 through I-503 and ZR1-P02-datums.csv with the six new connections. Keep the door sweeps, transit route and rescue space clear. The 170 proposed racks and 300.36 m² of shelf replace the earlier counts. Resolve storage for 135 lockers before allocating trays. The longest shortest route to a proposed threshold is 34.4 m. With one modelled segment unavailable the maximum rises to 51.4 m. Include discharge to grade in a separate safety review.
4. The solid screen tested 1,800 distinct placement pairs above a 0.1 mm³ reporting threshold and found no reportable intersections. The exported STEP reopened with 430 placement groups and 6,238 solids. Neither that test nor the browser meshes test soil loads, pressure integrity, utility clearances or emergency evacuation. The two cover depths are visual studies only.

## Review instrumentation

- Start with Device-schedule.csv. A tag can be a component, a mounting provision, a channel endpoint or a sensor. Station centres are references. Verify mounting coordinates, representative sampling, access, cable service loops and separation from moving hardware in the detailed design. LG1 through LG6 designate gallery sectors. Keep connections off moving sleeves.
- Match each SKU to Instrumentation-BOM.csv. Count active units plus initial spares once. Bulk cable, isolators, termination packs and annual services are allowances. Mission-crosswalk.csv replaces the overlapping Stage 02 allowances. The 12 screen channels in Demo-map.csv remain simulated. The proposed camera positions have audio and recording off. Review sightlines with hatches open before commissioning.
- Trace each powered endpoint in Copper-drops.csv to its cabinet and optical branch. The cabinets fit the provisional power allocations. Cabinet B has only 12 W left. All eight optical ports are reserved. Survey exterior routes and prove power class, optical loss, UPS duration, grounding, failover and data retention. A separate life safety design is required. The crew terminal and the detached Mission Control workstations have no direct safety function.
- The equipment subtotal sums quantity × reference price for priced rows only. Open quotes remain blank. Use Evidence.csv for URLs and Integration-labor.csv for counts, assumed hours and proxy wages. The donated case removes 104 h of setup and retains 61.5 h of technical work. Both exclude final engineering, installation beyond the stated tasks, taxes, shipping and open items. Session prices can be exported. Use Service-log.csv for future witnessed checks.

## Rebuild and verify

Run from the repository root using [the assembly dependencies](../assembly/README.md), Node, Pillow, ezdxf, ReportLab and PyMuPDF. Adjust the Inter, Space Grotesk and DM Mono font paths in drawings.py if needed. For audits of the committed package run only the last two commands.

```sh
python3 -B tools/mockup/zucrow.py --flex --check --export
python3 -B tools/instruments/build.py
node tools/instruments/art.cjs ../cad8
python3 -B tools/instruments/drawings.py ../cad8
python3 -B tools/instruments/check.py
node tools/instruments/check.cjs
```

The first command rebuilds the STEP and checks the solids. It can change archive timestamps and the digest. Regenerate the dependent files as a set. The final two checks validate the saved digest, registration, route pairs, prices, privacy defaults, connections, drawing bounds and references, DXF units and dimensions, virtual portal travel, cover clearances, price editing and download sizes.
