# Stage 19 · Structural review and lunar night

ZR7 P10 is geometry for modeling. The 0.5–2.0 atm absolute requirement remains open. The trial wall does not clear the inward pressure comparison. The cutout peaks change with mesh size. Keep the terrestrial mock-up at ambient conditions. No construction, pressure test, human suspension or occupancy is approved. Zucrow is a preferred hypothetical plot that the team hopes to secure.

## Review sequence

1. Read ASTRO-USA_Structure19.pdf and Design-changes.csv. Pressure.csv reports the pressure-only cases. Cover-FE.csv adds gravity and alternate soil paths for the room. Keep the shell and independent deck studies separate.
2. Use ASTRO-USA_ZR7_P10.zip for the full assembly and Airlock-P10.zip for the airlock and two ideal enclosed air solids. STEP dimensions are millimeters. Exclude the gas solids from mass and interference totals.
3. Shell-fields.zip contains centroid results at a 100 mm nominal mesh and the corresponding pressure bases. Use the calculations in this folder for other combinations. The site uses centroid stress rounded to 0.1 MPa, an unwrapped view and a square-root color scale.
4. The Stage 20 input ledger identifies the exact source revisions. Recover P09 placement and room schedules from the solar directory. Replace both airlock proxy volumes. Define terminals, obstructions and wall conditions before a flow solve.
5. Read References.csv for the sources and scope. Material trials, load allowances, crew yard dimensions and offload factors are sensitivity inputs. No allowable stress or soil capacity was supplied.

## Reproduction

Run from the repository root. Use the previous CAD and battery dependencies, Python 3, NumPy, SciPy, CadQuery with Open Cascade, a C++ compiler and Node. ReportLab uses Inter Regular and Bold, Space Grotesk Bold and DM Mono Regular from the font paths in sheets.py. To rebuild only the charts and tables, keep the released CAD and field archives. Run compact.py once per fresh structural solve. CAD regeneration replaces the active website geometry and refreshes STEP hashes.

```sh
OPENBLAS_NUM_THREADS=1 python -B tools/structure/study.py
python -B tools/structure/compact.py
python -B tools/structure/supports.py
python -B tools/structure/transport.py
python -B tools/structure/lunar.py
python -B tools/structure/habitat.py
python -B tools/structure/handoff.py
python -B tools/structure/check.py
python -B tools/structure/sheets.py
python -B tools/structure/package.py
node tools/structure/check.cjs
node tools/battery/check.cjs
```

## Shell calculation

Use signed pressure difference (inside absolute minus outside absolute) in kPa. Positive pushes outward. Hoop force per unit length equals ΔpR and closed end thrust equals ΔpπR². Closed door force uses 2.52 m². Vacuum cases include 0.5, 1 and 2 atm inside. A closed neighbor may be depressurized in either direction. The two lunar reference points are comparisons. Final cabin pressure and breathing mixture remain open.

The solver uses a four-node curved cylindrical element with bilinear displacement and director components in tangent, axial and radial coordinates. Plane stress, transverse shear with edge tying, 2 × 2 integration, linear static elasticity, small rotations and a sparse direct solution are assumed. Reactions are the assembled stiffness times nodal displacement minus applied load. At element centers, take the larger surface value of sqrt(σs² − σsσy + σy² + 3τsy²). P95 counts elements equally. The comparison peak omits only the 350 mm corner neighborhoods. It carries no allowable interpretation.

The 5.49 m lock has a 1.88 m analysis radius. The 8.5 m room has a 2.03 m radius. Fix radial and tangent translation on lock end rings or room rings at ±2.9325 m. Fix axial translation at the negative end, apply ΔpR/2 at the positive end and leave rotations free. Pressure normal to the side wall excludes the opening. Transfer the closed east door load along its perimeter in global +X for positive pressure. The opening projects to y = 0.765–1.965 m and relative height −1.2192 to +0.8808 m. The 200 mm band doubles the base thickness around the opening in unwrapped coordinates. It brackets stiffness only. Resolve the P10 collar, frame, radii, seal, hinges and connections with local geometry.

The envelope does not prescribe metal thickness. Compare 12, 20, 30 and 40 mm walls at the same mid-surface. Use E of 69 and 200 GPa, Poisson ratios of 0.33 and 0.30, densities of 2,700 and 7,850 kg/m³ and thermal expansion of 23 and 12 µm/(m K) for aluminum and steel. Compare αLΔT and EαΔT for a 40 K change. Cycle counts assume two excursions a day. No fatigue curve, fracture model, thermal gradient or safety factor is assigned.

