"""Conservative scalar update including all active dryer recirculation paths."""
from building import *
def loadflow(name):
    with (cache/('Global-'+name+'.pkl')).open('rb') as f:return pickle.load(f)
def scalars(c,dt=60):
    h=c['h'];V=h**3;own=c['own'];n=len(own)
    a,b=c['a'],c['b'];q=c['v']*h**2;D=c['nu']*1.2*h
    fw=q.clip(min=0)+D;rv=(-q).clip(min=0)+D
    sink=c['out'];r=c['dr'];s=c['ds']
    M=sp.coo_matrix((np.r_[fw,-fw,rv,-rv],(np.r_[a,b,b,a],np.r_[a,a,b,b])),shape=(n,n))
    M=(M+sp.diags(sink+r+V/dt)).tocsc()
    sl=splu(M,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options={'SymmetricMode':True}).solve
    ids=np.where(r>0)[0];source={own[j]:j for j in np.where(s>0)[0]}
    inlets=np.array([source[own[j]]for j in ids],int)
    assert np.allclose(s[inlets],r[ids])
    k=len(ids)
    # Compute the multi-loop return operator once. Bound dryer removal per pass by a 4 g/m3 change.
    if k:
        U=np.empty((n,k),order='F')
        for g in range(0,k,4):
            l=min(g+4,k);b1=np.zeros((n,l-g));b1[inlets[g:l],np.arange(l-g)]=r[ids[g:l]]
            U[:,g:l]=sl(b1)
        H=U[ids];J=np.linalg.inv(np.eye(k)-H)
        assert H.sum(1).max()<1
    force=np.zeros((n,4));force[:,0]=c['co']*ppm;force[:,1]=c['vap']
    field=np.zeros_like(force);field[:,2]=1
    west=np.array([m.zone=='W'for m in members])[own]
    core=np.array([m.zone=='C'for m in members])[own]
    field[west,3]=1
    original=field.sum(0)*V
    removed=np.zeros(4);ext=0.;mean=np.zeros(n);series=[];onset=np.zeros(269,int)
    steps=3600//dt
    assert steps*dt==3600
    for j in range(steps+1):
        if j:
            old=field
            field=sl(force+old*(V/dt))
            if k:
                u=field[ids];fb=J@u
                wet=u[:,1]-.004;g=wet>0
                for rep in range(k+1):
                    z=np.zeros(k)
                    if g.any():z[g]=np.linalg.solve((np.eye(k)-H)[g][:,g],wet[g])
                    new=wet+H@z>0
                    if (new==g).all():break
                    g=new
                else:raise ValueError('dryer active set')
                fb[:,1]=z;field+=U@fb
                dry=(field[ids,1]-z)
                assert dry.min()>-1.e-8 and dry.max()<=.004000001
                amount=dt*(r[ids]@dry)
                removed[1]+=amount;ext+=amount
            removed+=dt*(sink@field)
            mean+=(old[:,0]+field[:,0])/(2*steps)
        rh=50+100*field[:,1]/sat;wet=np.unique(own[rh>=100])
        onset[wet[onset[wet]==0]]=j*dt
        series.append([j*dt,2+field[:,0].mean(),2+field[:,0].max(),rh.mean(),rh.max(),(onset>0).sum(),100*field[:,2].mean(),100*field[core,3].mean(),100*field[core,3].max(),ext])
    add=force.sum(0)*3600;final=field.sum(0)*V
    error=np.abs(original+add-removed-final)/np.maximum(1,np.abs(force).sum(0)*3600+original)
    assert error.max()<1e-6,error
    assert field[:,2:].min()>-1e-6 and field[:,2:].max()<1.000001
    assert (field[:,0]+2).min()>=0
    return dict(C=2+mean,rh=rh,original=100*field[:,2],west=100*field[:,3],end=field[:,0]+2,sat=onset,history=np.asarray(series),balance=np.array([original,add,removed,final,error]),dry=ext)
def compute(n):
    d=loadflow(n);t=perf_counter()
    out=scalars(d);np.savez(cache/('Result-'+n+'.npz'),**out)
    print('scalar',n,round(perf_counter()-t,1),out['history'][-1].round(5),out['C'].max(),flush=True)
    if n=='Duty':
        x=scalars(d,30)
        np.savez(cache/'Results-half.npz',**x)
        print('step check',*[abs(out[k]-x[k]).max()for k in ['C','original','rh']])
if __name__=='__main__':
    import time
    for n in sys.argv[1:] or runs:
        p=cache/('Global-'+n+'.pkl')
        while not p.exists():time.sleep(3)
        time.sleep(1);compute(n)
