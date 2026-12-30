from loads import *
D=OUT
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_P11.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Reinforced barrels and cover loads')
c.setAuthor('ASTRO-USA   /   Purdue SEARCH team review')
def text(x,y,t,s=11,f='r',col=ink,w=728,align='l'):
    t=str(t);s=min(s,s*w/max(.01,fm.stringWidth(t,f,s)))
    assert s>=8.5,(t,s)
    c.setFillColor(color(col));c.setFont(f,s)
    {'l':c.drawString,'r':c.drawRightString}[align](x,y,t)
def para(x,y,w,t,s=10.7,col=gray):
    k=''
    for a in t.split()+[None]:
        nxt=k+' '+a if k and a else a
        if a and fm.stringWidth(nxt,'r',s)<=w:k=nxt;continue
        text(x,y,k,s,'r',col,w);y-=s*1.37;k=a
    return y
def rect(x,y,w,h,fill):
    c.setFillColor(color(fill));c.rect(x,y,w,h,stroke=0,fill=1)
def table(y,heads,widths,rr,h=23,x=32):
    assert sum(widths)<=728
    for i,row in enumerate([heads]+rr):
        rect(x,y-h,sum(widths),h,ink if not i else ice if i%2 else '#fafcfd')
        a=x
        for j,(t,w)in enumerate(zip(row,widths)):
            text(a+w-7 if j else a+7,y-h*.66,t,10.3 if i else 9.4,('m'if i else 'b')if j else 'b',white if not i else teal if not j else ink,w-14,'r' if j else 'l')
            a+=w
        y-=h
    return y
def note(x,y,w,title,body):
    text(x,y,title,15,'h',teal,w)
    return para(x,y-19,w,body)
