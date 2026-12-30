"""Real rack schedule, projected plate loads and conservative vertical transfer cases. All lengths in m."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'structure'))
from common import *
from section import *
from brushspec import HEAD,cleaner_mass
OUT=P/'reinforce';OUT.mkdir(exist_ok=True)
def table(name,cols,vals):
    import common
    prev=common.D;common.D=OUT
    save(name,cols,vals);common.D=prev
racks=[r for r in read('solar/Rack-layout')if r['Area'] not in ('PV1','PV2')]
assert len(racks)==108 and sum(int(r['Modules'])for r in racks)==1530
# P05 has three indicative posts at 1 m from each end and at mid-span.
# Unless explicitly isolated, assume perfect load sharing by three or two remaining posts.
pads=[]
for r in racks:
    x,y,L,n=float(r['Hub X west m']),float(r['Hub Y south m']),float(r['Span m']),int(r['Modules'])
    tilt=math.radians(float(r['Tilt deg']));normal=n*1.762*1.134*1.5
    for j,offset in enumerate([1,L/2,L-1]):
        pads.append(('-'.join([r['Area'],r['Row'],r['Bank'],str(j+1)]),x+offset,y+.03*math.sin(tilt)+.881*math.cos(tilt),(n*35+cleaner_mass(L))/3,normal*math.cos(tilt)/3,normal*math.sin(tilt)/3))
assert all(max(abs(a[1]-b[1]),abs(a[2]-b[2]))>=1 for i,a in enumerate(pads)for b in pads[:i])
def totals(w):
    g=worlds[w][0];wind=(w=='Earth')
    return [sum(a[3]*g/1000 for a in pads),sum(a[4]*wind for a in pads),sum(a[5]*wind for a in pads)]
def padmax(w,loss):
    # Static envelope puts a whole moving head on the most loaded post.
    # Actual dynamic response and cantilever moment need a rack stiffness model.
    share=1.5 if loss else 1.
    return max((((a[3]-HEAD/3)*share+HEAD)*worlds[w][0]/1000+a[4]*(w=='Earth')*share)for a in pads)
def atlas():
    # Each 1 m² spread footprint is a sensitivity, not a footing. Independent bridge is the primary concept.
    assoc=[];links=[];bytag={}
    for b in read('solar/P09-rooms'):
        tag=b['Tag'];cx=float(b['X m']);cy=float(b['Y m']);yaw=math.radians(float(b['Shell yaw deg']))
        A=M=F=H=0;patch=[]
        for pin,x,y,m,fc,h in pads:
            u=round((x-cx)*math.cos(yaw)+(y-cy)*math.sin(yaw),7)
            s=round((y-cy)*math.cos(yaw)-(x-cx)*math.sin(yaw),7)
            lo=max(u-.5,-2.15);hi=min(u+.5,2.15);a=max(s-.5,-4.25);z=min(s+.5,4.25)
            frac=max(0,hi-lo)*max(0,z-a)
            if frac>0:
                A+=frac;M+=frac*m;F+=frac*fc;H+=frac*h
                links.append([tag,pin,lo,hi,a,z,frac,m*frac,fc*frac])
                patch.append((lo,hi,a,z,m,fc))
        bytag[tag]=patch
        assoc.append([tag,A,M,M*.00981,F,H,M*.00981+F])
    assoc.sort(key=lambda a:-a[-1])
    return assoc,links,bytag
assoc,links,bytag=atlas()
worst=assoc[0][0]
def combinations(w,d,path,k,t=T):
    # q0 in kPa on top tangent, q1 the additional pressure at the springline.
    # Half placement and lateral pressure are independent load bases. Environmental mass proxy only offshore.
    g,rho,amb=worlds[w]
    wet=path in ['Wet','Combined','Bridge wet'] and w=='Earth'
    direct=path not in ['Bridge','Bridge wet','Open']
    H=6.09+covers[d]
    crown=(6.09 if k=='Hub'else 2.75+GEO[k][0]+t)
    col=H-crown if d else 0
    rho=2100 if wet else rho
    snow=1. if w=='Earth' and d else 0.
    water=.150*g if wet and d else 0
    pv=padmax(w,wet) if d else 0
    shift=5. if path in ['Combined','Settle','Bridge wet']and k=='Room'else 0.
    q0=rho*g*col*.001 if d else 0
    q1=(GEO[k][0]+t)*rho*g*.001 if d and k!='Hub' else 0.
    if path=='Soil':pv=0;snow=0
    if path=='Mapped':pv=0
    if not direct:q0=q1=pv=snow=water=0.
    front=q0+water+pv+snow
    side=(.5*((q0+q1+water+snow+pv) if k!='Hub'else (q0+water+snow+pv+rho*g*5.49/1000)))if direct and d and path in ['Side','Combined'] else 0.
    half=path in ['Half','Other half']
    ss=1 if path=='Half' else -1
    return [g,front if not half else 0,q1 if not half else 0,front if half else 0,q1 if half else 0,side,shift,ss,pv,col,q0]
def design(k,t=T):
    # Separate collapse check puts the maximum local vertical surcharge around the whole circumference.
    # It is an independent sensitivity, not a second applied pressure in the static model.
    g,front,q1,*_=combinations('Earth',36,'Combined',k,t)
    # Include self weight expressed over developed shell area, use the full 120 mm at every position.
    return 101.325+front+(q1 if k!='Hub'else 5.49*2.1*g*.5)+CAP*2.7*g
if __name__=='__main__':
    table('Rack-posts','Rack post,X m,Y m,Dead kg,Earth vertical wind kN,Earth lateral wind kN',pads)
    table('Rack-bays','Bay,Area m2,Dead kg,Earth dead kN,Wind vertical kN,Wind horizontal kN,Down combination kN',assoc)
    table('Rack-overlap','Bay,Post,X min local,X max local,Y min local,Y max local,Area m2,Mass kg,Earth wind kN',links)
    print('Earth',totals('Earth'),padmax('Earth',1),'mapped',assoc[:2])
    for k in GEO:print(k,design(k),quarter(k),quarter(k)/design(k))
