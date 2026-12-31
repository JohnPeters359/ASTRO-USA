"""Incompressible transient ventilation model. SI units, local frame. No pressure cycling."""
from layout import *
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from time import perf_counter
atm={a['name']:a for a in read('air/Atmospheres')}
worlds={'Earth':('Zucrow air',9.81),'Moon A':('Lunar A',1.624),'Moon B':('Lunar B',1.624),'Mars':('Lunar B',3.71)}
T0=295.15;MM=101325/760;R=8.314462618
sat=1e5*10**(5.40221-1838.675/(T0-31.737))*.01801528/(R*T0)
ppm=R*T0/.0440095/MM # partial pressure in mmHg per kg/m3
def setup(t,mode,world,h):
    # Case modes use only one duty train at a time. 'bridge' enables the inner train alone.
    air,g=worlds[world];a=atm[air]
    rho=sum(gas(a,j)for j in ['O2','N2','CO2','H2O'])
    xyz,mask,canopy,discard=mesh(t,h)
    i=np.stack(np.where(mask),axis=1)
    pos=np.stack([v[i[:,a]]for a,v in enumerate(xyz)],axis=1)
    x,y,z=pos.T;n=len(x)
    def weight(pt,width):
        r=np.sum(((pos-np.array(pt))/np.asarray(width))**2,axis=1)
        e=np.exp(-.5*r)*(r<8)
        assert e.sum()>0
        return e/e.sum()
    inj=np.zeros(n);out=np.zeros(n);ds=np.zeros(n);dr=np.zeros(n)
    momentum=np.zeros((n,3));zones=['Inner','Outer'] if t=='Open'else [t]
    ports=[]
    for room in zones:
        for kind in (['main','dry'] if t in cycles else ['main']):
            q,s,r,w,d=port(room,'B' if mode=='B'else 'A',kind,mode=='short'and kind=='main')
            factor=.5 if mode=='half' and kind=='main'else 1.
            if mode=='off'or(mode=='bridge' and room=='Outer')or(mode=='dryer off' and kind=='dry'):factor=0.
            q=q*factor/3600
            if q==0:continue
            def plane(pt):
                dis=np.abs(pos-pt);active=(dis[:,0]<=w/2)&(dis[:,2]<=d/2)
                candidates=dis[active,1]
                if not len(candidates):return weight(pt,[.16,.12,.16])
                f=active&(dis[:,1]<candidates.min()+1e-7)
                return f/f.sum()
            supply=plane(s);ret=plane(r)
            assert abs(supply@pos[:,1]-s[1])<.35 and abs(ret@pos[:,1]-r[1])<.35
            if kind=='dry':ds+=q*supply;dr+=q*ret
            else:inj+=q*supply;out+=q*ret
            sign=1 if s[1]<np.mean(bounds(room))else -1
            momentum[:,1]+=q*supply*sign*q/(w*d)
            ports.append([room,kind,q*3600,*list(supply@pos),*list(ret@pos),np.sum(supply>0),np.sum(ret>0)])
    heat=np.zeros(n);co=np.zeros(n);vap=np.zeros(n)
    sleepers=(.16418679/6,.36068551/6,70.)
    profile=read('air/Crew-profile')[28]
    wake=(float(profile['CO2 kg per h'])/6,float(profile['Moisture proxy kg per h'])/6,85.)
    def occupant(pt,source):
        b=weight(pt,[.20,.19,.17])
        co[:]+=b*(source[0]/3600);vap[:]+=b*(source[1]/3600)
        heat[:]+=weight([pt[0],pt[1],max(.38,pt[2]-.26)],[.24,.25,.31])*source[2]
    if t in cycles:
        a1=cycles[t];p1=lighting[t];lit=float(a1['Lit h']);dry=float(a1['Peak water kg per h'])
        vapor=float(a1['Mean water kg per day'])*.8/lit
        assert canopy.sum()>0
        dens=canopy/canopy.sum()
        # Equal distribution over structural tray positions pending an individual tray map.
        vap=dens*vapor/3600
        co=-dens*float(a1['Reference net CO2 kg per d'])*float(a1['Age mean 90d'])*1.1/(lit*3600)
        heat=dens*.15*(float(p1['LED on kW'])*1000+370)
    elif t=='U-A3':
        for side in [-1,1]:occupant([side*1.13,-2.12,.84],sleepers)
    elif t=='C-A5':
        for side in [-1,1]:
            occupant([side*.54,0,1.49],[(49.85*1.04/(4.55*8+49.85*.5+7.2*15.5)+7.2*1.04/(4.55*8+49.85*.5+7.2*15.5))/2,.29,180.])
    elif t=='U-B4':
        for side in [-1,1]:
            for j in [-1.15,0,1.15]:occupant([side*.55,j,1.28],wake)
    elif t in ['Inner','Outer','Open','HUB']:
        y0=np.mean(bounds('Outer'if t=='Open'else t))
        for side in [-1,1]:occupant([side*.48,y0,1.47],wake)
    else:raise ValueError(t)
    # The two open halves have the same two people as the occupied outer lock.
    return dict(xyz=xyz,mask=mask,canopy=canopy,pos=pos,coord=i,discard=discard,inj=inj,out=out,ds=ds,dr=dr,mom=momentum,heat=heat,co=co,vap=vap,g=g,rho=rho,ports=ports)
