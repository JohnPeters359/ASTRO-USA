"""Study geometry only. Run from the ASTRO-USA repository root with Python 3."""
import csv, json, math
from pathlib import Path
D=Path('primary-habitat/launch')
D.mkdir(exist_ok=True)
SRC=Path('primary-habitat/site/drawings/Bay-register.csv')
FT=.3048
LB=.45359237
A=dict(below=.40,end=.15,skin=.12,r=.10,kit=.10,pitch=4.80,height=8*FT,width=12*FT,
       width2=3.20,road=8.5*FT,projection=.35,sectors=6,liner=.12)
# The high-capacity adapter and the standard adapter have different datums.
SS=[[0,4],[8,4],[9,3.85],[10,3.68],[11,3.49],[12,3.27],[13,3.04],
    [14,2.78],[15,2.51],[16,2.20],[17.24,1.80]]
NG=[[0,6.2281/2],[11.43,6.2281/2]]
LIMITS=dict(ng=37200,ngmin=2300,ngstd=10000,ngtli=10000,f1=10885,f2=19050,
            moon=[12000,15000],mars=20000,leo=[100000,45000,63800])
def save(name,rows):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
def radial(profile,h):
    for (z0,r0),(z1,r1) in zip(profile,profile[1:]):
        if z0<=h<=z1:return r0+(h-z0)*(r1-r0)/(z1-z0)
    return None
def capsule(d,n=6):
    chord=d*math.sin(math.pi/n)
    depth=d/2*(1-math.cos(math.pi/n))+A['skin']
    return chord,depth,math.hypot(chord,depth)
def section(d,w,t=.12):
    diag=math.hypot(w,A['height'])
    return diag,d-2*t,(d-2*t-diag)*500,A['pitch']-d
def package(code,title,datum,d,l,finald,finall,pounds,note,kind,ref):
    return dict(code=code,title=title,datum=datum,d=d,l=l,outD=finald,outL=finall,
                kg=round(pounds*LB) if pounds is not None else None,note=note,kind=kind,ref=ref)
P=[
 package('R','Rigid bay','C / U / F / M',4.3,8.5,4.3,8.5,32000,
 'Use one closed cylinder. Stow outfitting within the transport diameter. Weigh each farm, utility and dry version independently.','Rigid','01'),
 package('F','Fold-in service racks','C / F / M',4.3,8.5,5.0,8.5,32000,
 'Stow the two 350 mm exterior service frames within the shell limit or pack them separately. They open outside the rigid wall. Adjacent deployed frames conflict at the present pitch.','Folding','01 + A'),
 package('K','Fixed service racks','C / F / M',5,8.5,5,8.5,32000,
 'Comparator for F. Both 350 mm frames stay out during transport. No assumed mass reduction in either arrangement.','Fixed','01 + A'),
 package('W','Wider rigid bay','12 × 8 ft study',4.7,8.5,4.7,8.5,None,
 'Test the full clear rectangle with room for a liner. Repack adjacent bays, brackets and cross-links before changing the site count.','Rigid','A'),
 package('H','Vertical hub','HUB',4.3,5.49,4.3,5.49,26225,
 'Use the A-101 diameter and a provisional Unity-length cylinder. Keep the node vertical at installation. Check all port protrusions and a bypass.','Rigid','02 + A'),
 package('A','Two-zone airlock','AL',4,5.49,4,5.49,21877,
 'Single Quest-scale reservation rounded to A-101. Doors, interlocks, exterior steps, parked rover tunnel and pressure design remain open.','Rigid','03 + A'),
 package('E','Expandable bay','Alternate bay',3.2,5.6,4.7,8.5,None,
 'The stowed dimensions are a design target. Verify softgoods, shielding, restraint volume, cycling and deployed geometry separately. No performance credit from BEAM.','Expandable','04 + A'),
 package('S','One shell sector','Purdue option',capsule(4.7)[2],8.5,4.7,8.5,None,
 'One of six 60° panels. The plotted cylinder circumscribes the packed cross-section. Ends, rings, fasteners, services, tools and assembly plant travel separately.','Site assembly','A')
]
BY={p['code']:p for p in P}
def calc(p,r=None,kg=None,f=None):
    r=A['r'] if r is None else r
    kg=p['kg'] if kg is None else kg
    f=A['kit'] if f is None else f
    d=p['d']+2*r
    h=p['l']+2*A['end']
    top=A['below']+h
    m=None if kg is None else kg*(1+f)
    def delta(b):return None if m is None else round(b-m,3)
    def gap(pro):
        rad=radial(pro,top)
        return None if rad is None else round((rad-d/2)*1000,5)
    road=(capsule(4.7)[0] if p['code']=='S' else p['d'])+2*r
    return dict(d=round(d,6),length=round(h,6),top=round(top,6),road=round(road,6),cg=round(A['below']+h/2,4),
                m=None if m is None else round(m,3),ss=gap(SS),ng=gap(NG),ngMass=delta(LIMITS['ng']),
                ngTLI=delta(LIMITS['ngtli']),fh=delta(LIMITS['f2']),lo=delta(12000),hi=delta(15000))
