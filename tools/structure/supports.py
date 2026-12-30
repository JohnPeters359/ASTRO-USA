"""Independent beam and column FE, geometry loads and interface checks. SI units."""
from common import *
from scipy.linalg import eigh
E=200e9
def matrices(l):
    k=np.array([[12,6*l,-12,6*l],[6*l,4*l*l,-6*l,2*l*l],[-12,-6*l,12,-6*l],[6*l,2*l*l,-6*l,4*l*l]])/l**3
    kg=np.array([[36,3*l,-36,3*l],[3*l,4*l*l,-3*l,-l*l],[-36,-3*l,36,-3*l],[3*l,-l*l,-3*l,4*l*l]])/(30*l)
    return k,kg
def solve(L,I,c,q,p=0,f=.5,n=24):
    # Pinned ends, exact uniform element loads, concentrated load at a mesh node.
    l=L/n;K=np.zeros((2*n+2,2*n+2));G=K.copy();F=np.zeros(len(K))
    k,g=matrices(l);k=k*E*I
    w=np.array([.5,l/12,.5,-l/12])*q*l
    for i in range(0,2*n,2):
        j=slice(i,i+4);K[j,j]+=k;G[j,j]+=g;F[j]+=w
    assert abs(round(n*f)-n*f)<1.e-7
    F[2*round(n*f)]+=p
    free=np.delete(np.arange(len(K)),[0,2*n]);ix=np.ix_(free,free)
    U=np.zeros(len(K));U[free]=np.linalg.solve(K[ix],F[free]);A,B=(F-K@U)[[0,2*n]]
    assert abs(A+B-q*L-p)<1e-4 and abs(B-(q*L/2+p*f))<1e-4
    cr=eigh(K[ix],G[ix],subset_by_index=[0,0],eigvals_only=True)[0]
    reactions=np.array([k@U[i:i+4]-w for i in range(0,2*n,2)])
    M=np.max(np.abs(reactions[:,[1,3]]))
    return [A/1000,B/1000,M/1000,max(abs(U[::2]))*1000,M*c/I/1e6,cr/1000]
