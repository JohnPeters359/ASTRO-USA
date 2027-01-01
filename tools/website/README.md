# ASTRO-USA website checks

Run the checks from the repository root with Node and Python 3. No build step is required.

```bash
node tools/website/check.cjs
node tools/website/check-mission.cjs
python3 tools/website/audit.py
```

The first two tests validate the script bundle, guided stops and redirects, task and quote references, crew totals, launch assumptions, 125 flow paths and indexed file checksums. The Python audit reads each STEP member inside its original archive, verifies the solver inputs, checks archive contents and recalculates the winter energy ratios. To compare the release byte for byte with the source tree, pass the staged public directory as the argument to audit.py.

Run the additional design tests from the same directory in Bash.

```bash
set -e
for area in game training handover funding operating capital materials operations integration flow reinforce structure battery solar power air thermal waste water food
do
  node "tools/$area/check.cjs"
done
```

## Publishing

Copy only index.html, SHA256SUMS, website, primary-habitat, systems, publications, downloads and moon-base-challenge to the static directory. Exclude Old, tools and repository metadata. Test the staged directory and serve that directory locally for browser checks. Never serve the private repository root.

Open the overview and use Start guided tour. Check every stop, the chapter list, previous, skip, pause, resume, restart, reposition and finish. Test crew and operator controls, the three training tracks, the free-drive rover and the 12 and 36 inch covers. Open the library and match actual link destinations against the checklist. The selected stop and pause state stay in the current browser session.

## Interpreting study files

The M23 site and habitat are current. P08 cover surfaces, P09 upper solar arrays and P11 brush drives remain part of the same assembly. The STEP register lists exact members and offsets. Published CFD inputs include the exact zone-load table and geometry sources used by the solver. These are inputs for reproducibility. Use the M23 room register and integrated handover for the final drawings and comparative loads.

The water outage and sensitivity tables report crop-factor net oxygen separately from the historical chamber ratio. Both subtract residue oxygen, solids oxidation and other process demand. The full mission calculation additionally accounts for atmospheric losses. Results are model checks that require physical validation.