def matrix():
    rows=[['Package','Description','Design basis','D prior to restraint m','L prior to restraint m','Packed diam m','Packed length m','Top at datum m','Deployed span m','Deployed length m','Road load width m','Geometric mid-height m NOT CG','SS radial gap mm [05]','NG HC radial gap mm [06]','Mass proxy kg','With kit kg','NG HC delta kg','Falcon 2624 delta kg (geometry unresolved)','NG GS3 7x2 TLI delta kg before other hardware','12 t delta kg','15 t delta kg','Approval','Notes']]
    for p in P:
        c=calc(p)
        rows.append([p['code'],p['title'],p['ref'],round(p['d'],6),p['l'],c['d'],c['length'],c['top'],p['outD'],p['outL'],c['road'],c['cg'],c['ss'],c['ng'],p['kg'],c['m'],c['ngMass'],c['fh'],c['ngTLI'],c['lo'],c['hi'],'OPEN for all vehicles. Empty mass = unknown.',p['note']])
    save('Package-options',rows)
    rows=[['Site basis','Bay','Role','Level','Package','Deployed diameter m','Deployed length m','Packed diameter m','Packed length m','Height charged m','SS radial gap mm','NG HC radial gap mm','Packed ISS sensitivity kg','NG HC delta kg','Falcon 2624 delta kg','NG 7x2 GS3 TLI delta kg','12 t delta kg','15 t delta kg','Flight evidence required']]
    tags=[]
    with SRC.open(encoding='utf-8-sig') as f:
        for b in csv.DictReader(f):
            if b['Tag'].startswith('V-'):continue
            assert (float(b['East-west m']),float(b['North-south m']))==(4.3,8.5)
            tags.append([b['Option'],b['Tag'],b['Use'],b['Level'],'R'])
    for variant in ('pilot','expanded'):
        tags.extend([[variant,'HUB','Connection hub','1–2','H'],[variant,'AL','Airlock','1','A']])
    for option,tag,use,level,k in sorted(tags):
        p=BY[k];c=calc(p)
        rows.append([option,tag,use,level,k,p['outD'],p['outL'],c['d'],c['length'],c['top'],c['ss'],c['ng'],c['m'],c['ngMass'],c['fh'],c['ngTLI'],c['lo'],c['hi'],'OPEN. Measured dry and loaded mass, CG, inertia, restraint and protrusions, provider fit, transfer, touchdown and offload. No SLS envelope.'])
    save('Transport-register',rows)
    save('Envelope-stations',[['Study profile','Z from profile origin m','Radius m','Use']]+
        [['Starship',z,r,'2020 dynamic envelope, approximate interpolation'] for z,r in SS]+
        [['New Glenn HC',z,r,'2018 straight section only, minimum diameter'] for z,r in NG])
    save('Clearance-study',[['Outside diameter m','Clear width m','Clear height m','Study buildup mm per side','Clear diagonal m','Ideal ID m','Radial margin mm','Bare gap on 4.8 m centres m','Geometry']]+
      [[d,round(w,6),round(A['height'],6),int(t*1000),*[round(f,5) for f in section(d,w,t)],
      'Conflict' if section(d,w,t)[2]<0 else 'Ideal rectangle only'] for d in [4.3,4.7] for w in [A['width'],A['width2']] for t in [0,.12,.15]])
    return tags

