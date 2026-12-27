# Maintaining the ASTRO-USA explorer

The site runs from the repository root. It uses plain HTML, CSS and JavaScript, with local fonts and assets. There is no compilation step. The six navigation tabs use URL fragments, so they also work when the project sits below a path prefix.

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
4. Exercise the cost slider and reset it. Check quote filters, a work-plan deep link, the review queue, a PDF and an editable download.
5. Publish the matching files to owner-only hosting. Include `index.html`, `website/`, `views/`, the five original project directories and `SHA256SUMS`. Keep developer tools and Git metadata out of the web root. Check audience settings before any change. A GitHub push alone does not update this separate private deployment.
