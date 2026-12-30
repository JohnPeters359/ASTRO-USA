"""Chronological storage, independent reserve and firm supply options. Run from repository root."""
from engine import *
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
def record(w,d):
    with ZipFile(S/f'{w}-{d}in-PV17.zip')as z:
        return np.loadtxt(z.open(z.namelist()[0]),delimiter=',',skiprows=1,usecols=1,dtype=int)
def item(path,w,d):
    return next(r for r in rows(path) if r['World']==w and (r.get('Cover') or r.get('Hub in'))==str(d))
def count(w,d):
    if w=='Earth':return 8512+(1530 if d else 0)
    return int(item(S/'Offworld-options.csv',w,d)['Modules'])
def design(w,d):
    q,p,_,s,_=source(w,d);n=count(w,d);k=n
    while curve(q,p*k/n,np.inf)[2] is None:
        assert w=='Moon';k+=104
    v=p*k/n;floor=curve(q,v,np.inf)[2]
    pc=up(s.max()*1.2,250)
    while True:
        u=curve(q,v,pc)[2]
        if u is not None and u<=floor+.01:break
        pc+=250
    return k,up(floor*1.15/F,1000),pc,up(s.max()*1.10,50)
def get(w,d):
    n,a,b,c=design(w,d)
    if d:
        _,x,y,z=design(w,48-d);a=max(a,x);b=max(b,y);c=max(c,z)
    return n,a,b,c
def events(a):
    h=np.where(a>.001)[0]
    if not len(h):return [0,0,'']
    steps=np.diff(np.r_[h,h[0]+len(a)])
    idx=np.where(steps!=1)[0]
    longest=len(a)if not len(idx)else int(np.diff(np.r_[idx,idx[0]+len(h)]).max())
    return [len(h),longest,h[0]]
def first(a):
    h=np.flatnonzero(a)
    return int(h[0]+1)if len(h)else None
