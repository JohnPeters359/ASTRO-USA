"""Linear elastic 4-node cylindrical shell. SI units. Bilinear field, MITC-style edge shear.
Local coordinates u tangent, v axial, w outward, b and c tangent/axial director change.
Use arc length on the analytical cylinder. Mid-surface radius is an idealization."""
from common import *
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
G=1/np.sqrt(3)
def N(x,y,dx,dy):
    a=np.array([-1,1,1,-1]);b=np.array([-1,-1,1,1])
    return (1+x*a)*(1+y*b)/4,a*(1+y*b)/(2*dx),b*(1+x*a)/(2*dy)
def strain(x,y,dx,dy,R):
    n,s,z=N(x,y,dx,dy)
    B=np.zeros((6,20))
    B[0,0::5]=s;B[0,2::5]=n/R
    B[1,1::5]=z
    B[2,0::5]=z;B[2,1::5]=s
    B[3,3::5]=s;B[3]-=B[0]/R
    B[4,4::5]=z
    B[5,3::5]=z;B[5,4::5]=s;B[5,1::5]-=s/R
    return B
def shear(x,y,dx,dy,R):
    a=np.zeros((2,20))
    for k in (-1,1):
        n,s,_=N(0,k,dx,dy);f=(1+y*k)/2
        a[0,0::5]-=n/R*f;a[0,2::5]+=s*f;a[0,3::5]+=n*f
        n,_,z=N(k,0,dx,dy);f=(1+x*k)/2
        a[1,2::5]+=z*f;a[1,4::5]+=n*f
    return a
def elastic(E,v):
    return E/(1-v*v)*np.array([[1,v,0],[v,1,0],[0,0,(1-v)*.5]])
def elem(dx,dy,R,t,E,v):
    C=elastic(E,v);K=np.zeros((20,20))
    for x in [-G,G]:
        for y in [-G,G]:
            B=strain(x,y,dx,dy,R);H=shear(x,y,dx,dy,R)
            K+=(B[:3].T@C@B[:3]+B[3:].T@C@B[3:]*(t*t/12)+H.T@H*(5/6*E/(2+2*v)))*t*dx*dy/4
    return K
def axes(key,h,R,L):
    left,right=math.asin(-1.2192/R)*R,math.asin(.8808/R)*R
    lo,hi=.765,1.965
    def cut(vals):
        return np.concatenate([np.linspace(a,b,math.ceil((b-a)/h),endpoint=False) for a,b in zip(vals,vals[1:])]+[vals[-1:]])
    # Fixed 0.2 m projected reinforcement band, with a monitor point outside the corners.
    xs=cut([-np.pi*R,left-.2,left,right,right+.2,np.pi*R])
    ys=cut([-L/2,lo-.2,lo,hi,hi+.2,L/2] if key!='Bay' else [-L/2,-.345*L,0,.345*L,L/2])
    return xs,ys,left,right,lo,hi