# Published design information is deliberately separated from study choices.
REFS=[
 ('01','NASA • Destiny laboratory','14 × 28 ft and 32,000 lb. Use the project’s 4.30 × 8.50 m envelope.','https://www.nasa.gov/international-space-station/destiny-laboratory-module/'),
 ('02','NASA • Unity module','14 × 18 ft and 26,225 lb. Hub length proxy only.','https://www.nasa.gov/international-space-station/unity-module/'),
 ('03','NASA • Quest airlock','13.1 × 18 ft and 21,877 lb. Use A-101 rounded envelope.','https://www.nasa.gov/international-space-station/quest-airlock/'),
 ('04','NASA • BEAM expansion, 2016','Expandable precedent. Do not scale capacity or structural properties.','https://www.nasa.gov/blogs/spacestation/2016/05/28/beam-fully-expanded-and-pressurized/'),
 ('05','SpaceX • Starship guide 1.0, 2020','Fig. 4, pp. 3–5. Historical dynamic payload profile.','https://www.spacex.com/media/starship_users_guide_v1.pdf'),
 ('05a','SpaceX • Fig. 4, archived copy','Plot radius versus height in metres. No extended bay.','https://newspaceeconomy.ca/wp-content/uploads/2022/10/starship_users_guide_v1.pdf#page=3'),
 ('06','Blue Origin • New Glenn Rev C, 2018','Archived guide, §§3.1 & 5.2.1.3, Fig. 5-4. High capacity only.','https://yellowdragonblog.com/wp-content/uploads/2019/01/new_glenn_payload_users_guide_rev_c.pdf#page=61'),
 ('07','Blue Origin • New Glenn','7 m fairing exterior. Orbit performance is a separate limit.','https://www.blueorigin.com/new-glenn'),
 ('08','Blue Origin • GS3 announcement','7×2 with GS3, up to 10 t to trans-lunar injection. Distinct configuration.','https://www.blueorigin.com/news/new-glenn-expands-reach-with-gs3'),
 ('09','SpaceX • Falcon guide, 2025','§4.1, Table 4-1. Obtain exact keep-in model and §4.2.1 CG envelope.','https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf#page=20'),
 ('10','SpaceX • Falcon Heavy','Performance by destination. No quoted surface capability.','https://www.spacex.com/vehicles/falcon-heavy/'),
 ('11','NASA • SLS Block 1 performance','More than 27 t lunar trajectory class. Includes mission payload.','https://www.nasa.gov/humans-in-space/space-launch-system/the-great-escape-sls-provides-power-for-missions-to-the-moon-duzxi/'),
 ('12','GAO • NASA major projects, 2026','GAO-26-108556, SLS Block 1B project cancellation in May 2026.','https://files.gao.gov/assets/gao-26-108556.pdf#page=66'),
 ('13','NASA • Artemis cargo concepts, 2024','12–15 t concept class for cargo landing. Sensitivity only.','https://www.nasa.gov/news-release/nasa-plans-to-assign-missions-for-two-future-artemis-cargo-landers/'),
 ('14','NASA • Human Mars entry and landing','Technology gap above 20 t. No contracted habitat payload.','https://www.nasa.gov/wp-content/uploads/2025/02/iparch12-wp-mars-edl.pdf#page=4'),
 ('15','NASA • Lunar cargo offloading','NTRS 20210023486. Surface delivery and offload are distinct tasks.','https://ntrs.nasa.gov/citations/20210023486'),
 ('16','Indiana • Enforcement deskbook','IC 9-20-3-2, 8 ft 6 in road comparison. Verify current route and exceptions.','https://www.in.gov/dA/4c4367e7bd/pubs-cdl-manual.pdf#page=8'),
 ('17','Indiana • Oversize permits','Confirm carrier, permit and route requirements with DOR.','https://www.in.gov/dor/resources/online-services/oversizeoverweight-permitting'),
 ('18','ASTRO-USA • Site P02','A-101, A-102 and C-108/109. Project inputs, not measured site data.','../site/drawings/ASTRO-USA_Site_Review.pdf#page=5')]
GATES=[
 ['01','Define','Systems and mass lead','Each tag, as-packed CAD and mass ledger. Include dry, wet and consumable states. Measure CG and inertia.','Unknown mass, interfaces or loading state'],
 ['02','Package','Integration team','Record every projection, shipping support, launch restraint, handling zone, center of gravity and removal path. Check all orientations against provider CAD.','Envelope contact, uncertain clearance or unsupported attachment'],
 ['03E','Purdue','Facilities and carrier','Check full load and trailer width, height, axle loads, turning path, bridges, rail separation, laydown space and assigned route. Obtain applicable approvals.','Missing survey, qualified lift plan or access release'],
 ['03L','Launch','Launch integrator','Request the mission-specific interface control document, separation system, loads, acoustic and thermal environments, coupled loads review and integration acceptance.','No provider acceptance, dynamic model or separation clearance'],
 ['04','Transit','Mission designer','List adapter, transfer vehicle, shielding and propellant by leg. Check interfaces, dwell, departure and arrival reserves.','No verified transfer or capture solution'],
 ['05','Surface','Lander team','Confirm delivered payload definition, landing loads, stability, unloader reach, clear lift volume, ground bearing and recovery access. Mars also requires entry, descent and landing evidence.','No verified descent, recovery and unloading capability'],
 ['06','Deploy','Habitat integration','Review independent handling equipment, support and recovery concept. Model rotation, travel path and access. Rehearse with non-occupied mock-ups and a professional lift review.','Unknown load path, clearance or emergency stop authority'],
 ['07','Connect','Subsystem leads','Check datum, hatch alignment, disconnects, isolation and service access. Keep the local crew station and detached ground team independent.','Blocked alternate exit, failed isolation or incomplete inspection'],
 ['08','Verify','Test director','Record empty-system tests, link loss, environmental monitoring and response drills. Close engineering, safety, campus and occupancy reviews independently.','No entry under this study issue']]
def output():
    tags=matrix()
    save('Launch-sources',[['ID','Source','Scope','URL or relative path']]+REFS)
    save('Handover-checks',[['Gate','Stage','Proposed lead','Evidence to obtain','Hold if','Status','Evidence link']]+[row+['OPEN',''] for row in GATES])
    data=dict(a=A,packages=P,limits=LIMITS,ss=SS,ng=NG,refs=REFS,gates=GATES,tags=sorted(tags),
              baseline={p['code']:calc(p)for p in P})
    Path('website/launch-data.js').write_text('const LAUNCH = '+json.dumps(data,ensure_ascii=False,indent=1)+';\n')
    print('Transport reservations',len(tags),'Options',len(P))
if __name__=='__main__':output()
