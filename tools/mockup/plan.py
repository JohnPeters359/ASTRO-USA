"""Scope, mock-up procurement and hold points. Unit prices are evidence snapshots."""
from fit import emit,js
refs=[
 ('01','NASA','NASA-STD-3001 Vol. 2 Rev F, §§8.3–8.4. Crew movement and hatches.','https://standards.nasa.gov/node/237'),
 ('02','DOJ','2010 ADA Standards §§304, 404. US screening dimensions.','https://www.ada.gov/law-and-regs/design-standards/2010-stds/'),
 ('03','OSHA','29 CFR 1910.36(d)–(e). Exit operation and side-hinged doors.','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.36'),
 ('04','NASA','Quest equipment and crew compartments. Architectural reference only.','https://www.nasa.gov/international-space-station/quest-airlock/'),
 ('05','UND','Human Spaceflight Laboratory, pp. 10–11. ILMAH and rover link.','https://aero.und.edu/space/_files/docs/human-spaceflight-laboratory-brochure.pdf#page=11'),
 ('06','UND','NDX-2 lunar suit integration and suitport precedent.','https://aero.und.edu/space/human-spaceflight-lab/projects/ndx-2.html'),
 ('07','Ferno','Model 71, item 0107972. External basket 86 × 24 × 8 inches.','https://www.ferno.com/us/product/model-71-basket-stretcher?hl=en-us'),
 ('08','Pantero','BXP-2875 corrugated 48 × 96 in, bundles of five. USD 4.37 per sheet.','https://www.pantero.com/productdetail/bxp-2875/48-x-96-single-wall-corrugated-sheet-32-ect'),
 ('09','Home Depot','3M 2090-48CP tape, 60 yards per roll. USD 7.88 reference.','https://www.homedepot.com/p/100550611'),
 ('10','BLS','Lafayette–West Lafayette May 2023 OEWS, mean wages 47-2031 and 17-2141.','https://www.bls.gov/oes/2023/may/oes_29200.htm'),
 ('11','Zhang et al.','Mars atmosphere and regolith depth. JGR Planets, 2022.','https://doi.org/10.1029/2021JE007157'),
 ('12','Nature Astronomy','Guidelines for radiation-safe human activities on the Moon, 2024.','https://doi.org/10.1038/s41550-024-02287-8'),
 ('13','NASA','Natural environments specification, lunar neutron environment §3.4.7.3.','https://ntrs.nasa.gov/citations/20205007447'),
 ('14','NASA','Destiny external dimensions, precedent for R shell.','https://www.nasa.gov/international-space-station/destiny-laboratory-module/')]
emit('Mockup-sources','ID|Source|Basis|Link',refs)
bom=[]
def pack(zone,ids,lines):
    for row in lines:
        label,n,unit,note,*price=row
        bom.append([f'P{len(bom)+1:02}',zone,ids,label,n,unit,note,*(price or ['', 'Quote required'])])
pack('Flat trial','Q03',[
 ('Corrugated gauge sheets',10,'sheet','Two bundles. Flat 1219 × 2438 mm blanks, nonstructural.',4.37,'08'),
 ('Removable tape',3,'roll','60 yd per roll. Get floor owner approval. Mark inner edges.',7.88,'09'),
 ('Survey and marking set',1,'kit','Check calibrated tape, square, markers, captive cutter and tape residue.'),
 ('Reference gauges',1,'kit','Straightedge, shims, gap gauges, timer and inspection record.'),
 ('Shop and floor access',1,'lot','Clear space, barriers, handling equipment and supervised setup.'),
 ('Required professional review',1,'scope','Quote facilities, accessibility, fire, medical and shop review. Do not add proxy hours again.')])
pack('Bay','Q03',[
 ('Bay outline',1,'set','8500 × 3200 mm. Open floor mock-up with removable profile templates.'),
 ('Bunk volume',3,'dummy','2080 × 750 base limit. No load-bearing or sleeping use.'),
 ('Linen volume',1,'dummy','2080 × 660 × 730 body with 22 mm fronts.'),
 ('Recessed display gauge',1,'set','One 1500 × 850 screen blank, frame and removable cover.'),
 ('Display surround',4,'piece','Two 106 × 1060 jambs and two 1488 × 106 rails, 120 deep.'),
 ('Rail and curtain footprint',3,'set','One rail, one track and one curtain stack per bay berth.'),
 ('Dummy drawer fronts',6,'piece','Flush handles on three pairs. Tape the service zone.'),
 ('Replacement rack template',1,'pair','Two 1175 × 400 × 1900 blocks. Check full and half configurations.')])
