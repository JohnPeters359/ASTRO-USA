const LAUNCH = {
 "a": {
  "below": 0.4,
  "end": 0.15,
  "skin": 0.12,
  "r": 0.1,
  "kit": 0.1,
  "pitch": 4.8,
  "height": 2.4384,
  "width": 3.6576000000000004,
  "width2": 3.2,
  "road": 2.5908,
  "projection": 0.35,
  "sectors": 6,
  "liner": 0.12
 },
 "packages": [
  {
   "code": "R",
   "title": "Rigid bay",
   "datum": "C / U / F / M",
   "d": 4.3,
   "l": 8.5,
   "outD": 4.3,
   "outL": 8.5,
   "kg": 14515,
   "note": "Use one closed cylinder. Stow outfitting within the transport diameter. Weigh each farm, utility and dry version independently.",
   "kind": "Rigid",
   "ref": "01"
  },
  {
   "code": "F",
   "title": "Fold-in service racks",
   "datum": "C / F / M",
   "d": 4.3,
   "l": 8.5,
   "outD": 5.0,
   "outL": 8.5,
   "kg": 14515,
   "note": "Stow the two 350 mm exterior service frames within the shell limit or pack them separately. They open outside the rigid wall. Adjacent deployed frames conflict at the present pitch.",
   "kind": "Folding",
   "ref": "01 + A"
  },
  {
   "code": "K",
   "title": "Fixed service racks",
   "datum": "C / F / M",
   "d": 5,
   "l": 8.5,
   "outD": 5,
   "outL": 8.5,
   "kg": 14515,
   "note": "Comparator for F. Both 350 mm frames stay out during transport. No assumed mass reduction in either arrangement.",
   "kind": "Fixed",
   "ref": "01 + A"
  },
  {
   "code": "W",
   "title": "Wider rigid bay",
   "datum": "12 × 8 ft study",
   "d": 4.7,
   "l": 8.5,
   "outD": 4.7,
   "outL": 8.5,
   "kg": null,
   "note": "Test the full clear rectangle with room for a liner. Repack adjacent bays, brackets and cross-links before changing the site count.",
   "kind": "Rigid",
   "ref": "A"
  },
  {
   "code": "H",
   "title": "Vertical hub",
   "datum": "HUB",
   "d": 4.3,
   "l": 5.49,
   "outD": 4.3,
   "outL": 5.49,
   "kg": 11895,
   "note": "Use the A-101 diameter and a provisional Unity-length cylinder. Keep the node vertical at installation. Check all port protrusions and a bypass.",
   "kind": "Rigid",
   "ref": "02 + A"
  },
  {
   "code": "A",
   "title": "Two-zone airlock",
   "datum": "AL",
   "d": 4,
   "l": 5.49,
   "outD": 4,
   "outL": 5.49,
   "kg": 9923,
   "note": "Single Quest-scale reservation rounded to A-101. Doors, interlocks, exterior steps, parked rover tunnel and pressure design remain open.",
   "kind": "Rigid",
   "ref": "03 + A"
  },
  {
   "code": "E",
   "title": "Expandable bay",
   "datum": "Alternate bay",
   "d": 3.2,
   "l": 5.6,
   "outD": 4.7,
   "outL": 8.5,
   "kg": null,
   "note": "The stowed dimensions are a design target. Verify softgoods, shielding, restraint volume, cycling and deployed geometry separately. No performance credit from BEAM.",
   "kind": "Expandable",
   "ref": "04 + A"
  },
  {
   "code": "S",
   "title": "One shell sector",
   "datum": "Purdue option",
   "d": 2.3898924844993448,
   "l": 8.5,
   "outD": 4.7,
   "outL": 8.5,
   "kg": null,
   "note": "One of six 60° panels. The plotted cylinder circumscribes the packed cross-section. Ends, rings, fasteners, services, tools and assembly plant travel separately.",
   "kind": "Site assembly",
   "ref": "A"
  }
 ],
 "limits": {
  "ng": 37200,
  "ngmin": 2300,
  "ngstd": 10000,
  "ngtli": 10000,
  "f1": 10885,
  "f2": 19050,
  "moon": [
   12000,
   15000
  ],
  "mars": 20000,
  "leo": [
   100000,
   45000,
   63800
  ]
 },
 "ss": [
  [
   0,
   4
  ],
  [
   8,
   4
  ],
  [
   9,
   3.85
  ],
  [
   10,
   3.68
  ],
  [
   11,
   3.49
  ],
  [
   12,
   3.27
  ],
  [
   13,
   3.04
  ],
  [
   14,
   2.78
  ],
  [
   15,
   2.51
  ],
  [
   16,
   2.2
  ],
  [
   17.24,
   1.8
  ]
 ],
 "ng": [
  [
   0,
   3.11405
  ],
  [
   11.43,
   3.11405
  ]
 ],
 "refs": [
  [
   "01",
   "NASA • Destiny laboratory",
   "14 × 28 ft and 32,000 lb. Use the project’s 4.30 × 8.50 m envelope.",
   "https://www.nasa.gov/international-space-station/destiny-laboratory-module/"
  ],
  [
   "02",
   "NASA • Unity module",
   "14 × 18 ft and 26,225 lb. Hub length proxy only.",
   "https://www.nasa.gov/international-space-station/unity-module/"
  ],
  [
   "03",
   "NASA • Quest airlock",
   "13.1 × 18 ft and 21,877 lb. Use A-101 rounded envelope.",
   "https://www.nasa.gov/international-space-station/quest-airlock/"
  ],
  [
   "04",
   "NASA • BEAM expansion, 2016",
   "Expandable precedent. Do not scale capacity or structural properties.",
   "https://www.nasa.gov/blogs/spacestation/2016/05/28/beam-fully-expanded-and-pressurized/"
  ],
  [
   "05",
   "SpaceX • Starship guide 1.0, 2020",
   "Fig. 4, pp. 3–5. Historical dynamic payload profile.",
   "https://www.spacex.com/media/starship_users_guide_v1.pdf"
  ],
  [
   "05a",
   "SpaceX • Fig. 4, archived copy",
   "Plot radius versus height in metres. No extended bay.",
   "https://newspaceeconomy.ca/wp-content/uploads/2022/10/starship_users_guide_v1.pdf#page=3"
  ],
  [
   "06",
   "Blue Origin • New Glenn Rev C, 2018",
   "Archived guide, §§3.1 & 5.2.1.3, Fig. 5-4. High capacity only.",
   "https://yellowdragonblog.com/wp-content/uploads/2019/01/new_glenn_payload_users_guide_rev_c.pdf#page=61"
  ],
  [
   "07",
   "Blue Origin • New Glenn",
   "7 m fairing exterior. Orbit performance is a separate limit.",
   "https://www.blueorigin.com/new-glenn"
  ],
  [
   "08",
   "Blue Origin • GS3 announcement",
   "7×2 with GS3, up to 10 t to trans-lunar injection. Distinct configuration.",
   "https://www.blueorigin.com/news/new-glenn-expands-reach-with-gs3"
  ],
  [
   "09",
   "SpaceX • Falcon guide, 2025",
   "§4.1, Table 4-1. Obtain exact keep-in model and §4.2.1 CG envelope.",
   "https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf#page=20"
  ],
  [
   "10",
   "SpaceX • Falcon Heavy",
   "Performance by destination. No quoted surface capability.",
   "https://www.spacex.com/vehicles/falcon-heavy/"
  ],
  [
   "11",
   "NASA • SLS Block 1 performance",
   "More than 27 t lunar trajectory class. Includes mission payload.",
   "https://www.nasa.gov/humans-in-space/space-launch-system/the-great-escape-sls-provides-power-for-missions-to-the-moon-duzxi/"
  ],
  [
   "12",
   "GAO • NASA major projects, 2026",
   "GAO-26-108556, SLS Block 1B project cancellation in May 2026.",
   "https://files.gao.gov/assets/gao-26-108556.pdf#page=66"
  ],
  [
   "13",
   "NASA • Artemis cargo concepts, 2024",
   "12–15 t concept class for cargo landing. Sensitivity only.",
   "https://www.nasa.gov/news-release/nasa-plans-to-assign-missions-for-two-future-artemis-cargo-landers/"
  ],
  [
   "14",
   "NASA • Human Mars entry and landing",
   "Technology gap above 20 t. No contracted habitat payload.",
   "https://www.nasa.gov/wp-content/uploads/2025/02/iparch12-wp-mars-edl.pdf#page=4"
  ],
  [
   "15",
   "NASA • Lunar cargo offloading",
   "NTRS 20210023486. Surface delivery and offload are distinct tasks.",
   "https://ntrs.nasa.gov/citations/20210023486"
  ],
  [
   "16",
   "Indiana • Enforcement deskbook",
   "IC 9-20-3-2, 8 ft 6 in road comparison. Verify current route and exceptions.",
   "https://www.in.gov/dA/4c4367e7bd/pubs-cdl-manual.pdf#page=8"
  ],
  [
   "17",
   "Indiana • Oversize permits",
   "Confirm carrier, permit and route requirements with DOR.",
   "https://www.in.gov/dor/resources/online-services/oversizeoverweight-permitting"
  ],
  [
   "18",
   "ASTRO-USA • Site P02",
   "A-101, A-102 and C-108/109. Project inputs, not measured site data.",
   "../site/drawings/ASTRO-USA_Site_Review.pdf#page=5"
  ]
 ],
 "gates": [
  [
   "01",
   "Define",
   "Systems and mass lead",
   "Each tag, as-packed CAD and mass ledger. Include dry, wet and consumable states. Measure CG and inertia.",
   "Unknown mass, interfaces or loading state"
  ],
  [
   "02",
   "Package",
   "Integration team",
   "Record every projection, shipping support, launch restraint, handling zone, center of gravity and removal path. Check all orientations against provider CAD.",
   "Envelope contact, uncertain clearance or unsupported attachment"
  ],
  [
   "03E",
   "Purdue",
   "Facilities and carrier",
   "Check full load and trailer width, height, axle loads, turning path, bridges, rail separation, laydown space and assigned route. Obtain applicable approvals.",
   "Missing survey, qualified lift plan or access release"
  ],
  [
   "03L",
   "Launch",
   "Launch integrator",
   "Request the mission-specific interface control document, separation system, loads, acoustic and thermal environments, coupled loads review and integration acceptance.",
   "No provider acceptance, dynamic model or separation clearance"
  ],
  [
   "04",
   "Transit",
   "Mission designer",
   "List adapter, transfer vehicle, shielding and propellant by leg. Check interfaces, dwell, departure and arrival reserves.",
   "No verified transfer or capture solution"
  ],
  [
   "05",
   "Surface",
   "Lander team",
   "Confirm delivered payload definition, landing loads, stability, unloader reach, clear lift volume, ground bearing and recovery access. Mars also requires entry, descent and landing evidence.",
   "No verified descent, recovery and unloading capability"
  ],
  [
   "06",
   "Deploy",
   "Habitat integration",
   "Review independent handling equipment, support and recovery concept. Model rotation, travel path and access. Rehearse with non-occupied mock-ups and a professional lift review.",
   "Unknown load path, clearance or emergency stop authority"
  ],
  [
   "07",
   "Connect",
   "Subsystem leads",
   "Check datum, hatch alignment, disconnects, isolation and service access. Keep the local crew station and detached ground team independent.",
   "Blocked alternate exit, failed isolation or incomplete inspection"
  ],
  [
   "08",
   "Verify",
   "Test director",
   "Record empty-system tests, link loss, environmental monitoring and response drills. Close engineering, safety, campus and occupancy reviews independently.",
   "No entry under this study issue"
  ]
 ],
 "tags": [
  [
   "expanded",
   "AL",
   "Airlock",
   "1",
   "A"
  ],
  [
   "expanded",
   "C-A3",
   "Service / core",
   "1",
   "R"
  ],
  [
   "expanded",
   "C-A4",
   "Service / core",
   "1",
   "R"
  ],
  [
   "expanded",
   "C-A5",
   "Service / core",
   "1",
   "R"
  ],
  [
   "expanded",
   "C-A6",
   "Service / core",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-A1",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-A2",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-A7",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-A8",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-B1",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-B2",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-B4",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-B5",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-B6",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-B7",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C1",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C2",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C3",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C4",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C5",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C6",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C7",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-C8",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D1",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D2",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D3",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D4",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D5",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D6",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D7",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "F-D8",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "HUB",
   "Connection hub",
   "1–2",
   "H"
  ],
  [
   "expanded",
   "M-B8",
   "Isolated mycoponics",
   "1",
   "R"
  ],
  [
   "expanded",
   "U-A3",
   "Dry core",
   "2",
   "R"
  ],
  [
   "expanded",
   "U-A4",
   "Dry core",
   "2",
   "R"
  ],
  [
   "expanded",
   "U-A5",
   "Dry core",
   "2",
   "R"
  ],
  [
   "expanded",
   "U-A6",
   "Dry core",
   "2",
   "R"
  ],
  [
   "expanded",
   "U-B4",
   "Dry core",
   "2",
   "R"
  ],
  [
   "expanded",
   "U-B5",
   "Dry core",
   "2",
   "R"
  ],
  [
   "pilot",
   "AL",
   "Airlock",
   "1",
   "A"
  ],
  [
   "pilot",
   "C-A3",
   "Service / core",
   "1",
   "R"
  ],
  [
   "pilot",
   "C-A4",
   "Service / core",
   "1",
   "R"
  ],
  [
   "pilot",
   "C-A5",
   "Service / core",
   "1",
   "R"
  ],
  [
   "pilot",
   "C-A6",
   "Service / core",
   "1",
   "R"
  ],
  [
   "pilot",
   "F-A7",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "pilot",
   "F-A8",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "pilot",
   "F-B4",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "pilot",
   "F-B5",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "pilot",
   "F-B6",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "pilot",
   "F-B7",
   "Hydroponics",
   "1",
   "R"
  ],
  [
   "pilot",
   "HUB",
   "Connection hub",
   "1–2",
   "H"
  ],
  [
   "pilot",
   "M-B8",
   "Isolated mycoponics",
   "1",
   "R"
  ],
  [
   "pilot",
   "U-A3",
   "Dry core",
   "2",
   "R"
  ],
  [
   "pilot",
   "U-A4",
   "Dry core",
   "2",
   "R"
  ],
  [
   "pilot",
   "U-A5",
   "Dry core",
   "2",
   "R"
  ],
  [
   "pilot",
   "U-A6",
   "Dry core",
   "2",
   "R"
  ],
  [
   "pilot",
   "U-B4",
   "Dry core",
   "2",
   "R"
  ],
  [
   "pilot",
   "U-B5",
   "Dry core",
   "2",
   "R"
  ]
 ],
 "baseline": {
  "R": {
   "d": 4.5,
   "length": 8.8,
   "top": 9.2,
   "road": 4.5,
   "cg": 4.8,
   "m": 15966.5,
   "ss": 1566.0,
   "ng": 864.05,
   "ngMass": 21233.5,
   "ngTLI": -5966.5,
   "fh": 3083.5,
   "lo": -3966.5,
   "hi": -966.5
  },
  "F": {
   "d": 4.5,
   "length": 8.8,
   "top": 9.2,
   "road": 4.5,
   "cg": 4.8,
   "m": 15966.5,
   "ss": 1566.0,
   "ng": 864.05,
   "ngMass": 21233.5,
   "ngTLI": -5966.5,
   "fh": 3083.5,
   "lo": -3966.5,
   "hi": -966.5
  },
  "K": {
   "d": 5.2,
   "length": 8.8,
   "top": 9.2,
   "road": 5.2,
   "cg": 4.8,
   "m": 15966.5,
   "ss": 1216.0,
   "ng": 514.05,
   "ngMass": 21233.5,
   "ngTLI": -5966.5,
   "fh": 3083.5,
   "lo": -3966.5,
   "hi": -966.5
  },
  "W": {
   "d": 4.9,
   "length": 8.8,
   "top": 9.2,
   "road": 4.9,
   "cg": 4.8,
   "m": null,
   "ss": 1366.0,
   "ng": 664.05,
   "ngMass": null,
   "ngTLI": null,
   "fh": null,
   "lo": null,
   "hi": null
  },
  "H": {
   "d": 4.5,
   "length": 5.79,
   "top": 6.19,
   "road": 4.5,
   "cg": 3.295,
   "m": 13084.5,
   "ss": 1750.0,
   "ng": 864.05,
   "ngMass": 24115.5,
   "ngTLI": -3084.5,
   "fh": 5965.5,
   "lo": -1084.5,
   "hi": 1915.5
  },
  "A": {
   "d": 4.2,
   "length": 5.79,
   "top": 6.19,
   "road": 4.2,
   "cg": 3.295,
   "m": 10915.3,
   "ss": 1900.0,
   "ng": 1014.05,
   "ngMass": 26284.7,
   "ngTLI": -915.3,
   "fh": 8134.7,
   "lo": 1084.7,
   "hi": 4084.7
  },
  "E": {
   "d": 3.4,
   "length": 5.9,
   "top": 6.3,
   "road": 3.4,
   "cg": 3.35,
   "m": null,
   "ss": 2300.0,
   "ng": 1414.05,
   "ngMass": null,
   "ngTLI": null,
   "fh": null,
   "lo": null,
   "hi": null
  },
  "S": {
   "d": 2.589892,
   "length": 8.8,
   "top": 9.2,
   "road": 2.55,
   "cg": 4.8,
   "m": null,
   "ss": 2521.05376,
   "ng": 1819.10376,
   "ngMass": null,
   "ngTLI": null,
   "fh": null,
   "lo": null,
   "hi": null
  }
 }
};
