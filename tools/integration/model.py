"""P11 mission study. All paths are relative to the repository root."""
from pathlib import Path
import numpy as np, csv,json,zipfile,math,itertools
from functools import lru_cache
H=Path("primary-habitat")
D=H/'integration'
D.mkdir(exist_ok=True)
def load(k):
    return json.loads(Path('website/'+k+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def rows(k):
    with (H/(k+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def pack(x):
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [pack(v)for v in x]
    if isinstance(x,(np.integer,)):return int(x)
    if isinstance(x,(np.bool_,)):return bool(x)
    if isinstance(x,(float,np.floating)):return round(float(x),7)
    return x
def save(name,a):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,list(a[0]));w.writeheader()
        for line in a:w.writerow(pack(line))
def zread(q):
    with zipfile.ZipFile(H/(q+'.zip'))as z:
        return np.loadtxt(z.open(z.namelist()[0]),delimiter=',',skiprows=1)
farm=load('farm12');old=load('food-data');waste=load('waste13')['cases'];w0=waste[0]
prior=old['prior']*32/44
crops=farm['rows'];names=[r['name']for r in crops]
def v(k):return np.array([r[k]for r in crops])
menu=v('g')*.006;opening=np.array([float(r['Single outage timing stock kg'])for r in rows('water/Harvest-buffer')])
tr=v('tray');kg=v('kg')/tr;unitC=v('c')/tr;cap=10*v('tiers')
nut=rows('food/Full-nutrition')
matrix=list(csv.reader(Path('tools/food/nutrient-inputs.csv').open()))[1:]
raw=np.array([[float(r[i]or 0)for i in [2,3,4,9,6,7,8]]for r in matrix])
basis=json.loads(Path('tools/food/diet-basis.json').read_text())
mat=np.stack([(raw[k]+(raw[k+1]if j in (37,38)else 0))*(.001 if j==7 else 1000 if j>=33 else 1)*10 for j,k in enumerate(basis['idx'])])
assert np.allclose(mat@menu,[float(x['Total at 18210 kcal'])for x in nut])
kcal,protein=mat[:2]
cases={
 'base':('Scheduled harvest','Mature staggered crops. Regular exercise, recovery and power.'),
 'pair':('Paired exercise','Two crewmembers at once. Keep daily gas demand unchanged and compare 15-minute peaks.'),
 'dark':('Six hours dark','Remove light at noon on day 1. Continue respiration, drying and waste demand. Harvest damage unknown.'),
 'batch':('Rice batch discarded','Quarantine every rice harvest on days 1–7. No consumption or recovery credit from that batch.'),
 'bay':('One wheat bay lost','Remove F-W01 from day 1. Withdraw its harvest, gas exchange and vapor. Keep electrical capacity available.'),
 'west':('West wing offline','No west production for the entire mission. Keep all shells pressurized and full electrical budget.'),
 'process':('Process demand +10%','Increase oxygen used to oxidize crop residues through the mission. Hold carbon return fixed.'),
 'delivery':('1% plant O₂ loss','Lose 1% of gross plant oxygen before it reaches the shared inventory.'),
 'dryer':('West dryer failed','Six hours without west capture, starting at noon on day 1. No later recapture. Check for condensation immediately.'),
 'drain':('Return path blocked','Hold captured farm water separately for eight hours from noon on day 1. Reject any overflow.'),
 'cloud':('Low solar output','Run Stage 17 adverse irradiance for the entire mission, with the same starting charge.'),
 'off':('BLiSS lost','Isolate the core from day 1. No farm or biological returns. One powered air train and a 15% respiratory allowance.'),
 'bank':('One CO₂ bed path lost','As for BLiSS loss, with only one 3.7 kg/day CO₂ removal unit left.'),
 'both':('Both air trains lost','As for BLiSS loss, with zero active gas capacity. Credit 72 h of proposed stores only for comparison.'),
 'trip':('Common power failure','Trip generation and normal storage at start. Lose BLiSS and feed core demand from a single independent A or B bank. No recharge.')}
worlds=['Earth','Moon','Mars'];covers=[0,12,36];spans=[14,30,90]
def only(tab,**criteria):
    found=[r for r in rows(tab)if all(r[k]==str(x)for k,x in criteria.items())]
    assert len(found)==1,(tab,criteria,len(found))
    return found[0]
def size():
    # Six independent gram scales. Rice closes the 18,210 kcal equality.
    menus=np.array(list(itertools.product([.9,.95,1,1.05,1.10],repeat=6)))*menu[:6]
    a=np.c_[menus,(18210-menus@kcal[:6])/kcal[6]]
    t=a@mat.T;req=np.array([float(x['Mixed target'])for x in nut])
    floors=[1,2,3,4,5,6,*range(8,10),*range(11,19),21,*range(23,26),*range(27,31),*range(33,42)]
    # Require existing lower-bound checks, also hold iron and P:Ca no worse than the issued diet.
    b0=mat@menu
    ok=((t[:,floors]>=req[floors]-1e-6).all(1)&(a[:,6]>0)&(t[:,22]<=b0[22]+1e-6)&(t[:,24]/t[:,21]<=b0[24]/b0[21]+1e-7))
    goal=np.ceil(a/kg-1e-8).astype(int)
    bays=np.maximum(3,1+np.ceil(goal/cap).astype(int))
    planted=goal+np.ceil(goal/(bays-1)).astype(int)
    assert (planted<=bays*cap).all() and (planted-np.ceil(planted/bays)>=goal).all()
    def rate(m,n):
        take=n@unitC
        ret=.96*(take-m@(v('h')/menu))
        fixed=w0['processO2']-w0['cropReturned']*32/44
        process=ret*32/44+fixed
        return take*prior-process,take-ret-w0['solidsCO2']-w0['liquidCO2'],take
    o,c,fix=rate(a,planted)
    fit=ok&(o>=.99*4.92)&(c>=.99*6.24)
    led=planted@(v('led')/tr)
    nbay=bays.sum(1)
    def describe(name,food,n,b):
        q=mat@food;O,C,g=rate(food,n);bmin=np.maximum(3,1+np.ceil(np.ceil(food/kg-1e-8)/cap))
        return dict(plan=name,bays=sum(b),wing=math.ceil(sum(b)/3),active=sum(n),area_m2=sum(n)*.792,lighting_kWh_d=n@(v('led')/tr),kcal_d=(kg*n)@kcal,
            served_protein_g_d=q[1],net_O2_pct=100*O/4.92,net_CO2_pct=100*C/6.24,delivery99_pct=100*(O-.01*prior*g)/4.92,
            feed_kg_d=max(0,C-6.24),iron_mg_person=q[22]/6,P_over_Ca=q[24]/q[21],choline_mg_person=q[20]/6,
            shortest_bays=sum(bmin),**{k+'_g_person':s/.006 for k,s in zip(names,food)},**{k+'_bays':s for k,s in zip(names,b)},**{k+'_trays':s for k,s in zip(names,n)})
    j=np.linalg.norm(a-menu,axis=1).argmin()
    assert abs(a[j]-menu).max()<1e-6 and fit[j]
    plans=[describe('Issued P11',menu,tr,v('bays')),describe('Minimum regular menu',a[j],planted[j],bays[j])]
    sweep=[]
    for w in range(17,24):
        pick=np.where(fit&(nbay<=3*w))[0]
        r=dict(wing=w,slots=w*3,tested=len(a),capacity_fit=int((nbay<=w*3).sum()),food_fit=int((ok&(nbay<=w*3)).sum()),food_and_gas=len(pick),best_lighting_kWh_d='',regular_menu=bool(3*w>=nbay[j]))
        if len(pick):
            k=pick[led[pick].argmin()];name=f'{w} per wing'
            plans.append(describe(name,a[k],planted[k],bays[k]))
            r['best_lighting_kWh_d']=led[k]
        sweep.append(r)
    save('Menu-frontier',sweep);save('Crop-plans',plans)
    report=[]
    for i,x in enumerate(nut):
        val=b0[i];note={7:'Intrinsic water only',10:'Zero credit',19:'Zero credit',20:'Short',22:'Above project reference',24:'P/Ca above 1.5',26:'Short',29:'Check upper bound',31:'Zero credit',32:'Zero credit'}.get(i,'Lower bound only')
        report.append(dict(nutrient=x['Nutrient'],unit=x['Unit'],six_per_day=val,mixed_floor=req[i],floor_gap=max(0,req[i]-val),candidate_per_day=t[np.where(fit)[0][led[fit].argmin()],i],review=note))
    save('Nutrient-screen',report)
    return sweep,plans,report
if __name__=='__main__':
    s,p,_=size()
    print(s)
    for y in p:print(list(y.values())[:18])
