# Stage 05 · Layout study P02

[Interactive layout](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#mission/layout) · [19-sheet PDF](../../primary-habitat/layout/ASTRO-USA_Layout_Review.pdf) · [CAD and schedules](../../primary-habitat/layout/) · [Team action list](../../REVIEW_QUEUE.md)

Open the root index.html and choose **Mission → Layouts** for offline use. Select a bay or use the room menu. Try **A only**, **B only**, **Block one link** and **Add X3 + X4**. The separate-routes option assigns different targets without shared gallery junctions. A single door may reach a closer target on its own. The optional pair is an alternative lower-level calculation.

## Model basis

The first letter gives the linear (L) or four-arm radial (R) arrangement. The next letter gives the reference 4.30 m cylinder (R) or the wide 4.70 m alternative (W). The suffix is pilot (1) or expanded (2). Use LR2 for the first full assembly and LR1 to start the expansion study. Compare alternatives separately. Adding their bills or door counts together would overstate procurement.

The coordinates are local metres. The origin is the centre of the vertical hub. +Y is up the drawing. The 90 × 70 m pad stays fixed between phases for each arrangement and shell size. The final envelope centres within it. Align the pad to the Stage 03 H reserve by translation at Zucrow and a quarter turn at Discovery. Convert between international feet and metres with 0.3048 m/ft. Do not scale the aerial imagery for setting out.

| Sheet | Read first |
| --- | --- |
| A-200 | Decision and linked drawing index |
| A-201 to A-206 | Matched expanded lower, pilot lower and upper plans |
| A-207 to A-210 | Roof projections and barrel elevations |
| A-211 and A-212 | Transverse stack and matching door interfaces |
| A-213 | Normal path, lost link and proposed X3 transfer |
| A-214 and A-215 | W alternatives |
| A-216 to A-218 | Room allocations, calculations, review gates and references |

Each DXF is independent model space in metres. Read the PDF alongside it. Print ARCH D at 100% and measure the 4 inch check bar. Plans retain P02 bay IDs, with new locations and explicit connection space. The upper floor is reserved for six dry positions. The access study void V-B3, stair blocks, connecting galleries, landing space, rover apron and staff building are outside the 19 or 39 module count. Budget for them separately. Roof PV receives no generation credit.

## Doors and handover

- Every horizontal cylinder has two opaque end doors with a common connection allowance. A is inboard, B is outboard. Both directions of travel are possible at either end. Keep approach, release, isolation and seal access available. The airlock requires its own safe operating sequence. The hub has two secured axial door positions in addition to side ports.
- The two door rows give face and gallery-centre coordinates. Use them with the module positions and service runs. A connection allowance does not guarantee an empty site beyond that end. Check the adjoining space in all three dimensions, including exterior landings, stairs, loads and utilities.
- X1 and X2 mark lower exterior faces. S1 and S2 mark upper stair entries. X3 and X4 are candidate exterior doors across a gallery aligned with a module end. Connecting a new bay there removes the old landing. Model the new escape route and obtain acceptance before withdrawing an existing route. Maintain protection during construction.
- Use the stowed and deployed geometry for both end interfaces in Stage 06. Keep the floor transition from the elevated first level, service crossovers, support frame and landing clearances visible. Test a crew passage, supply cart, assisted return, litter turn and door operation with lost power at full scale in Stage 07. Record all failures. Recheck fire protection, compartment boundaries, accessible evacuation, discharge and staffing in Stage 22.
- No pressure differential, HVAC performance, vehicle docking, occupant load, fire rating, accessibility approval or construction release is implied. A Moon or Mars extension needs a separately reviewed pressure boundary and safe receiving volume.

## Calculations and limitations

A-217 shows the arithmetic. The reserved rectangle includes X1/X2 landing footprints, the lock and the rover apron. The building spans omit exterior landing and rover allowances. Neither rectangle is finished floor area. A negative margin means the footprint extends past the pad. The 3 m edge strip is a planning sensitivity. The two additional landing reservations and the future barrels represent mutually exclusive uses of the same positions. The next gallery, accessible route, grading, canopy and landing would need additional area.

Gallery area is the union of 4.00 m plan allowances for 3.80 m round cylinders with port faces, excluding hub spurs. Check a 0.40 m overhead utility band separately from the clear passage. The area and volume of the new links will affect support mass, transport, power, ventilation, leakage and cost. The original energy, cost and mass cases have separate boundaries. Reconcile them before claiming full-site capacity.

Each route starts at a bay centre, follows one end to a gallery centreline, then follows a rectilinear network to a target. The graph splits at intersections, door stations and target stubs. It excludes travel through another occupied bay, hub, lock or vehicle. The paired calculation splits junctions into entry and exit nodes and allows one path through each. The stress calculation removes one segment at a time and permits a change of door. Removing an unused link cannot invalidate an existing shortest path, so the generator only needs to test the segments on one shortest path. The independent check recomputes distances from every target for every gallery cut and both door closures.

These are route lengths in a clear model. Include the farthest occupied point, actual partitions, door swings, vertical travel, exterior route and common fire or smoke exposure before drawing safety conclusions. Check landings outside the drawings against current Purdue and code requirements. See [sources and scope](../../primary-habitat/layout/Layout-sources.csv).

## Reproduce or verify

From the repository root, run the checks with Python 3, ezdxf, PyMuPDF and Node 20 or later.

```sh
python3 tools/layout/check.py
node tools/layout/check.cjs
```

To regenerate, first install ReportLab and Pillow and provide the Inter, Space Grotesk and DM Mono font paths in drawings.py. Keep the existing P02 bay register. Then run the following commands and repeat the checks above. DXF metadata and archive timestamps can change when rebuilding.

```sh
python3 tools/layout/schedules.py
python3 tools/layout/drawings.py
node tools/website/queue.cjs
```