def end():c.showPage()
def start(i,title,sub):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,577,'ASTRO-USA    /    PURDUE SEARCH     +     ZUCROW     /     ZR7 P11   ·   ZC01 P05',10,'m',teal)
    text(760,577,'19   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    30 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
    text(760,23,f'{i}  /  7',9,'m',teal,90,'r')
def pill(x,y,t,v,n,fill=ice,w=174):
    rect(x,y,w,76,fill);text(x+11,y+56,t,9,'m',gray,w-21);text(x+11,y+29,v,19,'h',ink,w-21);text(x+11,y+11,n,9.3,'r',gray,w-21)
def call(y,title,message,fill=mint):
    rect(32,y,728,64,fill)
    text(44,y+43,title,12,'b',teal if fill==mint else gold)
    assert para(44,y+26,700,message,10.1,ink)>y-6
def duo(y,title,left,title2,right,cutoff):
    assert min(note(32,y,349,title,left),note(411,y,349,title2,right))>cutoff
def rows(name):return read('reinforce/'+name)
def f(x,p=2):return format(float(x),f',.{p}f')
def link(x,y,t,url):
    w=fm.stringWidth(t,'b',10.3)
    text(x,y,t,10.3,'b',blue);rect(x,y-2,w,.6,blue)
    c.linkURL(url,(x,y-4,x+w,y+11),relative=0)
site='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
refs=rows('References')
allcases=rows('P11-combined')
def val(k,e,d,p,i):
    return next(t for t in allcases if t['Part']==k and t['Environment']==e and int(t['Cover in'])==d and t['Path']==p and float(t['Inside kPa'])==i)
def vrow(x,keys):return [f(x[k])for k in keys]
start(1,'A thicker pressure shell for ZR7','Stage 19 revision  /  Three 22-bay farm wings and 16 central bays retain the P10 centerlines. The airlock interior changes.')
for i,(k,v,n,b)in enumerate([('CONTINUOUS SKIN','80 mm','20 mm in the earlier trial',ice),('CIRCUMFERENTIAL RINGS','751','40 mm radial height',mint),('PLATES','170 mm','Ends and center divider',ice),('COMBINED CASES','1,452','78 flagged for uplift',sand)]):pill(32+185*i,410,k,v,n,b)
text(32,379,'Representative room barrel',16,'h')
text(760,379,'9 COMPLETE RINGS    /    8.50 m',10,'m',teal,235,'r')
X=lambda a:54+(a+4.25)*80
rect(54,251,680,100,'#cbdfe6')
for a,b in RINGS['Room']:
    rect(X(a),244,(b-a)*80,114,teal)
for z in (251,345):rect(54,z,680,6,ink)
for x in [54,720.4]:rect(x,251,13.6,100,ink)
for x in [-2.9325,2.9325]:rect(X(x)-17,230,34,13,gold)
text(32,209,'Teal bands show ring locations. Dark edges show end plates and skin. Gold marks ideal support stations. Radial buildup is exaggerated.',9.6,'r',gray)
duo(181,'What changed','Of eight trial walls, 80 mm was the first common thickness to clear the selected inward pressure check for the room, lock and hub. The trial adds a full band over each support on the room barrels. The hub and lock have heavier courses around the side ports.','What remains open','All barrel cases stayed below the exploratory stress and motion limits. Fixed-end restraint produced uplift in 78 settlement cases. A compatible tilt removed that result in the model. Port stresses, real bearings, seals and the pressure rating remain unresolved.',73)
link(32,57,'Compare the load cases',site+'#habitat/structure');link(249,57,'Revised CAD',site+'#habitat/files');link(387,57,'Original 20 mm comparison',site+'#habitat/structure/p10')
end()
start(2,'How the cover loads reach a room','Case 116  /  0.5 atm absolute inside, 1 atm outside, 36 inches over the hub. Earth gravity and a level soil surface.')
text(32,478,'The height above the hub understates the soil over the farm',15,'h',teal)
assert para(32,458,720,'The level crest sits 7.0044 m above grade. Over a typical bay, the layer is 2.1044 m at a ring and 2.1444 m at the 80 mm skin. Using the deeper skin line gives 37.87 kPa at the crown. Soil grows deeper toward either side. The analysis integrates weight over the curved upper surface.')>402
rr=[]
for name,e,d,pin in [('Earth 12 in','Earth',12,50.6625),('Earth 36 in','Earth',36,50.6625),('Moon 12 in','Vacuum',12,101.325),('Moon 36 in','Vacuum',36,101.325),('Mars 36 in','Mars',36,101.325)]:
    q=val('Room',e,d,'Mapped',pin)
    rr.append([name,*vrow(q,['Direct soil crown kPa','Soil kN','Water and snow kN','PV kN','Overhead total kN','Peak MPa'])])
table(391,['F-S06 footprint','Crown kPa','Soil kN','Snow kN','PV kN','Total kN','Peak MPa'],[146,102,104,89,84,103,100],rr,24)
duo(215,'Room loading','F-S06 and F-S17 tie for the highest mapped PV reaction. The Earth 36-inch case applies 1,741.24 kN overhead plus 270.56 kN of barrel weight. The two shell restraints carry 1,031.59 and 980.21 kN before adding closure and equipment allowances.','How to use the numbers','Positive internal pressure pushes outward on all sides. Soil pushes vertically over the upper half. Keep the gas differential separate from overhead weight. Earth PV includes cleaners and downward wind. Off-world panel loads use the same array as a mass sensitivity only.',96)
text(32,74,'Dry density is 1,800 kg/m³ on Earth and 1,500 kg/m³ for regolith. The Mars exterior is 0.6 kPa. No Earth weather is applied off-world.',10,'r',gray)
end()
start(3,'Where to support the solar array','In this alternative, a separate deck carries the top layer and all PV reactions. Count this load path separately from direct shell loading.')
for i,(k,v,n)in enumerate([('UPPER TABLES','108','324 post markers'),('PANELS','1,530','440 W nameplate each'),('DEAD MASS','61.58 t','Includes 8.03 t of cleaners'),('EARTH WEIGHT','604.15 kN','Before wind')]):pill(32+185*i,412,k,v,n)
table(390,['Earth layer','Soil kPa','Soil MN','Deck MN','Weather MN','PV dead MN','Total MN'],[123,88,100,102,112,104,99],[
 [r['Cover in']+' in · '+r['Case'],f(r['Soil kPa']),f(float(r['Soil kN'])/1000),f(float(r['Deck kN'])/1000),f(sum(float(r[k])for k in ['Snow kN','Ponding kN','Wind vertical kN'])/1000),f(float(r['Upper PV dead kN'])/1000),f(float(r['Total down kN'])/1000)]for r in rows('Top-force')if r['World']=='Earth'],23)
assert para(32,256,724,'These are totals for the 10,603.07 m² flat projection only. Side slopes and retaining works are separate. The trial support deck adds 0.92 m to the crest and requires a new clearance check. Earth weather includes a 1 kPa snow sensitivity and a 1.5 kPa normal wind sensitivity on the panels. The wet case adds 150 kg/m² of standing water and uses a density of 2,100 kg/m³.')>186
duo(173,'Rack concentration','A 26-panel table includes one 18 kg head. One of three ideal supports sees 13.62 kN down, rising to 20.34 kN if only two share it. A 1 m² spread area keeps those kPa values numerically equal to kN. Actual anchors and load sharing require a separate design.','Span matters','The wet 36-inch case with two concentrated reactions on a 5.5 m steel beam trial gives 6.04 mm movement for I = 0.0008 m⁴. At 11 m it gives 89.53 mm. These are individual members. Check posts, wind reversal, anchorage, openings, footings and drainage together.',62)
end()
start(4,'Checking inward stability before strength','Trial envelope  /  Full loss of internal pressure on Earth with wet 36-inch cover and concentrated panel loading.')
table(490,['Room skin','Ideal kPa','Quarter kPa','Target kPa','Ratio','Trial result'],[121,122,119,121,105,140],[
 [f(r['Wall mm'],0)+' mm',*vrow(r,['Ideal kPa','Quarter kPa','115 pct kPa','Ratio at 115 pct']),r['Status']]for r in rows('Thickness')if r['Part']=='Room'],20)
duo(284,'A deliberately severe comparison','The 214.96 kPa bound adds 101.33 kPa of inward gas, wet soil to the springline, ponding, snow, the largest two-post PV pressure and a wall-weight allowance. The comparison treats that local sum as uniform external pressure.','How the wall was selected','Increase the bound by 15% and compare against one quarter of 3D/R³, with D = Et³/[12(1 − ν²)]. Give no credit to the added ribs. These two assumptions define a sensitivity check. They are not code factors or a pressure rating.',168)
call(84,'Independent ring check with initial ovality','An unbraced, 144-segment ring with a 1% radial deviation retained positive tangent stiffness at the 247.21 kPa target. The calculated additional movement was 7.13 mm. This two-dimensional check omits ports, joints and nonuniform support.',mint)
link(32,59,'NASA shell buckling guidance',refs[4]['URL']);link(303,59,'Nonlinear ring reference',refs[6]['URL'])
end()
start(5,'Where the structure still needs work','The supports change the answer. These results cover individual elastic sections with ideal restraints.')
for i,(k,v,n)in enumerate([('FIXED END','78 / 1,452','Cases with uplift'),('SUPPORT SHIFT','5 mm','Stations 5.865 m apart'),('COMPATIBLE TILT','0.04885°','Rotation sensitivity only'),('MINIMUM REACTION','+21.78 kN','After allowing tilt')]):pill(32+185*i,410,k,v,n,sand if i==0 else ice)
duo(379,'A reaction that changes sign','In case 8 the north restraint needs 4,599 kN of downward force when one station settles and the end cannot rotate. A gravity bearing would lose contact. Adding metal to the wall cannot resolve that boundary condition.','A joint that can move','Letting the end follow the support slope leaves 139 and 132 kN on the two stations in case 8. All 78 alternate cases retain positive reactions. Confirm contact, travel, slip, hold-down loads and pressure seal movement with actual joint geometry.',279)
text(32,266,'Mesh refinement at 2 atm inside and vacuum outside',15,'h',teal)
refine=rows('Refinement')
def mesh(k,h):
    return next(x for x in refine if x['Case']=='Vacuum' and x['Section']=='P11' and x['Part']==k and float(x['Mesh m'])==h)
table(249,['Mesh pitch','Room MPa','Lock MPa','Hub MPa','Hub P95 MPa','Hub mm'],[136,118,115,110,136,113],[[f(h,2)+' m',*[f(mesh(k,h)['Peak MPa']) for k in ('Room','Lock','Hub')],*vrow(mesh('Hub',h),['P95 MPa','Motion mm'])]for h in [.24,.16,.10,.07]],21)
call(61,'Sharp opening corners still need a local model','The hub peak rises from 40.93 to 47.92 MPa as pitch falls from 100 to 70 mm. Model the actual corner radii, welds, door frames and seals. This mesh comparison uses Earth gravity. The combined lunar cases use 1.624 m/s².',sand)
end()
start(6,'A full-height brush for each solar table','The carriage travels east, returns west and parks outside the panel face. The two guides share one drive axis.')
rect(32,325,728,161,ink)
text(49,465,'WEST    /    HOME',9.5,'m',white)
text(396,465,'32.292 m     /     28 MODULES',10.5,'m','#92e7d6',235,'r')
text(743,465,'EAST    /    LIMIT',9.5,'m',white,152,'r')
for i in range(28):
    x=60+i*24
    rect(x,364,22.5,77,blue if i<16 else '#9e825e')
    for j in range(1,5):rect(x,364+j*15.4,22.5,.6,'#8fafbd'if i<16 else '#c1ad91')
    rect(x+11,364,.65,77,'#8fafbd'if i<16 else '#c1ad91')
for y in [355,447]:
    rect(46,y,700,4,'#b0c6d1')
    rect(434,y-3,19,10,'#ffc464')
rect(439,359,9,88,'#ffc464')
text(48,336,'Blue shows area traversed. The gold brush spans the 1.762 m slope. Rail and carriage sizes are enlarged for clarity.',9.7,'r',white)
rr=[]
for k,title in [('PV1','PV1 · west'),('PV2','PV2 · east'),('Upper','Mound · five banks')]:
    t=[r for r in rows('Brush-tables')if (r['Area']==k if k!='Upper'else not r['Area'].startswith('PV'))]
    rt=[float(a['Round trip s'])/60 for a in t]
    rr.append([title,str(len(t)),f(sum(int(a['Modules'])for a in t),0),f(sum(float(a['Total kg'])for a in t)/1e3),f(min(rt))+((' – '+f(max(rt)))if min(rt)!=max(rt)else ''),f(sum(float(a['Round trip Wh'])for a in t)/1e3)])
table(312,['Array','Tables','Panels','Added t','Cycle min','Drive kWh'],[160,86,94,100,167,121],rr,21)
duo(205,'Cleaner allowances','Each head adds 18 kg, fixed gear adds 6 kg and two guides add 1.5 kg/m each. The upper mass includes 53.55 t for panels and racks. At 0.10 m/s and 120 W per drive, a full site cycle uses 7.79 kWh before losses. No cleaning benefit enters the energy model.','Field checks','The travel extends 120 mm beyond each end. The closest envelope leaves 1.78 m to the next table and 2.007 m to the rim. Verify alignment and edge tolerances, drive faults, ice, wind and coating wear. Adhesive lunar dust can resist a brush.',85)
link(32,59,'Run a cleaning cycle',site+'#habitat/brush')
link(250,59,'Coating abrasion research',refs[10]['URL']);link(514,59,'NASA lunar dust research',refs[11]['URL'])
end()
start(7,'Before a pressure test or airflow study','The 0.5 to 2 atm absolute range remains a design requirement. No occupied or unoccupied pressure test is authorized.')
plates=rows('Plate-proxies')
def plate(rev,name,key):
    return max(float(q[key])for q in plates if q['Revision']==rev and q['Plate']==name)
table(486,['Intact disk proxy','Earlier mm','P11 mm','Old motion mm','P11 motion mm','P11 MPa'],[146,97,84,156,145,100],[[k,str(h),'170',f(plate('P10',k,'Movement mm')),f(plate('P11',k,'Movement mm')),f(plate('P11',k,'Plate MPa'))]for k,h in [('Hub top',110),('Room end',120),('Lock end',120),('Lock divider',80)]],22)
assert para(32,354,724,'These simply supported circles omit the door openings. A 2 atm difference across a closed 1.2 × 2.1 m hatch produces 510.68 kN of thrust. Check local bending and the forces on the frame, latches, seals and penetrations. The 30 airlock cases reverse which compartment carries the pressure.')>292
duo(267,'Mass and foundations','At 2,700 kg/m³, barrel walls and bands total 2,298.8 t. The 169 plates, including the divider, add 807.6 t after cutouts. The 3,106.4 t subtotal excludes galleries, equipment, doors, foundations and cover. Revisit transport and assembly before adopting this geometry.','Air volumes for Stage 20','The 170 mm plates shorten the clear length of each room to 8.16 m. The lock has 24.00 and 24.84 m³ of ideal air space above the floors. Use the revised air solids, update the other voids and account for people and equipment. The 269-zone list is an input to CFD.',139)
call(78,'Independent engineering review remains necessary','Resolve contact and settlement, load combinations, local buckling with imperfections, fatigue, fracture, fabrication tolerances, penetrations, leak control and safe test planning. The trial stress and motion limits are comparative only.',sand)
link(32,55,'ASME occupancy scope',refs[2]['URL']);link(231,55,'NASA pressure systems',refs[3]['URL']);link(451,55,'View field data and CAD',site+'#habitat/files')
end()
c.save()
