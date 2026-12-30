"""Pressure screening, mesh comparisons, material and cover paths."""
from shell import *
from scipy.linalg import null_space,eigh
def buckling(R,t,E,v,n):
    # Inextensible circular strip under uniform external follower pressure. Cubic Hermite radial FE.
    B=np.zeros((2*n,2*n));Q=B.copy();h=2*np.pi*R/n
    u,w=np.polynomial.legendre.leggauss(4)
    for j in range(n):
        a=np.array([2*j,2*j+1,(2*j+2)%(2*n),(2*j+3)%(2*n)])
        for x,f in zip((u+1)/2,w*h/2):
            N=np.array([1-3*x*x+2*x**3,h*x*(1-x)**2,3*x*x-2*x**3,h*x*x*(x-1)])
            Nd=np.array([6*x*(x-1)/h,1-4*x+3*x*x,6*x*(1-x)/h,3*x*x-2*x])
            Ndd=np.array([(12*x-6)/h**2,(6*x-4)/h,(6-12*x)/h**2,(6*x-2)/h])
            V=Ndd+N/R**2
            B[np.ix_(a,a)]+=f*np.outer(V,V)
            Q[np.ix_(a,a)]+=f*R*(np.outer(Nd,Nd)-np.outer(N,N)/R**2)
    angle=2*np.pi*np.arange(n)/n
    P=np.zeros((3,2*n));P[:,::2]=[np.ones(n),np.sin(angle),np.cos(angle)]
    Z=null_space(P);val=eigh(Z.T@B@Z,Z.T@Q@Z,subset_by_index=(0,0),eigvals_only=True)[0]
    return val*E*t**3/(12*(1-v*v))/1000
