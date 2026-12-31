# Stage 22 · Operations and Mission Control

The P11 exercise uses the P05 concept site. Zucrow is a preferred hypothetical plot that the team hopes to secure and build on. No site agreement, construction, pressure test, human study or occupancy approval is claimed.

## Use the site

- [Ground desk](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#control/ground) has 12 pinned trends, a full sensor and equipment register and a camera wall. The 20 ground-building entries include seven sensor tags and CAM-105 at the exterior entrance. CAM-106 covers the apron.
- [Camera desk](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#control/ground/cameras) has continuous read-only access at all simulated hours on a working link. There is no crew permission step for camera access. Use the search or group selector to pick a channel. Select Four views and choose three additional views, or let the filters fill the wall. The current selection stays in the first slot. Scene controls for recessed displays are independent of cameras.
- [All sensors](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#control/ground/sensors) supports station, family, class and text filtering. Pick a row and a measurement for its one-minute synthetic trace. The CSV export includes all matches. Blank readouts indicate missing data. A link failure holds the last ground sample and shows its age. The ground desk and crew terminal share one browser tab. Refresh starts a new exercise.
- [Crew safety](https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#habitat/operations) connects each room and route with the relevant camera. The route endpoint is a threshold above grade.

No public feed, recording, microphone, personal tracking, device authorization or hardware gateway is implemented. The public demonstration has no access to real equipment. Camera previews are static model views or exterior location diagrams. The labels give intended subjects. The lens fields, mounting heights, glare, occlusion, lighting and accuracy still require verification. CAM-06 uses an exterior diagram to keep changing spaces out of the model view. Inspect the actual fixed masks and sightlines with doors open and closed. Exclude sleeping, changing, hygiene, private communication and care areas. Provide visible camera indicators and qualified maintenance isolation. Before any installation, document participant notice and research review, ground operator access, restricted local video delivery, independent communication and approved outage procedures. Access rights alone cannot provide continued video through power or network failure.

## Data and calculations

The 2,958 P09 records match the inherited schedule before relabeling the camera subjects. Stage 22 adds 1,029 proposals. Watch-register.csv contains 1,665 sensors, 1,210 monitor packages, 571 status records, 429 equipment entries and 112 cameras. These are tags, not separately priced purchases. Some represent a combined instrument or an inspection point. An empty Z is an unassigned height. Positions for branches and external equipment can be station datums. Point-model.csv expands the tags into 7,627 signals, states and inventory records. Air nodes have several values. Some water interfaces and process gas boundaries require sampling. Never take an exercise state as a quality release or alarm threshold. Provision mounts, sampling, calibration, spares, independent protection and wiring during the detailed equipment review.

The 12 pinned channels and the register share an exercise clock and tag state. Other numeric examples use deterministic two-second test patterns, scheduled lighting or terminal design flows. Power and process readouts are test values independent of the engineering balances. A drill can remove a camera or a measurement without changing operator rights. Blank ground video on link loss. A restored link resumes only healthy views. Verify a new timestamp, current state, independent voice, headcount and available views before resuming a dependent exercise. Operator acknowledgment only records receipt.

Watch staffing assumes two roles across three eight-hour watches and 0.25 hours of handover per person per change. The total is 2 × (24 + 3 × 0.25) = 49.5 person-hours daily before relief. See Crew-watch.csv, Staffing.csv and Operations-checks.csv for the schedule, release evidence and unallocated responder roles.

### Power

HC07 already budgets 15 cameras at 15 W each. At 97% normal distribution efficiency the 97 additions require 36 kWh at the source each day. Keeping MC01 through MC03 at their daytime settings adds (0.58 + 0.22 + 0.65) kW during the other eight hours. Combined source increase is 47.959 kWh per day. Room conditioning already runs overnight. The extra 2 and 5 kW sensitivity cases cover uncertain equipment. They do not establish its actual load. At a hypothetical 4 Mbps per camera with 25% overhead, simultaneous delivery for 112 channels requires 560 Mbps before other traffic.

Winter-power.csv replays Stage 21 Earth baseline and cloud traces starting at local midnight December 1. The replay adds load before dispatch, caps charge and discharge at the existing converter rating and uses the square root of 85% for each direction. Original 90-day shortfalls match within 0.05 kWh. The estimates do not feed added heat into HVAC. A positive monthly balance alone does not guarantee service. The 12-inch 24-hour watch scenario needs 238,429.9 kWh in December. The baseline low store is 3,177.8 kWh. Cloud stress first misses load at hour 121 and needs 56,743.7 kWh of additional delivered energy over the month.

Watch-backup.csv treats video and the ground building separately from life safety. The Stage 16 critical schedule sheds HC06, HC07 and MC01 through MC04. The comparison uses 112 × 15 W plus the full-mode maxima for the research network, desks, wall, lighting and ground thermal allowance, held simultaneously. The resulting 6.334 kW load uses a 94% distribution assumption. Scale AC energy by 1.15 and divide by 0.80 × 0.80 × 0.90 × sqrt(0.85) using the Stage 18 reserve assumptions. The 24-hour example gives 350.18 kWh of nameplate capacity before extra continuous loads. This is a separate planning allowance. Verify real transient and steady loads, startup, transfer, converter rating, field equipment and independent network paths. Do not assign existing protected capacity twice.

### Paths and cover

Dijkstra search follows the P11 gallery graph without using other rooms for shortcuts. It removes one of 363 edges for each of 82 origins, then checks individual junctions and each single and paired local landing loss. The two inherited separate routes per room share no graph vertices after the origin. Graph independence cannot establish smoke compartmentation, clearance, accessibility, code compliance or a safe outdoor destination. Blocked-paths.zip contains all single-segment results keyed to Travel-edges.csv. Core-common-loss.csv shows the cross-wing dependency if both core landings fail. The EVA ramp and rover connection share a chamber and receive no independent exit credit.

The ramp screen compares a straight 1:12 layout with three runs and four 1.524 m landings against the cover cuts. A folded footprint uses a 1:13 slope, three equal runs and two 2 m turn allowances. Rectangles are centered on exit axes. The 4.40 m width is a study assumption. No rail, support, retaining wall or assisted-turn clearance is verified. Follow up the two 19.36 m² overlaps, safe discharge zones, exit separation, service paths, smoke protection, lighting and door hardware with qualified reviewers. No new ramp was added to the issued geometry.

Cover-screen.csv samples 100 locations at two cover depths with full and 75% remaining thickness. The Stage 19 ray routine uses 24 by 96 projected directions and 12 thickness slices at 1,500 kg/m³ and a 7.01 m reference elevation. Open sky is the projected fraction missing the soil layer. Columns marked P10 are tenth percentiles. The finite angular grid and simplified edges can give small nonmonotone changes. No secondary particles, measured dosimetry or radiation protection credit is included. Use Operations-sources.csv for review references and check local applicability.

## Reproduce from the repository root

Use the existing project Python environment with NumPy, ReportLab and the fonts referenced in report.py, plus Node. The data package includes the review tables and report. The private repository also contains generators, source datasets and regression tests.

```sh
python -B tools/operations/study.py
OPENBLAS_NUM_THREADS=1 python -B tools/operations/egress.py
node tools/operations/check.cjs --write
python -B tools/operations/report.py
python -B tools/operations/package.py
node tools/operations/check.cjs
```

The Stage 23 bill should reconcile all additions with the old allowances, update cabinet and switch quantities, allow for a separate watch power option and avoid double counting the inherited displays and devices.
