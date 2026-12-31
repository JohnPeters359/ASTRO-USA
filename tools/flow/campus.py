"""A single connected 3-D staggered domain with a flux mask at each bulkhead."""
from whole import *
from solver import run,worlds,atm,ppm,sat,stencil,sp,splu
from runs import cache
from time import perf_counter
idx={m.tag:j for j,m in enumerate(members)}
def space(h):
    axes=[h*(np.arange(math.floor(a/h),math.ceil(b/h))+.5) for a,b in [(-66,66),(-68,49),(0,4.5)]]
    grid=np.full(tuple(map(len,axes)),-1,dtype='i2')
    openings={}
    pts,ties=connections()
    def border(i,j,p,d,slot):
        openings[tuple(sorted([i,j]))]=(p,d,slot)
    # Place long galleries first. Room boundaries take precedence at branch joins.
    for m in sorted(members,key=lambda m:m.typ!='Hall'):
        u=m.L/2;R=m.R;i=idx[m.tag]
        ext=np.abs(m.d)*u+np.abs(m.n)*R
        if m.typ=='Hub':ext[:]=2.25
        a,b=tuple(np.flatnonzero(abs(axes[j]-m.c[j])<=ext[j]+h)for j in range(2))
        sub=np.ix_(a,b,np.arange(len(axes[2])))
        x,y,z=np.meshgrid(axes[0][a],axes[1][b],axes[2],indexing='ij')
        s,w=m.uv(np.stack([x,y],axis=-1))
        ok=(s>=-u-1e-7)&(s<u-1e-7)&(w*w+(z-m.z+1.5308)**2<R**2)
        if m.typ=='Hub':ok=(x*x+y*y<2.03**2)&(z<4.3842)
        if m.tag=='AL-Outer':ok|=(x>1.2)&(x<2.1)&(abs(y-42.86)<.6)&(z<2.1)
        if m.typ in ['Room','Lock']:
            ok&=(abs(s)<u-.17)|((abs(w)<.6)&(z<2.1))
        grid[sub]=np.where(ok,i,grid[sub])
    # Fill the fluid neck across subcell centreline gaps up to the receiving gallery.
    for k,a,l,b in ties:
        m=bytag[k];p=m.at(a);d=m.d*np.sign(a);i,j=idx[k],idx[l]
        border(i,j,p,d,'door' if m.typ in ['Room','Hub']else 'neck')
        A,B=[np.flatnonzero(abs(axes[r]-p[r])<1.6) for r in range(2)]
        sub=np.ix_(A,B,np.arange(len(axes[2])))
        x,y,z=np.meshgrid(axes[0][A],axes[1][B],axes[2],indexing='ij')
        s,w=m.uv(np.stack([x,y],axis=-1));s=(s-a)*np.sign(a)
        ok=(s>=-.33)&(s<1.25)&(abs(w)<.60)&(z<2.1)&(grid[sub]<0)
        grid[sub]=np.where(ok,np.where(s<0,i,j),grid[sub])
    ends=defaultdict(list)
    for i,m in enumerate(members):
        for s in [-m.L/2,m.L/2]:ends[tuple(m.at(s).round(7))].append(i)
    for key,q in ends.items():
        if len(q)<2:continue
        assert len(q)==2
        i,j=q
        border(i,j,np.array(key),members[i].d,'full' if members[i].typ=='Hall' else 'door')
    mask=grid>=0;own=grid[mask]
    pos=np.column_stack([v[a]for v,a in zip(axes,np.where(mask))])
    counts=Counter()
    def iface(a,b,axis):
        good=own[a]==own[b];ii=np.flatnonzero(~good)
        pairs=np.sort(np.c_[own[a[ii]],own[b[ii]]].astype(int),axis=1)
        codes=pairs[:,0]*1000+pairs[:,1]
        for w in np.unique(codes):
            pair=divmod(int(w),1000)
            if pair not in openings:continue
            p,d,slot=openings[pair]
            sel=ii[codes==w];cc=(pos[a[sel]]+pos[b[sel]])*.5
            t=(cc[:,:2]-p)@np.array([-d[1],d[0]])
            ok=np.ones(len(sel),bool) if slot=='full'else ((abs(t)<.6)&(cc[:,2]<2.1)) if slot=='door'else (t*t+(cc[:,2]-1.05)**2<1.25**2)
            if abs(d[axis] if axis<2 else 0)>.5:
                good[sel]=ok;counts[pair]+=int(ok.sum())
        return good
    return axes,mask,pos,own,iface,counts,openings
