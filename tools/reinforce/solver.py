"""Offset thickness cylindrical shell, projected overburden and closed hatch resultants. SI basis."""
from loads import *
from shell import strain,shear,elastic,coo_matrix,splu,G
from scipy.sparse.linalg import LinearOperator,eigsh
E=69e9;nu=.33;C=elastic(E,nu)
def kernel(dx,dy,R,t,d):
    # Integrate from the inner face to the actual stepped outer face. d=centroid offset.
    K=np.zeros((20,20))
    for x in (-G,G):
        for y in (-G,G):
            B=strain(x,y,dx,dy,R);H=shear(x,y,dx,dy,R)
            A=B[:3]+d*B[3:]
            K+=(A.T@C@A+B[3:].T@C@B[3:]*(t**2/12)+H.T@H*(5/6*E/(2+2*nu)))*t*dx*dy/4
    # Remove rigid motion strain from cylindrical interpolation. Construct the six
    # exact nodal translations/rotations analytically about the element center.
    Q=np.zeros((20,6))
    for j,(angle,z) in enumerate([(-dx/2/R,-dy/2),(dx/2/R,-dy/2),(dx/2/R,dy/2),(-dx/2/R,dy/2)]):
        co=math.cos(angle);si=math.sin(angle)
        rot=np.array([[-si,co,0.],[0.,0.,1.],[co,si,0.]])
        x,y=R*(co-1),R*si
        Q[5*j:5*j+3,:3]=rot
        Q[5*j:5*j+3,3:]=rot@np.array([[0,z,-y],[-z,0,x],[y,-x,0]])
        Q[5*j+3:5*j+5,3:]=rot[:2]@np.array([[0,0,-si],[0,0,co],[si,-co,0]])
    M=np.linalg.qr(Q,mode='reduced')[0];P=np.eye(20)-M@M.T
    return P.T@K@P,strain(0,0,dx,dy,R)@P
def stations(bounds,h):
    v=sorted(set(round(s,10)for s in bounds))
    return np.r_[np.concatenate([np.linspace(a,b,math.ceil((b-a)/h-1e-8),endpoint=False)for a,b in zip(v,v[1:])]),v[-1]]
def grid(k,t,h):
    ri,y0,y1,_=GEO[k];R=radius(k,t)
    # Arc angle from +X for horizontal barrel and +Y for hub, positive toward +Z and +X respectively.
    p=[]
    if k=='Lock':p=[(R*math.asin(-1.2192/R),R*math.asin(.8808/R),.765,1.965)]
    if k=='Hub':
        w=R*math.asin(.6/R)
        p=[(q-w,q+w,*PORT[k])for q in [0,math.pi*R]]
    xs=stations([R*math.pi*i/2 for i in (range(-1,4) if k=='Hub'else range(-2,3))]+[s for a,b,c,d in p for s in [a,b]],h)
    ys=stations([y0,y1]+[s for a,b in RINGS[k]for s in [a,b,(a+b)/2]]+([0.]if k=='Lock'else []),h)
    return xs,ys,p
