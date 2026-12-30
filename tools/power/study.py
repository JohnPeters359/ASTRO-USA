"""Run the 27 chronological cases, feeder checks, outage windows and electrical handoff."""
from loads import *
rows=[];feeds=[];components=[];stress=[];life=[];peaks=[];links=[];cycles=[];checks=[];trans=[];tested=[]
groups=['farm','wingFans','life','other','ground','yard','trim','cool','pump','loss']
extra=['galley','fan','lifeHeat','oxygen','scrub','coreThermal','reject']
cols=groups+['load','normal','A','B','source']+extra
def trace(name,o):
    # Readable chronological tables with the panel and source boundaries kept distinct.
    n=len(o['source']);f=io.StringIO();f.write('Hour,'+','.join(k+' kW' for k in cols)+'\n')
    np.savetxt(f,np.array([np.arange(n),*[o[k]for k in cols]]).T,delimiter=',',fmt=['%d']+['%.3f']*len(cols))
    with zipfile.ZipFile(D/(name+'.zip'),'w')as z:
        z.writestr(zipfile.ZipInfo(name+'.csv',(2026,12,29,0,0,0)),f.getvalue().encode(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
def small(t):
    if isinstance(t,(np.floating,float)):return round(float(t),4)
    if isinstance(t,(np.integer,int)):return int(t)
    if isinstance(t,(list,tuple)):return list(map(small,t))
    if isinstance(t,dict):return {k:small(v)for k,v in t.items()}
    return t
def emit(case,fields,base):
    w,d,mode=case
    o,p,b=network(w,d,fields,base,mode)
    src=o['source'];n=len(src);i=int(src.argmax())
    assert np.allclose(sum(b.values()),o['load'])
    for panel,load in p.items():
        assert np.allclose(sum(v for k,v in b.items()if k[0]==panel),load)
    label='-'.join([w,str(d)+'in',mode])
    trace(label,o)
    data=[*case,n,i,src[i],src[i]/pf,src.mean()*24,src.sum()/1000,src.mean()*8.76,o['load'].mean()*24,o['loss'].mean()*24]
    windows=[]
    for hrs in [6,24,72,354]:
        j,m=wkmax(src,hrs);data.extend([j,m]);windows.append([j,m])
    rows.append(data)
    for panel,load in p.items():
        eta=.94 if panel.startswith('E')else .97
        feeds.append([*case,panel,load.max(),int(load.argmax()),load[i],load.mean()*24,load.max()/eta,load.max()/eta/pf,load[i]/eta])
    for (panel,k,name),load in b.items():components.append([*case,panel,k,name,load.max(),load[i],load.mean()*24,int(load.argmax())])
    # Explicit data at the coincident peak, not a sum of individual load peaks.
    peaks.append([*case,i,*[o[k][i]for k in cols]])
    life.append([*case,o['life'].max(),o['lifeHeat'].max(),o['life'].mean()*24,o['oxygen'].max(),o['scrub'].max(),o['coreThermal'].max(),o['A'].max(),o['B'].max(),o['reject'].max()])
    sens=[]
    for k,en,ee in [('High efficiency',.99,.97),('Basis',.97,.94),('Lower efficiency',.93,.88)]:
        x=o['normal']*.97/en+(o['A']+o['B'])*.94/ee
        stress.append([*case,k,en,ee,x.max(),x.mean()*24,(x-o['load']).mean()*24,wkmax(x,72)[1]])
        sens.append([x.max(),x.mean()*24,wkmax(x,72)[1]])
    # 24 h around instantaneous peak and the actual worst continuous 72 h interval, never wrapped.
    i0=min(max(0,i-12),n-24);j=windows[2][0]
    viewkeys=['normal','A','B','source']
    bins=np.repeat(np.arange(12),th.mdays*24)if w=='Earth'else np.arange(n)*12//n
    means=[]
    for k in range(12):
        mask=bins==k
        cycles.append([*case,k+1,int(mask.sum()),src[mask].mean(),src[mask].max(),src[mask].sum()/1000])
        means.append([src[mask].mean(),src[mask].max()])
    return dict(w=w,d=d,mode=mode,peak=src[i],hour=i,days=src.mean()*24,energy=src.sum()/1000,annual=src.mean()*8.76,windows=windows,load=o['load'].mean()*24,loss=o['loss'].mean()*24,
       day=[i0,*[o[k][i0:i0+24]for k in viewkeys]],trace=[j,*[o[k][j:j+72]for k in viewkeys]],
       peaks=[o[k][i]for k in groups],cost=[o[k].mean()*24 for k in groups],panel=[[k,v.max(),v[i],v.mean()*24]for k,v in p.items()],
       life=life[-1][3:],sens=sens,seasons=means,peakFeeds=[o[k][i]for k in viewkeys[:3]],farmMax=o['farm'].max(),hours=n),o
def encode(v):
    if isinstance(v,np.ndarray):return encode(v.tolist())
    if isinstance(v,dict):return {k:encode(y)for k,y in v.items()}
    if isinstance(v,(tuple,list)):return list(map(encode,v))
    return small(v)
runs=[]
for w in th.worlds:
    g=gas(w)
    for d,dm in zip(depths,th.depths):
        q=th.wall(w,dm);q2=th.wall(w,dm,'Weather')
        a=th.balance('ZR7',w,q);b=th.balance('ZR7',w,q2)
        # Reproduce the previous release before replacing its three lumped equipment allowances.
        old=next(t for t in read('thermal/Stage16-handoff')if t[:2]==['ZR7',w]and float(t[2])==dm)
        assert abs(a['supply'].max()-float(old[8]))<.00001 and abs(a['supply'].mean()*8.76-float(old[9]))<.00001
        for mode in modes:
            root=[w,d,mode]
            u,o=emit(root,q if mode=='Full'else q2,a if mode=='Full'else b)
            runs.append(u)
            if mode=='Full':
                full=o
                checks.append([w,d,float(old[8]),a['supply'].max(),float(old[9]),a['supply'].mean()*8.76,o['load'].max(),o['source'].max(),o['load'].mean()*8.76,o['source'].mean()*8.76])
            elif mode=='Peak':peak=o
            else:crit=o
        print(w,d,*(round(t['source'].max(),2)for t in (full,peak,crit)),flush=True)
        tests={}
        for nm,m,var,weather in [('Weather alone','Full','',True),('LED interlock lost','Peak','Together',True),('A lost','Critical','A lost',True),('B lost','Critical','B lost',True),('One train rated','Critical','Rated',True),('Stored O2','Critical','Stored gas',True),('All stack heat local','Critical','Hot stack',True),('Six-hour wet trip','Critical','',True),('Whole wet','Full','Whole trip',True),('Whole dry','Full','Dark wings',True)]:
            if nm=='Six-hour wet trip':continue
            r=network(w,d,q2 if weather else q,b if weather else a,m,var)[0]
            if nm in ['A lost','B lost']:assert np.allclose(r['source'],crit['source'])and max(r['A' if nm=='A lost'else 'B'])==0
            if nm=='LED interlock lost':assert np.allclose(r['farm'],sum(allled)+24.42)
            tests[nm]=r
            tested.append([w,d,nm,r['source'].max(),int(r['source'].argmax()),r['A'].max(),r['B'].max(),r['normal'].max(),r['lifeHeat'].max(),r['reject'].max(),wkmax(r['source'],6)[1],wkmax(r['source'],72)[1]])
        # 6 h of lights-out humidity control on the entire system, then 66 h in the core.
        wet=tests['Whole wet']['source'];alive=crit['source'];N=len(wet)
        x=np.cumsum(np.r_[0.,wet]);y=np.cumsum(np.r_[0.,alive])
        mix=x[6:N-65]-x[:N-71]+y[72:]-y[6:N-65]
        s=int(mix.argmax());assert np.isclose(mix[s],wet[s:s+6].sum()+alive[s+6:s+72].sum())
        trans.append([w,d,s,mix[s],sum(wet[s:s+6]),sum(alive[s+6:s+72]),wet.max(),tests['Whole wet']['normal'].max(),tests['Whole wet']['A'].max(),wkmax(alive,72)[1],tests['Whole dry']['source'].max(),tests['LED interlock lost']['source'].max()])
        for i in range(72):
            z=tests['Whole wet']if i<6 else crit
            links.append([w,d,i,s+i,'Wet transition' if i<6 else 'Isolated core',*[z[k][s+i]for k in ('normal','A','B','life','trim','cool','loss','source')]])
        # Keep the cold-start energy distinct from operation. Reheat a cold occupied envelope before any crew entry.
        oldstart=next(r for r in read('thermal/Faults-startup')if r[:2]==['ZR7',w]and float(r[2])==dm)
        for r in runs[-3:]:
            r['transition']=trans[-1][2:]
            r['tests']=[[nm,x['source'].max(),wkmax(x['source'],72)[1]]for nm,x in tests.items()]
            r['cold']=float(oldstart[6])
            r['baseline']=checks[-1][2]
save('Load-cases','World,Cover in,Mode,Hours,Peak hour,Peak input kW,Peak kVA at PF 0.92,Mean kWh per day,Period MWh,Annualized MWh,Load kWh per day,Loss kWh per day,Start6,kWh6,Start24,kWh24,Start72,kWh72,Start354,kWh354',rows)
save('Panel-schedule','World,Cover in,Mode,Panel,Load peak kW,Panel peak hour,kW at site peak,Mean load kWh per day,Input peak kW,Input peak kVA at PF 0.92,Input kW at site peak',feeds)
save('Circuit-schedule','World,Cover in,Mode,Panel,Group,Function,Peak load kW,Load kW at site peak,Mean load kWh per day,First peak hour',components)
save('Coincident-peak',['World','Cover in','Mode','Hour']+[k+' kW'for k in cols],peaks)
save('Life-support-power','World,Cover in,Mode,Process kW,Local process heat kW,Process kWh per day,Oxygen generator kW,CO2 removal kW,Core HVAC kW,Input A kW,Input B kW,External thermal sink peak kW',life)
save('Efficiency','World,Cover in,Mode,Case,N efficiency,E efficiency,Peak input kW,Mean kWh per day,Mean loss kWh per day,Worst 72h kWh',stress)
save('Periods','World,Cover in,Mode,Period,Hours,Mean input kW,Max input kW,Period MWh',cycles)
save('Reconciliation','World,Cover in,Stage 15 peak kW,Replayed peak kW,Stage 15 MWh,Replayed MWh,Revised load peak kW,Revised input peak kW,Annualized load MWh,Annualized input MWh',checks)
save('Failure-tests','World,Cover in,Test,Max input kW,Peak hour,Peak A kW,Peak B kW,Peak N kW,Max process heat kW,Max rejection kW,Worst 6h kWh,Worst 72h kWh',tested)
save('Transition','World,Cover in,Window start,6h wet plus 66h core kWh,First 6h kWh,Next 66h kWh,Whole wet peak kW,Wet N peak kW,Wet A peak kW,Core-only 72h kWh,Whole dry peak kW,All LED stress kW',trans)
save('Transition-hours','World,Cover in,Elapsed hour,Period hour,State,N input kW,A input kW,B input kW,Life kW,Trim kW,Cooling kW,Loss kW,Total input kW',links)
gasrows=[]
for r in read('air/Emergency-reserve'):
    if r[0]not in ['Zucrow air','Lunar A','Lunar B']:continue
    need=float(r[6]);load=min(9.2,need)*7.5/24
    gasrows.append([*r[:4],need,9.2-need,max(0,need-9.2)*3,load,load*.4,r[8],r[9],r[10],r[11]])
save('Reserve-test','Atmosphere,Leak pct per day,Scope,Lock cycles daily,O2 required kg per day,Single unit margin kg per day,Extra O2 needed in 72h kg,Generator kW,Assumed local heat kW,72h O2 without generation kg,72h N2 kg,72h CO2 kg,72h feed L if generated',gasrows)
r17=[]
for x,y,z,r in zip(rows[::3],rows[1::3],rows[2::3],trans):
    r17.append([*x[:2],x[7],x[5],x[9],x[15],x[19],y[5],z[5],z[17],r[3],r[7],r[8],r[11]])
save('Stage17-18-inputs','World,Cover in,Full kWh per day,Full peak kW,Full annualized MWh,Worst full day kWh,Worst 354h full kWh,Stress peak kW,Single feed core kW,Core-only 72h kWh,Wet then core 72h kWh,Wet N kW,Wet A kW,All LED stress kW',r17)
Path('website/power16.js').write_text('const POWER16='+json.dumps(encode(dict(runs=runs,gas=gasrows,farm=farm,groups=groups,ports=panels,allOn=sum(allled)+24.42)),ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n')
