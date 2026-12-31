"""Conservative first-order implicit transport on time-averaged MAC fluxes."""
from runs import *
def transport(c,dt=10):
    h=c['h'];V=h**3;v=c['v'];p=c['pos'];n=len(p)
    a,b=c['a'],c['b'];q=v*h*h
    qin=c['inj'];sink=c['out'];s=c['ds'];r=c['dr']
    rec=r.sum()
    # Coefficients in m3/s. Cell fraction, mmHg, kg/m3 increments over the supply state.
    D=c['nu']*1.2*h
    fw=q.clip(min=0)+D;back=(-q).clip(min=0)+D
    M=sp.coo_matrix((np.r_[fw,-fw,back,-back],(np.r_[a,b,b,a],np.r_[a,a,b,b])),shape=(n,n))
    M=(M+sp.diags(sink+r+V/dt)).tocsc()
    sl=splu(M,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0,options={'SymmetricMode':True}).solve
    if rec:
        u=sl(s);f=r@u/rec
        assert 0<=f<1
    # Tracer 1 labels all room air. Tracer 2 starts only on the outer side in an open lock.
    field=np.zeros((n,4));field[:,2]=1
    start=c['t']=='Open'
    if start:field[:,3]=(p[:,1]>0)
    base=field.copy()
    forcing=np.zeros_like(field)
    forcing[:,0]=ppm*c['co'];forcing[:,1]=c['vap']
    source=forcing.sum(axis=0);removed=np.zeros(4)
    mean=np.zeros(n);steps=int(3600/dt);series=[];begin=0;external=0.;cap=0.
    assert steps*dt==3600
    for i in range(steps+1):
        time=i*dt
        if i:
            old=field
            field=sl(forcing+old*(V/dt))
            loss=np.zeros(4)
            if rec:
                # Return all carbon and both tracers through the local dryer.
                # Reset vapor to the reference level, limited to 4 g/m3 between inlet and outlet.
                incoming=r@field/rec
                feedback=incoming/(1-f)
                feedback[1]=max(0.,incoming[1]-.004)/(1-f)
                field+=np.outer(u,feedback)
                loss[1]=r@field[:,1]-rec*feedback[1]
                cap=max(cap,loss[1]*3600)
            removed+=dt*(sink@field+loss)
            external+=dt*loss[1]
            mean+=(field[:,0]+old[:,0])/(2*steps)
        rh=50+100*field[:,1]/sat
        if not begin and rh.max()>=100:begin=time
        if time%60==0:
            series.append([time,2+field[:,0].mean(),2+field[:,0].max(),rh.mean(),rh.max(),100*field[:,2].mean(),100*field[:,2].max(),100*field[p[:,1]<0,3].mean() if start else 0.])
    diff=V*(field-base).sum(axis=0)+removed-source*3600
    err=abs(diff)/np.maximum(1e-4,abs(source)*3600+V*base.sum(axis=0))
    assert err.max()<1e-6,err
    assert field[:,2].min()>-1e-6 and field[:,2].max()<1.00001
    assert field[:,0].min()>-2
    return dict(C=mean+2,end=field[:,0]+2,rh=rh,tracer=100*field[:,2],cross=100*field[:,3],series=np.array(series),error=err,removed=removed,start=begin,source=source,water=external,peakDry=cap)
def record(key,c,s):
    u=c['velocity'];speed=np.linalg.norm(u,axis=1);T=c['T'];p=c['pos'];h=c['h']
    band=(p[:,2]>.65)&(p[:,2]<1.85)&~c['canopy']
    a=c['history'][-1];prior=c['history'][-2];change=prior[3] if a[0]-prior[0]<1 else a[3];m=s['C'].argmax();k=s['rh'].argmax()
    S=s['series'];g=global_pos(c['t'],p[m])
    return {'Key':key,'Room':c['t'],'Mode':c['mode'],'World':c['world'],'Pitch m':h,'Cells':len(p),'Volume m3':len(p)*h**3,'Supply m3h':c['inj'].sum()*3600,'Dryer m3h':c['ds'].sum()*3600,'Main ACH':c['inj'].sum()*3600/(len(p)*h**3),'Heat W':c['heat'].sum(),'CO2 gph':c['co'].sum()*3.6e6,'Vapor kgph':c['vap'].sum()*3600,'Mean speed mps':speed.mean(),'P95 speed mps':np.percentile(speed,95),'Mean vertical abs mps':abs(u[:,2]).mean(),'Slow band pct':100*np.mean(speed[band]<.05),'Peak delta K':T.max(),'Mean delta K':T.mean(),'Mean 1h mmHg':s['C'].mean(),'Peak cell 1h mmHg':s['C'].max(),'Min cell 1h mmHg':s['C'].min(),'Peak band 1h mmHg':s['C'][band].max(),'Peak end mmHg':s['end'].max(),'Mean RH22 pct':s['rh'].mean(),'Peak RH22 pct':s['rh'].max(),'First sat s':s['start']or '','Dryer removed kg':s['water'],'Peak drying kgph':s['peakDry'],'Tracer left pct':s['tracer'].mean(),'Tracer 10min pct':S[10,5],'Peak inside pulse pct':S[:,7].max(),'Pulse at 5min pct':S[5,7],'CO2 X m':g[0],'CO2 Y m':g[1],'CO2 Z m':g[2],'Supply balance m3s':abs(c['inj'].sum()-c['out'].sum()),'Max cell imbalance m3s':c['div'],'Scalar balance relative':max(s['error']),'Final velocity change':change,'Heat error K m3':a[7],'Time s':a[0],'Steps':int(a[1]),'Min dt s':c['dtmin'],'Viscosity m2s':c['nu'],'Isothermal forcing':key=='bunk-isothermal','Ignored pockets':c['discard']}
