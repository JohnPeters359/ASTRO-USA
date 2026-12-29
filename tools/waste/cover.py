"""Level cover skins for the P07 deck. Dimensions in m. Site datum is at the hub."""
import cadquery as cq, json, csv, tempfile, zipfile, math
from pathlib import Path
D=Path('primary-habitat/waste')
def load(n):return json.loads(Path('website/'+n+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
rad=load('radial12')
cad=load('cad12')
def highest(g):
    return max(p for v in cad['parts'][g] for p in (v[1][2::3] if len(v)==3 else [v[3]+v[6]/2]))
assert not any(r[7] for r in cad['scene'])
z0=max(z+highest(g) for k,g,x,y,z,*_ in cad['scene'] if cad['parts'][g])
assert abs(z0-6.09)<1e-6
# East half of one connected footprint, from the airlock to the south bank.
rim=[(4.9,44.24),(6.1,36.6),(14,33.8),(16.7,31.1),(16.7,10.2),(20.5,6.5),(30.5,6.5),(34.8,10.2),(34.8,32.6),(37.2,35.3),(63.8,35.3),(66.15,32.6),(66.15,-32.6),(63.8,-35.3),(37.3,-35.3),(35.3,-37.3),(35.3,-65),(32.6,-67.6)]
foot=[(11.3,50.1),(13.7,43.5),(20,40.8),(23.9,36.6),(23.9,15.8),(25.1,13.9),(26.6,13.9),(27.9,15.8),(27.9,37.8),(32.3,42.6),(68.1,42.6),(73.5,37.8),(73.5,-37.8),(68.1,-42.6),(46.7,-42.6),(42.6,-46.7),(42.6,-67.3),(37.4,-72.5)]
def both(p):return p+[(-x,y) for x,y in reversed(p)]
def wire(poly,z):
    return cq.Wire.makePolygon([(x,y,z)for x,y in both(poly)],close=True)
slots=[]
for k,(x,y) in rad['exits'].items():
    if k.startswith(('E','W')):
        a,b=x, y+math.copysign(8,y);w,h=4.6,16
    else:
        a,b=x+math.copysign(6,x), y;w,h=12,4.6
    slots.append([k,x,y,a-w/2,b-h/2,w,h])
for s in (-1,1):slots.append(['Shared corner',38*s,-40,37.75 if s>0 else -51.75,-51.75,14,14])
slots.append(['DOCK',0,44.24,-5.5,44.24,11,15])
def box(x,y,w,h):
    return cq.Solid.makeBox(w,h,10,(x,y,-1))
voids=[box(x,y,w,h) for _,_,_,x,y,w,h in slots]
with (D/'Cover-openings.csv').open('w',newline='')as f:
    a=csv.writer(f);a.writerow(['Tag','Threshold X','Threshold Y','Cut X min','Cut Y min','Width m','Depth m']);a.writerows(slots)
def verts(f):
    return [[round(v.X,5),round(v.Y,5),round(v.Z,5)] for v in f.outerWire().Vertices()]
def outline(w):
    from OCP.BRepTools import BRepTools_WireExplorer
    from OCP.BRep import BRep_Tool
    it=BRepTools_WireExplorer(w.wrapped)
    q=[]
    while it.More():
        v=BRep_Tool.Pnt_s(it.CurrentVertex())
        q.append([round(v.X(),5),round(v.Y(),5)])
        it.Next()
    return q
def create(depth,tag):
    h=round(z0+depth,4)
    # Smooth shoulders on a ruled loft. The upper surface is a single plane.
    layers=[(0,0),(.24,.19),(.69,.74),(.88,.94),(1,1)]
    rings=[wire([(a+(x-a)*u,b+(y-b)*u)for (x,y),(a,b)in zip(rim,foot)],v*h)for u,v in layers]
    obj=cq.Solid.makeLoft(rings,ruled=True)
    assert obj.isValid()
    for cut in voids:obj=obj.cut(cut)
    assert len(obj.Solids())==1 and obj.isValid()
    top=[f for f in obj.Faces() if f.BoundingBox().zmin>h-.0001]
    bottom=[f for f in obj.Faces() if f.BoundingBox().zmax<.0001]
    print([(round(f.Area(),3),tuple(round(x,2) for x in f.Center().toTuple()),len(f.innerWires()))for f in top+bottom])
    assert len(top)==len(bottom)==1
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN
    cl=BRepClass3d_SolidClassifier(obj.wrapped)
    def inside(pt):
        cl.Perform(gp_Pnt(*pt),1e-7)
        return cl.State()==TopAbs_IN
    for r in rad['bays']:
        x,y=r['mid'];w,d=(4.25,2.15)if r['yaw'] else (2.15,4.25)
        for i in [-1,1]:
            for j in [-1,1]:
                assert inside((x+w*i,y+d*j,h-.0001)),r['tag']
    for t in rad['tunnels']:
        for p in [t['a'],t['b']]:
            assert inside((*p,h-.0001))
    pieces=[];groups={}
    for f in obj.Faces():
        b=f.BoundingBox()
        if b.zmax<.00001:continue
        pieces.append(f)
        vs,ts=f.tessellate(.02,.24)
        m='top' if b.zmin>h-.0001 else 'face' if abs(f.normalAt().z)<.02 else 'bank'+str(min(range(4),key=lambda j:abs(b.zmin-h*layers[j][1])))
        v,t=groups.setdefault(m,([],[]));s=len(v)//3
        v.extend(round(a,5) for pt in vs for a in pt.toTuple())
        t.extend(k+s for tri in ts for k in tri)
    skin=cq.Shell.makeShell(pieces)
    assert skin.isValid()
    with tempfile.TemporaryDirectory() as folder:
        p=Path(folder)/('ASTRO-USA_ZR7_level_'+tag+'.step')
        cq.exporters.export(skin.scale(1000),str(p))
        test=cq.importers.importStep(str(p)).val()
        assert test.isValid() and abs(test.BoundingBox().zmax/1000-h)<1e-4
        arc.write(p,p.name)
    a,b=([[*outline(f.outerWire())]]+[outline(w) for w in f.innerWires()]for f in [top[0],bottom[0]])
    def signed(q):return abs(sum(x*v-y*u for (x,y),(u,v)in zip(q,q[1:]+q[:1]))/2)
    def calc(p):return signed(p[0])-sum(map(signed,p[1:]))
    assert abs(calc(a)-top[0].Area())<.02,(calc(a),top[0].Area())
    assert abs(calc(b)-bottom[0].Area())<.02
    print(tag,h,round(top[0].Area(),2),round(bottom[0].Area(),2),list(groups),sum(len(g[1])//3 for g in groups.values()))
    return dict(z=h,depth=depth,area=round(top[0].Area(),2),base=round(bottom[0].Area(),2),rim=a,foot=b,parts=[[k,*g]for k,g in groups.items()])
with zipfile.ZipFile(D/'ZR7-Level-Cover.zip','w',zipfile.ZIP_DEFLATED) as arc:
    arc.writestr('Readme.txt','ZR7 P07 + ZC01 P03 | CONCEPT SURFACES ONLY | 29 Dec 2026\nInsert ONE STEP skin at the hub origin, units mm, +Y study north. 12in and 3ft refer to depth over the 6090 mm central crown. The flat surface extends over the lower roofs. The open underside omits fill and support design. Slots mark access reservations, including the north dock. Retaining edges, exits to grade, structure, services, dust, surface drainage and site clearance require review. Do not use this envelope as a fill quantity, shield rating or construction design.\n')
    out=[create(.3048,'12in'),create(.9144,'3ft')]
Path('website/cover13.js').write_text('const COVER13='+json.dumps(out,separators=(',',':'))+';\n')