class Model:
 def __init__(self,key,h,t=.020,mat='Al'):
    port=key in ('Cut','Band');bay=key=='Bay'
    R,L=(2.03,8.5)if bay else (1.88,5.49)
    E,v,rho,alpha=materials[mat];self.C=elastic(E,v);self.key=key
    self.R=R;self.L=L;self.t=t;self.mat=mat;self.h=h
    xx,yy,left,right,lo,hi=axes(key,h,R,L)
    self.xx=xx;self.yy=yy
    nodes={};cells=[];meta=[];edges=[]
    def ix(i,j):return nodes.setdefault((i%(len(xx)-1),j),len(nodes))
    for i,(a,b)in enumerate(zip(xx,xx[1:])):
        for j,(c,d)in enumerate(zip(yy,yy[1:])):
            s=(a+b)/2;y=(c+d)/2
            if port and left<s<right and lo<y<hi:continue
            band=key=='Band'and left-.2<s<right+.2 and lo-.2<y<hi+.2
            conn=[ix(i,j),ix(i+1,j),ix(i+1,j+1),ix(i,j+1)]
            cells.append(conn);meta.append([s,y,b-a,d-c,t*2 if band else t,i,j])
            if port:
                for axis,lim,m,n,l in [(a,right,0,3,d-c),(b,left,1,2,d-c),(c,hi,0,1,b-a),(d,lo,3,2,b-a)]:
                    if abs(axis-lim)<1e-8 and (lo<y<hi if m==0 and n==3 or m==1 and n==2 else left<s<right):
                        edges.append((conn[m],conn[n],l))
    cells=np.array(cells);self.cells=cells;self.meta=np.array(meta)
    nd=np.array([[xx[i],yy[j]]for i,j in nodes]);self.nd=nd
    dof=(cells[:,:,None]*5+np.arange(5)).reshape(-1,20);self.dof=dof
    Nn=len(nd);nc=len(meta);self.nc=nc
    # Columns: pressure per kPa, shell weight per g in m/s2, vertical projected load per kPa,
    # left half projected surcharge per kPa, 1 mm settlement at second ring, lateral pressure per kPa.
    F=np.zeros((Nn,5,6));U=np.zeros_like(F);fixed=np.zeros((Nn,5),bool)
    kt={};ki=[];Bs=[]
    for z,(s,y,dx,dy,th,i,j)in enumerate(meta):
        cache=(round(dx,9),round(dy,9),th)
        if cache not in kt:kt[cache]=elem(dx,dy,R,th,E,v),strain(0,0,dx,dy,R)
        K,B=kt[cache];ki.append(K);Bs.append(B)
        ns=cells[z];area=dx*dy
        F[ns,2,0]+=area*250
        co=np.cos(s/R);si=np.sin(s/R)
        # consistent nodal gravity, vertical projected surcharge over the upper half
        for l,q in [(1,rho*th),(2,1000*max(0,si)),(3,1000*max(0,si)*(co<0))]:
            F[ns,0,l]-=q*co*area/4;F[ns,2,l]-=q*si*area/4
        F[ns,2,5]-=1000*co*co*area/4
        if j==len(yy)-2:F[ns[[2,3]],1,0]+=1000*R*dx/4
    if port:
        perimeter=sum(x[2]for x in edges)
        assert abs(perimeter-2*(right-left+hi-lo))<1e-6,perimeter
        for a,b,l in edges:
            for node in [a,b]:
                theta=nd[node,0]/R
                F[node,0,0]-=np.sin(theta)*2520*l/(2*perimeter)
                F[node,2,0]+=np.cos(theta)*2520*l/(2*perimeter)
    pos=.345*L if bay else L/2
    ring=abs(abs(nd[:,1])-pos)<1e-7
    fixed[ring,0]=True;fixed[ring,2]=True
    fixed[abs(nd[:,1]+L/2)<1e-7,1]=True
    rhs=abs(nd[:,1]-pos)<1e-7
    U[rhs,0,4]=-.001*np.cos(nd[rhs,0]/R);U[rhs,2,4]=-.001*np.sin(nd[rhs,0]/R)
    # Axial reaction at the restrained end is the equal and opposite end pressure force.
    self.force=F.reshape(-1,6).copy()
    self.support=ring
    K=coo_matrix((np.asarray(ki).ravel(),(np.repeat(dof,20,axis=1).ravel(),np.tile(dof,(1,20)).ravel())),shape=(5*Nn,5*Nn)).tocsc()
    del ki
    U=U.reshape(-1,6);F=F.reshape(-1,6)
    free=np.flatnonzero(~fixed.ravel())
    lu=splu(K[free][:,free],permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,options={'SymmetricMode':True})
    U[free]=lu.solve((F-K@U)[free]);res=K@U-F
    self.res=float(abs(res[free]).max());assert self.res<.001,self.res
    self.reactions=res.reshape(-1,5,6);self.U=U.reshape(-1,5,6)
    self.axial=-self.reactions[:,1,0].sum()
    assert abs(self.axial-np.pi*R**2*1000)<.1
    # Report element-centroid membrane and extreme fiber normal and in-plane shear stresses.
    eps=np.array(Bs)@U[dof]
    self.sig=np.stack([self.C@(eps[:,:3]+f*self.meta[:,4,None,None]/2*eps[:,3:]) for f in [-1,1]])/1e6
    self.distance=np.minimum.reduce([np.hypot(self.meta[:,0]-a,self.meta[:,1]-b)for a in [left,right]for b in [lo,hi]])
 def result(self,p=202.65,g=0,fill=0,extra=0,settle=0,lateral=0,field=False):
    f=np.array([p,g,fill,extra,settle,lateral])
    sig=self.sig@f
    a,b,c=sig.transpose(2,0,1)
    vm=np.sqrt(a*a-a*b+b*b+3*c*c).max(axis=0)
    u=self.U[:,:3]@f*1000;disp=np.linalg.norm(u,axis=1)
    if field:return vm,u,sig
    # Remove a 350 mm corner neighborhood only for the reported comparison statistic.
    cmp=vm[self.distance>.35] if self.key in ['Cut','Band'] else vm
    return [vm.max(),np.percentile(vm,95),cmp.max(),disp.max(),abs(u[:,2]).max()]
