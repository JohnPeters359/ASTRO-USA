"""Full-scale dry mock-ups. Local axes in millimetres. No pressure design."""
import csv, hashlib, json, math, sys, tempfile, zipfile
from pathlib import Path
from collections import defaultdict
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
sys.dont_write_bytecode=True
out=Path('primary-habitat/mockup')
out.mkdir(parents=True,exist_ok=True)
palette=dict(shell='e0e9eb',seat='317f7b',frame='35556c',dark='1d3649',rim='80b1c2',
             seam='edab45',lever='eb7148',bed='e9ded2',panel='a7c2ce',pad='6f90a8',blue='5bb9da',
             black='213141',floor='9baeb5',lane='dfeced',silver='b9d0d9',gasket='23a191',wheel='314250',
             egress='c0dcaa',gold='ffc45d',suit='f7f5ed',burgundy='b94637',glass='234860')
models=defaultdict(list)
def new(k):
    global key
    key=k
def box(x,y,z,l,w,h):
    return cq.Solid.makeBox(l,w,h,(x-l/2,y-w/2,z-h/2))
def cyl(r,l,x,y,z,axis=0,ri=0):
    u=[0,0,0];u[axis]=1
    def core(a,b):
        p=[x,y,z];p[axis]-=b/2
        return cq.Solid.makeCylinder(a,b,p,u)
    return core(r,l).cut(core(ri,l+4)) if ri else core(r,l)
def put(label,color,s,op='',offset=(0,0,0)):
    assert s.isValid() and s.Volume()>0,(key,label)
    models[key].append((label,color,s,op,offset))
def part(label,color,b,op='',offset=(0,0,0)):
    put(label,color,box(*b),op,offset)
def door(s,h):
    # Base position is shut. Swing inward from both ends around vertical pivots.
    x=s*(h-160);end='A' if s<0 else 'B';op='door'+end
    for j in (-1,1):
        part(end+' jamb','frame',(s*(h-60),j*590,1035,120,20,2070))
    part(end+' head','frame',(s*(h-60),0,2085,120,1200,30))
    part(end+' leaf','seam',(x,5,1035,36,1130,2050),op)
    for j in (-1,1):
        part(end+' grip','lever',(x+j*39,405,980,42,180,40),op)
        part(end+' sight stripe','gold',(x+j*20,5,1850,4,985,50),op)
    for z in [235,1035,1835]:
        put(end+' hinge reference','dark',cyl(20,115,x,-580,z,2))
    part(end+' catch target','lever',(s*(h-132),590,980,24,20,130))
    # Witness strips outside the open path on both sides.
    for j in (-1,1):
        part(end+' witness','gasket',(s*(h-125),j*620,1040,10,22,2080))
def module(code,r,h,w):
    new(code)
    inner=r-120
    for x0,x1,m in [(-h,-h+75,'rim'),(-h+75,-h+123,'seam'),(-h+123,h-123,'shell'),(h-123,h-75,'seam'),(h-75,h,'rim')]:
        body=cyl(r,x1-x0,(x0+x1)/2,0,1219.2,0,inner)
        for j in (-1,1):
            put('Hull '+str(x0),'panel' if m=='shell' and j<0 else m,body.intersect(box(0,0,1219.2+j*r/2,9000,5000,r)),
                'lid' if j==1 else 'skirt',(0,0,j*740))
    for s in (-1,1):
        x=s*(h-60)
        put('End wall '+str(s),'silver',cyl(inner,120,x,0,1219.2).cut(box(x,0,1050,170,1200,2100)),'end',(s*800,0,0))
        door(s,h)
    put('Flat deck','floor',box(0,0,-56,2*h-240,w,112).intersect(cyl(inner,2*h,0,0,1219.2)),'',(0,0,-210))
