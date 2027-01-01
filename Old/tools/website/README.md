# Maintaining the ASTRO-USA explorer

[Stage 29 game guide](../game/README.md) covers #game, 105 destinations, terrain and cover toggles, Mission Control desks, jumping, traversable banks and off-track driving. Run `node tools/game/check.cjs` to exercise the collision, route and rendering checks.

[Stage 28 training guide](../training/README.md) covers #training, the three tracks, retries, the final scenarios, the local progress record and the headless question checks. Use #training/crew, #training/ground or #training/build to open a track.

[Stage 27 handover guide](../handover/README.md) documents #site/handover and the engineering, reviews and models sections. #site/zucrow retains the terrain map. Zucrow is the only site evaluated in Stage 27.

[Stage 26 funding guide](../funding/README.md) covers #costs/funding, funding restrictions, relative schedule, editable scenarios and quote evidence by item. Use the same published C24 and O25 bases.

[Stage 25 operating guide](../operating/README.md) covers #costs/operating, annual dispatch, both staffing cases and recurring costs. Stage 27 uses the existing Zucrow design only.

[Stage 24 capital guide](../capital/README.md) covers the M23 takeoff, scenario calculator and review bundle. Use #costs, #costs/cover, #costs/ledger and #costs/basis. Earlier form controls remain at #costs/history and #costs/requests.

The site runs from the repository root. It uses plain HTML, CSS and JavaScript, with local fonts and assets. There is no compilation step. The navigation tabs use URL fragments, so they also work when the project sits below a path prefix.

[Stage 23](../materials/README.md) adds the fitted habitat and site, #control/building, #habitat/materials and #habitat/materials/rooms. Use the M23 data with the issued P11 and P05 base catalogs. The detached building shares its colliders and hub transform with the planned Stage 29 game.

[Stage 22](../operations/README.md) connects the P11 watch register, cameras and route review. Test `#control/ground/sensors/AIR-MC`, `#control/ground/cameras/CAM-112`, `#habitat/operations` and both desks during outages.

[Stage 21](../integration/README.md) adds the six-person simulator and archived case tables. Check `#habitat/sim`, `#habitat/sim/Moon-12-base-90` and `#habitat/sim/Earth-12-both-14`. Keep superseded public files in `Old/` in the private repository.

[Stage 20](../flow/README.md) generates the CFD grids, pressure-volume inventory, review tables and P11 boundary overlay after Stage 19. Check `#habitat/whole`, `#habitat/whole/West`, `#habitat/flow`, `#habitat/flow/gym-off`, `#habitat/flow/wheat-dryer-off` and the revised gas and backup pages. Run `python -B tools/flow/check.py` and `node tools/flow/check.cjs` before release.

[Stage 19 revision](../reinforce/README.md) updates P10 to P11. Run these generators after Stage 18. Preserve P09 coordinates and the P05 rack schedule. Check `#habitat/structure`, `#habitat/brush` and the covered site. Run `node tools/reinforce/check.cjs` and `node tools/structure/check.cjs` to verify the current revision and retained studies. Keep older dated studies for comparison. Serve the active site without `Old/`. When superseding a public file, preserve the prior bytes at `Old/<original path>` in the private project.

[Stage 16](../power/README.md) revises the Stage 12 geometry to ZR7 P08 and ZC01 P04. Run Stage 16 generators before Stage 17 to retain the closed core ends, continuous cover, updated stations and two solar fields. The plan, room selector, walkthrough, exit study, site view, farm and water calculators share the original identifiers and revised data. See `website/zr7.js` for routing. Earlier reviewed designs are retained as reference studies.

[Stage 13](../waste/README.md) adds the shared material and level cover controls, the pressure load comparison and the recovery study. Check #site/zucrow/cover, #habitat/assembly/zucrow/cover, #habitat/pressure and #habitat/waste. Run node tools/waste/check.cjs after updating the manifest.

[Stage 19](../structure/README.md) replaces the active assembly with ZR7 P10. Run its generators after the earlier engineering studies. Preserve P09 room coordinates and P05 solar field schedules. Check `#habitat/structure` and `#habitat/battery/moon` with `node tools/structure/check.cjs`. Keep the dated study files as reference inputs. Serve the active site without `Old/`. When superseding a public file, preserve the prior bytes at `Old/<original path>` in the private project.

