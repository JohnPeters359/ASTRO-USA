"""Rebuild O25 Earth quantities and annual dispatch from the reviewed project files."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import json,csv,math
p=Path('primary-habitat')
def rows(name):
    with (p/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(name):
    with ZipFile(p/(name+'.zip')) as z:
        a=np.loadtxt(z.open(z.namelist()[0]),delimiter=',',skiprows=1)
        assert len(a)==8760 and np.array_equal(a[:,0],np.arange(8760))
        return np.roll(a,-8016,axis=0)
cases=[r for r in rows('integration/Mission-cases') if r['world']=='Earth' and r['scenario']=='base']
banks={int(r['Cover']):r for r in rows('battery/Bank-options') if r['World']=='Earth'}
roles={int(r['Days']):r for r in rows('operations/Staffing')}
assert float(roles[90]['Total person h'])==4455 and len(cases)==9
crops=rows('water/Full-crops')
trays=sum(int(r['tray']) for r in crops)
assert trays==len(rows('water/Full-lots'))==1360
refs={r['SKU']:float(r['Reference unit USD']) for r in rows('controls/Instrumentation-BOM') if r['SKU'] in ('PHREF','ECREF','DOREF','STORE')}
day=roles[1]
data=dict(asof='2027-01-01',seats=int(day['Seats']),shifts=int(day['Shifts per day']),hours=float(day['Staffed h']),overlap=float(day['Overlap h']),trays=trays,turns=sum(365*int(r['tray'])/int(r['days']) for r in crops),refs=refs,resources={},power={},banks={})
hour=np.arange(8760)%24
days=np.arange(8760)//24
def sweep(d):
    h=np.arange(24)
    a=np.zeros(24)
    for r in rows('reinforce/Brush-cycle'):
        if not d and not r['Table'].startswith('PV'): continue
        s,e=[9+float(r[k])/3600 for k in ('Start s','Finish s')]
        a+=float(r['Energy Wh'])/1000*np.maximum(0,np.minimum(h+1,e)-np.maximum(h,s))/(e-s)
    return a[hour]*(days%7==0)
def dispatch(q,v,cap,pcs):
    # Solve cyclic state of charge for all schedules at this depth, with no free initial charge.
    e=math.sqrt(.85)
    net=v-q
    delta=np.minimum(net.clip(min=0),pcs)*e-np.minimum((-net).clip(min=0),pcs)/e
    state=np.where(delta.sum(1)>=0,cap,0.)
    for row in delta.T:state=np.clip(state+row,0,cap)
    start=state.copy()
    for row in delta.T:state=np.clip(state+row,0,cap)
    assert np.allclose(start,state,atol=1.e-6,rtol=0)
    soc=np.empty_like(delta)
    for j,row in enumerate(delta.T):
        state=np.clip(state+row,0,cap);soc[:,j]=state
    change=np.diff(soc,prepend=start[:,None],axis=1)
    buy=(-net-(-change).clip(min=0)*e).clip(min=0)
    spill=(net-change.clip(min=0)/e).clip(min=0)
    loss=change.clip(min=0).sum(1)*(1/e-e)
    total,gen,backup,surplus=[arr.sum(1)for arr in (q,v,buy,spill)]
    assert np.max(abs(gen+backup-total-surplus-loss))<1e-5
    assert np.allclose(state,start,rtol=0,atol=1.e-6)
    return np.column_stack([total,gen,backup,surplus,loss,buy.max(1),(buy>1e-6).sum(1),start,soc.min(1),buy[:,:744].sum(1)])
data['columns']=['load','pv','imported','spill','loss','peak','gapHours','start','minimum','december']
for d,b in banks.items():
    a=load(f'battery/Earth-{d}in-B18')
    z=load(f'power/Earth-{d}in-Full')
    assert np.allclose(a[:,1],z[:,15])
    capacity=float(b['Accessible kWh']);pcs=float(b['Working PCS kW'])
    # M23 live camera counts exclude one stock unit. P16 included 15 powered cameras.
    cams=112 if d else 107
    brush=sweep(d)
    data['banks'][d]=dict(working=float(b['Working nameplate kWh']),usable=capacity,pcs=pcs,cams=cams,brush=round(float(brush.sum()),6))
    fixed=a[:,1]+(cams-15)*.015/.97+brush/.94
    activeLoads=(z[:,16]+2.5*((hour==6)|(hour==17)|(hour==18))+3.6*((hour>=17)&(hour<21))+.35*(hour==12))/.97
    night=((hour>=22)|(hour<6))*1.45/.97
    keys=[];loads=[];pvs=[]
    for r in cases:
        if int(r['cover_in'])!=d:continue
        length=int(r['days'])
        assert int(r['start_h'])==8016 and float(r['lock_delta_kWh'])==0
        scaled={k:float(r[k])for k in ['farm_L','urine_L','hygiene_L','water_L','reject_L','residue_kg','solids_kg','N2_need_kg','CO2_feed_kg','gas_delta_kWh']}
        data['resources'][f'{d}/{length}']=scaled
        for n in range(1+365//(length+2)):
            live=np.zeros(365,dtype=bool)
            for i in range(n):
                start=i*365//n
                live[start:start+length]=True
                assert not live[(start+length)%365] and not live[(start+length+1)%365]
            active=live[days]
            assert active.sum()==n*length*24
            for always in range(2):
                q=fixed-activeLoads*(~active)+active*scaled['gas_delta_kWh']/(24*length)+night*(1 if always else active)
                for dim in range(2):
                    keys.append(f'{d}/{length}/{n}/{always}/{dim}')
                    loads.append(q);pvs.append(a[:,2+dim])
    for k,x in zip(keys,dispatch(np.array(loads),np.array(pvs),capacity,pcs)):
        data['power'][k]=np.round(x,5).tolist()
Path('website/operating-data.js').write_text('const OPERATING25='+json.dumps(data,separators=(',',':'))+';\n')
print(len(data['power']),'annual cases,',round(data['turns'],2),'annual tray cycles')
for k in ['12/90/1/0/0','12/90/1/0/1','0/90/1/0/0','36/90/1/0/0']:print(k,data['power'][k])