module('BAY',2150,4250,3200)
for idx,(x,y) in enumerate([(-1470,-1155),(1470,-1155),(-1470,1155)]):
    side=1 if y>0 else -1
    group='Bunk '+str(idx+1)
    move=(0,side*470,0)
    part(group+' base','frame',(x,y+11*side,230,2080,728,460),'',move)
    part(group+' mattress','bed',(x,y,525,2040,730,130),'',move)
    part(group+' pillow','shell',(x-805,y,630,370,595,80),'',move)
    part(group+' blanket','seat',(x+318,y,608,1380,724,36),'',move)
    for j in (-1,1):
        part(group+' storage','rim',(x+j*497,y-side*360,240,960,14,335),'',move)
        part(group+' pull','dark',(x+j*497,y-side*371,302,180,8,23),'',move)
    part(group+' reading rail','frame',(x,y+side*310,1170,1970,90,54),'',move)
    part(group+' privacy track','pad',(x,y-side*340,1750,2080,42,32),'',move)
    part(group+' curtain stack','seat',(x+965,y-side*340,1187,118,52,1080),'',move)
# East-side linen cabinet, no hole in the outside pressure boundary.
part('Linen case','pad',(1470,1200,365,2080,660,730),'',(0,460,0))
for x in [968,1972]:
    part('Linen sliding front','rim',(x,859,370,990,22,635),'',(0,340,0))
part('Display support','dark',(1470,1480,1485,1700,75,1060),'',(0,470,0))
part('TV surface','blue',(1470,1420,1485,1500,45,850),'',(0,280,0))
for s in (-1,1):
    part('Window reveal','shell',(1470+s*797,1330,1485,106,120,1060),'',(0,-205,0))
    part('Window lintel','shell',(1470,1330,1485+s*477,1488,120,106),'',(0,-205,0))
module('LOCK',2000,2745,2800)
for j in (-1,1):
    # Always open, centre split marker with stowed textile returns.
    part('MID return','seat',(0,j*985,1060,80,650,2120),'',(0,j*290,0))
    part('MID edge','gold',(0,j*630,1060,80,60,2120),'',(0,j*240,0))
    part('Seat '+str(j),'pad',(j*1210,-1250,230,860,300,460),'',(0,-400,0))
    part('Bag cabinet '+str(j),'rim',(j*1210,-1250,1000,860,300,1080),'',(0,-400,0))
    part('Return tote '+str(j),'seam' if j>0 else 'seat',(j*1210,-1083,1010,740,34,945),'',(0,-260,0))
part('Soft partition guide','frame',(0,0,2150,86,2620,60),'',(0,0,460))
# Three sliding barrels. Local zero at AL-B. Deck removed before any stroke.
new('LINK')
for i,(ro,ri) in enumerate([(1510,1440),(1420,1350),(1330,1260)]):
    op='slide'+str(i)
    for x0,x1,c in [(0,55,'frame'),(55,107,'seam'),(107,1340,['shell','rim','silver'][i]),(1340,1400,'frame')]:
        x=1100*i+(x0+x1)/2
        wall=cyl(ro,x1-x0,x,0,1050,0,ri)
        for j in (-1,1):
            put('Stage '+str(i+1)+' barrel',c,wall.intersect(box(x,0,1050+j*800,1550,3250,1600)),op+('top' if j==1 else 'base'),(i*760,0,j*420))
    if i<2:
        # Coloured band marks where future seal tests are needed. Touches outer member only.
        put('Witness band '+str(i+1),'gasket',cyl(ri,22,1100*i+1370,0,1050,0,ri-5),op+'band',(i*760+370,0,0))
        for j in (-1,1):
            part('Index only '+str(i+1),'lever',(1100*i+1300,j*(ro+3),1050,88,6,76),op+'flag',(i*760,j*320,0))
for i in range(3):
    part('Bridge panel '+str(i+1),'lane',(600+1200*i,0,-20,1200,1200,40),'bridge',(i*760,0,-410))
# Portable circular face gauge for the two ends. No actual fastener/load specification.
new('RING')
for side in (-1,1):
    ring=cyl(1350,65,side*40,0,1050,0,1250)
    for i in range(8):
        a=(i+.5)*math.pi/4
        y,z=1300*math.cos(a),1050+1300*math.sin(a)
        ring=ring.cut(cyl(15,200,0,y,z))
    put('Cheek '+str(side),'silver' if side<0 else 'rim',ring,'plate',(side*375,0,0))
for j in (-1,1):
    put('Witness annulus','gasket',cyl(1275,6,j*4.5,0,1050,0,1260),'seal',(j*105,0,0))
