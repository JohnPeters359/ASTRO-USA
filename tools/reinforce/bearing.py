"""Resolve seating and separate deck comparisons. Forces in kN, pressures in kPa."""
from loads import *
import supports
def get(name):return read('reinforce/'+name)
def assembly():
    # Compare all negative reactions against the limit in which the supported structure can rotate.
    o=[];v=get('P11-vectors')
    with zipfile.ZipFile(OUT/'P11-Fields.zip')as z:
        a=np.load(io.BytesIO(z.read('Room.npz')))
        U=a['U_m_rad'].astype(float);S=a['stress_MPa'].astype(float)
        for name in ['Room','Hub','Lock']:
            with zipfile.ZipFile(OUT/('P11-'+name+'-FE.zip'),'w')as q:
                for item in [name+'.npz','README.txt']:dump(q,item,z.read(item))
                dump(q,'P11-vectors.csv',(OUT/'P11-vectors.csv').read_bytes())
    for r in get('P11-combined'):
        if r['Flags']!='Uplift':continue
        rid=int(r['ID']);assert r['Part']=='Room'
        f=np.array([float(z)for z in list(v[rid-1].values())[2:]])
        assert f[7]==5
        g=f.copy();g[7]=0
        t=f.copy();t[11]=t[7];t[7]=0
        # Compatible tilt is a rigid rotation with zero incremental reaction and strain.
        def vm(f):
            x,y,h=(S@f).transpose(2,0,1)
            return np.sqrt(x*x+y*y-x*y+3*h*h).max()
        assert abs(vm(g)-vm(t))<.0001
        assert abs(vm(f)-float(r['Peak MPa']))<.001
        dx=np.linalg.norm(U[:,:3]@t,axis=1).max()*1000
        south=float(r['First kN']);north=float(r['Second kN'])
        s=south-5*R0[0];n=north-5*R0[1]
        assert min(s,n)>0 and abs(s+n-south-north)<.001
        o.append([rid,r['Environment'],r['Cover in'],r['Path'],r['Inside kPa'],north,s,n,vm(t),dx,math.degrees(math.atan(.005/5.865))])
    table('Tilt-check','ID,Environment,Cover in,Path,Inside kPa,Fixed north kN,Tilt south kN,Tilt north kN,Peak MPa,Movement mm,Tilt deg',o)
    print('Alternate support cases',len(o),'minimum',min(min(r[6:8])for r in o))
    (OUT/'P11-Fields.zip').unlink()
def bridge():
    out=[];whole=[];tables=[];caps=[]
    for w,(g,rho,pout)in worlds.items():
        dead,wind,horiz=totals(w)
        for d in [12,36]:
            for wet in ([False,True]if w=='Earth'else [False]):
                mu=2100 if wet else rho
                depth=covers[d];earth=w=='Earth'
                soil=mu*depth*g/1000
                snow=float(earth);water=150*g/1000 if wet else 0
                p=soil+snow+water
                A=data('cover13')[0]['area'];mode='Wet'if wet else 'Nominal'
                assert A==data('cover13')[1]['area']
                whole.append([w,d,mode,A,depth,mu,soil,soil*A,dead,wind,horiz,water*A,snow*A,.180*g*A,p*A+dead+wind+.180*g*A,(p*A+dead+wind+.180*g*A)/A])
                q=(p+.180*g)*3
                for L in [5.5,11.]:
                    for I in [.0004,.0008]:
                        for ps,label in [(0,'No post'),(padmax(w,wet),'One post'),(2*padmax(w,wet),'Two posts')]:
                            z=supports.solve(L,I,.25,q*1000,ps*1000,.5)
                            out.append([w,d,mode,label,L,I,q,ps,*z[:5],z[0]+z[1],(z[0]+z[1])/2.25])
        for pin in [0,*points]:
            for d in covers:
                for wet in ([False,True]if d and w=='Earth'else [False]):
                    p0=pin-pout
                    top=(covers[d]*(2100 if wet else rho)*g/1000+float(w=='Earth')+(.15*g if wet else 0)+padmax(w,wet))if d else 0
                    # Unperforated simply supported flat plate approximation (circular end and lid).
                    for k,h,R in [('Hub top',.11,2.03),('Room end',.12,2.03),('Lock end',.12,1.88),('Lock divider',.08,1.88)]:
                        for rev,h in [('P10',h),('P11',.17)]:
                            q=top+h*2.7*g if k=='Hub top' else 0
                            net=(pin if k=='Lock divider'else p0)-q
                            bend=69e9*h**3/(12*(1-.33**2))
                            motion=abs(net)*1e6*R**4*(5+.33)/(64*bend*(1+.33))
                            vm=3*(3+.33)*abs(net)*R**2/(8*h*h*1000)
                            caps.append([rev,w,d,'Wet'if wet else 'Nominal',pin,k,q,net,net*math.pi*R**2,vm,motion])
    table('Top-force','World,Cover in,Case,Flat projection m2,Uniform depth m,Density kg per m3,Soil kPa,Soil kN,Upper PV dead kN,Wind vertical kN,Wind lateral kN,Ponding kN,Snow kN,Deck kN,Total down kN,Mean down kPa',whole)
    table('Deck-beams','World,Cover in,Case,Patch,Span m,I m4,Distributed kN per m,Midpoint kN,Left kN,Right kN,Moment kNm,Movement mm,Stress MPa,Shared post kN,Bearing kPa',out)
    table('Plate-proxies','Revision,World,Cover in,Case,Inside kPa,Plate,Overhead kPa,Net kPa,Thrust kN,Plate MPa,Movement mm',caps)
    for a in pads:
        M=a[3]*.00981;F=a[4]
        tables.append([a[0],M,F,a[5],M+F,max(0,F-M),(M+F)/(.09**2),M+F+HEAD*2/3*.00981,1.5*(M+F)+HEAD/2*.00981])
    table('PV-contact','Post,Dead kN,Wind vertical kN,Wind lateral kN,Down kN,Net uplift kN,Marker area kPa,Spread kPa,Lost support kPa',tables)
if __name__=='__main__':
    from solver import Barrel
    m=Barrel('Room',T,.10);R0=m.support[:,7]
    assert np.linalg.norm(m.support[:,11])<1.e-4
    bridge();assembly()
