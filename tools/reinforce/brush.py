"""Rail and swept-volume study. Run from repository root. Coordinates in m except STEP (mm)."""
from loads import *
from brushspec import *
import tempfile,hashlib,itertools
sys.path.insert(0,str(Path('tools/solar').resolve()))
import importlib.util
spec=importlib.util.spec_from_file_location("solarcheck",Path("tools/solar/check.py"))
checks17=importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks17)
ring,point,inside,distance,seg=[getattr(checks17,v) for v in ("ring","point","inside","distance","seg")]
S=math.sin(math.radians(67));C=math.cos(math.radians(67))
# Lower and upper tracks with fixed stops. Both trucks and the spanning head share one axis.
def shapes(L,x):
    stationary=[];mobile=[]
    for a in [-.032,BRUSH+.032]:
        stationary.append(['guide',-EXTRA,a-.020,0,rail(L),.040,.030])
        for b in [-.23,L+.209]:stationary.append(['stop',b,a-.019,.030,.021,.038,.050])
        mobile.append(['truck',x-.075,a-.026,.03,.150,.052,.080])
    mobile.extend([['bridge',x-.03,-.058,.110,.060,BRUSH+.116,.035],
       ['carrier',x-.020,0,.085,.040,BRUSH,.025],
       ['brush',x-.012,0,.030,.024,BRUSH,.055],
       ['motor',x-.065,-.058,.145,.130,.120,.075]])
    return stationary+mobile
def schedule():
    out=[];rect=[];arr=[];checks=[]
    for r in read('solar/Rack-layout'):
        k,i,j=list(r.values())[:3];x,y,L,d,n,tilt,h=map(float,list(r.values())[3:]);n=int(n)
        assert tilt==67 and h==.68 and abs(n*1.134+(n-1)*.020-L)<1e-5
        key=f'{k}-{i}-{j}'
        arr.append([k,int(i),int(j),x,y,L,n])
        # Project the entire moving volume and both rails, including overtravel and stop blocks.
        v=[(s*C+(.03-u)*S,h+s*S+u*C)for _,a,b,c,w,t,l in shapes(L,0)for s in (b,b+t)for u in (c,c+l)]
        south=min(p[0] for p in v);north=max(p[0] for p in v);bottom=min(p[1]for p in v)
        assert bottom>.6 and south<0 and north>d
        rect.append(ring(x-EXTRA,y+south,rail(L),north-south))
        out.append([key,k,i,j,n,x,y,L,tilt,BRUSH,x-OVER,x+L+OVER,stroke(L),rail(L),2*rail(L)*LINE,BOX,HEAD,cleaner_mass(L),seconds(L),wh(L),x-EXTRA,x+L+EXTRA,y+south,y+north,bottom])
    assert len(out)==len(set(t[0]for t in out))==412 and sum(t[4]for t in out)==10042
    table('Brush-tables','Table,Area,Row,Bank,Modules,West m,South m,Glass span m,Tilt deg,Brush m,West home X m,East limit X m,Stroke m,Each rail m,Guide pair kg,Control kg,Head kg,Total kg,Round trip s,Round trip Wh,West envelope m,East envelope m,South envelope m,North envelope m,Min ground m',out)
    def sub(k):return [n for n,t in enumerate(arr)if (t[0]==k if k!='Upper'else t[0]not in ['PV1','PV2'])]
    for k in ['PV1','PV2','Upper']:
        group=sub(k)
        gaps=[]
        for j,i in itertools.combinations(group,2):
            (x,y),_,(a,b),_=rect[i];(u,v),_,(m,n),_=rect[j]
            dx=max(0,x-m,u-a);dy=max(0,y-n,v-b)
            gaps.append(math.hypot(dx,dy))
        assert min(gaps)>1.75
        checks.append([k,0,'Between cleaner envelopes',min(gaps)])
        if k!='Upper':
            row=next(r for r in data('site12')['records'] if r[0]==k)
            plot=ring(*row[8:10],*row[4:6])
            assert all(inside(p,plot)for j in group for p in rect[j])
            checks.append([k,0,'Inside pad boundary',min(distance(rect[j],plot)for j in group)])
        else:
            for cover in data('cover13'):
                d=round(cover['depth']/.0254);rim=cover['rim'][0]
                assert all(inside(p,rim)for j in group for p in rect[j])
                edge=min(distance(rect[j],rim)for j in group)
                stack=min(point((x,y),s)for _,x,y,*_ in data('air14')['stacks']for j in group for s in seg(rect[j]))-.94/math.sqrt(2)
                assert min(edge,stack)>2,(edge,stack)
                checks+= [[k,d,'Inside level rim',edge],[k,d,'Outside vent cap radius',stack]]
        print(k,len(group),sum(out[i][17]for i in group),sum(out[i][19]for i in group))
    print('Limits',checks)
    # Longest processing time first. Ties go to the first available channel.
    finish=[0.]*12;queue=[]
    for a in sorted(out,key=lambda a:-a[18]):
        j=finish.index(min(finish));start=finish[j];finish[j]+=a[18]
        queue.append([a[0],j+1,start,finish[j],a[18],a[19]])
    table('Brush-cycle','Table,Drive slot,Start s,Finish s,Cycle s,Energy Wh',sorted(queue,key=lambda r:r[2]))
    print('12 concurrent drives, minutes',max(finish)/60)
    table('Brush-limits','Area,Cover in,Plan gap,Distance m',checks)
    js('brush-data','BRUSH11',dict(tables=arr,gaps=checks,forms={L:shapes(L,-OVER)for L in sorted(set(z[5] for z in arr))},speed=SPEED,watts=WATTS,over=OVER,extra=EXTRA,motion=HEAD,fixed=BOX,line=LINE))
    return arr
