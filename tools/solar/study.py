"""Reconcile source demand and generation at identical hours. Retain both energy and chronology."""
from plan import *
import hashlib
def pack(a):return np.rint(a*100).astype(int).tolist()
def kwh(a):return float(np.sum(a)/1000)
def write_trace(w,d,x):
    f=io.StringIO();f.write('Hour,Period,Full input kW,PV AC kW,Adverse PV kW,Direct kW,Surplus kW,Unserved before storage kW,Uncapped usable storage change kWh,Peak load kW,Critical load kW\n')
    np.savetxt(f,np.column_stack(x),fmt=['%d','%d']+['%.4f']*(len(x)-2),delimiter=',')
    name=f'{w}-{d}in-PV17'
    with zipfile.ZipFile(D/(name+'.zip'),'w')as z:
        z.writestr(zipfile.ZipInfo(name+'.csv',(2026,12,29,0,0,0)),f.getvalue().encode(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=8)
def window(w,d,tag,q,pv):
    lack,spare=paths(q,pv)
    balance=cash(q,pv);v=draw(q,pv)
    cyc=cyclic(q,pv)
    z=np.flatnonzero(pv>1.e-9);night=np.diff(np.r_[-1,z,len(pv)])-1
    dur=int(night.max());start=int(np.r_[-1,z][night.argmax()]+1)
    tt,hh=interval(-balance,72)
    return [w,d,tag,len(q),kwh(q),kwh(pv),sum(pv)/sum(q)*100,kwh(np.minimum(q,pv)),kwh(lack),kwh(spare),kwh(balance),lack.max(),spare.max(),dur,start,kwh(q[start:start+dur]),tt,hh/1000,v[0]/1000,v[1]/1000,v[2],v[3],cyc/1000 if cyc is not None else 'Net deficit']
def score(q,pv):
    u,v=paths(q,pv)
    return [kwh(q),kwh(pv),100*pv.sum()/q.sum(),kwh(np.minimum(q,pv)),kwh(u),kwh(v),kwh(cash(q,pv)),100*(pv.sum()-.1*v.sum())/q.sum()]
def solve():
    current()
    g=ground();r=cap();orig=earth(34,4.3,30,1)*6240*PAN
    compact=earth(67,3.224,40,1)*26*40*8*PAN
    q=load('Earth',12);dec=slice(-744,None)
    econ={'Bill':[],'Ground':[]};sweep=[];candidates=[]
    def option(label,n,t,p,z):
        a=p+z
        candidates.append([label,n,t,(n+t)*PAN,kwh(a),*score(q[dec],a[dec])])
    option('P04 issued 34 deg',6240,0,orig,0.)
    option('P04 plus crest',6240,totalR,orig,r)
    option('P04 at 67 deg plus crest',6240,totalR,earth(67,4.3,30,1)*6240*PAN,r)
    option('P04 dense 67 deg plus crest',8320,totalR,compact,r)
    # Canopy comparison replaces the two ground arrays. Larger fixed lanes and 22 rows.
    canopy=earth(34,5.9,22,1)*22*4*28*2*PAN
    option('Raised canopy plus crest',4928,totalR,canopy,r)
    option('P05 ground only',totalG,0,g,0.)
    option('P05 crest only',0,totalR,np.zeros_like(r),r)
    option('P05 ground and crest',totalG,totalR,g,r)
    roofparts=[['Outer W and E',756,EP,18,21,2],['South',468,SP,9,52,1],['Inner W and E',306,SP,9,17,2]]
    save('Crest-blocks','Region,Modules,Row pitch m,Rows per block,Modules per row,Blocks',roofparts)
    seasons='Demand MWh,PV MWh,Gross pct,Direct MWh,Residual MWh,Surplus MWh,After shift balance MWh,Equivalent pct incl shift'
    save('Purdue-layouts','Proposal,Ground modules,Crest modules,DC kWp,Year PV MWh,'+seasons,candidates)
    # Same 4 banks, 3 m plot border, 1.5 m wider middle passage. Quantize pitch down to mm.
    # Compare a maintained 2.8m service gap and a tighter 2.5m variant.
    for side in (134,138,142):
        cols=int(((side-6-3*2.25)/4+GAP)/(WID+GAP))
        for angle in (34,67,0):
            a=angle or 34
            for n in range(26,45):
                pitch=math.floor((side-7.5-dep(a))/(n-1)*1000)/1000
                lane=pitch-dep(a)
                if lane<2.5:continue
                ng=n*cols*8
                output=earth(angle,pitch,n,1)*ng*PAN+r
                scores=[kwh(cash(load('Earth',d)[dec],output[dec])) for d in (12,36)]
                sweep.append([side,n,cols,angle or 'winter 67 summer 34',pitch,lane,ng,totalR,ng+totalR,kwh(output),kwh(output[dec]),*scores,lane>=2.8])
    save('Spacing-sweep','Pad side m,Rows,Modules per bank,Tilt deg,Pitch m,Row gap m,Ground modules,Crest modules,All modules,Year PV MWh,Dec PV MWh,Dec shifted balance 12in MWh,Dec shifted balance 36in MWh,Gap at least 2.8 m',sweep)
    save('Yield-basis','Month,Days,DC 34 kWh per kWp day,DC 67 kWh per kWp day,Snow loss pct,Ground AC MWh,Crest AC MWh',
         [[i+1,MD[i],YIELD[34][i],YIELD[67][i],SNOW[i]*100,agg('Earth',g)[i]/1000,agg('Earth',r)[i]/1000] for i in range(12)])
    # Exact December dispatch tests. Seed at usable capacity. Include a zero-start row.
    trials=[];battery=[];worlds={};tab=[];cycles=[];comparators=[];cold=[];files=[]
    for w,n in WORLDS.items():
        b=bins(w);h=np.arange(n)
        e=w=='Earth';bands=worlds[w]={'loads':{},'period':np.bincount(b).tolist(),'rating':{},'traces':{}}
        if e:
            bands['traces']=dict(pads=pack(g),crest=pack(r),p04=pack(orig),tight=pack(compact))
        else:
            for mode,tracking in [('fixed',False),('track',True)]:
                for adverse in (False,True):
                    unit=cosmic(w,tracking,adverse)
                    bands['traces'][mode+('Bad'if adverse else '')]=pack(unit*1000)
        for d in DEPTHS:
            for mode in ('Full','Peak','Critical'):
                z=P/f'{w}-{d}in-{mode}.zip';files.append([z.name,hashlib.sha256(z.read_bytes()).hexdigest(),n,mode])
            q=load(w,d);peak=load(w,d,'Peak');crit=load(w,d,'Critical')
            bands['loads'][d]=pack(q)
            if e:
                top=r if d else r*0
                out=g+top;bad=out*np.where(b==11,.71,1)
                blackout=out.copy();blackout[-336:-264]=0
                bands['rating'][d]=[totalG+(totalR if d else 0)]
                tests=[('P05',out),('Dim December',bad),('Dec 18 to 20 snow',blackout),('PV1 lost',.5*g+top),('Crest isolated',g),('P04 plus crest',orig+top),('P04',orig),('Dry panels',earth(67,GP,38,1,loss=False)*totalG*PAN+top/(1-SNOW[b]))]
                for label,p in tests:
                    vals=p[dec];m=q[dec];k=draw(m,vals)
                    trials.append([d,label,*score(m,vals),k[0]/1000,k[1]/1000,k[2],k[3],kwh(cash(m,vals,.80)),kwh(cash(m,vals,.95))])
                    for c in (0,5000,10000,12500,15000,20000,50000,75000,100000):
                        for charge in ([1.] if not c else [0.,1.]):
                            hold,dem,spill=dispatch(m,vals,c,c*charge)
                            battery.append([d,label,c/1000,100*charge,hold[-1]/1000,kwh(dem),kwh(spill),max(dem),int((dem>.00001).sum())])
                for label,p in tests[2:]:tab.append(window(w,d,label,q,p))
            else:
                rating=[]
                for tr in [False,True]:
                    unit=cosmic(w,tr);modules=size(w,q,unit,104);rating.append(modules)
                    p=modules*PAN*unit;dust=cosmic(w,tr,True)*modules*PAN
                    area=134*(6+LEN+(modules//104-1)*4.3+1.5*((modules//104-1)//15))
                    title='Backtracking' if tr else 'Fixed horizontal'
                    comparators.append([w,d,title,modules,modules*PAN,modules//104,area,kwh(q),kwh(p),kwh(dust),min(agg(w,cash(q,p)))/1000,cyclic(q,p)/1000])
                    if not tr:out=p;bad=dust
                    else:
                        tab.append(window(w,d,'Tracker',q,p))
                        tab.append(window(w,d,'Tracker impaired',q,dust))
                        tab.append(window(w,d,'Tracker parked flat',q,modules*PAN*cosmic(w,False)))
                bands['rating'][d]=rating
            tab.append(window(w,d,'Proposed',q,out))
            tab.append(window(w,d,'Adverse',q,bad))
            # Keep demand stress separate from the resource-only adverse series.
            dark=np.zeros(n) if w=='Moon' else bad if w=='Mars' else out*np.where((h>=312)&(h<384),.18,1.)
            tab.append(window(w,d,'Severe demand with weather',peak,dark))
            tab.append(window(w,d,'Isolated core no PV',crit,np.zeros(n)))
            for i in range(12):
                ii=b==i
                cycles.append([w,d,i+1,int(ii.sum()),*score(q[ii],out[ii]),kwh(bad[ii]),kwh(cash(q[ii],bad[ii]))])
            direct=np.minimum(q,out)
            write_trace(w,d,[h,b+1,q,out,bad,direct,out-direct,q-direct,cash(q,out)/ETA,peak,crit])
            prev=next(a for a in rows(P/'Stage17-18-inputs.csv') if a['World']==w and int(a['Cover in'])==d)
            warm=next(a for a in rows(P/'Warm-up.csv') if a['World']==w and int(a['Cover in'])==d and a['Ramp h']=='12')
            cold.append([w,d,peak.max(),prev['All LED stress kW'],warm['Electric input peak at 97 pct kW'],prev['Single feed core kW'],prev['Core-only 72h kWh'],prev['Wet then core 72h kWh'],prev['Wet N kW'],prev['Wet A kW']])
    save('Trace-register','Stage 16 ZIP,SHA256,Hours,Mode',files)
    save('December','Hub in,Case,'+seasons+',Minimum initial usable MWh,Peak draw MWh,Draw start h,Draw end exclusive h,Balance at 80 pct MWh,Balance at 95 pct MWh',trials)
    save('December-dispatch','Hub in,Case,Usable MWh,Initial SOC pct,End usable MWh,Unserved MWh,Spill MWh,Peak shortfall kW,Short hours',battery)
    save('Stage18-windows','World,Hub in,Case,Hours,Load MWh,PV MWh,Gross pct,Direct MWh,Residual MWh,Excess MWh,Shift margin MWh,Peak residual kW,Peak excess kW,Zero PV h,Zero PV start,Zero PV load MWh,Worst 72 start,Worst 72 deficit after shift MWh,Minimum initial usable MWh,Max draw MWh,Draw start,Draw end exclusive,Repeating trace usable floor MWh',tab)
    save('Period-balances','World,Hub in,Period,Hours,'+seasons+',Adverse PV MWh,Adverse balance MWh',cycles)
    save('Offworld-options','World,Hub in,Layout,Modules,DC kWp,104-module rows,Access footprint m2,Input MWh,PV MWh,Impaired PV MWh,Weakest period shifted margin MWh,Cyclic floor MWh',comparators)
    save('Independent-peaks','World,Hub in,Severe peak kW,Lamp fault kW,Cold 12h heat alone kW,Surviving train peak kW,Core 72h kWh,Wet then core 72h kWh,Wet N kW,Wet A kW',cold)
    Path('website/pv-data17.js').write_text('const PV17='+json.dumps(dict(worlds=worlds,racks=[[k,x,y,w,d,n]for k,_,_,x,y,w,d,n,*_ in rows17()]),separators=(',',':'))+';\n')
    print('Sweep cases',len(sweep),'annual traces',len(tab),'December battery runs',len(battery))
if __name__=='__main__':solve()
