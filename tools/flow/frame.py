"""P11 connected line-element model in SI. Local shell FE in ../reinforce remains separate."""
from whole import *
import scipy.sparse as sp
from scipy.sparse.linalg import splu
E=69e9;nu=.33;G=E/(2+2*nu);rho=2700
mass={r['Part']:float(r['Each kg']) for r in read('reinforce/P11-masses')}
cap=defaultdict(float)
for r in read('reinforce/P11-closures'):cap[r['Part']]+=float(r['P11 kg'])
farm={r['Bay']:float(r['Bay kN'])*1e3/9.81 for r in read('structure/Farm-loads') if r['World']=='Earth'}
posts=np.array([[float(r[k])for k in list(r)[1:]] for r in read('reinforce/Rack-posts')])
def el(x,y,R,t,fact):
    dx=y-x;L=np.linalg.norm(dx);e=dx/L
    v=np.cross([0,0,1],e)
    if np.linalg.norm(v)<1e-10:v=np.array([0.,1.,0.])
    v/=np.linalg.norm(v);w=np.cross(e,v)
    T=np.kron(np.eye(4),np.array([e,v,w]))
    A=np.pi*((R+t)**2-R**2);I=np.pi*((R+t)**4-R**4)/4
    # Shear-flexible closed tube. Rotations follow right-hand convention.
    B=np.zeros((12,12))
    for j,k in [(0,E*A/L),(3,2*G*I/L)]:B[np.ix_([j,j+6],[j,j+6])]=np.array([[k,-k],[-k,k]])
    r=12*E*I/(.5*G*A*L**2)
    for i,j,s in [(1,5,L),(2,4,-L)]:
        ix=[i,j,i+6,j+6]
        B[np.ix_(ix,ix)]=E*I/L**3/(1+r)*np.array([[12,6*s,-12,6*s],[6*s,(4+r)*L**2,-6*s,(2-r)*L**2],[-12,-6*s,12,-6*s],[6*s,(2-r)*L**2,-6*s,(4+r)*L**2]])
    return L,T,B*fact,A,I
def discretize(maxlen,soft):
    pts,ties=connections()
    ids={};nodes=[];ele=[];seats=[];zones=defaultdict(list)
    def node(p):
        k=tuple(np.round(p,7))
        if k not in ids:ids[k]=len(nodes);nodes.append(k)
        return ids[k]
    def segment(k,p,q,R,t,kg,kind):
        L=np.linalg.norm(q-p);n=max(1,math.ceil(L/maxlen-1e-7))
        idx=[node(z)for z in np.linspace(p,q,n+1)]
        for i,j in zip(idx,idx[1:]):
            h,T,B,A,I=el(np.array(nodes[i]),np.array(nodes[j]),R,t,soft if kind=='Tunnel' else 1)
            ele.append([k,i,j,h,T,B,A,I,R,t,kg/n,kind])
            zones[k].extend([i,j])
    def pos(m,s):return np.r_[m.at(s),2.75]
    for m in members:
        k=m.tag;cat=m.typ
        if cat in ['Room','Lock']:
            arm=(4.25 if cat=='Room' else 2.745)*.69
            for a in [-arm,arm]:
                s=a if cat=='Room' else a+41.495-m.y
                if abs(s)>m.L/2:continue
                pts[k].add(s)
                for b in [-1.32,1.32]:seats.append((k,node(pos(m,s)),np.r_[m.n*b,-2.75],'Saddle'))
        if cat in ('Spine','Hall','Tunnel','Dock'):
            seats.append((k,node(pos(m,0)),np.array([0.,0.,-2.75]),'Pier'))
        if cat=='Hub':
            mid=node([0.,0.,2.75])
            for x in [-1.32,1.32]:
                for y in [-1.32,1.32]:seats.append((k,mid,np.array([x,y,-2.75]),'Base'))
            # Two in-plane arms idealize load transfer to the central hub. The vertical pressure vessel is explicit.
            for lo,hi in [(.6,2.75),(2.75,6.09)]:
                segment(k,np.array([0.,0.,lo]),np.array([0.,0.,hi]),2.03,.08,(mass['Hub']+cap['HUB'])*(hi-lo)/5.49,'Vertical')
        splits=sorted(pts[k])
        for a,b in zip(splits,splits[1:]):
            if b-a<1e-7:continue
            R,t=m.R,m.wall
            kg=(b-a)*np.pi*((R+t)**2-R**2)*rho
            if cat=='Room':kg=(mass['Room']+cap['RC']+8000+farm.get(k,0))*(b-a)/m.L
            if cat=='Lock':kg=(mass['Lock']+cap['AL'])*(b-a)/5.49
            if cat=='Hub':kg=0
            segment(k,pos(m,a),pos(m,b),R,t,kg,cat)
    for k,a,l,b in ties:
        segment(k,pos(bytag[k],a),pos(bytag[l],b),1.25,.1,0,'Link')
    X=np.array(nodes);index=np.array([[i,j]for k,i,j,*_ in ele])
    mask=sp.coo_matrix((np.ones(len(ele)),index.T),shape=(len(X),len(X)))
    assert sp.csgraph.connected_components(mask,directed=False)[0]==1
    assert len({k for k,*_ in ele})==269 and len([s for s in seats if s[3]!='Pier'])==336
    return X,ele,seats,{k:np.unique(v)for k,v in zones.items()}