def make(arr):
    import cadquery as cq
    def place(a,b,c):return cq.Location(cq.Vector(a*1000,b*1000,c*1000))
    def block(row):
        _,a,b,c,w,d,h=row
        return cq.Solid.makeBox(w*1000,d*1000,h*1000,(a*1000,b*1000,c*1000))
    libs={}
    for L in set(t[5]for t in arr):
        panel=block(['panel',0,0,0,L,BRUSH,.03])
        for x in [-OVER,0,L/2,L,L+OVER]:
            solids=[block(o)for o in shapes(L,x)]
            def clash(a,b):
                p=a.BoundingBox();q=b.BoundingBox()
                return all(min(getattr(p,i+'max'),getattr(q,i+'max'))-max(getattr(p,i+'min'),getattr(q,i+'min'))>1e-5 for i in 'xyz')
            assert not any(clash(a,b)for a,b in itertools.combinations(solids+[panel],2))
            if x==-OVER:
                libs[L]=cq.Compound.makeCompound(solids).rotate((0,0,0),(1,0,0),67)
                assert libs[L].isValid()
    with tempfile.TemporaryDirectory()as tmp,zipfile.ZipFile(OUT/'P11-Brush.zip','w')as arc:
        register=[]
        def pack(a,name,count,nsolid):
            fn=name+'.step';p=Path(tmp)/fn
            a.export(str(p))
            c=cq.importers.importStep(str(p)).val()
            n=len(c.Solids())
            assert n==nsolid,(name,n,nsolid)
            b=p.read_bytes()
            print(name,count,n,len(b),flush=True)
            register.append([fn,count,n,hashlib.sha256(b).hexdigest()])
            dump(arc,fn,b)
        for name,ground,z in [('Ground',True,0.),('Upper12',False,6.3948),('Upper36',False,7.0044)]:
            group=cq.Assembly(name=name);n=0
            for k,i,j,x,y,L,_ in arr:
                if ground!=k.startswith('PV'):continue
                n+=1
                group.add(libs[L],loc=place(x,y+.03*S,.68+z),name=f'{k}-{i}-{j}')
            pack(group,name,n,12*n)
        a=cq.Assembly(name='AtMidspan')
        for i,row in enumerate(shapes(32.292,16.146)+[['panel',0,0,0,32.292,BRUSH,.030]]):
            a.add(block(row),name=row[0]+str(i))
        pack(a,'OneTable-Local',1,13)
        table('Brush-STEP','STEP,Tables,Solids,SHA256',register)
        dump(arc,'Brush-tables.csv',(OUT/'Brush-tables.csv').read_bytes())
        dump(arc,'Brush-STEP.csv',(OUT/'Brush-STEP.csv').read_bytes())
        dump(arc,'README.txt',b"""ASTRO-USA   /   P11 single-axis dust sweeper study
STEP in mm. Ground goes on ZC01 P05. Add either Upper12 or Upper36 at the
hub origin together with the corresponding P08 cover and P09 panel overlay.
Each assembly shows all heads parked off the west edge. No panel duplication.
OneTable-Local is a separate untilted detail including a reference panel.
+X follows the rails. +Y runs up the face. The carrier, trucks, passive
brush, bridge and motor translate together. The contact plane is Z = 30 mm.
Change the single carriage coordinate from -120 to span + 120 mm and back.
The guide pair and stops remain fixed. No transverse scan or brush rotation.
Solid envelopes only. Shaft, synchronization, bearings, guards, power,
fasteners, end switches and rail attachment details require design.
Do not use for fabrication or field control.
""")
if __name__=='__main__':
    arr=schedule()
    if '--plan'not in sys.argv:make(arr)