for i in range(8):
    a=(i+.5)*math.pi/4
    y,z=1300*math.cos(a),1050+1300*math.sin(a)
    put('Gauge pin '+str(i+1),'gold',cyl(10,155,0,y,z),'pin',(-750,0,0))
    put('Pull tab '+str(i+1),'lever',cyl(29,24,-89.5,y,z),'pin',(-750,0,0))
new('CAB')
# X=0 at the rear receiver, flush with the bridge in the parked study.
part('Platform','frame',(2100,0,-100,4200,3200,200),'',(0,0,-200))
part('Static stand envelope','pad',(2100,0,-570,3860,2140,740),'',(0,0,-380))
for x in [850,3350]:
    for j in (-1,1):
        put('Wheel reference','wheel',cyl(570,360,x,j*1340,-880.8,1),'',(0,j*320,0))
        put('Hub reference','silver',cyl(326,60,x,j*1550,-880.8,1),'',(0,j*360,0))
        put('Hub cap','seam',cyl(117,24,x,j*1592,-880.8,1),'',(0,j*390,0))
put('Rear receiver','panel',box(60,0,1220,120,3200,2440).cut(box(60,0,1050,160,1200,2100)),'end',(-400,0,0))
part('Nose','silver',(4140,0,1220,120,3200,2440),'end',(440,0,0))
part('Fixed side','panel',(2100,-1540,1220,3960,120,2440),'skirt',(0,-480,0))
put('Side opening','rim',box(2100,1540,1220,3960,120,2440).cut(box(1320,1540,1050,1200,180,2100)),'lid',(0,480,0))
part('Roof','shell',(2100,0,2500,4200,3200,120),'lid',(0,0,800))
part('Roof strip','seam',(2100,0,2570,4040,290,20),'lid',(0,0,800))
part('Exterior band','seam',(2100,-1620,950,3960,40,130),'skirt',(0,-480,0))
for j in (-1,1):
    move=(0,j*110,415)
    for b,c,s in [('plinth','dark',(2920,j*810,185,410,440,370)),('seat','seat',(2920,j*810,420,560,620,100)),
       ('back','seat',(2580,j*810,762,120,620,874)),('pad','frame',(2580,j*810,1309,140,366,220)),
       ('station','frame',(3910,j*810,997,340,815,234)),('display','blue',(4030,j*810,1530,100,900,520)),
       ('controls','seam',(3810,j*810,1131,110,410,34))]:
        part('Station '+str(j)+' '+b,c,s,'',move)
    part('Headlight','gold',(4212,j*1120,670,24,450,125),'end',(440,0,0))
# Garment fit blocks have no pressure or breathing function. Model steps outside, no contact load.
new('SUIT')
def roundbox(b,r):
    x,y,z,l,w,h=b
    return cq.Workplane('XY').box(l,w,h).edges().fillet(r).val().translate((x,y,z))
def soft(label,c,b,r,off=(0,0,0),op=''):
    put(label,c,roundbox(b,r),op,off)
for j in [-1,1]:
    off=(0,j*110,-95)
    soft('Overboot','frame',(65,j*143,77,330,208,154),41,off)
    soft('Shin','suit',(0,j*143,318,220,214,328),48,off)
    soft('Knee patch','pad',(119,j*143,409,18,158,121),7,off)
    soft('Thigh','shell',(0,j*143,684,228,222,404),43,off)
    soft('Leg band','burgundy',(0,j*143,903,228,222,34),9,off)
    off=(0,j*206,0)
    soft('Upper arm','suit',(0,j*360,1390,208,180,320),54,off)
    soft('Arm stripe','burgundy',(0,j*360,1205,208,172,50),20,off)
    soft('Forearm','silver',(0,j*360,1050,188,165,260),48,off)
    soft('Cuff','dark',(0,j*360,897,165,150,46),14,off)
    soft('Glove','suit',(10,j*360,787,155,140,174),46,off)