def pack_trace(w,d,q,p,alt,base,adverse,designOut):
    buf=io.StringIO()
    hdr='Hour,Load kW,PV kW,Adverse PV kW,Option PV kW'
    for case in ['Issued','Adverse','Option']:
        hdr+=','+','.join(case+' '+t for t in ['end kWh','charge kW','discharge kW','spill kW','need kW'])
    np.savetxt(buf,np.column_stack([np.arange(len(q)),q,p,source(w,d)[2],alt]+[o[j]for o in (base,adverse,designOut)for j in [0,1,2,3,5]]),delimiter=',',header=hdr,comments='',fmt=['%d']+['%.5f']*19)
    key=f'{w}-{d}in-B18'
    with ZipFile(D/(key+'.zip'),'w')as z:
        z.writestr(ZipInfo(key+'.csv',(2026,12,30,0,0,0)),buf.getvalue().encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
def match(q,p,s,out,cap,pc,rte=RTE):
    b,c,t,r,u,g=out
    assert max(abs(p+t+u+g-q-c-r))<.00001
    assert max(abs(np.diff(np.r_[s,b])-c*math.sqrt(rte)+t/math.sqrt(rte)))<.00001
    assert -1e-6<=out.min() and b.max()<=cap+.0001 and max(c.max(),t.max())<=pc+.0001
    assert abs(b[-1]-s)<.001
def compact(a):
    if isinstance(a,np.integer):return int(a)
    if isinstance(a,(float,np.floating)):return round(float(a),4)
    if isinstance(a,list):return [compact(v)for v in a]
    if isinstance(a,dict):return {k:compact(v)for k,v in a.items()}
    return a
def study(w,d):
    n=count(w,d);k,name,pc,rating=get(w,d);cap=F*name
    q,p,bad,storm,core=source(w,d);alt=p*k/n
    e=item(D/'Protection.csv',w,d)
    E=int(e['Each protected installed kWh']);N=int(e['Transition installed kWh'])
    pk=item(S/'Independent-peaks.csv',w,d)
    lamp=float(pk['Lamp fault kW']);heat=float(pk['Cold 12h heat alone kW'])
    ref=curve(q,p,np.inf,.90)[2];orig=curve(q,p,np.inf);trial=curve(q,alt,pc)
    assert cap>=trial[2]*1.15-.03
    case={'n':n,'k':k,'name':name,'use':cap,'pc':pc,'rated':rating,'ref':ref,'orig':orig[2],'margin':orig[0],'floor':trial[2],'e':{key:float(v)for key,v in list(e.items())[2:]},'cases':{},'sens':[]}
    designs.append([w,d,n,k,ref,orig[0],orig[2],*trial[2:],name,cap,cap*ETA,pc,rating,E,N,name+2*E+N,q.max(),storm.max(),lamp,heat])
    print(w,d,n,k,name,pc,rating,round(orig[0]/1000,2),round(trial[2]/1000,3),flush=True)
    for layout,v in [('Issued',p)]+([('Option',alt)] if n!=k else []):
        for eta in (.8,.85,.9):
            for power in sorted({250,500,750,1000,1250,1500,1750,2000,2500,3000,pc,math.inf}):
                net,block,low,start,span=curve(q,v,power,eta)
                limits.append([w,d,layout,eta,power if power!=np.inf else 'Free',net,block,low,start,span])
    for label,rt,life,temp,pf,extra in [('Fresh',.85,1,1,1,0),('Aged',.85,.8,1,1,0),('Design',.85,.8,.9,1,0),('Cold',.85,.8,.75,.75,0),('Low efficiency',.80,.8,.9,1,0),('High efficiency',.90,.8,.9,1,0),('Auxiliary',.85,.8,.9,1,5),('Half converter',.85,.8,.9,.5,0)]:
        usable=name*.8*life*temp
        a,o=recurring(q+extra,alt,usable,pc*pf,rt)
        match(q+extra,alt,a,o,usable,pc*pf,rt)
        sens.append([w,d,k,label,rt,life,temp,pf,extra,usable,pc*pf,a,o[0].min(),o[5].sum(),o[5].max(),o[2].sum()/math.sqrt(rt)/usable])
        case['sens'].append([label,usable,o[5].sum(),o[0].min()])
    # Recovery of dedicated emergency banks, each at its own worst draw. No double use of source headroom.
    a=max(float(e['Core kWh']),float(e['Protected kWh']))
    b=float(e['Transition kWh']);hours=a/RTE/int(e['Each protected PCS kW'])+b/RTE/int(e['Transition PCS kW'])
    spare=rating-storm.max()
    recovery.append([w,d,a/RTE,b/RTE,hours,spare,a/RTE/min(spare,int(e['Each protected PCS kW']))+b/RTE/min(spare,int(e['Transition PCS kW'])),cap/ETA,cap/ETA/pc,cap/ETA/spare,cap*ETA/q.mean(),sums(q,72).max()])
    per=record(w,d);assert np.all(np.diff(per)>=0)
    paths={};labels=['Base','Adverse']
    if w=='Earth':labels+=['Snow','One field']+(['No upper PV']if d else [])
    if n!=k:labels+=['Extra rows','Extra + adverse']
    labels+=['Stress','Stress + adverse','Stage 17 severe','No PV','Core only']
    for label in labels:
        load,v=supply(w,d,label)
        if label.startswith('Extra'):v=(p if label=='Extra rows' else bad)*k/n
        if label=='Stage 17 severe':
            load=storm;v=bad if w=='Mars' else p*0 if w=='Moon' else p.copy()
            if w=='Earth':v[312:384]*=.18
        s,out=recurring(load,v,cap,pc)
        match(load,v,s,out,cap,pc)
        st,c,t,r,_,g=out;paths[label]=out
        m=st.argmin();f=first(np.roll(st,-m-1)>cap-.001)
        net,block,low,_,_=curve(load,v,pc)
        if low is not None:assert (low<=cap+.01)==(g.sum()<.01)
        else:assert g.sum()>.001
        energy=load.sum();j=int(sums(g,72).argmax())
        dispatch.append([w,d,label,len(load),energy,v.sum(),np.minimum(load,v).sum(),s,st.min(),st[-1],c.sum(),t.sum(),c.sum()-t.sum(),r.sum(),g.sum(),g.max(),*events(g),j,sums(g,72)[j],net,block,low,c.max(),t.max(),m,f])
        series=[]
        for title,start in [('Empty',0),('Half',cap/2),('Full',cap),('Recurring',s)]:
            z=run(load,v,cap,pc,initial=start)
            restart.append([w,d,label,title,start,z[0,-1],z[5,:72].sum(),z[5].sum(),first(z[0]>cap-.001)])
        for size in [0,150,rating]:
            u=np.minimum(g,size);loss=g-u
            backup.append([w,d,label,size,u.sum(),loss.sum(),loss.max(),*events(loss),sums(u,72).max(),sums(loss,72).max()])
        # periods + daily December breakdown, with independent start and end
        for period in range(1,13):
            ii=np.flatnonzero(per==period)
            left=s if ii[0]==0 else st[ii[0]-1]
            part=[load[ii].sum(),v[ii].sum(),left,st[ii].min(),st[ii[-1]],g[ii].sum(),np.minimum(g[ii],150).sum(),np.minimum(g[ii],rating).sum(),g[ii].max()]
            series.append(part)
            periods.append([w,d,label,period,len(ii),*part,r[ii].sum(),c[ii].sum(),t[ii].sum(),curve(load[ii],v[ii],pc)[0]])
        dt=[]
        if w=='Earth':
            for h in range(len(v)-744,len(v),24):
                sl=slice(h,h+24);dt.append([st[sl].min(),st[h+23],g[sl].sum(),np.minimum(g[sl],150).sum(),np.minimum(g[sl],rating).sum()])
        case['cases'][label]={'periods':series,'dec':dt,'start':s,'trough':st.min(),'recharge':f,'spill':r.sum(),'charge':c.sum(),'discharge':t.sum(),'gap':g.sum(),'peak':g.max(),'hours':events(g)[0],'empty':restart[-4][-2],'full':restart[-2][-2],'low':low,'net':net}
    target=paths.get('Extra rows',paths['Base'])
    assert target[5].sum()<.001
    pack_trace(w,d,q,p,alt,paths['Base'],paths['Adverse'],target)
    web[w][d]=compact(case)
dispatch=[];periods=[];designs=[];limits=[];restart=[];backup=[];recovery=[];sens=[]
web={w:{}for w in WORLDS}
if __name__=='__main__':
    for w in WORLDS:
        for d in COVERS:study(w,d)
    save('Bank-options','World,Cover,Issued modules,Trial modules,Stage17 floor kWh,Issued AC margin kWh,Issued floor kWh,Trial floor kWh,Draw start,Draw hours,Working nameplate kWh,Accessible kWh,Delivered kWh,Working PCS kW,Alternate kW,Each A or B kWh,N kWh,All banks kWh,Full kW,Severe kW,Lamp fault kW,Cold heat only kW',designs)
    save('Converter','World,Cover,Layout,RTE,PCS kW,Margin kWh,Peak blocked kW,Floor kWh,Start,Draw hours',limits)
    save('Sensitivity','World,Cover,Modules,Case,RTE,Retained,Temperature,PCS factor,Added kW,Usable kWh,PCS kW,Start kWh,Min kWh,Gap kWh,Peak gap kW,Equivalent usable cycles',sens)
    save('Dispatch','World,Cover,Case,Hours,Load kWh,PV kWh,Direct kWh,Start kWh,Minimum kWh,End kWh,Charge kWh,Discharge kWh,Loss kWh,Spill kWh,Backup need kWh,Peak need kW,Hours short,Longest h,First short hour,Worst 72 start,Worst 72 need kWh,Before capacity margin kWh,Blocked kW,Floor kWh,Peak charge kW,Peak discharge kW,Minimum hour,Refill h',dispatch)
    save('Periods','World,Cover,Case,Period,Hours,Load kWh,PV kWh,Start kWh,Minimum kWh,End kWh,Backup need kWh,150 kW supply kWh,Rated supply kWh,Peak need kW,Spill kWh,Charge kWh,Discharge kWh,Before capacity margin kWh',periods)
    save('Restart','World,Cover,Case,Initial,Start kWh,End kWh,First 72 h gap kWh,Total gap kWh,First full h',restart)
    save('Alternate','World,Cover,Case,AC kW,Energy kWh,Unserved kWh,Peak unserved kW,Hours short,Longest h,First short hour,Worst 72 supply kWh,Worst 72 short kWh',backup)
    save('Recharge','World,Cover,One protected refill AC kWh,N refill AC kWh,Sequential h unconstrained,Headroom kW,Sequential h at headroom,Working refill AC kWh,Working h rated,Working h at headroom,Average full load equivalent h,Peak 72 h load kWh',recovery)
    Path('website/battery-data18.js').write_text('const B18='+json.dumps(web,separators=(',',':'),allow_nan=False)+';\n')
