# Design basis for Stage 10

This is the T10 equipment study inside the ZR1 P04 ground analog. All dimensions and service reservations are for team review. No pressure, fire, breathing-air, electrical, medical, permitting or occupancy release is implied. The operator exercise does not communicate with any real appliance or camera.

## Reproduce from the repository root

Use the Python environment for the Stage 07–09 generators, including CadQuery, ezdxf, ReportLab, Pillow, PyMuPDF and the Inter, Space Grotesk and DM Mono fonts referenced by [sheets.py](sheets.py). The viewer and JavaScript checks use plain JavaScript and Node. Exporting a new STEP changes embedded timestamps and checksums. Keep all generated registers from the same run.

```sh
python3 -B tools/mockup/zucrow.py --farm --check --export
python3 -B tools/instruments/build.py --farm
python3 -B tools/farm/tower.py
python3 -B tools/farm/study.py
python3 -B tools/farm/sheets.py
node tools/website/queue.cjs
node tools/farm/check.cjs
python3 -B tools/farm/check.py
```

The earlier generators keep their previous behavior without the farm switch. Tests in tools/controls use the P03 fixture. The site loads the P04 fixture. The assembly generator exports compact rack envelopes. T10 exports each detailed, colored component with a common origin at the center of the base. CSV placement coordinates are in metres and local part bounds in millimetres. For insertion, rotate the tower about its local vertical axis by the scheduled yaw, then translate the base center to the scheduled coordinates. Suppress the corresponding envelope first. Verify which face opens to the aisle. Unmodeled supply fittings, joint clearances, tools, and panel access require a fabrication review.

## Review the numbers

- [Drawings and arithmetic](../../primary-habitat/farm/ASTRO-USA_Farm.pdf) contain tower and room plans, duty points, failure checks, reserve calculations, costs and evidence. The [references](../../primary-habitat/farm/Farm-sources.csv) record how each source was used. H references cover controlled-environment research. A references cover NASA and the existing mission basis. C references are price and performance comparators.
- [Tower-BOM](../../primary-habitat/farm/Tower-BOM.csv) contains alternative scopes. Select exactly one. Blank prices are open. The proxy lamp price and the custom fixtures represent the same function. Replace the proxy cost once the correct dimensions are quoted. RACK and BUS are included in the instrument schedule. Retain the 13 watch-kit and two collector spares in that schedule. R1–R6 describe safety functions whose detailed costs are still open.
- [Plant-air](../../primary-habitat/farm/Plant-air.csv) models net daily demand. The upper area estimate uses the 25 m²/person end of the NASA screen. Multiply productive m² by 0.82/25 to get the indicative O₂ ceiling. Convert the measured or assumed molar quotient to mass ratio r by multiplying by 32/44. The smaller of the available CO₂ and the ceiling divided by r limits removal. Multiply this removal by r to estimate oxygen supplied. A scenario with the ratio needed for full closure tests an assumption. It is not a measurement.
- Apply these balances over complete crops and lit/dark cycles. Track all imports, losses and sinks once. If another process produces CO₂ by consuming oxygen, include both terms before comparing percentages. Track discarded biomass, trapped carbon, water vapor and nutrients independently. For each interval, retained mass equals prior inventory plus all production and imports less crew, process, purge, lock and leakage losses. Allocate no credit for recycling nitrogen through photosynthesis.
- [Air-reserve](../../primary-habitat/farm/Air-reserve.csv) starts with zero crop and reactor credit. The interactive test removes equal numbers of generator and scrubber equivalents. A rate comparison cannot prove hardware fits, independence, adequate mixing, regeneration capacity, safe transients or continuous operation. A backup inventory alone cannot sustain an occupied cabin.
- [Sizing-screen](../../primary-habitat/farm/Sizing-screen.csv) tests 54 area cases. Area required = six times the larger of a chosen food proxy and 25 m². Subtract optional link area after dividing by productive fraction. Divide remaining area by 9.6 m² per bay, round up and add unavailable bays. One primary position per farm bay plus 16 others is a placeholder for comparing designs.
- The [location register](../../primary-habitat/farm/Tower-locations.csv) and [gallery audit](../../primary-habitat/farm/Gallery-audit.csv) distinguish the base and optional equipment. Every gallery position is either allocated to displaced storage or held for later work. No tower on a moving sleeve gets crop credit. A dry unit on a sleeve still needs a temporary home before retraction.

## Next engineering decisions

1. Start with one unoccupied bench rack. Measure actual pump power, pressure drop, each return, leakage, dark intervals, daily water use and illumination at each shelf. Verify ease of access and both end approaches with an empty frame.
2. Review the menu, crop geometry, mature mass per unit time, crew effort, heat, condensate, tank displacement, supplemental provisions and all biological gas terms in Stages 11–16. Obtain measured daily and peak data across the actual growth and maintenance schedule.
3. Check supply, storage, airflow and structure in Stages 17–20. Stage 21 will resize the habitat for six and rerun affected analyses. Keep two people per cabin and all essential rooms, including hygiene, medical, exercise, quiet space, kitchen, science, repair, storage and emergency services. Keep Mission Control separate. Carry physical unknowns as open constraints.
4. Stage 22 reviews life safety and operability of any changed layout. Stage 23 will replace the original Primary Habitat concept and its area figures with the current integrated CAD, recalculate quantities and update both virtual camera views and proposed mounts. Keep the legacy revision records traceable.