soft('Soft coverall','suit',(0,0,1220,310,540,600),73)
soft('Harness marker','frame',(169,0,1330,28,290,187),10,(110,0,0))
part('Status patch','seam',(186,0,1340,6,176,52),'',(110,0,0))
soft('Removable dummy pack','rim',(-245,0,1250,180,445,530),42,(-270,0,0),'pack')
part('Pack ID','burgundy',(-340,0,1280,10,380,60),'pack',(-270,0,0))
put('Open collar','frame',cyl(212,54,0,0,1547,2,167),'',(0,0,95))
# Front of hood stays open. Dark face is a recessed manikin reference.
put('Hood back','shell',cyl(205,346,0,0,1747,2,173).cut(box(144,0,1747,245,430,350)),'',(0,0,200))
put('Hood top','suit',cyl(205,40,0,0,1940,2),'',(0,0,200))
soft('Headform','glass',(7,0,1747,200,249,314),77,(0,0,200),'head')
for j in [-1,1]:
    put('Comm target','seam',cyl(70,42,-55,j*231,1755,1),'',(0,j*100,200))
def common(a,b):
    op=BRepAlgoAPI_Common(a.wrapped,b.wrapped)
    assert op.IsDone()
    return cq.Shape.cast(op.Shape()).Volume()
def screen(parts):
    boxes=[p[2].BoundingBox() for p in parts];n=0
    for i,b in enumerate(boxes):
        for j,a in enumerate(boxes[:i]):
            if any(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))<.0001 for k in 'xyz'):continue
            v=common(parts[i][2],parts[j][2]);n+=1
            if v>.1:raise ValueError((i,j,parts[i][:2],parts[j][:2],v))
    return n
def mesh(shape):
    vs,tr=shape.tessellate(.35,.30)
    u={};ids=[]
    for v in vs:ids.append(u.setdefault(tuple(round(x,2) for x in v.toTuple()),len(u)))
    return [a for v in u for a in v],[ids[j]for t in tr for j in t]
def export():
    allparts={};items=[];summary=[]
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(out/'Stage07-Models.zip','w',zipfile.ZIP_DEFLATED,compresslevel=8)as z:
            for name,parts in models.items():
                print(name,len(parts),'items.',screen(parts),'fine checks',flush=True)
                assembly=cq.Assembly(name=name)
                allparts[name]=[]
                for i,(tag,c,o,op,v) in enumerate(parts):
                    shade=[int(palette[c][j:j+2],16)/255 for j in [0,2,4]]
                    label=f'{name}-{i+1:03d}'
                    assembly.add(o,name=label+' '+tag,color=cq.Color(*shade))
                    bb=o.BoundingBox()
                    items.append([label,tag,c,*[round(t,3) for t in [bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax]],op or 'Fixed'])
                    allparts[name].append([tag,c,op,v,*mesh(o)])
                p=Path(temp)/('S07-'+name+'-P01.step');assembly.export(str(p))
                read=cq.importers.importStep(str(p)).val()
                assert read.isValid() and len(read.Solids())==sum(len(a[2].Solids()) for a in parts)
                b=read.BoundingBox()
                summary.append([name,p.name,len(parts),len(read.Solids()),*[round(x,2)for x in [b.xlen,b.ylen,b.zlen]],hashlib.sha256(p.read_bytes()).hexdigest()])
                z.write(p,p.name)
            z.writestr('README.txt','''ASTRO-USA Stage 07 P01. All coordinates in mm. No construction or human-use release.
Separate studies. Replace simplified inserts before overlaying. ZR1 single level at Zucrow.
BAY maps to U-A3 with rotation +90 degrees about Z, then (-2750,10500,1530.8).
LOCK, LINK and CAB share +X travel with floor z=0. For ZR1 translate each to
(33645,0,1530.8), (36390,0,1530.8), (39990,0,1530.8) respectively.
The parked CAB wheels rest at Z=80 mm on the apron. The side landing is unresolved.
Door stations are shown closed. MID is open. LINK is extended with loose bridge gauges.
SUIT stands on z=0 and faces +X. RING is a separate fit gauge (x=0 reference midplane).
No mobility, pressure boundary, rated seal, atmospheric control, or lifting capability.''')
    for name,heads,rows in [('Mockup-components','Part,Description,Finish,X min,X max,Y min,Y max,Z min,Z max,Display group',items),('Mockup-models','Model,STEP,Items,Solids,X size mm,Y size mm,Z size mm,SHA256',summary)]:
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
            w=csv.writer(f);w.writerow(heads.split(','));w.writerows(rows)
    Path('website/mockup-data.js').write_text('const MOCK_SHAPES='+json.dumps(dict(colors=palette,models=allparts),separators=(',',':'))+';\n')
    print('STEP readback OK',len(items),'items')
if __name__=='__main__':export()
