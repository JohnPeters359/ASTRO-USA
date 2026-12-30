"""Stage 16. Hourly AC load-side paths and net power required at each input, in kW."""
from pathlib import Path
import sys,tempfile,os,io,csv,zipfile,json
import numpy as np
ROOT=Path.cwd()
# The Stage 15 reader writes intermediates during import. Isolate those outputs.
sys.path.insert(0,str(ROOT/'tools/thermal'))
with tempfile.TemporaryDirectory()as td:
    q=Path(td);(q/'tools').symlink_to(ROOT/'tools',target_is_directory=True)
    (q/'primary-habitat').mkdir()
    for item in ('waste','galley','air','water','food'):
        (q/'primary-habitat'/item).symlink_to(ROOT/'primary-habitat'/item,target_is_directory=True)
    try:
        os.chdir(q)
        import model as th
    finally:os.chdir(ROOT)
D=Path('primary-habitat/power');D.mkdir(exist_ok=True)
read=th.read
def save(k,h,rows):
    with (D/(k+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        c=csv.writer(f);c.writerow(h.split(',')if isinstance(h,str)else h)
        for row in rows:c.writerow([round(float(x),6)if isinstance(x,(float,np.floating))else x for x in row])
def data(f):return list(csv.reader((D/(f+'.csv')).open(encoding='utf-8-sig')))[1:]
def wkmax(x,h):
    s=np.cumsum(np.r_[0.,x]);a=s[h:]-s[:-h];i=int(a.argmax());return i,a[i]
modes=['Full','Peak','Critical'];wings='WES';zones='CWES';depths=[0,12,36]
panels=['FW','FE','FS','HW','HE','HS','HC','WT','YD','MC','EA','EB']
pf=.92
# Fixed branches. kW is the demand at the load terminals. Ten pumps per bay.
bays=read('water/Full-bays');racks=read('water/Full-racks');devices=read('power/P08-instruments')
waste=read('waste/Utility-budget');gal=np.array(read('galley/Galley-hours'),float)
assert len(bays)==66 and len(racks)==660 and len(devices)==2958
assert sum(d[1]=='CAM'for d in devices)==15
ends=read("power/P08-exits")
assert len(ends)==14 and sum(x[0].startswith("C-") for x in ends)==2
ref=np.array(read('water/Full-power'),float);hours=np.arange(24)
wing={};br=[];farm=[];allled=[]
for w in wings:
    rows=sorted(b for b in bays if b[0][2]==w);assert len(rows)==22
    led=np.zeros(24);active=0.
    for i,b in enumerate(rows):
        name,crop=b[:2];st,span,kw=map(float,[b[5],b[6],b[9]])
        mask=(hours-st)%24<span
        assert sum(x[0].startswith(name+'-')for x in racks)==10 and mask.sum()==span
        led+=kw*mask;active+=kw
        for suffix,desc,draw,run,start in [('L','LED bank',kw,span,st),('P','Ten tower pumps',.330,24,0),('C','Bay control allowance',.040,24,0)]:
            br.append(['F'+w,f'{i+1:02}'+suffix,name,crop,desc,draw,run,start,run*draw,'Shed after wing isolation'])
    allled.append(active);wing[w]=led
    for h,val in enumerate(led):farm.append([w,h,val,7.26,.88,val+8.14])
assert np.allclose(sum(wing.values())+24.42,ref[:,5])
save('Farm-branches','Panel,Branch,Bay,Crop,Function,kW on,Hours daily,Local start,Daily kWh,Disposition',br)
save('Farm-clock','Wing,Hour,LED kW,Pumps kW,Controls kW,Total kW',farm)
# Whole-habitat and core gas bases from Stage 14. Values in kg/day.
def gas(w):
    case='Zucrow air' if w=='Earth'else 'Lunar A'
    def reserve(s):return next(r for r in read('air/Emergency-reserve')if r[:3]==[case,'0.1',s])
    full=next(r for r in read('air/Total-makeup')if r[:5]==[case,'0.1','95.0','1','99.0'])
    return float(full[8])/90,float(reserve('Core')[6]),float(reserve('Whole')[6])
def static(w,mode,h):
    # All fixed load rows are modeled explicitly. Losses and variable HVAC follow later.
    peak=mode=='Peak';crit=mode=='Critical';earth=w=='Earth'
    a=h%24;day=(a>=6)&(a<22);business=(a>=8)&(a<18)
    on=lambda s,n:((a-s)%24<n)*1.
    def row(panel,tag,name,normal,high=None,low=0.):
        y=low if crit else high if peak and high is not None else normal
        return (panel,tag,name),np.asarray(y+np.zeros_like(a),float)
    result=dict([
      row('HC','01','Ambient lighting in core',.16+1.12*day,1.28),
      row('HC','02','Terminals and crew displays',.08+.38*day,.56),
      row('HC','03','Research and service outlets',1.8*business,3.6),
      row('HC','04','Kitchen appliances incl. soybean batch',gal[h%168,2],np.maximum(gal[h%168,2],4*on(16,3))),
      row('HC','05','Laundry and hygiene water heat',2.5*(on(6,1)+on(17,2)),3.5*(on(6,2)+on(16,4))),
      row('HC','06','Research network and wall clock',.32,.45),
      row('HC','07','15 camera power budgets only',.015*15,.02*15),
      row('HC','08','Lock service and pump-back allowance',(.35 if earth else 2.5)*on(12,1),4.*on(12,2)),
      row('WT','01','Raw water lift and treatment',.65+.6*on(7,8),1.8),
      row('WT','02','Nutrient transfer and collection',.48,.96),
      row('WT','03','Crop gas transfer and analyzers',1.,1.6),
      row('YD','01','Rover charge at charger input',3.6*on(17,4),7.2*on(16,5)),
      row('YD','02','Yard lights and telemetry',.18+.42*on(17,4),.8),
      row('MC','01','Two desks and four screens',.58*day*earth,.75*earth),
      row('MC','02','Radio, network and video wall',(.3+.22*day)*earth,.65*earth),
      row('MC','03','Room lighting, fixtures and outlets',(.1+.65*day)*earth,1.4*earth),
    ])
    for i,(r,start) in enumerate(zip(waste,[0,7,0,10,0,13])):
        if not int(r[3]):
            result.update([row('WT','W'+str(i+1),r[0],float(r[1])/1000*on(start,float(r[2])),float(r[1])/1000)])
    for z in wings:
        result.update([row('F'+z,'L','22 staggered LED groups',wing[z][a]),
            row('F'+z,'P','220 pumps',7.26),row('F'+z,'C','22 control groups',.88)])
    return result
def network(w,d,fields,base,mode,variant='',etaN=.97,etaE=.94,p08=True):
    n=fields[2]['n'];h=np.arange(n);a=h%24;week=h%168
    crit=mode=='Critical';peak=mode=='Peak';e=w=='Earth'
    oldled,oldaux,vap,eq,crew,fans=[x[:,week]for x in th.loads['ZR7']]
    inp=static(w,mode,h)
    one=variant in ['A lost','B lost','Whole trip','Dark wings'] or crit
    reverse=variant=='A lost';off=variant=='Stored gas'
    actual=gas(w)
    # Core A/B independently supported. Crew reserve includes a 15% activity uplift.
    required=actual[1] if crit else actual[2] if variant in ['Whole trip','Dark wings'] else 0 if e else actual[0]
    if not crit and variant in ('Whole trip','Dark wings'):
        for k in inp:
            inp[k]*=0
    if variant=='Together':
        for j,z in enumerate(wings):inp['F'+z,'L','22 staggered LED groups'][:]=allled[j]
    if variant=='Dark wings' or crit:
        fans[1:]=0;vap[1:]=0
    fixed={k:sum((arr for (panel,*_),arr in inp.items()if panel==k),np.zeros(n)) for k in panels}
    if e and not crit and variant not in ('Whole trip','Dark wings'):
        outdoor=fields[2]['air']-273.15
        room=(.18+np.maximum(0,18-outdoor)*.09+np.maximum(0,outdoor-22)*.10)*(1.25 if peak else 1.)
        inp['MC','04','Ground building thermal allowance']=room;fixed['MC']+=room
    else:inp['MC','04','Ground building thermal allowance']=np.zeros(n)
    standby=crit or variant in ('Whole trip','Dark wings')
    if standby:
        crew*=1.15
        vap[0]=crew[0]*13.68/(24*.8)
        fans[0]=2740/3600+vap[0]/.004/3600*.45/.6
    shares=[0.,1.]if reverse else [1.,0.]if one else [.5,.5]
    ec=np.zeros(n);ecQ=np.zeros(n);oga=np.zeros(n);co2=np.zeros(n)
    for leg,share in zip('AB',shares):
        online=float(share>0)
        # A failed path produces zero power and heat. Never deliver the peak test gas to a crew.
        gen=0. if off else 9.2*online if peak or variant=='Rated' else min(share*required,9.2)
        og=gen*7.5/24
        scrub=2*1.2*online if peak or standby else (.12 if e else .55)*share
        strip=[
         ('01','Oxygen generation',og),('02','CO2 removal pair',scrub),
         ('03','Trace control and gas regulation',.32*online),
         ('04','Protected sensing, alarms and voice',.28*online),
         ('05','Local controller and network',.18*online),
         ('06','Egress and emergency lighting',.24*online),
         ('07','Potable and electrolyzer feed',.18*share),
         ('08','Cold storage and medical loads',.65*share),
         ('09','Core air and moisture fans',fans[0]*share),
         ('10','Wing fans on interruptible branch',fans[1:].sum(0)*share)]
        for i,(r,st)in enumerate(zip(waste,[0,7,0,10,0,13])):
            if int(r[3]):strip.append(('W'+str(i+1),r[0],share*float(r[1])/1000*((a-st)%24<float(r[2]))))
        for tag,label,value in strip:
            arr=value+np.zeros(n);inp['E'+leg,tag,label]=arr;fixed['E'+leg]+=arr
            if tag in ('01','02','03','07','09'):
                ec+=arr;ecQ+=arr*(.4 if tag=='01' and variant!='Hot stack'else 1)
        oga+=og;co2+=scrub
    protected=fixed['EA']+fixed['EB']
    # Recompute latent and sensible loads by zone, shedding the old lumped allowance.
    # Removing the Stage 15 internal heat from net leaves environment + sensible ventilation.
    env=base['net']-oldled-oldaux-eq+th.loads['ZR7'][2][:,week]*2450/3600-th.loads['ZR7'][4][:,week]-th.loads['ZR7'][5][:,week]
    hum=base['zoneCool']-np.maximum(0,base['net'])-(base['raw']-np.maximum(0,-base['net']))-th.loads['ZR7'][2][:,week]*2450/3600
    if standby:
        env=th.A['ZR7']@fields[0]/1000;hum*=0
    if p08:
        # Replace two 1.20 x 2.10 m core opening allowances with insulated gallery faces.
        # Retain the P07 area and climate with no change to intentional ventilation.
        env[0]+=5.04*(fields[0][1]-fields[0][4])/1000
    if crit:env[1:]=0
    zinput=np.array([fixed['HC']+fixed['WT']+protected-fans[1:].sum(0),*[fixed['F'+k]for k in wings]])
    zinput[0]-=0 if variant=='Hot stack'else .6*oga
    latent=vap*2450/3600
    # Added kitchen test duty supplies dry heat only. Nominal menu moisture remains in the trace.
    sensible=zinput+crew+env-latent
    coil=latent+hum
    heat=np.maximum(-sensible,0)+np.maximum(-coil,0)
    cool=np.maximum(sensible,0)+np.maximum(coil,0)
    recover=0 if peak or standby else .75
    cop=2 if peak or standby else 3.
    used=np.minimum(heat,cool*recover)
    trim=heat-used;refrig=cool/cop;reject=cool+refrig-used
    transport=.025*(reject+trim)+.12
    if crit:transport[1:]=0
    assert np.allclose(cool-heat,zinput+crew+env+hum)
    assert np.allclose(reject,cool+refrig-heat+trim)
    for j,pnl in enumerate(['core','HW','HE','HS']):
        for panel,s in (zip(['EA','EB'],shares) if j==0 else [(pnl,1.)]):
            for code,name,arr in [('H','Trim heating',trim),('C','Cooling and drying',refrig),('T','Heat transport and rejection pumps',transport)]:
                inp[panel,'T'+code,name]=s*arr[j]
                fixed[panel]+=s*arr[j]
    N=sum(fixed[p] for p in panels[:-2]);A=fixed['EA'];B=fixed['EB']
    L=N+A+B;source=N/etaN+(A+B)/etaE
    if crit:assert np.allclose(N,0.) and (max(A)==0 or max(B)==0)
    farm=sum(fixed['F'+k]for k in wings)
    out=dict(farm=farm,fan=fans.sum(0),galley=inp['HC','04','Kitchen appliances incl. soybean batch'],
      life=ec,lifeHeat=ecQ,other=L-farm-ec-fans[1:].sum(0)-trim.sum(0)-refrig.sum(0)-transport.sum(0)-fixed['MC']-fixed['YD'],
      ground=fixed['MC'],yard=fixed['YD'],trim=trim.sum(0),cool=refrig.sum(0),pump=transport.sum(0),
      load=L,loss=source-L,normal=N/etaN,A=A/etaE,B=B/etaE,source=source,reject=reject.sum(0)+transport.sum(0),
      oxygen=oga,scrub=co2,wingFans=fans[1:].sum(0),coreThermal=(trim+refrig+transport)[0])
    assert np.allclose(source,sum(out[k]for k in ('farm','wingFans','life','other','ground','yard','trim','cool','pump','loss')))
    return out,fixed,inp
