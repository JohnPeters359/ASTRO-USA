"""Stage 14. Six-person gas balances on the P07 planting calendar. Project estimates."""
from pathlib import Path
from collections import defaultdict,Counter
import math,json,csv
import numpy as np
D=Path('primary-habitat/air')
D.mkdir(exist_ok=True)
def load(name):return json.loads(Path('website/'+name+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def table(folder,name):
    with Path('primary-habitat',folder,name+'.csv').open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def val(v):
    if isinstance(v,np.integer):return int(v)
    return round(float(v),8) if isinstance(v,(np.floating,float))else v
def write(name,cols,items):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        a=csv.writer(f);a.writerow(cols.split(',') if isinstance(cols,str)else cols)
        for row in items:a.writerow([val(v)for v in row])
def save(name,items):write(name,list(items[0]),[x.values()for x in items])
R=load('radial12');H=load('farm12');Z=load('waste13');W=load('water12')
t=H['t'];bays=R['bays'];rooms={b['tag']:b for b in bays};prior=load('food-data')['prior']
days=90;steps=96;dt=24/steps
time=np.arange(steps)*dt
# NASA OCHMO-TB-004 Rev D p6. Small adjustments preserve published daily totals after rate rounding.
def loads(pair=False):
    result=[]
    for i in range(6):
        h=[10,13,15][i//2]+(0 if pair else .5*(i%2))
        rest=(time<6)|(time>=22);work=(time>=h)&(time<h+.5)
        def rate(s,e,n,d):
            r=np.where(rest,s,np.where(work,e,n))*60e-4
            return d*r/(r.sum()*dt)
        result.append([rate(3.60,39.40,5.68,.82),rate(4.55,49.85,7.2,1.04),work])
    return np.array(result)
crew=loads();crowd=loads(True)
co,cc=crew.sum(axis=0)[:2];po,pc=crowd.sum(axis=0)[:2]
write('Crew-profile','Clock h,Exercising,O2 kg per h,CO2 kg per h,Pair exercise O2 kg per h,Pair exercise CO2 kg per h,Moisture proxy kg per h',
    zip(time,crew[:,2].sum(axis=0),co,cc,po,pc,co*13.68/4.92))
# Age factor has cycle mean exactly one. Harvest at the end of the scheduled day.
phases=defaultdict(list)
for tray,n,a,b,c,g in table('water','Full-lots'):phases[tray[:5]].append(int(b))
assert sum(map(len,phases.values()))==1360
# Positive and negative parts are in kg CO2/h. A full cycle retains the Stage 12 daily mean.
day=np.arange(days)[:,None]
farm={};moist={};cyc=[]
for tag,name,tiers,n,_,start,hours,*_ in H['plan']:
    z=tag[2];r=H['rows'][H['program'][tag][0]]
    assert len(phases[tag])==n and r['name']==name
    age=((day-np.array(phases[tag])-1)%r['days']+.5)/r['days']
    factor=(1-.6*np.cos(np.pi*age)).mean(axis=1)
    on=((time-start)%24<hours)
    # Dark net respiration costs 10% of the reference net gas amount.
    rate=r['c']*n/r['tray'];lit=on*rate*1.10/hours;dark=(~on)*rate*.10/(24-hours)
    H2O=r['water']*n/r['tray']
    # 80% vapor in light and 20% in darkness. Fixed mature crop water basis separate from gas response.
    v=H2O*(.80*on/hours+.20*(~on)/(24-hours))
    moist[tag]=v
    farm[tag]=(factor[:,None]*lit,factor[:,None]*dark,lit-dark)
    cyc.append([tag,z,name,n,r['days'],start,hours,rate,factor.min(),factor.mean(),factor.max(),H2O,v.max()])
write('Bay-cycles','Bay,Wing,Product,Trays,Days,Start h,Lit h,Reference net CO2 kg per d,Age multiplier min,Age mean 90d,Age max,Mean water kg per day,Peak water kg per h',cyc)
baseline=Z['cases'][0]
specs=[('ref','Uniform crop age',0),('p07','Staggered harvest',0),('peak','Exercise in pairs',0),('high','Crew demand +15%',0),('dark','Six-hour light loss',0),('oxy','Oxidation +10%',13),('none','No additional CO₂',12),('store','Surplus retained',7),('W','West farm isolated',18),('E','East farm isolated',19),('S','South farm isolated',20),('off','Independent air only',17)]
def calc(code,j):
    base=Z['cases'][j]
    sel=[v for k,v in farm.items() if k[2]!=code and code!='off']
    light=sum((v[0] for v in sel),np.zeros((days,steps)));dark=sum((v[1]for v in sel),np.zeros((days,steps)))
    if code=='dark':
        # Single loss at noon on day 1. Respiration in affected lit bays continues. Feed inventory initially unchanged.
        ix=(time>=12)&(time<18)
        for pos,neg,_ in sel:
            lit=pos[0]>0
            dark[0,ix&lit]+=neg[0].max()
        light[0,ix]=0
    take=(light-dark)*base['yieldScale']
    if code in ('ref','none'):take[:]=sum(v[2]for v in sel)*base['yieldScale']
    u,v=(po,pc)if code=='peak'else(co,cc)
    factor=1.15 if code=='high'else 1
    use=np.broadcast_to(u*factor,take.shape);exhale=np.broadcast_to(v*factor,take.shape)
    oxygen=take*prior*32/44-base['processO2']/24
    other=(base['cropReturned']+base['solidsCO2']+base['liquidCO2'])/24
    # Deficits are positive. O2 needs supply. CO2 needs removal.
    return take,oxygen,use,exhale,use-oxygen,exhale+other-take
def size(v):
    # Minimum reversible working swing with constant correction equal to interval mean.
    q=np.r_[0,np.cumsum((v.flatten()-v.mean())*dt)]
    return q.max()-q.min(),q.max()
def excursion(v):
    # Largest continuous draw from a full store if unused capacity can replenish it. No credit for negative draw at full.
    c=np.r_[0,np.cumsum(v*dt)];return (c-np.minimum.accumulate(c)).max()
def summary(data,n):
    take,o,u,v,do,dc=[x[:n] for x in data]
    d=lambda x:x.sum(axis=1)*dt
    so,io=size(do);sc,ic=size(dc)
    pct=100*d(o)/d(u)
    return dict(days=n,crewO2=d(u).mean(),crewCO2=d(v).mean(),netO2=d(o).mean(),cropCO2=d(take).mean(),
        O2pct=100*o.sum()/u.sum(),minDayPct=pct.min(),maxDayPct=pct.max(),daysBelow99=int(sum(pct<99)),
        O2add=max(0,d(do).sum()),O2export=max(0,-d(do).sum()),CO2add=max(0,-d(dc).sum()),CO2remove=max(0,d(dc).sum()),
        O2swing=so,O2start=io,CO2swing=sc,CO2start=sc-ic,peakO2shortPerH=max(0,do.max()),peakCO2excessPerH=max(0,dc.max()),
        unshiftedO2pct=100*np.minimum(np.maximum(o,0),u).sum()/u.sum(),CO2pct=100*max(0,min(1,1-dc.sum()/v.sum())),unshiftedCO2pct=100*np.minimum(np.maximum(v-dc,0),v).sum()/v.sum())
summaries=[];examples=[];calendar=[];interactive=[];profiles={}
for code,name,j in specs:
    data=calc(code,j);profiles[code]=data
    a=[];traces={}
    for n in [14,30,90]:
        x=summary(data,n);summaries.append(dict(scenario=name,**x));a.append({k:val(v) for k,v in x.items()})
    take,o,u,v,do,dc=data
    for i in range(days):
        total=lambda x:sum(x[i])*dt
        calendar.append([code,i+1,total(o),total(u),total(v),total(take),total(do),total(dc),100*total(o)/total(u),size(do[i])[0],size(dc[i])[0]])
    for n,row in zip((14,30,90),a):
        i=int(np.argmax(do[:n].sum(axis=1)))
        row['day']=i+1
        if str(i+1) in traces:continue
        traces[str(i+1)]=[x[i].round(6).tolist() for x in [o,u,dc]]
        for h in range(steps):
            examples.append([code,i+1,time[h],*[x[i,h] for x in data]])
    interactive.append(dict(key=code,name=name,rows=a,traces=traces,daily=(100*o.sum(axis=1)/u.sum(axis=1)).round(5).tolist()))
save('Mission-balances',summaries)
write('Daily-cycle','ID,Day,Net O2 kg,Crew O2 kg,Crew CO2 kg,Net crop CO2 uptake kg,O2 deficit kg,CO2 excess kg,O2 pct,O2 daily swing kg,CO2 daily swing kg',calendar)
write('Peak-day','ID,Day,Local h,Net crop CO2 uptake kg per h,Net O2 available kg per h,Crew O2 kg per h,Crew CO2 kg per h,O2 deficit kg per h,CO2 excess kg per h',examples)
if __name__=='__main__':
    for r in summaries[2::3]:print(r['scenario'],*[round(r[k],4)for k in ['O2pct','minDayPct','daysBelow99','O2add','CO2add','O2swing','CO2swing','unshiftedO2pct','CO2pct','unshiftedCO2pct']])