def envelope(dx=.20):
    # Highest projected surface owns each patch once. Wall crest follows P11 skin outside radius.
    record={}
    for m in members:
        r=m.R+m.wall;ext=np.abs(m.d)*m.L/2+np.abs(m.n)*r
        if m.typ=='Hub':ext=np.array([r,r])
        x,y=np.mgrid[tuple(slice(math.floor(a/dx),math.ceil(b/dx)) for a,b in zip(m.c-ext,m.c+ext))]
        p=(np.stack([x.ravel(),y.ravel()],axis=1)+.5)*dx
        a,b=m.uv(p);z=m.z+np.sqrt(np.maximum(0,r*r-b*b))
        ok=(abs(a)<m.L/2+1e-9)&(abs(b)<r)
        if m.typ=='Hub':ok=a*a+b*b<r*r;z[:]=6.09
        for (px,py),hi in zip(p[ok],z[ok]):
            if hi>record.get((px,py),(-1,))[0]:record[(px,py)]=(hi,m.tag)
    out=defaultdict(list)
    for (x,y),(z,k) in record.items():out[k].append([x,y,z])
    return {k:np.array(v)for k,v in out.items()}
def skew(r):
    a,b,c=r;return np.array([[0,-c,b],[c,0,-a],[-b,a,0]])