def stencil(mask,interface=None):
    # Store each internal fluid face once, oriented from lower cell a to upper cell b.
    ids=np.full(mask.shape,-1,dtype=np.int32);ids[mask]=np.arange(mask.sum())
    neighbors=[(slice(None),)*k+(slice(0,-1),)for k in range(3)]
    legs=[]
    for k,L in enumerate(neighbors):
        U=L[:-1]+(slice(1,None),)
        j=mask[L]&mask[U]
        if interface is not None:j[j]=interface(ids[L][j],ids[U][j],k)
        legs.append((ids[L][j],ids[U][j],np.full(j.sum(),k,np.int32)))
    a,b,axis=[np.concatenate(r)for r in zip(*legs)]
    m=len(a);n=mask.sum();ind=np.arange(m)
    ident=np.full((3,n),-1,dtype=np.int32);ident[axis,a]=ind
    plus=np.full((3,n),-1,dtype=np.int32);plus[axis,b]=ind
    def adjacent(v):
        rows=[]
        for c in range(3):
            f=v[c,a]
            rows.append(np.where(f<0,-1,ident[axis,np.where(v is ident,b[f],a[f])]))
        return np.array(rows,dtype=np.int32)
    right=adjacent(ident);left=adjacent(plus)
    B=sp.csr_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[a,b],np.r_[ind,ind])),shape=(n,m))
    return a,b,axis,right,left,ident,plus,B
def run(t,mode='A',world='Earth',h=.22,nu=.012,seconds=90,step=1.,plume=True,log=False,geometry=None):
    start=perf_counter()
    cfg=setup(t,mode,world,h) if geometry is None else geometry;mask=cfg['mask'];i=cfg['coord'];n=len(i);V=h**3
    a,b,axis,right,left,ident,plus,B=stencil(mask,cfg.get("interface"))
    m=len(a);A=h*h;B=B.tocsr()
    L=(B@B.T).tocsc()
    solve=splu(L[1:,1:],permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options={'SymmetricMode':True}).solve
    wall=(6-L.diagonal())*A
    qin=cfg['inj']+cfg['ds'];qout=cfg['out']+cfg['dr']
    target=(qin-qout)/A;assert abs(target.sum())<1e-9
    def project(v):
        p=np.empty(n);p[0]=0;p[1:]=solve((target-B@v)[1:])
        return v+p[a]-p[b]
    # Lumped inlet momentum for a prescribed plane jet into the active cells.
    vol_rate=qin/V
    drive=(cfg['mom'][a,axis]+cfg['mom'][b,axis])/(2*V)
    chi=.42*cfg['canopy'].astype(float)+vol_rate
    damp=(chi[a]+chi[b])/2
    v=project(np.zeros(m));T=np.zeros(n)
    g=cfg['g']/T0 if plume else 0
    heat=cfg['heat']/(cfg['rho']*1005)
    sink=qout+wall*3/(cfg['rho']*1005)
    U=np.zeros(m+1);time=0.;k=0;history=[];integr=np.zeros(m);temp=np.zeros(n);energy=0.;aver=seconds/3
    last=v.copy();tlast=0.;dtmin=1.;maxdiv=0;diff=nu*1.2
    # Velocity neighbors at no-slip stair faces use zero velocity.
    factors=6*diff/(h*h)+max(damp.max(),(sink/V).max())
    while time<seconds-1e-9:
        U[:-1]=v
        uv=(U[ident]+U[plus])*.5
        dt=min(seconds-time,tlast+10-time,step*.78/(factors+3*np.max(abs(v))/h+1e-9))
        assert dt>1e-5,(time,t,mode,v.max())
        dtmin=min(dtmin,dt)
        accel=drive-damp*v
        for c in range(3):
            f=U[right[c]]-v;d=U[left[c]]-v
            w=(uv[c,a]+uv[c,b])*.5
            accel+=nu/(h*h)*(f+d)+np.where(w>0,w*d,-w*f)/h
        accel+=np.where(axis==2,g*((T[a]+T[b])*.5-T.mean()),0.)
        flux=A*v*np.where(v>0,T[a],T[b])+h*diff*(T[a]-T[b])
        net=heat-sink*T
        energy+=dt*net.sum()
        T+=dt*(net-B@flux)/V
        v=project(v+dt*accel)
        delta=max(0.,time+dt-max(time,seconds-aver));integr+=delta*v;temp+=delta*T
        time+=dt;k+=1
        if time-tlast>=9.999 or seconds-time<1e-8:
            div=np.max(abs(B@v-target))*A;maxdiv=max(maxdiv,div)
            change=np.linalg.norm(v-last)/max(1e-12,np.linalg.norm(v))
            history.append([time,k,div,change,np.max(abs(v)),T.max(),T.mean(),abs(energy-V*T.sum())])
            last=v.copy();tlast=time
    v=integr/aver;Tavg=temp/aver
    U[:-1]=v;uvw=((U[ident]+U[plus])*.5).T
    assert maxdiv<1e-7 and abs(V*T.sum()-energy)<1e-7 and np.isfinite(v).all()
    if log:print('flow',t,mode,h,n,k,'speed',abs(v).max(),'dT',Tavg.max(),'change',history[-1][3],'elapsed',round(perf_counter()-start,1),flush=True)
    cfg.update(a=a,b=b,v=v,velocity=uvw,T=Tavg,Tend=T,history=history,dtmin=dtmin,nu=nu,t=t,mode=mode,world=world,h=h,div=maxdiv,seconds=seconds)
    return cfg
