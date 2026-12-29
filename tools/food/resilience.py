"""P06 steady-state loads, single-bay losses and periodic harvest timing."""
from design import load, write
from pathlib import Path
from collections import Counter
import json, math, csv
m=load('website/settlement11.js')
db=load('website/cargo11.js')
cad=load('website/food-campus.js')
q=load('website/food-data.js')['prior']
t=m['t']; rows=m['rows']; plan=m['plan']
waste=t['oxygen']-4.92
solids=.234*.4189*.90*44/12
names=[r['name'] for r in rows]
def scenario(fail='', rate=.8, ret=.96, separate=True, extra=True, ox=1, hold=False, low=False):
    lost=Counter()
    for key,name,tiers,n,*_ in plan:
        if key==fail or cad['program'][key][2]==fail or fail=='all': lost[name]+=n
    weights=[(r['minimum'] if low else r['tray']-lost[r['name']])/r['tray']*rate/.8 for r in rows]
    amount=lambda k:sum(w*r[k] for w,r in zip(weights,rows))
    # Reserve food fills missing portions. The crew and separately measured waste stay fixed.
    available=t['carbon']+(solids if separate else 0)
    def flows(f):
        fixed=f*amount('c')
        fractions=[r['kg']*w*f/(r['g']*.006) for w,r in zip(weights,rows)]
        removed=sum(r['h']*(s if hold else min(1,s)) for r,s in zip(rows,fractions))
        back=ret*(fixed-removed)
        return fixed,back,fixed-back-available,fractions
    f=1.
    if not extra and flows(f)[2]>1e-10:
        lo,hi=0.,1.
        for _ in range(65):
            a=(lo+hi)/2
            if flows(a)[2]>1e-12:hi=a
            else:lo=a
        f=lo
    c,b,gap,pct=flows(f)
    demand=waste+b*32/44*ox+(solids*32/44 if separate else 0)
    net=f*amount('o')-demand
    old=c*q*32/44-demand
    return dict(kcal=amount('kcal')*f,share=min(pct),passAll=int(min(pct)>=1-1e-9),factor=f,
        plantCO2=c,residueCO2=b,makeupCO2=max(0,gap),scrubCO2=max(0,-gap),cropNetO2=net,
        chamberNetO2=old,chamberPct=max(0,min(100,old/4.92*100)),trimO2=max(0,4.92-old),
        powerKWh=586.08+sum(r['led']*(r['minimum'] if low else r['tray']-lost[r['name']])/r['tray'] for r in rows))
def save(name,d):
    write(name,','.join(d[0].keys()),[r.values() for r in d])
screen=[dict(off=key,crop=name,traysDown=n,**scenario(key)) for key,name,_,n,*_ in sorted(plan)]
assert all(x['passAll'] and x['chamberPct']>=99 for x in screen)
save('Bay-outages',screen)
cases=[('Design',{}),('Minimum trays with no outage allowance',dict(low=True)),('Store surplus instead of returning it',dict(hold=True)),
       ('95% crop return',dict(ret=.95)),('99% crop return',dict(ret=.99)),('Ideal 100% crop return',dict(ret=1.)),
       ('No separate solids',dict(separate=False)),('No added CO2',dict(extra=False)),
       ('No added CO2 at 99%',dict(extra=False,ret=.99)),('No added CO2 at 100%',dict(extra=False,ret=1)),
       ('Residue oxygen cost +10%',dict(ox=1.1)),('70% yield',dict(rate=.7))]
cases+=[(f'Isolate {s}',dict(fail=s)) for s in ('Core','E','W','all')]
values=[dict(case=k,**scenario(**opts))for k,opts in cases]
save('Farm-sensitivity',values)
def input_csv(name):
    with open('primary-habitat/food/'+name+'.csv',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
lots=input_csv('Full-lots')
# With nonnegative net production per cycle, the largest stock deficit over
# all starting phases fits inside one cycle. Harvest is available before meals.
timing=[]
for r in rows:
    name=r['name']; days=r['days']; goal=r['g']*.006
    lt=[e for e in lots if e['Crop']==name]
    batch=r['kg']*days/r['tray']
    worst=[]
    for key in ['']+sorted({e['Tray'].rsplit('-',2)[0] for e in lt}):
        n=Counter(int(e['First harvest day']) for e in lt if e['Tray'].rsplit('-',2)[0]!=key)
        assert sum(n.values())*batch>=days*goal
        # Maximum cumulative deficit on any contiguous period of the repeated cycle.
        size=running=0
        for i in range(days*2):
            running=max(0,running+goal-n[i%days]*batch)
            size=max(size,running)
        worst.append((size,key))
    worst_kg,k=max(worst[1:])
    timing.append([name,days,goal,batch,r['minimum'],r['tray'],r['tray']-math.ceil(r['tray']/r['bays']),worst[0][0],worst_kg,k])
write('Harvest-buffer','Product,Days,Menu kg per day,Lot kg,Minimum trays,Planted trays,After worst outage,Base timing stock kg,Single outage timing stock kg,Timing case',timing)
# Tray-level light survey for the enlarged farm. Local X,Y from the center of each rack.
# Z is a target canopy plane above deck, checked against the embedded tower envelopes.
by={r[0]:r for r in plan}
def grid():
    for lot in lots:
        tag,side,k=lot['Tray'].rsplit('-',2)
        bay=by[tag]
        z=(int(k)-1)*(1.15 if bay[2]==2 else .766)+(1.01 if bay[2]==2 else .635)
        for x in [-.24,0,.24]:
            for y in [-.3667,0,.3667]:
                yield [lot['Tray'],lot['Crop'],x,y,z,bay[8],'','','']
write('Full-survey','Tray,Crop,Rack X m,Rack Y m,Z above deck m,Design PPFD micromol per m2 s,Observed,Date,Meter',grid())
# Largest integer recovery percentage consistent with 99% of the historical
# crew O2 target for all 66 one-bay cases. Not a measured process efficiency.
def maxret(x):
    return (x['plantCO2']*540/739-waste-solids*32/44-.99*4.92)*44/32/(x['residueCO2']/.96)
v=dict(cases=values,worst=min(x['kcal']for x in screen),lowest=min(x['chamberPct'] for x in screen),
       ceiling=min(maxret(x) for x in screen),timing=timing,full=66,solids=solids)
assert .96 <= v['ceiling'] < .97
Path('website/outage11.js').write_text('const OUTAGE11='+json.dumps(v,separators=(',',':'))+';\n')
print('Min kcal, min historical %, limit',v['worst'],v['lowest'],v['ceiling'])
print('Timing kg',[(r[0],round(r[-2],3))for r in timing])
for x in values:print(x['case'],*[round(x[k],4)for k in ['kcal','share','makeupCO2','cropNetO2','chamberPct','powerKWh']])