class Barrel:
 def __init__(self,k,t,h,hoops=True,retain=False):
    self.k=k;self.t=t;self.h=h
    ri,y0,y1,_=GEO[k];R=self.R=radius(k,t);vert=k=='Hub'
    xx,yy,cut=grid(k,t,h);self.xx=xx;self.yy=yy
    nodes={};cells=[];meta=[];edges=[[]for _ in cut]
    def ix(i,j):return nodes.setdefault((i%(len(xx)-1),j),len(nodes))
    for i,(a,b)in enumerate(zip(xx,xx[1:])):
        for j,(c,d)in enumerate(zip(yy,yy[1:])):
            x=(a+b)/2;y=(c+d)/2
            if any(l<x<r and u<y<v for l,r,u,v in cut):continue
            th=CAP if hoops and interval(k,y)!='Skin' else t
            ns=[ix(i,j),ix(i+1,j),ix(i+1,j+1),ix(i,j+1)]
            cells.append(ns);meta.append([x,y,b-a,d-c,th,i,j])
            for q,(l,r,u,v)in enumerate(cut):
                if u<y<v:
                    if abs(a-r)<1e-7:edges[q].append((ns[0],ns[3],d-c))
                    if abs(b-l)<1e-7:edges[q].append((ns[1],ns[2],d-c))
                if l<x<r:
                    if abs(c-v)<1e-7:edges[q].append((ns[0],ns[1],b-a))
                    if abs(d-u)<1e-7:edges[q].append((ns[2],ns[3],b-a))
    cells=self.cells=np.array(cells);meta=self.meta=np.array(meta)
    nd=self.nd=np.array([[xx[i],yy[j]]for i,j in nodes]);n=len(nodes)
    dof=self.dof=(cells[:,:,None]*5+np.arange(5)).reshape(-1,20)
    # 0 gas, 1 gravity, 2 uniform top, 3 curved cover, 4-5 west half,
    # 6 lateral, 7 settlement, 8-9 projected dead/wind patches, 10 outer lock only, 11 compatible support tilt.
    N=12;F=np.zeros((n,5,N));U=np.zeros_like(F);fix=np.zeros((n,5),bool)
    cache={};kes=[];bs=[];pads0=bytag[worst] if k=='Room'else []
    for z,(x,y,dx,dy,th,i,j)in enumerate(meta):
        key=(round(dx,8),round(dy,8),th)
        if key not in cache:cache[key]=kernel(dx,dy,R,th,(th-t)/2)
        Ke,B=cache[key];kes.append(Ke);bs.append(B)
        ns=cells[z];a=dx*dy/4;ang=x/R;co,si=math.cos(ang),math.sin(ang)
        q=np.zeros((5,N));q[2,0]=a*1000*math.tan(dx/(2*R))/(dx/(2*R))
        if k=='Lock' and y>0:q[2,10]=q[2,0]
        mass=2700*th*a*(1+(th-t)/(2*R))
        if vert:
            q[1,1]=-mass;q[2,6]=-a*1000
        else:
            q[0,1]=-co*mass;q[2,1]=-si*mass
            q[2,6]=-a*1000*co*co
            if si>0:
                # Exact projected arc width at outer envelope, sign convention positive downward.
                x0=(ri+CAP)*math.cos((x+.5*dx)/R);x1=(ri+CAP)*math.cos((x-.5*dx)/R)
                A=(x1-x0)*dy*250
                v=np.zeros(N);v[2]=A;v[3]=A*(1-si)
                if co<0:v[4:6]=v[2:4]
                for lo,hi,u,w,m,wind in pads0:
                    a0=max(0,min(hi,x1)-max(lo,x0))*max(0,min(w,y+dy/2)-max(u,y-dy/2))
                    v[8]+=m*a0/4;v[9]+=wind*a0*250
                q[0]-=co*v;q[2]-=si*v
        if abs(y+dy/2-y1)<1e-7:
            val=250*R*dx
            F[ns[[2,3]],1,0]+=val
            if vert:
                F[ns[[2,3]],1,2]-=val*((ri+CAP)/R)**2
                F[ns[[2,3]],1,1]-=val*.17*2.70
                if co<0:F[ns[[2,3]],1,4]-=val*((ri+CAP)/R)**2
            if k=='Lock':F[ns[[2,3]],1,10]+=val
        if k=='Lock'and abs(y-dy/2)<1e-7:F[ns[[0,1]],1,10]-=250*R*dx
        F[ns]+=q
        if not vert:
            # Distribute global vertical loads in the nodal cylindrical frames.
            for side,ids in [(-1,ns[[0,3]]),(1,ns[[1,2]])]:
                angN=ang+side*dx/(2*R);wgt=np.zeros(N);wgt[1]=mass
                if si>0:wgt+=v
                F[ids,0,:]+=(co-math.cos(angN))*wgt
                F[ids,2,:]+=(si-math.sin(angN))*wgt
    # Replace the projected load missing at the lock aperture by perimeter resultants.
    if k=='Lock':
        z0=nd[:,0]/R
        vertical0=np.cos(z0)@F[:,0,:]+np.sin(z0)@F[:,2,:]
        # The even radial side field has zero net force on a closed ring.
        # Transfer the missing force at the asymmetrical hatch to its perimeter.
        horizontal6=-np.sin(z0)@F[:,0,6]+np.cos(z0)@F[:,2,6]
        width=2*(ri+CAP)*(y1-y0)
        residual=np.array([width*1000+vertical0[2],width*1000*(1-math.pi/4)+vertical0[3]])
    for z,(l,r,u,v)in enumerate(cut):
        length=sum(a[2] for a in edges[z]);assert abs(length-2*(r-l+v-u))<1e-6
        for i,j,s in edges[z]:
            for node in (i,j):
                b=nd[node,0]/R
                if vert:b=(nd[node,0]-(l+r)/2)/R
                e=2520*s/(2*length)
                if k=='Lock':
                    fraction=s/(2*length)
                    F[node,0,6]+=fraction*(math.sin(b)*horizontal6-math.cos(b)*vertical0[6])
                    F[node,2,6]-=fraction*(math.cos(b)*horizontal6+math.sin(b)*vertical0[6])
                    v0=residual*fraction
                    F[node,0,2:4]-=math.cos(b)*v0
                    F[node,2,2:4]-=math.sin(b)*v0
                for idx in ([0]if vert else [0,10]):
                    F[node,0,idx]-=math.sin(b)*e;F[node,2,idx]+=math.cos(b)*e
                    # The offset east cut also removes a vertical pressure resultant.
                    if k=='Lock':
                        rz=1000*R*(math.cos(l/R)-math.cos(r/R))*(v-u)*s/(2*length)
                        F[node,0,idx]+=math.cos(b)*rz
                        F[node,2,idx]+=math.sin(b)*rz
    s0,s1=(-2.9325,2.9325) if k=='Room'else (y0,y1)
    a=abs(nd[:,1]-s0)<1e-7;b=abs(nd[:,1]-s1)<1e-7
    fix[a|b,0]=True;fix[a|b,2]=True;fix[abs(nd[:,1]-y0)<1e-7,1]=True
    if k=='Room':
        U[b,0,7]=-.001*np.cos(nd[b,0]/R);U[b,2,7]=-.001*np.sin(nd[b,0]/R)
        U[:,:,11]=U[:,:,7]
        # Limit case with the end allowed to follow the support tilt, no hold-down credit.
        end=abs(nd[:,1]-y0)<1e-7
        U[end,1,11]=R*np.sin(nd[end,0]/R)*.001/(s1-s0)
    def sparse(K):
        return coo_matrix((np.asarray(K).ravel(),(np.repeat(dof,20,axis=1).ravel(),np.tile(dof,(1,20)).ravel())),shape=(5*n,5*n)).tocsc()
    K=sparse(kes);del kes
    U=U.reshape(-1,N);F=F.reshape(-1,N)
    free=np.flatnonzero(~fix.ravel());kf=K[free][:,free]
    lu=splu(kf,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options={'SymmetricMode':True})
    U[free]=lu.solve((F-K@U)[free]);res=K@U-F
    self.res=abs(res[free]).max();assert self.res<.001
    self.U=U.reshape(-1,5,N);Re=res.reshape(-1,5,N)
    assert abs(Re[:,1,0].sum()+math.pi*R**2*1000)<.01
    self.F=F.reshape(-1,5,N)
    zz=nd[:,0]/R
    def vertical(Q):
        return Q[:,1,:] if vert else np.cos(zz)[:,None]*Q[:,0,:]+np.sin(zz)[:,None]*Q[:,2,:]
    vr=vertical(Re);self.support=np.stack([vr[a].sum(0),vr[b].sum(0)])/1000
    self.ext=-vertical(self.F).sum(0)/1000
    if vert:
        # Equal bottom closure pressure balances the top end force in the foundation resultant.
        self.support[0,0]+=math.pi*R**2
        self.ext[0]+=math.pi*R**2
    self.err=self.support.sum(0)-self.ext
    assert abs(self.err).max()<.0001,(k,h,self.err)
    assert abs(self.ext[0])<.0001 and abs(self.ext[6])<.0001
    if not vert:assert abs(self.ext[2]-2*(ri+CAP)*(y1-y0))<.0001
    self.hold=Re
    eps=np.array(bs)@U[dof]
    low=-t/2;high=meta[:,4]-t/2
    self.sig=np.stack([C@(eps[:,:3]+(a if np.isscalar(a)else a[:,None,None])*eps[:,3:]) for a in [low,high]])/1e6
    if retain:self.extra=kf,lu,free,sparse
 def vector(self,w,d,path,pin,ext):
    g,u,q,a,b,side,shift,ss,pv,col,p0=combinations(w,d,'Combined' if path=='Tilt' else path,self.k,self.t)
    if ss==-1:u+=a;q+=b;a=-a;b=-b
    patch=path=='Mapped' and self.k=='Room'
    return np.array([pin-ext,g,u,q,a,b,side,0 if path=='Tilt' else shift,g if patch else 0.,float(patch and w=='Earth'),0.,shift if path=='Tilt'else 0])
 def solve(self,f,field=False):
    sig=self.sig@f;A,B,H=sig.transpose(2,0,1)
    vm=np.sqrt(A*A-A*B+B*B+3*H*H).max(0)
    u=self.U[:,:3]@f*1000;disp=np.linalg.norm(u,axis=1)
    if field:return vm,u,sig
    idx=vm.argmax();s,y,_,_,th=self.meta[idx,:5]
    return [vm[idx],np.percentile(vm,95),disp.max(),abs(u[:,2]).max(),*list(self.support@f),s,y,th]
 def eigen(self,f):
    # Linearized membrane initial-stress stability indicator for transverse slopes.
    # Excludes follower-load stiffness. Use the independent ring calculation as well.
    kf,lu,free,sparse=self.extra
    sig=(self.sig@f).mean(axis=0)
    blocks=[];cache={}
    for (x,y,dx,dy,th,i,j),vals in zip(self.meta,sig):
        key=round(dx,9),round(dy,9)
        if key not in cache:
            from shell import N
            hh=np.zeros((3,20,20))
            for u in (-G,G):
                for v in (-G,G):
                    n,m,l=N(u,v,dx,dy);A=np.zeros(20);B=A.copy()
                    A[0::5]=-n/self.R;A[2::5]=m;B[2::5]=l
                    hh+=np.stack([np.outer(A,A),np.outer(B,B),np.outer(A,B)+np.outer(B,A)])*dx*dy/4
            cache[key]=hh
        blocks.append(-th*1e6*np.einsum('i,ijk->jk',vals,cache[key]))
    kg=sparse(blocks)[free][:,free]
    op=LinearOperator(kf.shape,matvec=lu.solve)
    v=eigsh(kg,k=2,M=kf,Minv=op,which='LA',v0=np.random.default_rng(10).normal(size=len(free)),tol=1e-6,return_eigenvectors=False)
    return 1/v[-1] if v[-1]>0 else np.inf
if __name__=='__main__':
  for k in GEO:
    m=Barrel(k,T,.16,retain=True)
    print(k,len(m.cells),m.res,m.ext.round(2),flush=True)
    for path,p in [('Combined',0),('Wet',50.6625),('Half',50.6625),('Open',202.65),('Mapped',101.325)]:
        f=m.vector('Earth',0 if path=='Open'else 36,path,p,0 if path=='Open'else 101.325)
        print(k,path,m.solve(f)[:6],m.eigen(f) if path=='Combined' else '',flush=True)
    del m
