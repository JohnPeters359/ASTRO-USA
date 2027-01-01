'use strict';
// Order is topological. All lead times, durations and study budgets are planning inputs.
const FUNDING26={
 date:'2027-01-01',
 packages:[
 ['S','Zucrow feasibility',3,1,'','Project lead and facilities','Faculty and campus planning support','Check the preferred plot, utility capacity, soil study scope and the owner brief. Review exits and design assumptions.','Secure written study permission and agree on the spending ceiling. Record the site decision and unresolved conditions at day 90.','Keep a desk study, risks and quote requests. Defer field access and site spending.','T01–06, T09–10, T31–32'],
 ['M','Full-size fit trial',3,1,'','Crew and shop leads','Space, material and fabrication partners','Build one unpressurized two-berth floor trial with a rack outline and a connector gauge. Document clearances and changes.','Get shop permission and a fixture review before the trial. Bring observed fit, access and removal issues to the day-90 decision.','Keep templates and the fit report. Defer fixtures, structural articles and occupancy.','T07–10, T15'],
 ['D','Design and site approvals',9,3,'S M','Facilities and design leads','Design and engineering partners','Reconcile M23 drawings, utility service, access, geotechnical work, pressure loads, egress, emergency response and agency reviews.','Proceed only after the day-90 review. Require written site rights, signed design reviews, acceptable exits and a funded scope before field work or fabrication.','Keep reviewed drawings and the site decision. Defer procurement and all ground disturbance.','T11–21, T29–33'],
 ['C','Site and foundations',8,3,'D','Civil and facilities leads','Capital works and civil partners','Prepare the Zucrow pad, utilities corridors, response access, drainage, foundations and support pads.','Require site rights and approved civil plans. Obtain survey, foundation and drainage acceptance before dependent work.','Complete only a funded, independently usable civil scope with an approved protection and demobilization plan.','T11, T14, T20'],
 ['H','Shell fabrication',18,12,'D','Structures lead','Metal suppliers and qualified fabricators','Fabricate pressure shells, reinforcement, door interfaces and passages. Include shop assurance and inspection.','Require independent pressure and support review, approved joint details, a first-article decision and a route to site before any series order.','Seek a separate quote for a reviewed test article only. Defer series orders and pressure operation.','T12–17, T29'],
 ['E','Ground solar and storage',12,8,'C','Electrical and energy leads','Power, storage and grid partners','Provide PV1, PV2, brushes, working and protected storage, conversion, and site protection.','Require an agreed service point, interconnection decision and approved protection design. Confirm long-lead equipment and acceptance tests.','Retain the electrical design and procurement terms. Avoid partial energized installations.','T14, T21, T24'],
 ['B','Mission Control and yard',10,5,'C','Ground and field leads','Telecommunications, mobility and training partners','Build the detached room, install operator stations and provide the yard, rover mock-up and field systems.','Confirm the independent building, field protection, rig certification route, rescue arrangements and network boundaries.','Limit the demonstration to offline virtual consoles or an approved stationary mock-up. Defer field operations.','T22, T24–25, T33'],
 ['L','Transport and assembly',6,2,'C H','Structures and logistics leads','Logistics and lifting partners','Reconcile shipping splits and lift allowances with foundations, transport routes and the assembly sequence.','Require accepted support locations, inspected shipments, approved lifting plans and funding to complete each stable installation.','Retain accepted components at an agreed storage location. Defer transport until the complete lift scope is funded.','T12–17, T29'],
 ['R','Cover and upper array',6,3,'L','Structures and solar leads','Civil, drainage and solar partners','Provide the independent deck, grading, retention, drainage, upper PV and its cleaning equipment.','Require load-path and settlement review, including wet soil, panels, brushes, risers and access. Obtain enclosure inspection before cover work.','Hold cover and panel orders. An uncovered operating case requires a separate power and battery decision.','T14, T19, T21'],
 ['U','Utilities and life support',8,5,'L','Life support and facilities','Building services, air and water partners','Install distribution, thermal control, air treatment, water and waste, fire systems and grade exits.','Check accepted assembly interfaces, two south discharge conflicts, utility isolation and maintainable access before close-in.','Protect unfinished interfaces under an approved preservation plan. Keep systems out of service.','T21–27'],
 ['F','Crew rooms and farms',6,3,'U','Food and crew operations','Agriculture, fixtures and research partners','Fit out the core, crew spaces, research equipment and three wings of 22 bays. Include grow lights, pumps and trays.','Require acceptable service interfaces, sanitation plans and measured equipment fit. Verify both exits and maintenance access.','Keep a separately approved single-bay trial. Do not credit partial crop capacity toward a crewed mission.','T18, T23, T26–28'],
 ['I','Controls and integration',4,2,'E B R F','Systems and Mission Control','Controls, instrumentation and network partners','Integrate instruments, alarms, local controls, cameras, field systems and operator interfaces.','Require accepted power and services, privacy masks, loss-of-link tests, isolation evidence and signed interface records.','Retain the simulator and isolated bench tests. Defer integrated and occupied operation.','T06, T24–25, T33'],
 ['V','Verification and handover',6,2,'I','Safety and operations leads','Commissioning and research partners','Complete professional checks, opening stocks, training, acceptance trials, uncrewed fault tests and the readiness record.','Require written dispositions of pressure, air, water, backup and egress findings. Obtain separate approvals for day, overnight and extended trials.','Remain unoccupied. Preserve the equipment and record open findings, stop authority and the next test.','T28, T33–34'],
 ['P','Project management',0,0,'','Project office','Program management support','Fund the remaining coordination hours across design and delivery after day 90. This work runs alongside other packages.','Name a budget owner, authorize the work and maintain issue, procurement, change and closeout logs.','Limit the appointment to funded closeout and record retention.','T01, T09–10, T31–32'],
 ['Y','First operating year',12,0,'V','Operations and finance','Annual operating allocation and study partners','Support the six-person plan, year-round farm, staff and consumables. Deposit the asset replacement provision separately.','Identify recurring funding and a budget owner before committing to occupancy. The assumed mission still requires a readiness decision.','Price an approved uncrewed preservation plan separately. A running farm still needs staff, maintenance and utilities.','T30–35']
 ],
 // Supplemental non-pressure mock-up only. Only reference consumables use Stage 07 unit values.
 trial:[
 ['P01','Corrugated gauge sheets',10,'sheet',4.37,'Stage 07 P01 · source 08'],
 ['P02','Removable tape',3,'roll',7.88,'Stage 07 P02 · source 09'],
 ['M03','Measuring and marking supplies',1,'lot',250,'Allowance · P03–04'],
 ['M04','Supervised shop and floor access',1,'lot',900,'Allowance · P05'],
 ['M05','Two-berth bay templates',1,'set',2400,'Allowance · BAY P03 geometry'],
 ['M06','Rack removal template',1,'set',600,'Allowance · current service envelope'],
 ['M07','Portal and connector gauges',1,'set',3000,'Allowance · inert fit gauges only'],
 ['M08','Layout and documentation',60,'h',35,'20 h initial setup plus 40 h records and preparation','prep'],
 ['M09','Fixture fabrication and handling',80,'h',85,'Qualified shop time','trade'],
 ['M10','Professional review and observation',24,'h',145,'4 h initial review plus 20 h for fixtures and witnessed trial','pro']
 ],
 actions:[
 ['Week 1','T01','Project lead','Name the responsible faculty member, purchasing authority, finance lead and alternates. Confirm the study ceiling.'],
 ['Week 2','T02–03','Crew and site leads','Agree the six-person brief. Request a Zucrow-only feasibility determination and identify boundary and utility records.'],
 ['Week 3','T04','Life Support','Verify ownership, condition and transfer rights for any proposed reuse. Exclude unsupported credits.'],
 ['Week 4','T05','Architecture','Overlay the current 12- and 36-inch cover arrangements on the same Zucrow footprint. Record unresolved access and site assumptions.'],
 ['Week 5','T06','Systems','Assign interface owners. Mark isolation, power, alarms, data and emergency access evidence.'],
 ['Week 6','T07','Structures','Check current two-berth and connector dimensions. Obtain a shop quote, fixture review and trial permission.'],
 ['Weeks 7–10','T08','Crew and shop leads','If authorized, run the inert fit trial. Record movement and removal clearances, exceptions and changes.'],
 ['Weeks 11–12','T09, T29–32','Business and finance','Reconcile installed quotes, restrictions, grant dates, recurring support, lead times and minimum closeout provisions.'],
 ['Day 90','T10','Design review chair','Decide whether to continue, revise or pause. Record owners and due dates. Leave construction and occupancy subject to separate decisions.']
 ],
 references:[
 ['Schedule logic','https://www.gao.gov/products/gao-16-89g','GAO Schedule Assessment Guide · dependencies, available delay and schedule uncertainty.'],
 ['Cost basis','https://www.gao.gov/products/gao-20-195g','GAO Cost Estimating and Assessment Guide · work breakdown, assumptions, risk and updates.'],
 ['Industry proposals','https://purdue.edu/business/sps/preaward/contact/industrial.html','Purdue Sponsored Program Services · Industrial Pre-Award Center. A starting point for faculty-led industry research proposals.']
 ]
};
