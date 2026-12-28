# Stage 07 • Crew fit and single-floor Zucrow

Open [the assembly](../../index.html#habitat/assembly/cover) for the cover comparison. The individual models and records are in the [fit lab](../../index.html#habitat/mockup). [M-400 through M-415](../../primary-habitat/mockup/ASTRO-USA_Mockup_Review.pdf) give the proposed dimensions, assumptions, references and calculation steps.

## Review order

1. Check positions in ZR1. Insert the ZR1 and ZC01 P02 STEP files together at the same origin and scale, in mm. The site grid places the hub at (84.755, 204) m. DXF sheets use metres. The site is a planning outline. There is no surveyed property boundary, airport clearance or grant of land.
2. Inspect the roof layer using Exposed, 12 inches or 3 feet. Choose Earth, Moon or Mars independently. The viewer renders a smooth mound with vertical cutouts, allowing for access to X1–X4, the rear transfer and top hub hatch. It disappears for interior, isolated, cut and split views. The roof offset is nominal. Texture, rounding, stepped shoulders and access cutouts make thickness variable. The mesh is excluded from CAD, shipment, quantities and performance calculations.
3. Substitute individual details for corresponding schematic placeholders. BAY and LOCK local zero is deck centre. See M-402 for U-A3. Align LOCK with global +X at x = 33.645 m, LINK at 36.39 m, CAB at 39.99 m, all at y = 0 and z = 1.5308 m. The parked CAB floor datum is its rear face. RING is a loose gauge. SUIT is an inert size study. The browser draws lightweight triangle meshes from the solid definitions.
4. Check the 37 bay centreline routes in ZR1-routes.csv. Each has distinct A and B paths. The worst case is the longest of the shortest paths after loss of one gallery or approach segment. Maxima stop at the proposed side thresholds. Both a complete discharge path and a rescue plan remain open. The hub, lock, terrain field and external endpoints require separate checks. See the numbered source register for the hatch visibility issue. A video display serves the analog crew study only.
5. Review the exceptions in Clearance-matrix.csv and Transit-tests.csv. A failed stationary square test warrants a larger space or a translated path test. It cannot establish that every motion is impossible. A positive result provides no human-use or emergency-egress approval. Reference reserves are study assumptions. Motion-checks.csv covers sampled rigid-body positions in the absence of live loads or contact. Never rely on a trial pin, loose bridge or gap marker as restraint.
6. Plan the flat exercise with Trial-log.csv. Leave hardware, unpriced equipment and facilities as open quotes. The two material rates and editable time assumptions cover an unoccupied floor outline only. Document any change to access, locks, guides, releases, garment fit, cabin or rescue route. Obtain appropriate engineering and facilities review before physical activity.

## Rebuild

Run from the repository root using the [Stage 06 prerequisites](../assembly/README.md). The figures script uses Node and Pillow. For drawing regeneration adjust font paths for Inter, Space Grotesk and DM Mono in sheets.py if needed. Keep generated PNGs outside the repository. The title block uses a 36 × 24 in sheet. Verify its 4-inch scale bar at actual size.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 tools/mockup/zucrow.py --check --export
python3 tools/mockup/terrain.py
python3 tools/mockup/geometry.py
python3 tools/mockup/motion.py
python3 tools/mockup/fit.py
python3 tools/mockup/plan.py
node tools/mockup/figures.cjs ../fit-art 1600
python3 tools/mockup/sheets.py ../fit-art
python3 tools/mockup/check.py
node tools/mockup/check.cjs
```

The last two commands can also audit the checked-in package without regenerating the CAD. Regeneration updates the associated geometry and manifests. STEP headers and archive timestamps may change file hashes. Rebuild downstream files together.

## Evidence boundaries

The ZR1 solid screen found zero intersections above 0.1 mm³ among 1,300 distinct placement cases. Its reopened STEP contains 6,115 solids in 427 placement groups. The six detail models contain a separate 256 solids. A discrete motion screen tested 50 stations. Adjacent assemblies with no candidate bounding-box overlap contribute zero exact pair tests at that station. These checks exclude continuous movement, deformation, manufacturing tolerances, loads, pressure seals and site services.

For the cover cases in Stages 15 and 20, compare the exposed assembly with 304.8 and 914.4 mm using measured material properties. Check a separately supported canopy as well as direct fill. Maintain open portals, drainage, ventilation and access to buried equipment. Record temperatures, conditioning loads and structural responses separately from particle transport and dose. Leave uncomputed values blank. No physical observation, structural rating or radiation reduction has been inferred from these drawings.