def configure(h,mode,world):
    axes,mask,pos,own,iface,counts,openings=space(h)
    n=len(own);air,g=worlds[world];rho=sum(gas(atm[air],j)for j in ['O2','N2','CO2','H2O'])
    gr=[np.flatnonzero(own==j)for j in range(269)]
    inj,out,ds,dr,heat,co,vap=np.zeros((7,n))
    dryid=np.full(n,-1,'i2');mom=np.zeros((n,3));canopy=np.zeros(n,bool)
    ports=[]
    def nearest(k,p):
        ids=gr[idx[k]];delta=np.linalg.norm(pos[ids]-p,axis=1);return ids[np.argmin(delta)],delta.min()
    for p in read('flow/Terminals'):
        if p['Train'][-1]!=('B'if mode=='B'else 'A'):continue
        k=p['Room'];dry=p['Circuit']=='dry'
        if mode=='off'or (mode=='west'and k.startswith('F-W')and dry):continue
        q=float(p['Flow m3h'])/3600
        def pick(r):return nearest(k,np.array([float(p[r+' '+d])for d in 'XYZ'])-[0,0,1.5308])
        a,da=pick('Supply');b,db=pick('Return')
        assert a!=b and max(da,db)<h*1.5
        (ds if dry else inj)[a]+=q;(dr if dry else out)[b]+=q
        if dry:dryid[[a,b]]=idx[k]
        mom[a]+=q*float(p['Face mps'])*np.array([float(p['Jet '+c])for c in 'XYZ'])
        ports.append([k,p['Circuit'],q*3600,a,b,da,db])
    litcount=0
    for k,a1 in cycles.items():
        ids=gr[idx[k]];s,w=bytag[k].uv(pos[ids,:2]);z=pos[ids,2]
        leaves=ids[(abs(w)>.77)&(abs(s)<3.6)&(z>.28)&(z<2.34)]
        assert len(leaves);canopy[leaves]=True
        lit=float(a1['Lit h']);on=(16-float(a1['Start h']))%24<lit;litcount+=on
        dp=lit if on else 24-lit
        vap[leaves]=float(a1['Mean water kg per day'])*(.8 if on else .2)/dp/3600/len(leaves)
        co[leaves]=float(a1['Reference net CO2 kg per d'])*float(a1['Age mean 90d'])*(-1.1 if on else .1)/dp/3600/len(leaves)
        heat[leaves]=.15*(370+int(on)*float(lighting[k]['LED on kW'])*1000)/len(leaves)
    # Two exercising/recovering, two in the galley, one in the lab, one in the lounge.
    for k,people in [('C-A5',2),('U-B4',2),('U-A5',1),('U-B5',1)]:
        for i in range(people):
            m=bytag[k];p=np.r_[m.c+m.n*(i-.5)*1.1,1.49];ids=gr[idx[k]]
            w=np.exp(-.5*np.sum((pos[ids]-p)**2,axis=1)/.24**2);w/=w.sum()
            exercise=k=='C-A5'
            heat[ids]+=w*(180 if exercise else 85)
            co[ids]+=w*(.343108284/2 if exercise else .25981206/6)/3600
            vap[ids]+=w*(.29 if exercise else .56908159/6)/3600
    return dict(xyz=axes,mask=mask,pos=pos,coord=np.stack(np.where(mask),axis=1),canopy=canopy,discard=0,inj=inj,out=out,ds=ds,dr=dr,mom=mom,heat=heat,co=co,vap=vap,g=g,rho=rho,ports=ports,own=own,dryid=dryid,interface=iface,counts=counts,openings=openings,lit=litcount)
def testmesh(h):
    a=configure(h,'A','Earth')
    i,j,*rest=stencil(a['mask'],a['interface']);B=rest[-1]
    n,lab=sp.csgraph.connected_components(B@B.T,directed=False)
    print(h,len(lab),n,len(a['openings']),len(a['counts']),np.sort(np.bincount(lab))[-4:],len(a['ports']),a['lit'],sum(a['ds'])*3600)
    print('missing',[(members[i].tag,members[j].tag)for i,j in a['openings']if not a['counts'][i,j]][:6])
    if n>1:print(Counter(members[i].tag for i in a['own'][lab!=np.bincount(lab).argmax()]).most_common(7))
if __name__=='__main__':
    for h in [.6,.5,.4]:testmesh(h)
