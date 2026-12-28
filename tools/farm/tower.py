"""T10 envelope and detailed demonstrator. Run at repo root. All dimensions in mm."""
from pathlib import Path
import cadquery as cq
import csv,hashlib,json,math,tempfile,zipfile
D=Path('primary-habitat/farm')
D.mkdir(exist_ok=True)
colors=dict(post='acbdc6',rail10='e1eced',lift='29c5d4',feed='88dfec',drain='ffaf58',lid='f7f9ef',
    pan10='447689',tank10='2496a2',strip='ffd672',socket='2e5b71',core='426583',probe='eb6a45',deck10='8baeb8',shoe='58a196')
parts=[];rows=[];items=[];assembly=cq.Assembly(name='T10')
def write(name,header,vals):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header.split(','));w.writerows(vals)
def box(x,y,z,l,w,h):return cq.Solid.makeBox(l,w,h,(x-l/2,y-w/2,z-h/2))
def tube(x,y,z,l,r,axis=(0,0,1)):return cq.Solid.makeCylinder(r,l,(x,y,z),axis)
def add(layer,mat,ref,s):
    n='T%03d'%(len(parts)+1);b=s.BoundingBox()
    assert s.isValid() and len(s.Solids())==1,n
    color=bytes.fromhex(colors[mat])
    assembly.add(s,name=n+'_'+ref.replace(' ','_'),color=cq.Color(*(v/255 for v in color)))
    items.append((s,b))
    rows.append([n,layer,ref,mat]+[round(v,3) for v in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)])
    pts,tris=s.tessellate(.4,.3)
    a=[];mp={};q=[]
    for v in pts:
        p=tuple(round(w,3) for w in v.toTuple())
        if p not in mp:mp[p]=len(a)//3;a.extend(p)
        q.append(mp[p])
    parts.append([layer,mat,a,[q[t]for tri in tris for t in tri]])
for si in (-1,1):
    for sj in (-1,1):add('Frame','post','Post',box(si*567.3,sj*187.3,950,25.4,25.4,1900))
    for z in (155,780,1310,1840):
        add('Frame','rail10','Rail',box(0,187.3*si,z,1109.2,25.4,25.4))
        add('Frame','rail10','End tie',box(567.3*si,0,z,25.4,349.2,25.4))
add('Frame','deck10','Base shelf',box(0,0,172.85,1100,345,10.3))
add('Water','pan10','Secondary pan',box(0,0,60,1090,338,120).cut(box(0,0,65,1080,328,120)))
add('Water','tank10','Reservoir',box(0,0,263,960,300,170).cut(box(0,0,268,950,290,170)))
add('Controls','probe','Pan wet contact',box(0,-140,11,60,16,12))
add('Water','core','Pump space',box(-407,0,218,112,88,70))
add('Controls','probe','Low level',tube(405,0,185,122,11))
add('Controls','probe','Return high',box(410,-99,320,32,20,28))
add('Water','lift','Pump stub',tube(-407,0,253,108,8))
add('Water','lift','Filter meter space',box(-460,0,370,119,26,18))
add('Water','lift','Supply',tube(-532,0,353,1142,12))
add('Water','drain','Gravity return',tube(531,0,357,1138,18))
add('Water','drain','Outlet',tube(442,0,341,32,15))
add('Water','drain','Discharge',box(488,0,361,46,26,22))
# Branch runs end at fitting boundaries. No representation of a sealed bore or operating joint.
for j in range(3):
    z=413+530*j
    def slope(s):return s.rotate((0,0,z),(0,1,z),math.degrees(math.atan(.015)))
    for x in (-309,309):
        add('Frame','post','Bearer',slope(box(x,0,z-40,25,300,20)))
    for y in (-158,158):
        add('Frame','post','Gutter rail',slope(box(0,y,z-40,1106,16,20)))
    for side in (-1,1):
        y=80*side
        add('Channels','shoe','Gutter',slope(box(0,y,z,1000,96,60).cut(box(0,y,z+3,994,90,60))))
        lid=box(0,y,z+32,1000,96,4)
        for x in range(-400,401,200):lid=lid.cut(tube(x,y,z+28,9,25))
        add('Channels','lid','Five site cover',slope(lid))
        add('Water','feed','Feed',tube(-526,y,z+11,24,6,(1,0,0)))
        add('Water','drain','Drain branch',tube(502,y,z-21,20,9,(1,0,0)))
    for s in tube(-532,-85,z+11,170,6,(0,1,0)).cut(tube(-532,0,z-30,90,12)).Solids():add('Water','feed','Distribution tee',s)
    for s in tube(531,-89,z-21,178,9,(0,1,0)).cut(tube(531,0,z-60,90,18)).Solids():add('Water','drain','Collection tee',s)
    for t in (-1,1):
        add('Light','socket','Lamp carrier',box(310*t,0,z+419.5,26,346,7))
    add('Light','strip','Lamp bar',box(0,0,z+400,1016,130,32))
add('Controls','core','Control enclosure',box(-140,-166,260,194,27,142))
add('Controls','probe','Local inhibit',tube(-190,-180,262,16,13,(0,-1,0)))
def inside(a,b):return all(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))>.0001 for k in 'xyz')
tests=0;clashes=[]
for i,(s,b) in enumerate(items):
    for l,(other,b2) in enumerate(items[:i]):
        if not inside(b,b2):continue
        tests+=1
        v=s.intersect(other).Volume()
        if v>.1:clashes.append((rows[i][:3],rows[l][:3],round(v,3)))
assert not clashes,clashes
with tempfile.TemporaryDirectory()as d:
    p=Path(d)/'ASTRO-USA_Tower_T10.step'
    assembly.save(str(p))
    reopened=cq.importers.importStep(str(p)).val()
    b=reopened.BoundingBox()
    dims=[round(t,2) for t in (b.xlen,b.ylen,b.zlen)]
    assert dims==[1160,400,1900] and len(reopened.Solids())==len(parts)
    write('Tower-register','Unit,Components,Length mm,Depth mm,Height mm,Fine pairs,Intersections above 0.1 mm3,STEP SHA256',
        [['T10',len(parts),*dims,tests,0,hashlib.sha256(p.read_bytes()).hexdigest()]])
    with zipfile.ZipFile(D/'ASTRO-USA_Tower.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as out:out.write(p,p.name)
write('Tower-parts','ID,Group,Description,Finish key,Min X,Min Y,Min Z,Max X,Max Y,Max Z',rows)
Path('website/tower-data.js').write_text('const TOWER10='+json.dumps(dict(colors=colors,parts=parts),separators=(',',':'))+';\n')
print(len(parts),'components. Reopened',dims,'mm.',tests,'close pairs.')