def run():
    mesh=[];boundary=[];burial=[];materials19=[];cyc=[];ring=[];web={};raw={}
    cases=read('waste/Pressure-cases')
    assert len(cases)==75
    for i in [8,16,32,64,128]:
        E,v,*_=materials['Al'];r=2.03;t=.02;b=buckling(r,t,E,v,i);a=E*t**3/(4*(1-v*v)*r**3)
        ring.append([i,b,a/1000,(b*1000/a-1)*100])
    save('Ring-convergence','Elements,Eigen kPa,Analytic kPa,Error pct',ring)
    assert abs(ring[-1][-1])<.002
    stability=[]
    for name,R in [('Room or hub',2.03),('Lock',1.88),('Gallery',1.78),('Rover small sleeve',1.26)]:
        for mat,(E,v,rho,alpha)in materials.items():
            for mm in [12,20,30,40,50]:
                t=mm/1000;cr=buckling(R,t,E,v,48)
                stability.append([name,R,mat,mm,rho*t,cr,50.6625/cr,101.325/cr,cr*.5,cr*.25])
    save('Stability','Boundary,R m,Material,t mm,kg per m2,Ideal ring kPa,Half atm demand over ideal,Full loss demand over ideal,Half ideal kPa,Quarter ideal kPa',stability)
    zfile=zipfile.ZipFile(D/'Shell-fields.zip','w')
    for key in ['Plain','Cut','Band','Bay']:
        air=key!='Bay';web[key]={}
        for h in [.40,.25,.16,.10,.07]:
            if key in ['Bay','Plain']and h==.07:continue
            m=Model(key,h)
            output=m.result()
            print(key,h,m.nc,np.round(output,3),flush=True)
            mesh.append([key,h,m.nc,len(m.nd)*5,m.res,m.axial,*output])
            if h!=.10:continue
            for label,f in [('Vacuum2',[202.65,0,0,0,0,0]),('EarthLow',[-50.6625,0,0,0,0,0])]+([('Earth36',[-50.6625,9.81,1800*9.81*2.1044/1000,0,0,0])] if not air else []):
                vm,u,sig=m.result(*f,field=True)
                buf=io.StringIO();np.savetxt(buf,np.c_[m.meta[:,:5],vm,u[m.cells].mean(axis=1),sig[0],sig[1]],fmt='%.6g',delimiter=',',comments='',header='Arc m,Axis m,dArc m,dAxis m,t m,Mises max MPa,u mm,v mm,w mm,Hoop inner MPa,Axial inner MPa,Shear inner MPa,Hoop outer MPa,Axial outer MPa,Shear outer MPa')
                dump(zfile,key+'-'+label+'.csv',buf.getvalue())
                if label=='Vacuum2':
                    npz=io.BytesIO();np.savez_compressed(npz,nodes=m.nd,connectivity=m.cells,thickness=m.meta[:,4],radius=m.R,U=m.U,stress=m.sig)
                    dump(zfile,key+'-basis.npz',npz.getvalue())
                if label=='Vacuum2' or label=='Earth36':
                    web[key][label]={'x':np.round(m.xx,6).tolist(),'y':np.round(m.yy,6).tolist(),'peak':float(vm.max()),'grid':np.rint(vm*10).astype(int).tolist(),'i':(m.meta[:,5]*(len(m.yy)-1)+m.meta[:,6]).astype(int).tolist()}
            for r in cases:
                if float(r['Hub cover m'])>0:continue
                pin,pout=float(r['Inside kPa abs']),float(r['Outside kPa abs'])
                p=pin-pout;R=m.R;th=m.t
                y=m.result(p)
                boundary.append([key,r['Exterior'],r['Case'],pin,pout,p,p*R,p*math.pi*R**2,p*2.52,*y])
            for s1,s2,label in [(0,202.65,'Lock to vacuum'),(50.6625,202.65,'Full operating swing'),(0,56.5370074,'Lunar A'),(0,70.3265214,'Lunar B'),(0,101.325,'One atmosphere')]:
                a=m.result(s2-s1)
                for days in [14,30,90,365]:
                    cyc.append([key,label,days,2*days,s2-s1,a[0],a[1],a[2],a[3],(s2-s1)*2.52])
            if not air:
                for w,(g,rho,ambient)in worlds.items():
                    for d,depth in covers.items():
                        H=(1.19+depth if d else 0)
                        for pin in [0,*points]:
                            for case,fill,extra,shift,lateral in [('Separate',0,0,0,0),('Settlement',0,0,5,0),('Direct',rho*H,0,0,0),('Half placement',0,rho*H,0,0),('Lateral',rho*H,0,0,.5*rho*H)]+([('Drain blocked',2100*H+150,0,5,.5*2100*H)]if w=='Earth'and d else []):
                                if not d and case not in ['Separate','Settlement']:continue
                                p=pin-ambient
                                q=np.array([fill,extra,lateral])*g/1000
                                f=[p,g,q[0],q[1],shift,q[2]]
                                y=m.result(*f)
                                Re=m.reactions@np.array(f);angle=m.nd[:,0]/m.R
                                rz=(Re[:,0]*np.cos(angle)+Re[:,2]*np.sin(angle))/1000
                                ra,rb=[rz[abs(m.nd[:,1]-z)<1e-6].sum()for z in (-.345*8.5,.345*8.5)]
                                burial.append([w,d,case,pin,p,g,H,q[0],q[1],shift,q[2],*y,ra,rb])
        for mat in materials:
            for t in [.012,.020,.030,.040]:
                m=Model(key,.16,t,mat);E,nu,rho,alpha=materials[mat]
                for p in [-101.325,-50.6625,50.6625,101.325,202.65]:
                    a=m.result(p)
                    materials19.append([key,mat,t*1000,p,np.sum(np.prod(m.meta[:,2:5],axis=1))*rho,*a,E*alpha*40/1e6,alpha*40*m.L*1000])
    zfile.close()
    hdr=',Peak VM MPa,P95 VM MPa,Compared VM MPa,Peak vector mm,Peak radial mm'
    save('Mesh','Part,Target h m,Elements,DOF,Max free residual SI,End N per kPa'+hdr,mesh)
    save('Pressure','Part,Exterior,State,Inside kPa,Outside kPa,Delta kPa,Hoop kN per m,End kN,Closed door kN'+hdr,boundary)
    save('Cover-FE','World,Cover in,Load,Inside kPa,Delta kPa,g,Local depth m,Uniform kPa,Half extra kPa,Settlement mm,Lateral amplitude kPa'+hdr+',Ring A kN,Ring B kN',burial)
    save('Materials','Part,Metal,t mm,Delta kPa,Shell only kg'+hdr+',40K fixed stress MPa,40K free mm',materials19)
    save('Cycles','Part,Excursion,Days,Illustrative cycles,Range kPa,Elastic range peak MPa,P95 MPa,Compared MPa,Movement range mm,Opening force range kN',cyc)
    js('shell19','SHELL19',web)
if __name__=='__main__':run()