pack('Portals','Q03 / F02',[
 ('End leaf gauge',4,'unit','Two on BAY and two on LOCK. 1130 × 2050 × 36 mm target.'),
 ('Jamb and head markers',4,'set','Two 20 mm jambs and one 30 mm head within each opening.'),
 ('Pivot markers',12,'piece','Three per leaf. No hardware strength assigned.'),
 ('Two-face grip envelopes',8,'piece','Two per leaf. Projection 42 mm each beyond panel.'),
 ('Nonlocking catch witness',4,'piece','Indicate position only. No operative lock.'),
 ('Jamb witness strips',8,'strip','2080 mm each. Inspection marks only.'),
 ('Approved mock door fixture',1,'lot','Obtain restraint, controlled stop and pinch review before moving any article.')])
pack('Lock','F01–04',[
 ('Lock zone outline',1,'set','5490 × 2800 mm. Mark clean and return sides.'),
 ('MID soft split return',2,'piece','Central 1200 lane always open, overhead guide marker only.'),
 ('Changing station',2,'dummy','860 × 300 mm seat footprint plus locker and bag marker. No sitting.'),
 ('Status and call station',2,'dummy','One per zone. Stage 08 covers electrical parts.'),
 ('Litter template',1,'unit','2184.4 × 609.6 × 203.2 mm unloaded envelope. No patient transport.')])
pack('Ring','Q03 / F06',[
 ('Female gauge cheeks',2,'piece','OD 2700, ID 2500, depth 65 mm. Check loose coupon first.'),
 ('Witness annuli',2,'piece','OD 2550, ID 2520, thickness 6. Face separation 15 mm.'),
 ('Pull gauge set',8,'piece','20 mm dummy shank, 155 long. Loose fit, no structural function.'),
 ('Face position fixture',1,'lot','Measure eccentricity and stand-off without applying a clamping load.')])
pack('Tunnel','F05–06',[
 ('Outer band template',1,'unit','1400 long, ID 2880, OD 3020.'),
 ('Middle band template',1,'unit','1400 long, ID 2700, OD 2840.'),
 ('Inner band template',1,'unit','1400 long, ID 2520, OD 2660.'),
 ('Witness markers',2,'ring','22 axial × 5 radial. No leak-rate or restraint credit.'),
 ('Travel index marks',4,'piece','Two per sliding joint. Check overlap on both sides.'),
 ('Bridge panel gauges',3,'piece','1200 × 1200 × 40. Remove before slide. No load rating.'),
 ('Independent bridge and sleeve supports',1,'lot','Professional design, travel stops, guarding, immobilisation and edge protection pending.')])
pack('Garment','F07–10',[
 ('Open coverall size sample',2,'set','Soft removable shells with knee and elbow indicators. One shown in STEP.'),
 ('Open hood and collar',2,'set','Unsealed head clearance mock-ups. No protective function.'),
 ('Detachable glove samples',2,'pair','Glove fit and grip checks.'),
 ('Overboot samples',2,'pair','Check stepping, snagging and visibility.'),
 ('Inert pack',2,'unit','180 × 445 × 530 mm envelope. Attachment loads unresolved.'),
 ('Comms and status markers',2,'set','One set per wearer, no batteries in this trial.'),
 ('Liners and cleaning supplies',1,'lot','Reconcile sizing and disposal with rosters.')])
pack('Cabin','F12–13',[
 ('Stationary cabin boundary',1,'set','4200 × 3200 body with aft and side cutouts. No drive system.'),
 ('Seat and seatback gauge',2,'set','560 × 620 mm seat area, 470 mm top. Clear leg reference in front.'),
 ('Display and controls',2,'set','One station each. Reach and visibility unresolved.'),
 ('Wheel envelope',4,'dummy','1140 mm diameter. No tire, steering or load claim.'),
 ('Independent side landing',1,'lot','Reserve access to grade. Geometry and rescue approval required.'),
 ('Stand and separation restraint',1,'lot','Professional fixture, immobilisation, exclusion area and lockout review.')])