def solve(task):
    key,kw=task;c=load(key);s=transport(c)
    if key in ['bunk-A','wheat-A','outer-A','gym-A','door-A']:
        ref=transport(c,5)
        np.savez(cache/(key+'-ref.npz'),C=ref['C'],rh=ref['rh'],tracer=ref['tracer'])
    np.savez(cache/(key+'-s.npz'),**s)
    row=record(key,c,s)
    print(key,*(round(float(row[k]),4)for k in ['Peak cell 1h mmHg','Peak RH22 pct','Tracer left pct','Final velocity change']),flush=True)
    return row
def export():
    with ProcessPoolExecutor(int(os.getenv('FLOW_JOBS','3')))as pool:
        records=list(pool.map(solve,cases))
    save('Cases',records)
    hist=[];series=[];gr=[];con=[];dtr=[]
    for j,(key,kw)in enumerate(cases):
        c=load(key);s=np.load(cache/(key+'-s.npz'))
        for h in c['history']:
            hist.append(dict(zip(['Case','s','Step','Max divergence m3s','Velocity L2 change','Peak face speed mps','Max delta K','Mean delta K','Heat closure K m3'],[key,*h])))
        for a in s['series']:
            series.append(dict(zip(['Case','s','Mean CO2 mmHg','Max CO2 mmHg','Mean RH22 pct','Max RH22 pct','Mean remaining pct','Max remaining pct','Outer pulse in inner pct'],[key,*a])))
        for port1 in c['ports']:
            gr.append(dict(zip(['Case','Room','Loop','m3h','Supply local x','Supply local y','Supply local z','Return local x','Return local y','Return local z','Inlet cells','Outlet cells'],[key,*port1])))
        for i,v in enumerate(['CO2 mmHg m3','Vapor kg','All tracer m3','Outer tracer m3']):
            z0=(len(c['pos']))if i==2 else ((c['pos'][:,1]>0).sum() if i==3 and c['t']=='Open'else 0)
            before=z0*c['h']**3;add=s['source'][i]*3600;rem=s['removed'][i]
            after=c['h']**3*[np.sum(s['end']-2),np.sum((s['rh']-50)*sat/100),np.sum(s['tracer']/100),np.sum(s['cross']/100)][i]
            con.append(dict(zip(['Case','Increment basis','Initial','Added','Removed','Final','Residual','Relative error'],[key,v,before,add,rem,after,before+add-rem-after,s['error'][i]])))
        if key in ['bunk-A','wheat-A','outer-A','gym-A','door-A']:
            ref=np.load(cache/(key+'-ref.npz'))
            dtr.append(dict(zip(['Case','Max cell CO2 difference mmHg','Max RH difference points','Max tracer difference points'],[key,*[abs(s[a]-ref[a]).max()for a in ['C','rh','tracer']]])))
    for k,v in [('Iteration',hist),('Minute-history',series),('Grilles',gr),('Balance',con),('Scalar-step',dtr)]:save(k,v)
    series=[]
    for group in ['bunk','wheat','outer','gym','door']:
        r=next(q for q in records if q['Key']==group+'-A')
        for q in records:
            if q['Key'].startswith(group+'-')and q['Key'].split('-')[1]in ['A','coarse','fine','dt','long','mix']:
                out=dict(Case=q['Key'],Reference=r['Key'])
                for col in ['Pitch m','Time s','Viscosity m2s','Cells','Steps','Volume m3','Mean speed mps','Peak cell 1h mmHg','Peak RH22 pct','Tracer left pct','Peak delta K']:
                    out[col]=q[col]
                    if col in ['Mean speed mps','Peak cell 1h mmHg','Peak RH22 pct','Tracer left pct','Peak delta K']:out['Difference '+col]=q[col]-r[col]
                series.append(out)
    save('Sensitivity',series)
if __name__=='__main__':export()