def run():
    beams=[];columns=[];stats=[];bays=[];yard=[];loads=[];support=[];pv=[];joint=[];converge=[]
    def test(w,tag,case,L,I,c,q,p=0,f=.5):
        z=solve(L,I,c,q*1000,p*1000,f)
        beams.append([w,tag,case,L,format(I,'.10g'),c,q,p,f,*z]);return z
    for n in [2,4,8,16,32]:
        z=solve(5.5,.0004,.25,25000,n=n)
        exact=5*25000*5.5**4/(384*E*.0004)*1000;ec=np.pi**2*E*.0004/5.5**2/1000
        converge.append([n,z[3],exact,z[-1],ec,100*(z[-1]/ec-1)])
    save('Beam-convergence','Elements,FE mm,Exact mm,Mode kN,Euler kN,Error pct',converge)
    # P05 panel table loads. Test projected normal wind in either direction, mass plus rails.
    for r in read('solar/Rack-layout'):
        c=int(r['Modules']);area=1.762*1.134*c;mass=35*c
        p=1.5*area;f=p*math.cos(math.radians(67));a=p*math.sin(math.radians(67))
        pv.append([r['Area'],r['Row'],r['Bank'],r['Hub X west m'],r['Hub Y south m'],c,area,mass,mass*9.81/1000,a,f,f-mass*9.81/1000,a*(.68+.881*math.sin(math.radians(67)))])
    save('Tables','Area,Row,Bank,West m,South m,Panels,Face m2,Panel and rail kg,Dead kN,Horizontal kN,Vertical kN,Net uplift kN,Horizontal moment kNm',pv)
    # Four posts per tower, equivalent section sensitivity. The bays remain one story.
    crop=read('water/Full-bays')
    for w,(g,rho,pout)in worlds.items():
        for b in crop:
            t=int(b['Tiers']);wet=.12 if t==3 else .085
            water=t*.72*1.10*wet*1000
            mass=water+40+15*t
            bays.append([w,b['Bay'],t,10,mass,water,10*mass*g/1000,1.5*mass*g/4000])
        for role,L,B,h in [('Farm upright',2.298,.0254,.0016),('Farm brace interval',.766,.0254,.0016),('Canopy post',6.39,.25,.01),('Two-level post',5.10,.18,.008),('Ramp post',1.431,.14,.005)]:
            I=(B**4-(B-2*h)**4)/12
            for k in [1.,2.]:
                z=solve(k*L,I,B/2,0)
                columns.append([w,role,L,B,h,format(I,'.10g'),k,z[-1]])
        for title,multiples in [('Single',1),('Stack option',2)]:
            # 20 mm Al barrel only + 8 t allowance for deck, ends, racks and equipment.
            m0=2*math.pi*2.03*8.50*.02*2700+8000
            m=m0+max(rr[4]*10 for rr in bays if rr[0]==w)
            for footprint in [.66*.68,1.20*1.20]:
                load=m*g*multiples/1000
                support.append([w,title,m,load,footprint,load/4,load/3,load/4/footprint,load/3/footprint])
        for d,depth in covers.items():
            # Common member comparison for each concept, before locating foundations.
            head=6.09+.30+.50+.12
            depthBay=depth+1.19 if d else 0.
            for design,num,farms,links in [('ZR7',82,66,10),('ZR1',40,26,40)]:
                area=num*4.3*8.5;added=1530*35 if d and design=='ZR7'and w=='Earth' else 0
                stats.append([design,w,d,num,farms,links,area,rho*depth*g/1000,rho*depthBay*g/1000,area*rho*depthBay/1000,area*rho*depth/1000,added,head+depth if d else 0])
            if d:
                for mark,mass in [('Nominal',rho*depth),('Uneven lift',rho*(depth+.3))]+([('Wet plus water',2100*depth+150)]if w=='Earth'else []):
                    # 3 m tributary. Assumed 180 kg/m² permanent load, component loads separate.
                    q=(mass+180)*g*.003
                    if w=='Earth':q+=(1.0+.5)*3 # snow and local PV dead sensitivity
                    for L in [5.5,11]:
                        z=test(w,'Bridge '+str(d)+' in',mark,L,.0004,.25,q)
                        loads.append([w,d,mark,L,head+depth,q,z[0]+z[1],z[3],z[4],(z[0]+z[1])/2.25])
        test(w,'Light canopy','No soil',5.5,.0004,.25,180*g*.003+(3. if w=='Earth' else 0))
        for r in read('solar/EVA-profile'):
            L=float(r['End X m'])-float(r['Start X m'])
            if r['Segment'].startswith('L'):continue
            for k in [1,2]:
                test(w,'EVA '+r['Segment'],'Full span' if k==1 else 'Mid support',L/k,2.4e-5,.10,160*g/1000+4.,1.0)
        for t in [2,3]:
            test(w,str(t)+' tiers','Tray beam',1.10,1.44e-8,.0127,(.72*1.10*(.120 if t==3 else .085)*1000+15)*g/(2*1100))
    for tag,pout in [('Space',0),('Earth',101.325),('Zucrow',99.2),('Mars low',.6),('Mars high',1.)]:
        for inside in [0,*points]:
            dp=inside-pout
            for label,r in [('Room',2.03),('Hub',2.03),('Lock divider',1.88),('Gallery',1.78),('Slide outer',1.835),('Slide inner',1.78),('Rover root',1.44),('Rover middle',1.35),('Rover tip',1.26),('Hatch',0)]:
                area=np.pi*r**2 if r else 2.52
                joint.append([tag,label,inside,pout,dp,area,dp*area,dp*area/8,dp*area/7,dp*area*.05])
    for a,b in [(0,50.6625),(0,101.325),(0,202.65),(50.6625,202.65),(70.3265214,101.325)]:
        for i,j in [(a,b),(b,a)]:
            for label,area in [('Isolation door',2.52),('Lock divider',np.pi*1.88**2),('Tunnel closed',np.pi*1.78**2)]:
                f=(i-j)*area;joint.append(['Neighbor',label,i,j,i-j,area,f,f/8,f/7,f*.05])
    # A thin strip is only a sensitivity to support span, not a door design.
    for dp in [50.6625,101.325,202.65]:
        for s in [1.2,.6]:
            test('All','Door strip '+str(dp),'1 m wide',s,.04**3/12,.02,dp)
    for mass in [100,150,200]:
        for w in ['Moon','Mars']:
            # Independent 15 x 10 m test cell inside the proposed yard, with inert surrogate only.
            f=mass*(9.81-worlds[w][0])/1000
            for frac in [.25,.5,.75]:
                z=test('Earth','XY surrogate','Bridge '+str(mass)+' '+w,10,.00008,.15,.75,2.+1.5*f,frac)
                yard.append([w,mass,f,frac,2+1.5*f,*z[:4]])
    save('Beam-loads','World,Item,Case,Span m,I m4,c m,q kN per m,F kN,Station,Left kN,Right kN,Moment kNm,Deflection mm,Stress MPa,Euler kN',beams)
    save('Column-modes','World,Member,Length m,Side m,Wall m,I m4,Length multiplier,Ideal kN',columns)
    save('Yard','Gravity target,Inert kg,Ideal offload kN,Trolley fraction,Trial point kN,Left kN,Right kN,Moment kNm,Deflection mm',yard)
    save('Farm-loads','World,Bay,Tiers,Towers,Loaded kg per tower,Water kg per tower,Bay kN,Uneven post kN',bays)
    save('Footings','World,Layout,One loaded kg,Total kN,Each m2,Four equal kN,Three equal kN,Four bearing kPa,Three bearing kPa',support)
    save('Layouts','Layout,World,Cover in,Bays,Farm bays,Telescoping modules,Projected bay m2,Hub fill kPa,Bay fill kPa,Direct crown proxy t,Bridge bay fill t,Upper PV kg,Trial crest m',stats)
    save('Bridge','World,Cover in,Case,Span m,Crest m,Linear kN per m,Interior post kN,Movement mm,Stress MPa,Bearing kPa',loads)
    save('Connections','Exterior,Part,Inside kPa,Adjacent kPa,Delta kPa,Projected m2,Net kN,8 equal kN,7 equal kN,50mm offset kNm',joint)
if __name__=='__main__':run()
