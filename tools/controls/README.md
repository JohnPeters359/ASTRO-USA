# ZR1 P03 · Quarters and controls

[Open the review drawings](../../primary-habitat/controls/ASTRO-USA_Controls.pdf) or start the [local explorer](../../index.html). The current Zucrow configuration lives in **primary-habitat/controls**. The historical P02 instrument release remains in **primary-habitat/instruments**. The P02 site terrain and detached Mission Control building are unchanged.

## Cabin design

U-A3, U-A4 and FX-01 house two people each. Keep the other two FX bays available. The unchanged flight-sized envelope in this study is 8.50 m long by 4.30 m outside diameter. The 8.26 × 3.20 m deck gives 26.432 m² per cabin before fittings, or 79.296 m² for the three. The conversion reallocates existing floor space. Crew, route, rack and food-production assumptions stay at the P02 baseline. No off-world structural or launch qualification is implied.

1. Open the ZR1 P03 assembly and ZC01 P02 site at a common origin in millimetres. The assembly uses a simplified shell, support and furniture insert for each cabin.
2. For more detail, hide the selected station's R and PAIR groups. Retain its SUPPORT. Insert BAY P03 once at that station. Rotate +90° about local Z and move the deck origin to the station coordinates in [Quarters.csv](../../primary-habitat/controls/Quarters.csv). Avoid counting both copies of the furniture.
3. For FX-01 the station is (−24750, 23000, 1530.8) mm. The TV centre is (1470, 1420, 1485) mm relative to the deck. Rotating and translating gives (−24750 − 1420, 23000 + 1470, 1530.8 + 1485) = (−26170, 24470, 3015.8) mm. Divide by 1000 for the device schedule in metres.
4. Inspect Q-601 and Q-602. The narrowest static gap between opposite berth pulls in the cross section is 2 × (784 − 8/2) = 1560 mm. The 1160 mm reference stripe is a circulation guide. Frames, leaves, door clearances, tolerances, furniture in use, mobility aids and passage to grade need physical review. The two DXF sections are separated by 6.2 m in model space.
5. Inspect the [fit-out](../../primary-habitat/controls/Cabin-fitout.csv). Each of the 42 interior solids belongs to one package. Principal sizes are CAD envelopes, without fastening, certification or installation allowances. The three retained screens and room control provisions overlap TV and DIM in the instrument BOM. Do not charge them twice. Seating, task lighting integration, supports, textiles, ventilation, labor and training remain open.

The revised STEP assembly reopened with 6,306 solids in 430 groups. The generator checked 1,886 distinct placement cases. The standalone detail reopened with 83 solids and passed 130 detailed pair checks. The two leaves were also checked at 90/5 + 1 = 19 angles with the stored handles and furniture. The screen uses 0.1 mm³ as its interference threshold. Sampling cannot establish continuous-motion clearance. Neither test simulates forces, human use, sealing, airflow or fire behavior.

## Exercise

Open #control and switch desks in one tab. A second tab starts an independent run. The simulation uses the existing synthetic field model and 12 published channels. The 15 preview choices combine six concept illustrations with nine CAD location views. They establish no camera optics or field of view. All start inhibited. The three cabins contain no cameras. No live feed, audio, recording, real controller write, remote network link or authentication service is present.

Use OP-603 through OP-605 for expected responses. The clock, the 300 ppm demonstration excursion, manual levels, expiry, daily schedule and sleep interval are test parameters. They do not prescribe exposure limits or circadian lighting. Ground sees the last snapshot while disconnected. Local operation continues. A lost link clears pending requests, and reconnecting copies the current state. Acknowledging an alarm only records awareness. Treat safety functions separately and have qualified reviewers assess the proposed hardware and privacy controls.

The instrument price basis remains in the [Stage 08 notes](../instruments/README.md) and the current Evidence.csv. The 1,287 earlier tags plus TV-FX-01 and GAS-FX-01 give 1,289. One three-output player replaces the two-output specification. These items need quotes. Only 35 initial lines have reference prices. Adding limited setup labor to $81,743.76 gives $84,577.68 with donated setup and retained review or $87,899.44 with paid setup. Neither amount includes a full cabin fit-out or a complete control system.

## Reproduce and check

Run from the repository root with the CAD, font and drawing environment used by the [mockup](../mockup/README.md) and [instrument](../instruments/README.md) tools. Node.js handles simulation tests and rendering. Python uses CadQuery, Pillow, ReportLab, ezdxf and PyMuPDF. The drawings use the same Inter, DM Mono and Space Grotesk font paths as the earlier sheets.

```sh
python3 -B tools/mockup/zucrow.py --quarters --check --export
python3 -B tools/instruments/build.py --quarters
node tools/controls/render.cjs ../cad9
node tools/controls/check.cjs --save
python3 -B tools/instruments/drawings.py ../cad9 --quarters
node tools/website/queue.cjs
```

For existing artifacts, run the following without regenerating the geometry. The Stage 08 checks cover the reference prices and unchanged wiring records. The new checks compare those records and verify the changed counts, transforms, cabin geometry, route and exercise files, manifest, archives, drawings and source links.

```sh
python3 -B tools/instruments/check.py
node tools/controls/check.cjs
python3 -B tools/controls/check.py
node tools/website/check.cjs
```

The CAD exports and DXF files include generated identifiers. Rebuilding can change file hashes. Regenerate the registers and the web index together. Do not release these sheets for fabrication or occupancy.