[Stage 16](../power/README.md) adds `#habitat/electrical` with hourly charts, three modes, discharge windows, feeder and isolation checks. For the historical P08 layout use `python -B tools/power/geometry_check.py` before Stage 17. Run `node tools/power/check.cjs` and `python -B tools/power/check.py` after regeneration. Hourly ZIPs are linked individually in the explorer and Library. Keep `Old/` private.

[Stage 15](../thermal/README.md) adds `#habitat/cookbook` with day, meal and cooked yield controls, and `#habitat/thermal` with two layouts, three worlds, three cover selections and four chart windows. Run `node tools/thermal/check.cjs` and `python -B tools/thermal/check.py` after rebuilding. Generated public files sit under `primary-habitat/galley` and `primary-habitat/thermal`. Preserve previous website bytes in `Old/` at their original relative paths in GitHub only.

[Stage 14](../air/README.md) adds the air model, Earth service risers and failure review. Check #habitat/air, #habitat/air/inventory, #habitat/air/routes and #habitat/air/backup. Run `node tools/air/check.cjs` after regenerating the air package.

## Publication and archive

The public source includes the website, active project files and linked downloads. Exclude `Old/`, tools and development notes from site output. When replacing a website file, preserve the previous bytes in the private repository by prepending `Old/` to the exact repository path. For example, archive `website/main.js` at `Old/website/main.js`. Git history retains earlier snapshots when the same path changes again.

Stage 30 includes a site-wide audit. Review every route, selector, text block, label, diagram, illustration, virtual view, calculator default, cost, CAD model, table and downloadable file against the final design. Update or remove obsolete content, correct incoming links and clear retired copies from the public site. Check the guided tour, deep links, screen sizes, archive exclusions and downloaded versions against the release manifest before publishing.

## Preview

Download the full tree and open `index.html`. For the most reliable behavior, serve the checkout on this computer's loopback interface. Browsers that isolate local files can block automatic highlighting when jumping from the interface register to the drawing.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local preview](http://127.0.0.1:8000/). The viewer needs the sibling asset directories. GitHub's source viewer displays the HTML as text.

## Update content

- `website/main.js` holds the room schedule, the review queue, the site context and the page logic. Advance the released stage count only after the corresponding work has been reviewed for publication. The queue counts engineering deliverables. The 35 rows in the team action register track separate work, including physical activities.
- `website/main.css` supplies the responsive layout. `website/icons.js` contains Lucide icons. Typeface and icon licenses are in `website/licenses`.
- `website/data.js` contains a static index of the original files, the task, interface and quote records, and the projected marker locations. `SHA256SUMS` covers the initial 35 project files. Keep the originals intact, or reconcile reviewed replacements with the checksum list and the expected counts before rebuilding.
- Use the published figure only as a concept. The cylindrical hub is a proposed change from the earlier spherical-hub study. The visualization follows the windowless research objective in ICES-2026-251, pages 7 and 13, with an opaque hatch. The illustrated shell, connectors, stairs, solar panels and equipment positions have no dimensional or performance authority. Flight packaging, heating, energy storage, structure, airflow and site approval remain open.

## Regenerate and check

Run the following in the repository root with Python 3 and Node.js 20 or later. The checks cover project file hashes, task references, connection IDs, room totals and every orbit frame.

```sh
python3 tools/website/catalog.py
node --check website/main.js
node tools/website/check.cjs
```

To change the illustration, use Blender 4.3 and an installed Inter Bold TrueType font. Set `ASTRO_FONT` to the local TTF path. The script uses its own empty scene. Both runs write the projected anchors, so regenerate the index after the second run.

```sh
blender -b -t 8 --python-exit-code 1 --python tools/website/orbit.py -- views 0 1 1700 32
blender -b -t 8 --python-exit-code 1 --python tools/website/orbit.py -- views 1 36 1160 12
python3 tools/website/catalog.py
node tools/website/check.cjs
```

## Release checks

