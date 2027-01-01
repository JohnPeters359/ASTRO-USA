# Stage 23 · Mission Control and the M23 bill

[Explore Mission Control](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#control/building) · [Walk in](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#control/building/entry) · [Materials](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#habitat/materials) · [Room list](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#habitat/materials/rooms)

The proposed Zucrow location is a hypothetical preferred plot. It has not been confirmed or secured. M23 is a space and quantity study for six crew and two ground seats. It grants no pressure, electrical, occupancy, medical, rigging or construction approval.

## Model coordinates

Use one copy of ASTRO-USA_ZR7_M23.step and ASTRO-USA_ZC01_M23.step together at their original millimeter origins. +Y is study north. M23 keeps the reinforced P11 geometry and P05 plot coordinates. Earlier analyses retain their original inputs. Keep the level cover, solar overlay and brush overlays matched to the chosen depth. The independent upper support system still requires design and coordination.

The standalone Mission-Control-M23.step uses the southwest slab corner as its local horizontal origin. Add 147,000 mm to X and subtract 46,000 mm from Y to compare with the same building already in the site STEP. The slab top and 13 × 7 m apron meet at +30 mm. A-2301.dxf uses hub-relative meters. A-2302.dxf uses local meters with a separate hidden roof layer. Both drawings are schematic plans. The STEP controls three-dimensional placement. Final walls, door leaves, hardware, mobility clearances, utilities and foundations remain open.

## Read the quantities

Start with Materials.csv. Each specification names a source table and a drawing or schedule revision. Sources in the review ZIP retain their original subdirectories. Use the materials folder for sources beginning with materials/. Select All plus the chosen depth. Include Covered once for a 12 or 36 inch case. Never sum battery alternatives or combine the two cap quantities. For the Earth 12 inch case, the 90-day water figure describes cumulative makeup. It does not size a single tank. The mass-balance rows are a reference case, independent of a calendar start.

- Counted lines use model placements or an assigned count. An installed position may still need design.
- Allowance lines carry proposed purchasing quantities pending configuration and quote. Total includes the Spare column once.
- Reference lines describe parent quantities, operating demand, earlier scopes or quantities counted elsewhere. Exclude these lines from additional purchases.
- Open lines have no defensible quantity yet. Keep the work in the budget review.
- Option lines are separate comparisons. Reserve-menu alternatives and watch batteries need their own decisions.

Room decks use the nominal 3.20 × 8.16 m rectangle in the P11 file. Room-index.csv reports the sum of fit-out boxes, including new end cameras, compared with the earlier boxes. This displacement estimate does not establish habitable area or effective gas volume. Check ventilation again after final equipment selection. Terminal-check.csv transforms the issued face centers to the room axes and checks each width and height against local fit-out boxes. It excludes the other 32 faces, walls, ducts behind the face, service clearance, air throw and pressure loss.

Two CO₂ capture modules per train and one generator per train replace the original three-capture-unit plan. With one train, nominal removal is 7.4 kg/day against 7.176 kg/day. A 9.2 kg/day generator falls short in the 0.10% daily leak case. OG-B follows three connected segments from PW-01 to C-A6. Its two risers and routing allowance match the water schedule. The shared source still defeats full independence. New feed hardware is outside the issued tag list. Do not credit a redundant supply or certify pressure capability from this study.

## Operations and the planned game

The 3,987 watch tags include equipment states as well as sensors. Watch-mounts.csv maps each to a bill line and indicates how to interpret the coordinates. A station reference or a rack base does not define a drilled mounting hole. Camera-coverage.csv distinguishes 75 CAD brackets, five hub and tunnel views, one proposed outside entrance viewpoint and 31 station references. Operational channels are simulated, read-only while linked, with no recording, microphones or crew approval step. No real devices are attached. Test masks, movement and coverage before installation. Private rooms are excluded. The tour is independent of the camera desk.

The Stage 29 game should reuse Control23.world, local, origin, entries, blocks, clear and stops in website/mc23.js. The player uses a 0.23 m radius and 1.65 m view height. Door leaves and handles are hidden during the tour. Paths through the south entry and both east rooms have been checked at 50 mm spacing. Use local coordinates at the building, then return to the site collision model on the apron. The isolated tour boundary in allowed() is only for the building preview. Keep the yard and driving course separate. Verify the yard approach and re-entry for Earth, Moon and Mars in the whole-site game.

## Reproduce in the repository

Run the following commands at the repository root with the same CAD libraries and fonts used by the prior stages. STEP metadata can change on re-export. The registers correspond to the packaged files. Rebuild the two STEP assemblies only when geometry changes.

```sh
python -B tools/materials/build.py
python -B tools/materials/ground.py
python -B tools/materials/takeoff.py
python -B tools/materials/drawings.py
node tools/materials/render.cjs
python -B tools/materials/report.py
python -B tools/materials/package.py
node tools/materials/check.cjs --all
node tools/operations/check.cjs
```

Review the report and totals after any change. The tests check the geometry interface, references, counts, synthetic camera projections and navigation. Earlier FEA and CFD have not been rerun for this fit-out. Grade discharge from all 14 perimeter landings remains unresolved.
