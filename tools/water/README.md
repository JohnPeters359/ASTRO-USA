# Stage 12 · Connected Zucrow habitat and water services

The [eight-sheet set](../../primary-habitat/water/ASTRO-USA_ZR7.pdf) is the drawing index. ZR7 P07 and ZC01 P03 are a matched pair. Insert the two STEP assemblies at zero, with millimetre units and Z up. The site origin in the tract study is (91, 231) m at the hub. A-901, A-902, A-903 and W-906 DXFs are in hub-relative metres. North means +Y on this study grid. The [review bundle](../../primary-habitat/water/Stage12-Review.zip) contains the drawings, schedules and input tables. STEP files stay separate.

## Review the layout

- Each farm places 22 long bays in two banks across three galleries. F-W, F-E and F-S are the west, east and south prefixes. Numbers 01–11 start on the inner bank. The 16 core rooms include three shared two-person cabins, the galley, food inspection, research, a separate culinary room, utilities and backup life support. The central hub and north airlock sit outside the 82-room count.
- Use P07-crossings.csv for face-to-face tunnel spans. TN-N goes through a separate airlock to a 3.60 m rover sleeve. The exterior rover is a position allowance in the site STEP. The sleeve serves crew transfer. The vehicle stays outside.
- P07-routes.csv reports the shortest path from each bay center to a local threshold, then the longest remaining shortest path under a single blocked segment. A blockage outside the original shortest path cannot increase that distance. Pairs use separate ends and share no junction after the room. The maximum after one closure is 53 m. Other rooms are excluded from through routes. Egress to grade, smoke zones, traffic, landing separation at the south corners and accessible evacuation remain open.
- The 148 × 132 m pad is larger than the P02 study. The digitized boundary clears all study rectangles. This check does not establish property rights, utilities, setbacks or construction fit. The CAD interference screen uses the project assembly checks, including existing exclusions for nested parts. Detailed pressure interfaces, protective cover, supports and foundations need their own reviews.

## Review the model

The seven Stage 11 ingredient allocations keep 1,360 active trays in 1,480 positions. All wings include tomatoes. The 66 one-bay failures and three whole-wing failures assume the permitted carbon makeup and mature staggered crops. Every full-wing loss falls below the six-person target of 18,210 kcal/day. Retain stored food, independent air and water and the nutrition review. The material and electricity tables cover part of the farm only.

Farm makeup equals potential vapor minus released condensate plus moisture carried out with harvest. At 98% capture and 98% acceptance, 96.04% of potential vapor returns to the same farm. The external balance adds 17.4 L/day for six crew plus generator feed. It gives no credit for untreated water, rejected streams or crew wastewater. The result excludes startup fill, reserve stock, extra cooking, cleaning, laundry, EVA, unallocated lab demand and leaks. See Water-references.csv for sources and scenario assumptions.

Each raw receiver must have room for six hours at 1.5 times mean collection. The three clean tanks have separate duties. Preserve at least 60.03 L usable crew water plus 5 L medical and 21.24 L independent electrolyzer feed for the 72-hour case. These are screening values. They require quality, usable volume, mass, delivery, fault response and power verification.

Water lines in W-906 follow the corridor graph. Open individual LINE layers for a nominated plan and 3D risers. No pipe solids are included in the STEP. Survey separation, pipe sizing, containment, access, heat and support loads before installation.

## Reproduce

Use Python with CadQuery and OCP, ezdxf, Pillow, ReportLab and PyMuPDF, plus Node.js. The sheets use the same Inter, Space Grotesk and DM Mono fonts as Stage 11. Update the font directory in sheets.py on other workstations. Run at the repository root with the Stage 11 inputs present.

```sh
for step in build terrain12 farm12 hydrology stations sheets package check
do
    python3 -B "tools/water/$step.py" || exit 1
done
node tools/water/check.cjs
node tools/website/check.cjs
node tools/website/check-mission.cjs
node tools/food/check.cjs
```

The build exports and reopens each assembly. CAD export metadata can change the file hashes. Compare the STEP hashes with the registers from that run. The JavaScript check exercises the browser calculation functions, view geometry and file index against the independent schedules.