def frame(maxlen=.8,soft=1,dx=.20):
    X,ele,seats,zones=discretize(maxlen,soft)
    n=len(X);ii=np.array([[e[1],e[2]]for e in ele]);dof=(ii[:,:,None]*6+np.arange(6)).reshape(-1,12)
    L,T,B,A,I,R,t,kg=[np.array([e[j]for e in ele])for j in range(3,11)]
    tags=np.array([e[0]for e in ele]);kind=np.array([e[-1]for e in ele])
    Tt=T.transpose(0,2,1);K=Tt@B@T
    Dof=lambda z:np.stack(np.broadcast_arrays(z[:,:,None],z[:,None,:])).reshape(2,-1)
    H=sp.coo_matrix((K.ravel(),Dof(dof)),shape=(6*n,6*n)).tocsc()
    # Spring feet at actual lateral saddle offset. Horizontal bearings are an assumed restraint.
    J=np.array([np.column_stack([np.eye(3),-skew(r)])for _,_,r,_ in seats])
    ss=np.array([i for k,i,*_ in seats]);sd=6*ss[:,None]+np.arange(6)
    S=X[ss]+np.array([r for k,i,r,m in seats])
    force=np.zeros((n,6,7))
    for col in ii.T:np.add.at(force[:,2,0],col,-kg/2)
    # Basis 1 projected area, 2 depth below 6.09 m, 3 post mass, 4 downwind, 5 lateral, 6 added cover-height torque.
    def apply(idx,p,F,j):
        np.add.at(force[:,:3,j],idx,F)
        np.add.at(force[:,3:,j],idx,np.cross(p-X[idx],F))
    area=0
    for k,p in envelope(dx).items():
        i=zones[k];i=i[cKDTree(X[i,:2]).query(p[:,:2])[1]]
        w=np.zeros_like(p);w[:,2]=-dx**2;area+=len(p)*dx**2
        apply(i,p,w,1);apply(i,p,w*(6.09-p[:,2,None]),2)
    # Transfer all crest post loads, including eccentricity, for this sensitivity.
    pt=np.c_[posts[:,:2],np.full(len(posts),6.09)];idx=cKDTree(X[:,:2]).query(pt[:,:2])[1]
    for j in range(3):
        w=np.zeros_like(pt);w[:,0 if j==2 else 2]=posts[:,2+j]*(1000 if j==2 else -1000 if j else -1)
        apply(idx,pt,w,j+3)
    np.add.at(force[:,4,6],idx,posts[:,4]*1000)
    # Closed thin-wall approximation. Free longitudinal strain includes transverse contraction.
    active=~np.isin(kind,['Link','Hub'])
    thrust=(np.pi*R*R-nu*A*R/t)*active
    fixed=np.zeros((len(L),12));fixed[:,0]=-thrust;fixed[:,6]=thrust
    def stack(a):
        f=np.zeros(6*n);np.add.at(f,dof.ravel(),a.ravel());return f
    axial=stack((Tt@fixed[:,:,None])[:,:,0])
    saved={}
    def solve(key,world='Earth',inches=0,p=101.325,wet=False,piers=False,move=False,wind=1.,factor=1.):
        g,density,ambient={'Earth':(9.81,2100 if wet else 1800,101.325),'Moon':(1.624,1500,0),'Mars':(3.71,1500,.6)}[world]
        h=inches*.0254;dp=(p-ambient)*1000
        load=force[:,:,0]*g
        if h:
            soil=density*g
            load=load+force[:,:,1]*(h*soil+(1000+wet*150*g if world=='Earth'else 0))+force[:,:,2]*soil+force[:,:,3]*g
            if world=='Earth':load+=wind*force[:,:,4]+force[:,:,5]+h*force[:,:,6]
        F=load.ravel()+axial*dp
        sup=np.array([typ!='Pier'or piers==True or (piers=='Pair' and k in ['TN-W','TN-E']) for k,_,_,typ in seats])
        stiff=sup[:,None]*factor*np.array([2e7,2e7,2e8])
        base=np.zeros((len(ss),3))
        if move:base[[k=='F-W06' and (X[i,0]<-44.25) for k,i,r,typ in seats],2]=-.005
        if (piers,factor) not in saved:
            Ks=J.transpose(0,2,1)@(stiff[:,:,None]*J)
            M=sp.coo_matrix((Ks.ravel(),Dof(sd)),shape=H.shape).tocsc()+H
            saved[piers,factor]=splu(M,permc_spec='MMD_AT_PLUS_A')
        d=saved[piers,factor].solve(F+np.bincount(sd.ravel(),weights=((J.transpose(0,2,1)@(stiff*base)[:,:,None])[:,:,0]).ravel(),minlength=n*6))
        reactions=stiff*(base-(J@d[sd][:,:,None])[:,:,0])
        delta=load[:,:3].sum(0)+reactions.sum(0)
        torque=(load[:,3:]+np.cross(X,load[:,:3])).sum(0)+np.cross(S,reactions).sum(0)
        err=np.max(abs(delta))/abs(load[:,2].sum());mer=np.max(abs(torque))/abs(load[:,2].sum())/70
        assert err<1e-5 and mer<1e-5,(err,mer)
        local=(B@T@d[dof][:,:,None])[:,:,0]-fixed*dp
        N=local[:,6];bend=np.maximum(np.hypot(*local[:,4:6].T),np.hypot(*local[:,10:12].T))
        tors=np.abs(local[:,3]);shear=np.hypot(*local[:,1:3].T)
        hoop=dp*R/t*active;ax=N/A+dp*np.pi*R**2/A*active
        tau=tors*(R+t)/(2*I)+2*shear/A
        vm=np.maximum.reduce([np.sqrt(hoop**2-hoop*a+a**2+3*tau*tau)for a in [ax+bend*(R+t)/I,ax-bend*(R+t)/I]])/1e6
        mm=d.reshape(-1,6)[:,:3]*1e3
        down=-mm[:,2];mv=np.linalg.norm(mm,axis=1)
        by=[]
        for k,i in zones.items():
            u=tags==k
            by.append([k,round(mv[i].max(),6),round(down[i].max(),6),round(vm[u].max(),6),round(bend[u].max()/1000,6)])
        r=reactions[:,2]/1000;bad=r<-.01
        peak=lambda col:max(by,key=lambda v:v[col])[0]
        wh=0 if not h else (posts[:,2].sum()*g/1000+(wind*posts[:,3].sum() if world=='Earth'else 0))
        rec=[key,world,inches,p,ambient,dp/1000,wet,piers,move,wind,factor,len(X),len(ele),sup.sum(),area,kg.sum()/1000,kg.sum()*g/1e6,-load[:,2].sum()/1e6-kg.sum()*g/1e6-wh/1000,wh/1000,-load[:,2].sum()/1e6,load[:,0].sum()/1e6,r.sum()/1000,mv.max(),peak(1),down.max(),vm.max(),peak(3),r.max(),seats[np.argmax(r)][0],r[sup].min(),bad.sum(),-r[bad].sum(),err*1e6,mer*1e6]
        return rec,by,mm,vm,bend/1000,reactions/1000,sup
    return solve,X,ii,ele,S,seats
