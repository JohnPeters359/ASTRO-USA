# Stage 29 · Explore Zucrow

Open [the game](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#game) or open index.html and select Explore. Zucrow is the preferred hypothetical plot. The team has not secured or confirmed it.

## Taking a walk

Start at the north port. Drag to look around. Use W and S to walk, A and D to turn and Q and X to step sideways. Shift increases the walking speed. Touch users can hold the arrow controls and drag the view. H opens help and M opens Locations.

- Choose Crew yard and walk east to the south apron at Mission Control. Align with the entrance, press E to open it and walk to a chair. T uses the nearest desk. Switch between simulated systems and camera views. Stand up to continue moving.
- Choose Central hub to walk through the single-floor network, or select any of the 16 central rooms and 66 farm bays. The airlock, rover sleeve and EVA walkway have separate stops. Room leaves slide aside on approach. E operates the nearest manual door at the lock or in Mission Control. Head east from the outer chamber, turn north and turn east again onto the ramp. You can walk back up from the foot.
- Walk on cover selects 12 inches if the habitat is bare. Use 36 in to raise the entire walking surface. Removing the cover from the top returns the player to the hub. On the ground, step outside the mound footprint before adding cover. Panel brush travel and air risers limit walking space.
- Earth, Moon and Mars change the outer ground, yard, driving course, cover and sky together. The cover depth is independent. These are visual alternatives for the same proposed plot. They keep the geometry, collision limits, motion and open doors. Earth represents the Purdue concept. The horizon is illustrative.

## Rover

F boards near the rover or through the open connector when the vehicle is aligned at its starting point. W accelerates, S brakes into reverse and A and D steer. Steering assist is on at first. Hold W to follow the marked approach and oval. Manual steering takes priority. C changes between cab and chase views.

Space brakes. Stop before pressing P to park. Press F to step out. The game checks a patch of ground on each side and at the ends before placing the player. If all are occupied, the player stays aboard. R resets the vehicle at the port provided that space is free. Opening the map or leaving the page parks the vehicle. Find rover returns a walker to the parked vehicle. The lap counter uses five ordered gates and counts a completed circuit on returning to the east straight.

## Data, limits and verification

- Motion uses hub-relative metres with north along positive Y. The room graph comes from RADIAL12. Walking clearance is constrained to the gallery and aisle graph and the EVA ramp. Equipment areas in habitat rooms stay outside the playable centerlines. The Mission Control interior uses Control23 and GROUND23 at the M23 site transform, including furniture, south entrance and the two interior doors. It supports the same local stops and two desk viewpoints.
- HANDOVER27 supplies the seven-sided perimeter, bays, track and solar tables. Walk17 supplies perimeter geometry and roof access limits. The 304 ground and 108 upper tables use the final panel row geometry. Upper tables appear on either mound. The renderer uses lighter geometry for the exterior, distant objects and posted markers. The vehicle is a game model. Its collision envelope is 4.90 by 3.96 m. Steering uses a 3 m wheelbase, 9 m/s forward limit, 3.5 m/s reverse limit and motion substeps up to 1/120 s. These choices support exploration only.
- A 13 by 11 point grid on the vehicle footprint tests the union of the approach and oval. The 8 m wide course has a 34 m centerline radius and two 27 m straights. The centerline totals about 267.63 m. The simulated driving limits do not evaluate physical vehicle clearance, traction or safety. Door interaction does not simulate pressure cycling. The game makes no connections to equipment or live cameras.
- The site runs without additional dependencies. The game reuses the CAD renderer with an opt-in depth buffer for ground detail and haze. No project data is sent out. Appearance preferences are shared with the existing terrain views in the current browser tab. Player and rover state remain in memory during navigation.

Run `node tools/game/check.cjs` from the repository root. The test loads the same scripts as the website. It walks all 82 hub-to-bay paths under nine surface combinations, traverses the EVA ramp both ways, checks the yard-to-desk route and doors, verifies array boundaries, drives the course at three time steps, checks blocked exits and renders sample views. For manual checks, use #game, #game/MC, #game/HUB, #game/AL and #game/F-E01.
