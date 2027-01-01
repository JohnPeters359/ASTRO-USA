<p align="center"><img src="website/astro-usa.webp" height="94" alt="ASTRO-USA"> &nbsp; <img src="website/search.webp" height="94" alt="SEARCH at Purdue University"></p>

# ASTRO-USA

**Analog Simulation Training and Research Outpost Utilizing Self-sustaining Architecture**  
Purdue University · Space & Earth Analogs Research Chapter (SEARCH)

[Project overview](https://johnpeters359.github.io/ASTRO-USA/) · [Guided tour](https://johnpeters359.github.io/ASTRO-USA/#tour) · [Explore on foot or by rover](https://johnpeters359.github.io/ASTRO-USA/#game) · [Document library](https://johnpeters359.github.io/ASTRO-USA/#library)

The proposed Zucrow plot is hypothetical, unconfirmed and unsecured. SEARCH would like to secure the site for a six-person Earth analog. The perimeter comes from an image trace. No site survey, right of entry, construction approval, pressure-test approval or crew safety certification is implied.

## Current design

| Area | Basis for review |
| --- | --- |
| Habitat | Single-deck ZR7 M23. The 16-room core includes three two-person cabins. West, east and south farm wings each contain 22 food bays. |
| Access | The north tunnel serves a shared lock with a rover connector and separate EVA door and ramp. Two ramp pairs overlap. All 14 egress paths require discharge review. |
| Site | ZC01 M23 includes the two ground arrays and detached Mission Control. Use the [handover](primary-habitat/handover/ASTRO-USA_Handover27.pdf) for the traced fence, service access and drawings. |
| Structure | The P11 screening includes an 80 mm skin, reinforcement and cover and solar loads. Interior pressure spans 0.5–2.0 atm absolute with separate vacuum cases. Inspect [shell checks](primary-habitat/handover/Shell-screen.csv) before [assembly airflow](primary-habitat/flow/Assembly-CFD.csv). |
| Power | Ground fields have 4,256 panels each. A matched 12 or 36 inch cover adds 1,530, all at 440 W. The 12 inch [reference December](primary-habitat/handover/Winter-check.csv) produces about 259.88 MWh for 238.43 MWh of integrated load. Check dim conditions and unserved hours separately. No lunar reactor is credited. |
| Resource balances | The [90-day scenario](primary-habitat/handover/Resource-check.csv) separates crop yield from post-loss oxygen, nitrogen, water and other makeup. Diet adequacy, isolation and reserve duration still need physical validation. |
| Costs | The [capital model](https://johnpeters359.github.io/ASTRO-USA/#costs) separates purchases, trade and professional labor, supervised preparation, risk allowances and gifts. The [30 applicable requests](primary-habitat/worklists/03_Cost_Requests.csv) retain the original IDs. |
| Operations | The consoles use simulated values and camera scenes. Training covers crew, ground and student roles. Completion of an exercise does not authorize physical work. |

## Using the models

Start with the [STEP register](primary-habitat/handover/STEP-register.csv). Import habitat, site and ground brushes on their common millimeter origin. For covered configurations add only the selected cover, corresponding PV overlay and sweep drives. The detail building offset is listed separately. Do not count its volumes twice.

In Explore, use WASD to move, drag to look, Space to jump and E for doors. Use F near the rover to board. Space brakes when driving. Free driving is the default and course assist is optional on the track. The environment and cover controls change the terrain and crest.

## Release and verification

All 30 website design reviews have been published. The [35 team actions](primary-habitat/worklists/01_Team_Actions.csv) and [24 evidence reviews](primary-habitat/handover/Evidence-register.csv) are separate from publication status.

The [website checks](tools/website/README.md) describe release checks and the public file set. The public library indexes the 450 deliverables in [SHA256SUMS](SHA256SUMS). Research publications retain their original scope. Technical reports document the assumptions used in each study. The handover reconciles the current inputs. Preserve the solver input files in [Inputs.csv](primary-habitat/flow/Inputs.csv) and [P11-CFD.csv](primary-habitat/reinforce/P11-CFD.csv) byte for byte for reproducibility.

The public [main branch](https://github.com/JohnPeters359/ASTRO-USA/tree/main) includes the [Old archive](Old/), tools and review notes. Keep each retired file under `Old/` at its original relative path. Git history preserves earlier versions of the same path. Legacy generation scripts may require their original source tree.

GitHub Pages uses the root of [gh-pages](https://github.com/JohnPeters359/ASTRO-USA/tree/gh-pages). This branch contains the website and current downloads. After editing `main`, follow the [publishing instructions](tools/website/README.md#publishing) to update the website.