emit('Mockup-BOM','ID|Package|Register|Item|Qty|Unit|Scope and limits|Unit USD|Source or status',bom)
trials=[
 ('Survey','Facilities','Compare 1 m datum, deck diagonals and both end marks.','Target ±5 mm per setup mark. Record actuals.'),
 ('A and B','Structures','Check both faces, end frames, grips, catches and 0–90° sweep.','No contact. Confirm clear width, head and tool-free release from either face.'),
 ('Connector','Structures','Compare loose face gauge at both ends with 0, 3 and 6 mm offsets.','Record gap at eight stations. Reject forced fit or damaged witness.'),
 ('Replacement','Farms','Move or trace full and split dry dummy through both portals.','Record yaw, minimum gaps and removal time. Preserve an independent exit.'),
 ('Rack staged','Crew operations','Overlay staged replacement against the rescue lane and 1525 mm circle.','No overlap with release or rescue clearance. Remove staging if blocked.'),
 ('Litter','Medical lead','Trace a basket plus escorts, from both ends, with main route blocked.','Prove full swept route including landing and responders. Do not use a patient.'),
 ('TV panel','Human factors','Swap a dummy insert, simulate video loss and confirm independent lighting.','Record time and reach. No exit obstruction or simulated-view dependency.'),
 ('Lock','Life support','Mark clean to return flows, buddy staging, loss of power and blocked sleeve.','Independent exit with no simulated cycle, network or interlock dependency.'),
 ('Bridge','Structures','Use marks for two strokes and both overlap gauges. Record dock offset.','No occupied slide. Stop at shifted datums, pinch risk or unverified bridge restraint.'),
 ('Garment','Crew operations','Use manikin before approved mobility review. Check reach, sight and emergency removal.','No sealed hood, respiratory load, heat stress or blocked release.'),
 ('Parked cabin','Mobility','Check two seat positions, controls, rear transfer, independent side landing and stalled link.','No motion. Hold for missing landing, restraint or inaccessible egress.'),
 ('Closeout','Systems','Record photographs of fixtures only, issues, drawing revision and repeat checks.','Each open conflict has an owner and retest evidence before closeout.')]
emit('Trial-log','ID|Topic|Suggested owner|Unoccupied check|Acceptance or hold|Status|Date|Observer|Instrument|Reading and units|Elapsed s|Issue and next owner|Revision|Retest|Evidence link',[[f'TR{i:02}',*r,'NOT RUN',*['']*9] for i,r in enumerate(trials,1)])
covers=[]
for site,material,load,dose in [
 ('Purdue','Site soil after sampling','Wet, frost, water head, drainage, freeze and weather','Background reference, indoor radon and soil gas. No extrapolation to space.'),
 ('Moon','Local regolith by site','Vacuum, thermal cycling, construction loads, dust and debris','GCR, design SPE and secondaries, including neutrons.'),
 ('Mars','Local regolith by site','Atmospheric pressure, wind, dust, cold and seasonal properties','Site atmospheric column, GCR, SPE and secondaries, including neutrons.')]:
    for h in (0,12,36):
        covers.append([site,h,round(h*.0254,4),material if h else 'Exposed control',load,dose,'Keep doors, discharge, service paths, vents, apron and observables clear.','15 thermal / 20 structure + radiation','PLANNED','','','','','','','',''])
emit('Cover-cases','Setting|Cover in|Cover m|Material|Boundary conditions|Radiation scope|Openings|Stage|Status|Density kg per m3|Gravity m per s2|Areal mass g per cm2|Surcharge kPa|Peak HVAC kW|Governing load case|Dose quantity and units|Evidence',covers)
js('mockup-plan','MOCK_PLAN',dict(bom=bom,trials=trials,refs=refs,covers=covers))
print(len(bom),'cost lines,',len(trials),'protocols,',len(covers),'future scenarios')
