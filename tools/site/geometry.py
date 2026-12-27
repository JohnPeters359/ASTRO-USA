"""Stage 03 geometric test. Run /usr/bin/python3 tools/site/geometry.py with GDAL and GEOS."""
import math, json, csv, itertools
from pathlib import Path
from osgeo import ogr
ogr.UseExceptions()
OUT=Path("primary-habitat/site/drawings")
OUT.mkdir(exist_ok=True,parents=True)
MISSION=Path("primary-habitat/mission")
FT=.3048
ACRE=43560*FT**2
def csvfile(name,rows):
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
def read(name):
    with (MISSION/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def poly(points):
    return ogr.CreateGeometryFromWkt("POLYGON (("+','.join(f'{x} {y}' for x,y in points+points[:1])+"))")
def coords(g):
    return [[x,y] for x,y,*_ in g.GetGeometryRef(0).GetPoints()[:-1]]
def corners(b):
    x,y,w,h=b
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def shape(b):return poly(corners(b))
def close(a,b):assert abs(a-b)<.0001,(a,b)
# Fit a nominal area without pretending that any edge is a regulatory setback.
def inset(g):
    low,high=0,12
    for _ in range(46):
        m=(low+high)/2
        if g.Buffer(-m).Area()>ACRE:low=m
        else:high=m
    return m
trace=[[(float(r[1])-369)*80/187,(547-float(r[2]))*80/187] for r in read('Boundary_points')]
gross=poly(trace)
assert gross.IsValid()
offset=inset(gross)
nom=gross.Buffer(-offset)
close(nom.Area(),ACRE)
close(gross.Area(),5308.2902)
# Supplied 2048 x 1022 image. Retain the measured area. One roof corner ties the two source views.
pixels=[(266,362),(449,368),(454,551),(269,555)]
scale=(1977.64/poly(pixels).Area())**.5
def place(x,y):return [(568-369)*80/187+(x-502)*scale,(547-418)*80/187+(448-y)*scale]
patch=[place(x,y) for x,y in pixels]
base=poly(patch)
close(base.Area(),1977.64)
road=[place(x,y) for x,y in [(103,280),(103,399),(114,460),(139,512),(171,563),(210,606),(253,638),(315,672),(372,693),(470,708),(670,708)]]
rail=[place(x,y) for x,y in [(80,279),(650,296)]]
adm=[place(x,y) for x,y in [(502,448),(891,448),(891,553),(822,553),(822,581),(653,581),(653,553),(502,553)]]
evidence={'trace':trace,'nominal':coords(nom),'patch':patch,'road':road,'rail':rail,'adm':adm,'scale':scale,'offset':offset,'grassArea':gross.Area(),'overlap':nom.Intersection(base).Area()}
def block(id,name,cat,box,note):
    return dict(id=id,name=name,cat=cat,box=box,note=note)
common=[
 block('AL','Two-bay lock reserve','entry',[62.4,33.3,5.49,4],'Ambient test only. Resolve interfaces, return separation and escape before sizing doors.'),
 block('R','Rover apron','entry',[67.89,30.3,10,10],'Stationary transfer study. Keep the sleeve and parked vehicle off both escape paths. Check swept paths.'),
 block('Y','Gravity yard','yard',[7.5,47,10,15],'Independent structure and retrieval zone to be engineered. No human suspension or driving beneath it.'),
 block('U','Utility reservation','control',[63.5,43.5,4,8],'Placeholder for isolation and service interfaces. No connection, utility alignment or equipment selection assumed.'),
 block('S1','South service approach','access',[69,14,6,16.3],'Gate study only. Prove turning space. No through route across the rover.'),
 block('S2','Delivery and rescue strip','access',[36,18.5,33,6],'Keep free of equipment. Check staging, unloading, crane reach, door heights and winter access.'),
 block('S3','South exit link','access',[39,24.5,4.4,1],'Short link to proposed central circulation. Confirm grades and accessible escape.'),
 block('E1','East response approach','access',[62.4,53,14.6,6],'Independent east approach to the second spine. Confirm permission and continuity to the ADM drive.'),
 block('W1','West bypass','access',[17.5,34,2.5,26],'Pedestrian reserve beside the yard. Confirm separation from fall zones and reconcile the pilot tie.'),
 block('W2','West escape branch','access',[12.4,35,5.1,2.5],'Ends inside the study limit. A route on to the public way needs review.'),
 block('P','Serviceable PV test strip','solar',[46,11,21,6],'Gross land only. Keep service at grade and test winter shadows. Do not assume all residual grass is usable.')]
scenarios={}
rows=[['Option','ID','Use','Local X m','Local Y m','E-W m','N-S m','Area m2','Area ft2','Distance to rough trace m','Inside nominal acre','To verify']]
slots=[['Option','Tag','Use','Level','Bay','Local SW X m','Local SW Y m','East-west m','North-south m','Plan m2','Plan ft2','Scope']]
# The fixed blocks are independent reservations, not pavement, foundations or usable room areas.
for expanded in [False,True]:
    key='expanded' if expanded else 'pilot'
    box=[20,25.5,42.4,42] if expanded else [29.6,25.5,32.8,23.15]
    blocks=[block('H','Habitat planning envelope','building',box,'Contains rack, core, fungal, hub and internal circulation allowances. See A-101. No slab or shell quantity implied.')]+common
    if not expanded:blocks=blocks+[block('W3','Interim west link','access',[20,34,9.6,2.5],'Remove or reconfigure on expansion. Avoid interruption of occupied egress.')]
    used=0
    for B in blocks:
        b=B['box'];g=shape(b)
        assert nom.Contains(g),B['id']
        B['distance']=g.Distance(gross.Boundary())
        used+=g.Area()
        rows.append([key,B['id'],B['name'],*b,round(g.Area(),3),round(g.Area()/FT**2,1),round(B['distance'],2),'YES',B['note']])
    for a,b in itertools.combinations(blocks,2):
        assert shape(a['box']).Intersection(shape(b['box'])).Area()<1e-6,(a['id'],b['id'])
    modules=[]
    totals={'C':0,'F':0,'M':0,'V':0}
    for r in range(4 if expanded else 2):
        for j in range(8):
            if not expanded and j<2:continue
            bay='ABCD'[r]+str(j+1)
            typ='C' if bay in ('A3','A4','A5','A6') else 'M' if bay=='B8' else 'V' if bay=='B3' else 'F'
            totals[typ]+=1
            # Stable bay identifiers preserve the original pilot references on expansion.
            sb=[round(20.25+4.8*j+(4 if j>=4 else 0),2),[25.5,36.6,47.9,59][r],4.3,8.5]
            assert shape(box).Buffer(.00001).Contains(shape(sb))
            caption=dict(C='Service / core',F='Hydroponics',M='Isolated mycoponics',V='Access study void')[typ]
            upper=bay in ('A3','A4','A5','A6','B4','B5')
            modules.append(dict(bay=bay,code=typ,upper=upper,box=sb,name=caption))
            for layer in range(1,3 if upper else 2):
                slots.append([key,('U-' if layer==2 else typ+'-')+bay,caption if layer==1 else 'Dry core',layer,bay,*sb,36.55,round(36.55/FT**2,2),'Allow space only' if typ=='V' else 'Reference cylinder projection. No foundation or manufacturing authority.'])
    for a,b in itertools.combinations(modules,2):assert not shape(a['box']).Intersects(shape(b['box']))
    assert totals==dict(C=4,F=26 if expanded else 6,M=1,V=1)
    assert sum(a['upper'] for a in modules)==6
    assert all(shape(a['box']).Distance(ogr.CreateGeometryFromWkt('POINT(41.2 46.5)'))>=2.15 for a in modules)
    data=read('Site_scenarios')[0 if expanded else 8]
    grade=len(modules)-1
    close(grade,int(data[13]))
    bare=grade*8.5*4.3+math.pi*(4.3/2)**2+5.49*4
    close(bare,float(data[14]))
    sitepv=21*6*.4*.19; target=float(data[3])*.52
    need=(target-sitepv)/(.19*.4)
    cellkw=20*20*.19*.4
    pads=math.ceil(need/400)
    nr=6 if expanded else 2
    field=[134,134 if expanded else 48]
    solar=[]
    for i in range(6*nr):
        col=i%6;rw=i//6
        solar.append(dict(box=[4+20*col+6*(col>=3),4+20*rw+6*(rw>=3),20,20],id=f'P{i+1:02}' if i<pads else ('SERVICE' if i==pads else 'SPARE')))
    assert pads==(34 if expanded else 11)
    scenarios[key]=dict(blocks=blocks,modules=modules,occupied=used,left=ACRE-used,bare=bare,core=box[2]*box[3]+5.49*4,grade=grade,insidePatch=shape(box).Intersection(base).Area(),minGrass=min(B['distance'] for B in blocks),slots=totals,lights=float(data[3]),sitepv=sitepv,target=target,need=need,cellkw=cellkw,pads=pads,field=field,solar=solar,fieldArea=field[0]*field[1],factor=sitepv/target*100)
csvfile('Site-allowances',rows)
csvfile('Bay-register',slots)
csvfile('Trace-register',[['Line','Vertex','X local m','Y local m','X local ft','Y local ft','Status']]+[[k,i+1,round(x,4),round(y,4),round(x/FT,4),round(y/FT,4),'Illustration only. No survey datum or staking use.'] for k in ('trace','patch','nominal') for i,(x,y) in enumerate(evidence[k])])
csvfile('Option-totals',[['Option','On-grade cylinders','Upper dry','Hydroponic','Mycoponics','Bare plan m2','Envelope plus lock m2','All reservations m2','Unassigned m2','Lamp kWh per day','December proxy kWp','Pilot strip kWp','Residual ground PV m2 at assumed GCR','20m pad count','With lanes and spares m2','PV block + one acre in acres']]+[[key,s['grade'],6,s['slots']['F'],1,round(s['bare'],3),round(s['core'],3),round(s['occupied'],3),round(s['left'],3),s['lights'],round(s['target'],3),round(s['sitepv'],3),round(s['need'],3),s['pads'],s['fieldArea'],round(1+s['fieldArea']/ACRE,3)] for key,s in scenarios.items()])
record=dict(base=evidence,cases=scenarios,acre=ACRE)
# Supplied Google Earth screenshot, 14 July 2023 imagery. Local image axes only.
points=[(618,209),(1207,320),(1260,336),(1325,386),(1332,409),(1039,648),(924,654),(552,608)]
dp_area=9.82*ACRE
dp_scale=(dp_area/poly(points).Area())**.5
outline=[[(x-552)*dp_scale,(654-y)*dp_scale] for x,y in points]
dp=poly(outline)
assert dp.IsValid()
close(dp.ConvexHull().Area(),dp_area)
def turn(points,x,y,angle):
    a=math.radians(angle);c,s=math.cos(a),math.sin(a)
    return [[x+i*c-j*s,y+i*s+j*c] for i,j in points]
# Candidate translations from the angle check in tools/site/angles.py. Each is rechecked here.
large=turn(corners([0,0,225,150]),-5.48908,45.12310,-10.66)
search=[]
for code,label,b in [('PV','Lamp-only field',[0,0,134,134]),('T','Transfer reserve',[134,48,8,70]),('H','Habitat reserve',[142,48,90,70])]:
    pts=turn(corners(b),22.25043,22.82743,-3.14)
    g=poly(pts)
    assert dp.Contains(g)
    search.append(dict(id=code,name=label,points=pts,box=b,distance=g.Distance(dp.Boundary()),area=g.Area()))
for a,b in itertools.combinations(search,2):assert poly(a['points']).Intersection(poly(b['points'])).Area()<.0001
dp_reserve=sum(q['area']for q in search)
close(dp_reserve,24816)
evidenceDP=dict(area=dp_area,trace=outline,large=large,slots=search,taken=dp_reserve,remaining=dp_area-dp_reserve,edge=min(a['distance']for a in search),scale=dp_scale,perim=dp.Boundary().Length(),spill=poly(large).Difference(dp).Area())
record['discovery']=evidenceDP
csvfile('Discovery-check',[['Element','Vertex','Image u px','Image v px','Local X m','Local Y m','Scope']]+[[tag,i+1,round(552+x/dp_scale,2),round(654-y/dp_scale,2),round(x,4),round(y,4),'Image axes only. No actual boundary, orientation or build rights established.'] for tag,pts in [('DP-01',outline),('C-105 rotated',large)]+[(b['name'],b['points'])for b in search] for i,(x,y) in enumerate(pts)])
print('DP', {k:round(v,3) for k,v in evidenceDP.items() if isinstance(v,float)})
# The second DP-01 image supersedes the first as the planning boundary.
outer_px=[(566,220),(1002,241),(1061,309),(1146,369),(1316,364),(1317,509),(1299,609),(1271,647),(994,669),(992,615),(919,585),(753,552),(569,543)]
unit=(23.46*ACRE/poly(outer_px).Area())**.5
def screen(p):return [[(u-566)*unit,(669-v)*unit]for u,v in p]
outer=screen(outer_px);whole=poly(outer)
assert whole.IsValid()
close(whole.Area(),23.46*ACRE)
alignments=[screen(p)for p in [[(566,498),(816,502),(876,480),(1061,309)],[(876,480),(909,542),(917,584)]]]
# C-105 turned counterclockwise about local origin, then translated by (253,98).
def rotate90(b):
    x,y,w,h=b
    return [253-y-h,98+x,h,w]
main=[28,98,225,150];additional=[288,32,134,134]
def reserve(id,name,b,note):
    g=shape(b); assert whole.Contains(g)
    return dict(id=id,name=name,box=b,distance=g.Distance(whole.Boundary()),note=note)
zones=[reserve('D','Combined search block',main,'Rotated C-105. Contains the central PV field, transfer and habitat pad. Count the outside rectangle once.'),
       reserve('PV1','Central solar field',rotate90([8,6,134,134]),'Land for 34 solar cells plus access and two non-generating cells. Re-evaluate actual row orientation and shadows.'),
       reserve('T','Transfer corridor',rotate90([8,140,134,8]),'Reserve for connections. Check turning, fire separation, grades, rights and utility routes.'),
       reserve('H','Habitat pad',rotate90([30,148,90,70]),'90 × 70 m planning block turned counterclockwise. Resolve responder access and any remaining underground services.'),
       reserve('PV2','Eastern expansion reserve',additional,'Space study for a second field only. No generation credited. Check demand and ownership first.')]
for pts in alignments:
    old=ogr.CreateGeometryFromWkt('LINESTRING ('+','.join(f'{x} {y}' for x,y in pts)+')')
    assert not old.Intersects(shape(zones[3]['box']))
zones.append(reserve('MC','Mission Control · location TBD',[96,86,8,6],'Freestanding two-operator building on the plot, outside D and H. Includes its own restroom, break room and entry. Actual site and utility routes remain open.'))
assert all(shape(zones[-1]['box']).Distance(shape(g['box']))>0 for g in zones[:-1])
for pts in alignments:assert not ogr.CreateGeometryFromWkt('LINESTRING ('+','.join(f'{x} {y}' for x,y in pts)+')').Intersects(shape(zones[-1]['box']))
for g in zones[1:4]:assert shape(main).Contains(shape(g['box']))
for g,h in itertools.combinations(zones[1:5],2): assert not shape(g['box']).Intersects(shape(h['box'])) or shape(g['box']).Touches(shape(h['box']))
assert shape(main).Distance(shape(additional))>0
taken=shape(main).Area()+shape(additional).Area()+shape(zones[5]['box']).Area()
record['tract']=dict(trace=outer,road=alignments,area=whole.Area(),perim=whole.Boundary().Length(),scale=unit,blocks=zones,occupied=taken,left=whole.Area()-taken,reported=23.46,oldArea=dp_area)
csvfile('Discovery-tract',[['Line','Vertex','Pixel X','Pixel Y','Local X m','Local Y m','X ft','Y ft','Basis']]+[[tag,i+1,round(566+x/unit,2),round(669-y/unit,2),round(x,4),round(y,4),round(x/FT,3),round(y/FT,3),'Image study only. No geodetic control.']for tag,pts in [('DP-01',outer),('Old road',alignments[0]),('Old branch',alignments[1])]+[(g['id'],corners(g['box']))for g in zones] for i,(x,y) in enumerate(pts)])
csvfile('Discovery-zones',[['ID','Zone','X m','Y m','Width m','Height m','Area m2','Land accounting','Trace distance m','Comment']]+[[b['id'],b['name'],*b['box'],shape(b['box']).Area(),'Freestanding outside D' if b['id']=='MC' else 'Inside D'if b['id']not in ('D','PV2','RV','L','Y')else 'Top level',round(b['distance'],2),b['note']]for b in zones])
print('Full tract',whole.Area(),unit,whole.Boundary().Length(),taken,whole.Area()-taken)
# ZC-01. Match the separate team's 28.27-acre measurement, never borrowing the DP frame.
zc_px=[(783,229),(852,189),(874,227),(969,383),(1130,551),(1150,747),(786,743)]
zu=(28.27*ACRE/poly(zc_px).Area())**.5
zo=[[(u-783)*zu,(747-v)*zu]for u,v in zc_px]
zg=poly(zo)
assert zg.IsValid()
def zreserve(id,name,b,note):
    g=shape(b);assert zg.Contains(g)
    return dict(id=id,name=name,box=b,distance=g.Distance(zg.Boundary()),note=note)
zb=[zreserve('D','Combined search block',[16,18,150,225],'C-105 translated to the broader end of the trace. No grant of land, security status or utility connection is assumed.'),
    zreserve('PV1','Primary solar field',[24,24,134,134],'Lamp-only land allowance. Check glare, airport compatibility and maintenance access. No power from nearby arrays assumed.'),
    zreserve('T','Transfer corridor',[24,158,134,8],'Service and transfer reserve. Emergency and delivery routes need campus and responder review.'),
    zreserve('H','Habitat pad',[46,166,90,70],'Evaluate controlled visitor entry, crew quiet hours, emergency access and separation from research operations.'),
    zreserve('PV2','Expansion reserve',[174,18,134,134],'Second field space only. No capacity credit. An 8 m gap from D does not establish safe separation.')]
for g in zb[1:4]:assert shape(zb[0]['box']).Contains(shape(g['box']))
for g,h in itertools.combinations(zb[1:],2):assert shape(g['box']).Intersection(shape(h['box'])).Area()<1e-6
assert shape(zb[0]['box']).Distance(shape(zb[4]['box']))==8
zb.append(zreserve('MC','Mission Control · location TBD',[238,185,8,6],'Separate two-operator building beside the yard. Includes break room and restroom. Verify separation from noise and moving vehicles.'))
assert all(shape(zb[-1]['box']).Distance(shape(g['box']))>0 for g in zb[:-1])
extra=[
 zreserve('RV','Rover driving area',[16,263,110,120],'Independent test area. No driving under the offload rig. Establish turning, stopping, containment and emergency procedures separately.'),
 zreserve('Y','Moon / Mars yard',[174,164,50,60],'Separate 3,000 m² terrain reserve. An independent rig study area fits inside. Human suspension demands specialist design and approval.'),
 zreserve('L','Response link',[166,232,80,6],'Reserve the strip along the yard for response planning. Check vehicle recovery, emergency access and gates.')]
for a,b in itertools.combinations([zb[0],zb[4],zb[5]]+extra,2): assert shape(a['box']).Intersection(shape(b['box'])).Area()<1e-7
extra_area=sum(shape(q['box']).Area()for q in extra)
assert extra_area==16680
zb.extend(extra)
assert zb[7]['box'][1] > zb[4]['box'][1]+zb[4]['box'][3]
assert shape(zb[7]['box']).Distance(shape(zb[5]['box']))==14
record['zucrow']=dict(trace=zo,road=[],area=zg.Area(),perim=zg.Boundary().Length(),scale=zu,blocks=zb,occupied=taken+extra_area,left=zg.Area()-taken-extra_area,extra=extra_area,reported=28.27)
csvfile('Zucrow-tract',[['Line','Vertex','Pixel X','Pixel Y','Local X m','Local Y m','X ft','Y ft','Basis']]+[[tag,i+1,round(783+x/zu,2),round(747-y/zu,2),round(x,4),round(y,4),round(x/FT,3),round(y/FT,3),'Study only. Verify ownership and operational compatibility.']for tag,pts in [('ZC-01',zo)]+[(g['id'],corners(g['box']))for g in zb] for i,(x,y) in enumerate(pts)])
csvfile('Zucrow-zones',[['ID','Zone','X m','Y m','Width m','Height m','Area m2','Land accounting','Trace distance m','Comment']]+[[b['id'],b['name'],*b['box'],shape(b['box']).Area(),'Freestanding outside D' if b['id']=='MC' else 'Inside D'if b['id']not in ('D','PV2','RV','L','Y')else 'Top level',round(b['distance'],2),b['note']]for b in zb])
(OUT/'geometry.json').write_text(json.dumps(record,indent=1)+'\n')
Path('website/site-geometry.js').write_text('const SITE_GEOMETRY = '+json.dumps(record,separators=(',',':'))+';\n')
for name,s in scenarios.items():
 print(name,{k:round(s[k],3)for k in ('occupied','left','minGrass','insidePatch','core','target','need','factor')})
print('Offset',round(offset,4),'original overlap',round(evidence['overlap'],1))
