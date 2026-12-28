# Stage 06 · Assembly review P01

[3D viewer](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#habitat/assembly) · [B-300 through B-312](../../primary-habitat/assembly/ASTRO-USA_Assembly_Review.pdf) · [Model packages](../../primary-habitat/assembly/) · [Next reviews](../../REVIEW_QUEUE.md)

Open index.html in the project root and choose **Explore the 3D assembly**. Use **Isolate** for an individual bay. Choose **Farm link** for a rack cutaway, then **Telescope** and change extension. In **Walk inside**, focus the drawing and use WASD, arrows and drag. The map and floor transfer are for checking orientation. The separate walking and driving game is scheduled for Stage 29.

## Coordinate systems and scope

- Assembly-register.csv records the four neutral assemblies, their exact bounds, solid counts and uncompressed STEP hashes. Open one of LR1 and LR2 at a time. PACK and DEPLOY show independent samples. Their mass, launcher compatibility and restraint design remain open.
- STEP coordinates are millimetres. DXFs and schedules use metres. For a combined model insert ZC01 and LR2 without rotation or translation. Their common origin lies below the hub at C-108 local (84.755, 204) m. Site coordinates in ZC01-use.csv remain in the C-108 frame. The source polygon is a planning trace. It cannot locate foundations or establish setbacks.
- The Zucrow proposal extends H by 6 m into its parent block D. Sheet B-312 supersedes the original H reservation for this assembly. The two PV areas reserve land only. The independent control building, yard, rover, service lane and range are spatial allowances. Confirm actual access and sight lines with Purdue.
- A-200 series P02 tests alternative footprints on the original comparison pad. Nominal LR2 plan depth is 62.50 m. Measured model depth is 31.198 − (−31.198) = 62.396 m. Keep the larger planning allowance. The A-series wall-pocket options are alternatives to the B-series allocations. Counting both in the same space would overstate capacity.
- Each Link-furnishings row belongs to a module in Link-modules. Multiply usable length by 0.40 m and three tiers for the nominal lower shelf area. No credit is taken for the upper lockers. Pilot and expansion are alternative states. Keep growing hardware clear of the joint zones, vestibules and side openings. Trays are removed before any sleeve movement. Deck continuity, locking, drainage, moving seals and service connections still require design.
- Read B-308 for calculations and B-309 for sources and remaining verification. The models are preliminary fit studies. They do not establish food or power autonomy, accessible discharge, assembly sequence, pressure capability, flight suitability, safe construction or permission to occupy.

## Rebuild and check

Run from the repository root with Python 3, CadQuery 2.7.0 with Open Cascade, ezdxf, Pillow, ReportLab, PyMuPDF and Node.js. The drawings use Inter, DM Mono and Space Grotesk. Adjust the local font directory at the top of the drawing scripts if necessary. The figure directory below is outside the repository.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 tools/layout/schedules.py
python3 tools/layout/drawings.py
python3 tools/layout/check.py
node tools/layout/check.cjs
python3 tools/assembly/check.py
python3 tools/assembly/export.py
python3 tools/assembly/zucrow.py
node tools/assembly/plates.cjs ../cad6 1800
python3 tools/assembly/sheets.py ../cad6
node tools/assembly/check.cjs
python3 tools/assembly/doccheck.py
node tools/website/queue.cjs
```

The exporters reopen STEP solids. Timestamps and drawing identifiers may change on rebuild. Regenerate the registers and web manifests together. The interactive renderer uses triangles from the source solids, with detail reduced for site and walking views. Use the neutral files for dimensional review.

The static overlap check screens LR1, LR2, PACK and DEPLOY. It skips disjoint bounding boxes, objects fully within a tubular void and previously evaluated relative placements. It tests the remaining pairs with Open Cascade common volumes and flags values above 0.1 mm³. Separate checks measure the two gaps at U-A3 and U-A4. This does not test motion sweeps, tolerances, structural performance, material compliance or physical rescue paths. Site area tests use the separate top-level rectangles without adding subdivisions twice.

For a quick check on a downloaded copy run just check.cjs and doccheck.py from the assembly commands above. These exercise 108 round trips, side limits, transfer corridors, three slider positions, seven rendered views, the file manifest, drawing borders, CAD units, archives, link counts and site arithmetic.