1. Drag the model, test keyboard rotation and reset, and inspect each zone. Compare the area view against the work plan.
2. In Systems, open Interfaces, filter for V5, and select the path. Confirm the direction warning. Switch to portrait and back.
3. Check all three site cases. Confirm that the measured land area appears only in the Purdue case.
4. Check the three capital cases, zero donated hours, gift limit and a battery-rate change. Reset the scenario. Exercise the historical cost slider and reset it. Check quote filters, a work-plan deep link, the review queue, a PDF and an editable download.
5. Publish the matching files to the existing public site. Include `index.html`, `website/`, `views/`, the five original project directories and `SHA256SUMS`. Keep developer tools and Git metadata out of the web root. Check audience settings before any change. A GitHub push alone does not update the public deployment.

## Mission study

Use the repository root for all commands below. Python 3 with ReportLab, Pillow and the Inter, Space Grotesk and DM Mono TTF families is needed for the report. Set TYPE_ROOT to the directory containing the three font folders shown in basis.py. The built files are checked in.

```sh
node tools/website/export-cases.cjs
python3 tools/website/basis.py
python3 tools/website/mission.py
node tools/website/queue.cjs
node tools/website/check.cjs
node tools/website/check-mission.cjs
```

The site and crew scenario exports come from simulation.js. The other registers in primary-habitat/mission are inputs. Regenerate the offline data after changing a CSV or the PDF. The older project checksum list stays unchanged. The patch and helmet in website are unchanged user-provided WebP assets.

The indoor camera and panorama studies share the Blender geometry in interior.py. To reproduce the whole render set, keep a backup or work in a fresh checkout. Set ASTRO_FONT to the Inter bold TTF file if necessary. The extra screen conditions share the same geometry. For the 12-sample commons renders use 2048 px. Other rooms use 10 samples and 2048 px.

```sh
for room in H A B B-mars B-off C D E G M
do
    blender -b -t 8 --python-exit-code 1 -P tools/website/interior.py -- "$room" 2048 12
done
```

For the published WebP encoding, run FFmpeg on each rendered source in a separate working directory. Use the video filter `format=yuv420p,median=radius=1:radiusV=1,hqdn3d=15:12:0:0` with WebP quality 84. Recheck all room routes and the three camera and close-up conditions. The images use original procedural terrain. They do not document the Purdue site or the final CAD geometry.

The demo runs in one browser tab. Navigation within the app retains the exercise clock, privacy controls, TV scene and entered unit prices. Reloading clears them. The two views share synthetic local values and no actual network or hardware. Check failure, ground recovery, crew access, inventory counts, lab interface filters, TV blackout, field choices and the land calculator before publication.

[Stage 17](../solar/README.md) publishes the P09 rover port, ramp, P05 fields and compatible cover overlays. Run the solar generators before the structural update. Use `#habitat/solar` to compare supply and storage, `#site/zucrow/cover` for the full plan, `#habitat/assembly/rover` for north access and `#habitat/assembly/walk/EVA` for the ramp. Check the solar toggle in both 2D and 3D. The terrain palette does not change the Purdue layout. The offworld power models use independent arrays. Keep superseded site files private under `Old/` with their former paths.


Use `#habitat/assembly/walk/ROOF12` and `#habitat/assembly/walk/ROOF36` for the two walking surfaces. The map, rim constraint, collision envelopes, ground selector and perimeter reference are in `website/walk17.js`, `website/zr7.js` and `website/terrain13.js`. The preferred Zucrow plot remains hypothetical and unsecured. Keep the full site walking and rover-driving scope in Stage 29.

## Stage 18

Open `#habitat/battery` or `#systems/battery` for the chronological comparison. Build the nine cases using the [battery method](../battery/README.md). Rebuild `website/files18.js` after changing any battery deliverable and run `node tools/battery/check.cjs`. The solar page retains the original 90% model. The battery page uses the closed-record 85% dispatch. Keep the mission stage references aligned with the queue. Stage 19 is structural FEA and Stage 20 uses the resulting geometry for airflow CFD. Only live assets belong in public builds. The private repository preserves previous public files under `Old/` at their prior paths.
