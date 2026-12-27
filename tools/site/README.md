# Reproducing the P02 site study

Use the repository root. Open the [issued sheets](../../primary-habitat/site/drawings/ASTRO-USA_Site_Review.pdf) and [drawing register](../../primary-habitat/site/drawings/Drawing-register.csv) for scope and release status. P02 is for feasibility and budget review only. Do not lay out work from the image coordinates. Plot the PDF on ARCH D at actual size. All ten-foot, twenty-foot and other scales refer to the four-inch bar on the specific sheet.

## Source and units

The original ADM team images remain in [the site folder](../../primary-habitat/site/). The Stage 02 vertices and lamp scenarios remain in [the mission folder](../../primary-habitat/mission/). The two Discovery Park outlines are separate views with independent local coordinates. The larger outline includes the former road reported by the team. Use 23.46 acres once. The 9.82-acre exercise only illustrates the effect of a tapered boundary. The Zucrow-area study is an independent 28.27-acre trace. The drawings use team-supplied Google Earth views dated July 14, 2023. Pixel positions, scaling assumptions, measurements and links are included with the release.

The primary data use metres. Multiplying a model-space DXF distance by 0.3048 returns metres. Each DXF uses international feet at 1:1 with native decimal-foot dimensions and layers for survey references, programs, holds and text. Use the PDF for title blocks, plotted line conventions, sheet scales, notes and color key. No surveyed coordinates or title information are present. Do not merge local frames.

## Regeneration and checks

1. Run `/usr/bin/python3 tools/site/geometry.py` with GDAL/OGR and GEOS. It creates the study polygons, reservations, schedules, JSON and browser data. It rejects overlaps and checks containment. The singular Stage 02 lamp assumptions are held constant for comparability.
2. Run `python3 tools/site/angles.py` with NumPy and SciPy to recheck the sampled rotations on C-107. It does not optimize the campus sites.
3. Run `python3 tools/site/drawings.py` with ezdxf 1.4.5, ReportLab 4.4.10 and Pillow. Set the local font directory in the script to a tree with Inter, Space Grotesk and DM Mono TTFs. The script writes the plotted set, one R2013 model per drawing, registers, ZIP with checksums and web manifest. Native CAD identifiers, timestamps and archive hashes can differ on regeneration.
4. Run `python3 tools/site/check.py` with PyMuPDF 1.26.6 and ezdxf. This cross-checks actual model dimensions, plotted strings, scale bars, units, gross site accounting, site and equipment schedules, archive and web copies.
5. Run `node tools/site/check-site.cjs`, `node tools/website/check.cjs`, `node tools/website/check-mission.cjs` and `sha256sum -c SHA256SUMS --quiet`. Keep the original evidence manifest unchanged.

## Budget assumptions

A light estimate for the farm drives the initial field size. It omits all non-light loads. Test the complete system in the power and storage stages before assigning any additional land to generation. Count PV1 and the habitat within the combined block. Add the separate 48 m² Mission Control building on DP-01 and ZC-01 once. Count PV2 once as optional space. At ZC-01 count RV, Y and L separately. The generic 150 m² yard in the combined block becomes staging when the larger yard is used. The two locations have different access and permitting issues.

Use Estimate-return.csv for scope discussions. Record material, equipment, required professional work, other paid labor and other costs in USD. Add these five amounts for the all-paid total. Subtract only the avoidable portion of other paid labor that approved student work can replace. Do not sum both site options, price the outer envelope again on top of its components, or use land area as a billable slab quantity. Get drawings, quantities, specifications, safety and code reviews and applicable approvals before any construction release.
