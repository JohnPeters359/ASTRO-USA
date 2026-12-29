# Six-person food and oxygen study

Start with the [ten review sheets](../../primary-habitat/food/ASTRO-USA_Food.pdf) or the [interactive food study](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#habitat/food). The calculations describe an unoccupied testbed concept. Do not use them to set breathing equipment, prescribe diets, authorize occupancy or order construction.

## Which files go together

- **ZR6 P06** includes the core and both farm wings. Import this STEP alone for the campus. The model has full canopy envelopes at all possible tray positions. See [Full-bays](../../primary-habitat/food/Full-bays.csv) for planted positions and [Full-racks](../../primary-habitat/food/Full-racks.csv) for coordinates in meters. The STEP units are millimeters. Locations for the 12,240 survey points are relative to rack centers in plan and the deck in height. Observation columns are intentionally blank.
- **ZR1 P05** shows the core alone, including the updated room assignments. Its instrument and camera schedules cover the core. The smaller trial in `design.py` and the trial tables remain available for comparison. Do not add trial outputs to P06. The Stage 10 tower and P04 archives retain the earlier design.
- See [Evidence-11](../../primary-habitat/food/Evidence-11.csv) and [Evidence](../../primary-habitat/food/Evidence.csv) for sources, substitutions and validation needs. The seven ingredients include flour and milled rice. The production units use the food composition basis before meal preparation. No routine food credit comes from the lab or culinary fungi.

## Reproduce the checks

Run from the repository root. The browser runs offline with local assets. Use Node and Python with PyMuPDF and ezdxf for verification. Regenerating the analysis also needs NumPy, SciPy, Pillow, ReportLab and the fonts listed in `sheets.py`. CAD generation needs the same CadQuery and OCP installation as the preceding assembly studies.

```sh
node tools/food/check.cjs
python3 -B tools/food/check.py
```

For a fresh CAD export, first run the following commands in order. Skip this block when working from the checked-in geometry. STEP files carry export timestamps, so preserve the new registers together with the corresponding archives.

```sh
python3 -B tools/mockup/zucrow.py --food --check --export
python3 -B tools/instruments/build.py --food
python3 -B tools/food/rack.py
python3 -B tools/food/design.py
python3 -B tools/food/fullcad.py
```

Recalculate food, gases, costs, draw sheets and rebuild the download manifest in this order. `resupply.py` loads `full.py` and updates the lot and bay schedules. Run both checks again after packaging.

```sh
python3 -B tools/food/allocation.py
python3 -B tools/food/resupply.py
python3 -B tools/food/resilience.py
python3 -B tools/food/menu_check.py
python3 -B tools/food/evidence.py
python3 -B tools/food/sheets.py
python3 -B tools/food/package.py
```

## How to read the balances

1. For each crop, divide the daily meal requirement by usable production per 0.792 m² tray. Round up to `m` trays. For `n` occupied bays, plant `m + ceil(m / (n − 1))` and spread them evenly. Removing the largest share must leave at least `m`. The model uses 1,360 of 1,490 positions. F-E14 stays empty. The one-bay result assumes established harvests and operating utilities. Check the timing stock table, startup food and independent outage reserves separately.
2. In `Full-crops.csv`, `g` is grams per person per day and `kg` is usable output for six in kg/day. `c` is CO₂ uptake, `h` is the carbon in the assigned meal as equivalent CO₂, `r` is the balance for potential recovery and `o` is oxygen from the crop-specific estimate, all in kg/day. `dm` and the legacy field `wet` both use **dry** kg/day. The latter is the dry material outside the menu. `water` is potential condensate in L/day. `led` is daily lighting energy in kWh. Fixture and continuous loads are a partial electrical budget.
3. The default case returns carbon from unused growth once. Storing surplus instead removes that carbon from the return path. The gas balance charges oxygen to oxidation of residues and separate wastes. The historical comparison multiplies CO₂ uptake by 540/739 by mass. The crop-specific option uses separate molar quotients. Compare both against measured light and dark cycles before relying on either. Losses of nitrogen, oxygen leakage and other habitat logistics need separate allowances.
4. The percentages for carbon recovery are design assumptions. Turning off supplemental CO₂ solves the carbon limit again with the meal requirement held fixed and shortfalls covered from stores. The annual mass comparison covers routine food only. Delivered gas, containers, startup stock, seed, fertilizer, emergency food, spare parts and power are separate.
5. `menu_check.py` minimizes iron at 3,041 kcal with successive nutrient constraints and no crop limits. It checks the lower bound independently with the dual coefficients. An infeasible screen requires reviewing the ingredients or processing assumptions. The calculation cannot approve a menu or indicate individual supplement doses.