cols='Key,World,Cover in,Inside absolute kPa,Outside absolute kPa,Difference kPa,Wet,Added piers,Settle 5mm,Wind sign,Spring scale,Nodes,Elements,Active seats,Crown projection m2,Equivalent mass t,Gravity MN,Soil snow pond MN,PV and wind down MN,Total down MN,Wind lateral MN,Reaction MN,Peak displacement mm,Movement tag,Max down mm,Equivalent stress MPa,Stress tag,Max reaction kN,Reaction tag,Min reaction kN,Tension seats,Hold down kN,Force residual ppm,Moment residual ppm'.split(',')
def polylines(X,ii,dis,stress,moment):
    out=io.StringIO();pr=lambda x:out.write(x+'\n')
    pr('# vtk DataFile Version 3.0\nP11 frame, undeformed m, displacement mm\nASCII\nDATASET POLYDATA')
    pr(f'POINTS {len(X)} float');np.savetxt(out,X,fmt='%.7g')
    pr(f'LINES {len(ii)} {3*len(ii)}');np.savetxt(out,np.c_[np.full(len(ii),2),ii],fmt='%i')
    pr(f'POINT_DATA {len(X)}\nVECTORS movement_mm float');np.savetxt(out,dis,fmt='%.8g')
    pr(f'CELL_DATA {len(ii)}')
    for name,v in [('Equivalent_MPa',stress),('Bending_kNm',moment)]:
        pr(f'SCALARS {name} float\nLOOKUP_TABLE default');np.savetxt(out,v,fmt='%.8g')
    return out.getvalue()
def matrix():
    verify()
    solve,X,ii,ele,S,seats=frame()
    rr=[];zz=[];ss=[];test=[];keys=['Pair-36','Earth-36-1','Wet-36-1','Pier-36','Moon-36-1','Mars-36-B','Wet-36-05','Earth-0-1']
    with zipfile.ZipFile(D/'Assembly-frame.zip','w')as out:
        def calc(*args,**kw):
            r,b,d,v,m,t,s=solve(*args,**kw);k=r[0]
            rr.append(dict(zip(cols,r)))
            zz.extend(dict(zip(['Key','Tag','Displacement mm','Down mm','Equivalent MPa','Moment kNm'],[k,*a]))for a in b)
            if k in keys:
                arcwrite(out,k+'.vtk',polylines(X,ii,d,v,m))
                for j in np.where(s)[0]:
                    ss.append(dict(zip(['Key','Tag','Seat','X m','Y m','Z m','Fx kN','Fy kN','Fz kN'],[k,seats[j][0],seats[j][-1],*S[j],*t[j]])))
        for world in ['Earth','Moon','Mars']:
            for depth in [0,12,36]:
                for name,p in zip(['0','05','A','B','1','2'],[0,50.6625,56.5370074,70.3265214,101.325,202.65]):
                    calc(f'{world}-{depth}-{name}',world,depth,p)
                    if world=='Earth'and depth:calc(f'Wet-{depth}-{name}',world,depth,p,True)
        calc('Pair-36','Earth',36,101.325,True,'Pair')
        calc('Pier-36','Earth',36,101.325,True,True)
        calc('Pier-12','Earth',12,101.325,True,True)
        calc('Settle','Earth',36,101.325,True,move=True)
        calc('Suction','Earth',36,101.325,False,wind=-1.)
        calc('Soft-feet','Earth',36,101.325,True,factor=.5)
        calc('Stiff-feet','Earth',36,101.325,True,factor=2.)
        save('Assembly-seats',ss)
        save('Assembly-members',[dict(zip(['Element','Tag','Type','A','B','Length m','R m','Wall m','Assigned kg'],[j,k,kind,i,l,h,R,t,kg]))for j,(k,i,l,h,T,B,A,I,R,t,kg,kind)in enumerate(ele)])
        for name in ['Assembly-members','Assembly-seats']:arcwrite(out,name+'.csv',(D/(name+'.csv')).read_bytes())
        arcwrite(out,'README.txt','Read VTK as line cells in global metres. Warp by vector movement_mm with factor 0.001 for physical movement in metres. Use Assembly-members.csv to look up zero-based line and point IDs. Equivalent section stress includes line section actions. No joint, weld, saddle or opening stresses.')
    save('Assembly-FEA',rr);save('Assembly-zone-FEA',zz)
    for a,h,soft,dx in [('Mesh-coarse',1.6,1,.20),('Mesh-base',.8,1,.20),('Mesh-fine',.4,1,.20),('Crown-fine',.8,1,.1),('Sleeve-25pct',.8,.25,.2)]:
        fun=frame(h,soft,dx)[0] if a!='Mesh-base'else solve
        q=fun(a,'Earth',36,101.325,True)[0]
        test.append(dict(zip(cols+['Pitch m','Stiffness factor','Projection pitch m'],q+[h,soft,dx])))
    save('Assembly-refinement',test)
    print('Solved',len(rr),len(zz),len(ss))
if __name__=='__main__':matrix()