For external pressure use an inextensible unit-width ring with cubic Hermite interpolation and radial displacement w. With derivatives by arc length, divide D times the integral of (w″ + w/R²)² by R times the integral of (w′² − w²/R²), excluding breathing and rigid modes. D = Et³/[12(1 − ν²)]. Compare the first mode to 3D/R³. Half and quarter values illustrate sensitivity only. The next structural review needs geometric nonlinearity, measured imperfections, real supports, local joints, material nonlinearity, seal contact, cyclic demand and independent professional review.

## Weight, supports and interfaces

Earth, Moon and Mars use 9.81, 1.624 and 3.71 m/s². Cover densities are 1,800, 1,500 and 1,500 kg/m³. The direct level mound adds 1.19 m above the room crown beyond the depth over the 6.09 m hub. Vertical surcharge is ρgh on the horizontal projection. Half placement loads one side. The lateral case adds half the nominal surcharge weighted by cos² of the angle from the horizontal radius. The blocked drain case on Earth includes 2,100 kg/m³ fill, an extra 150 kg/m², lateral pressure and 5 mm settlement. Negative reaction means the imposed support requires restraint. Recompute contact and flotation with site data. Projected bay totals omit slopes, hub, galleries, access and edge details.

An independent bridge reserves a 0.30 m gap plus 0.50 m framing and 0.12 m deck. The trial soil base is 7.01 m. It would change the exterior design and risers. Keep this alternative separate from the current P08 cover. Compare 5.5 and 11 m simply supported steel beam spans, a 3 m tributary width, 180 kg/m² permanent load and on Earth another 1 kPa snow and 0.5 kPa local PV allowance. Use 1.5 kPa normal wind as an independent PV sensitivity and 35 kg per module with mounting. No code combinations or foundation allowable is assumed. Check support columns, slides, ramp clearances and upper PV reactions before fixing post locations.

Beam-convergence.csv compares pinned beam movement and column modes with the uniform-load and Euler expressions. Connections.csv divides each interface load among eight or seven hypothetical equal restraints and separately shows the total moment at 50 mm eccentricity. It cannot establish lock strength. Yard.csv compares a moving inert test mass. The rover site remains separate. An independent specialist must address fall protection, dynamics, fault arrest, travel limits, controls and rescue.

## Radiation and power

Transport.csv integrates reciprocal Bethe stopping power in silica from a 1 MeV cutoff using I = 139.2 eV and Z/A = 0.49930. Treat each solar event and galactic proton energy as an independent probe. If the path is shorter than the calculated range, estimate the uncollided fraction as exp(−x/97.8) for areal mass x in g/cm². Otherwise set it to zero. Interaction opportunity is one minus this exponential evaluated at the lesser of range and path length. The constant interaction length is a rough high-energy comparison. It supplies no secondary neutron yield or human dose. The slab ignores sides, atmosphere, other materials and scattering. Sightlines.csv uses the same ZR7 overhead rim for all destinations, 9,216 projected directions and 12 thickness samples. Use full geometry, spectra and coupled particle transport for exposure assessment.

Lunar-night.csv repeats the Stage 18 solar dispatch. Cycle minima are separate from the trajectory. The chart samples every eight hours and retains extrema and changes between lit, dark, empty and charged states. Each dark interval in Night-demand.csv begins at the first hour below 0.001 kW solar after a lit hour. The final interval can wrap around the repeating record. Divide summed AC kWh by hours for mean delivered kW. Stress and isolated core comparisons use those same hours.

The 12-inch reference uses 2,808 panels. The highest-energy night requires 112.71 MWh in 354 hours or 318.4 kW delivered on average. NASA and DOE demonstrated conversion on the ground in [KRUSTY](https://ntrs.nasa.gov/citations/20180007748). [NASA’s proposed Lunar Reactor-1](https://www.nasa.gov/technology/nasa-seeks-partners-to-design-first-nuclear-reactor-for-the-moon/) gives a 20 kW electrical scale for comparison. The concept could scale through larger or multiple dedicated sources, with storage to buffer peaks and outages. Conversion, transmission, heat rejection, separation, shielding and independent review remain open. No NASA power, heat, hardware, funding or connection is assumed. No fission input appears in the working energy balance.
