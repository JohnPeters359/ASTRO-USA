# Stage 13 · P07 cover, pressure and waste recovery

Use the seven sheets in ASTRO-USA_Review13.pdf. S-1001 and R-1002 are editable DXFs in hub-relative metres. North is +Y in this study. The reference geometry is Stage 12 ZR7 P07 on ZC01 P03.

## Surface and access

Insert either STEP skin from ZR7-Level-Cover.zip at the assembly origin in millimetres. The outer skin has an open underside. The flat crest lies 304.8 mm or 914.4 mm above the 6,090 mm hub. Both choices run continuously above all three farm wings, the 16-room core, galleries, tunnels and north airlock. The exposed dock, 16 landing slots and two shared corner clearances are geometry reservations. Two wells in the southern core need independent discharge to grade. The toe approaches within 0.5 m of three pad edges. Resolve actual land needs, drainage, slope stability, retaining structures, service routes, overhead penetrations, vents and emergency access before fixing this footprint.

The public map and 3D site share a material selector with the habitat. Earth soil, lunar regolith and Martian regolith change surface appearance. The cover control changes geometry. Use the floor plan or cutaway for internal inspection. The section is schematic with exaggerated vertical scale. Do not derive fill quantities or shielding performance from these studies.

## Loads and verification

R07 sets the full internal structural range at 0.5–2.0 atm absolute. Atmospheric pressure on each side is absolute. The signed difference is inside minus outside. Calculate gas loads independently of the appearance selector. Pressure-cases.csv crosses five internal states, five external states and three cover conditions. The repeated gas loads let the structures team assign separate gravity, fill, groundwater, thermal and local loads. No soil pressure is subtracted from the pressure differential.

The two required vacuum comparisons give 50.6625 and 101.325 kPa outward. The high bound gives 202.65 kPa outward. Compare standard air and the project's separate 99.2 kPa Zucrow proxy. Neither is a site extreme. The 8.2 and 10.2 psia study points are NASA concepts. Selection of a crew atmosphere remains open. See Pressure-sources.csv.

Load-checks.csv compares the analytic end force against triangulated projected areas for 32, 128 and 512 sides. The other check sums the horizontal projections of a half barrel. The ideal closed cylinder uses a reference radius of 2.03 m from the bay envelope. The CAD skin space includes nonstructural systems. Signed hoop and axial resultants are forces per unit length. These calculations cannot establish material stress, collapse, wall capacity or allowable pressure. See Hatch-loads.csv and Structural-basis.csv. Physical mock-ups remain at ordinary room pressure. No test or occupancy is authorized by this release.

## Resource accounting

Every gas mass in Daily-balances.csv is kg/day. Columns ending Eq are CO2 mass equivalents, with elemental C equal to 12/44 of that mass. Food quantities use the ingredient basis in Full-crops.csv. Usable energy is the surviving harvest before storing surplus. For each crop deduct storage loss from usable yield, fill its daily menu quantity, then optionally retain some or all surplus. Quarantine spoiled stocks with zero return credit. Count remaining crop carbon once. The calculation uses the P07 dry fraction and the existing 10% handling loss. The historic wet column actually records non-menu dry mass.

The balance treats steady crew metabolism as fixed with outside food replacing shortfalls. Use the analytical chamber proxy for oxygen. The independent solids stream is 0.234 kg dry per day at 41.89% C. For the primary case apply 0.96 to eligible crop carbon and 0.90 to separate solids carbon. The liquid allowance carries forward 0.04510275 kg CO2 and 0.3338736 kg O2 daily. Disabling it removes both terms. For no makeup, bisection finds the common yield fraction where added gas falls to zero. Net chamber oxygen includes oxidation. Pressure effects, time lag, batch timing, leaks and thermal performance require separate evidence.

P07 still needs 0.793466 kg CO2/day or 23.804 kg for 30 days before reserve, losses or tankage. Plan a separate approved supply. Full capture of both eligible streams leaves 0.065 kg/day unresolved in the inherited model. This residual calls for reconciling dietary carbon with actual crew outputs and inventory changes. Do not infer an unavoidable physical loss from this estimate. During total biological failure use the independent Stage 10 air capacity targets and Stage 12 reserves.

The three-day peak for each crop uses all rolling windows in its repeating lot calendar. Wing bounds add separate maxima even when peaks do not coincide. Food hold calculations assume pooled three-day demand and adequate timing stock by ingredient. Wet density, harvest timing, inactive biomass, existing waste, cleaning, spares, other disposal classes, unmodeled uses and required space must be checked independently. A collection quantity is separate from the process recovery credit. The 72-hour study assumes no outgoing shipments. The source and destination of every transfer remain subject to containment review.

Use the blank gas and inventory logs with approved measurements. Resolve all outlets, unknown species, storage and timing before comparing carbon recovery. Keep nutrients, water and gas inventories separate. Report uncertainties, detection limits, gas phase, calibration, unmeasured streams and the material remaining in the system. Never credit an unmeasured return. Utility loads are placeholder allocations. Sources.csv, Gas-points.csv, Segregation.csv and Review-gates.csv describe the evidence required.

## Reproduce from repository root

Use Python 3, CadQuery, ezdxf, ReportLab, Pillow, PyMuPDF, Inter, Space Grotesk and DM Mono fonts and Node.js. Set the font directory in sheets.py for your system. The P07 calculation and rendering data must already exist.

```sh
python -B tools/waste/cover.py
python -B tools/waste/services.py
python -B tools/waste/pressure.py
python -B tools/waste/sheets.py
python -B tools/waste/package.py
python -B tools/waste/check.py
node tools/waste/check.cjs
```

The exported STEP and DXF files may have new serialization identifiers after regeneration. Rebuild the file manifest last. Retain prior website files in Old/ at their original relative paths when publishing a replacement. Keep that tree out of the public site.
