"""Cross-check published balances against previous stages and independent conservation identities."""
from model import *
a=rows('integration/Mission-cases');meta=load('sim-data')
def near(x,y,tol=.00011):
    assert abs(x-y)<tol,(x,y)
assert len(a)==459==len(meta['runs'])
assert len(set((r['world'],r['cover_in'],r['scenario'],r['days'])for r in a))==459
def at(code='base',world='Earth',cover=12,days=90):
    return {k:float(v)if k not in ['scope','scenario','world']else v for k,v in next(r for r in a if [r[q]for q in ('world','cover_in','scenario','days')]==[world,str(cover),code,str(days)]).items()}
for r in a:
    f=lambda k:float(r[k])
    key='-'.join(r[k]for k in ['world','cover_in','scenario'])
    if r['scenario']=='carbon'and f('days')!=90:key+='-'+r['days']
    end=meta['paths'][key][int(f('days'))-1]
    for k,y in zip(meta['traces'],end):near(f(k),y/10,.051)
    near(f('load_kWh')+f('end_kWh')+f('spilled_kWh')+f('loss_kWh'),f('PV_kWh')+f('start_kWh')+f('unserved_kWh'))
    near(f('water_L'),sum(f(k)for k in ('crew_L','galley_L','generator_L','farm_L')))
    near(f('generator_L'),f('O2_generator_kg')*1.25)
    assert 0<=f('low_kWh')<=f('end_kWh')<=f('usable_kWh')+1e-5
    assert f('O2_generator_kg')<=9.2*f('days') and f('O2_generator_kg')<=f('O2_need_kg')+1e-6
    if r['scenario']=='carbon':assert f('CO2_feed_kg')==0 and f('yield_scale')<.82
    if r['scope']=='Core':assert not f('food_kcal')and not f('farm_L')
for r in rows('integration/Pantry'):
    val=lambda k:float(r[k+'_kg'])
    near(val('opening')+val('harvest')+val('extra')+val('process_pool'),val('served')+val('routed')+val('closing'))
for w in worlds:
    air='Zucrow air'if w=='Earth'else 'Lunar A'
    expected=only('flow/Makeup',Case=air,Events=int(w!='Earth'),**{'Leak pct per day':.01,'Recovery pct':95,'Process delivered pct':100.0})
    r=at(world=w)
    for k,val in zip(['O2_need_kg','N2_need_kg','CO2_feed_kg'],list(expected.values())[-3:]):near(r[k],float(val))
    near(r['farm_L']/90,float(rows('water/Water-cases')[0]['farmMakeup']))
    for d in covers:
        assert at('both',w,d)['first_air_gap_day']==4 and at('bank',w,d)['first_air_gap_day']==7
        assert at('trip',w,d)['first_gap_hour']>72
near(at()['O2_net_pct'],99.54683)
near(at()['O2_after_losses_pct'],91.859729)
assert at('pair')['CO2_peak_crew_kg_h']>at()['CO2_peak_crew_kg_h']
assert at('batch')['first_extra_day']==7 and at('west')['extra_kcal']>0
assert at('dark')['O2_swing_kg']>at()['O2_swing_kg']
assert at('hold')['CO2_feed_kg']>at()['CO2_feed_kg'] and at('hold')['O2_need_kg']<at()['O2_need_kg']
assert at('process')['O2_net_pct']<75 and at('delivery')['O2_net_pct']<96
assert at('dryer')['uncaught_L']>at()['uncaught_L'] and at('drain')['delay_buffer_L']>550
assert at()['unserved_kWh']==0 and at('cloud')['unserved_kWh']>0 and at(world='Moon')['unserved_kWh']>0
for tab,n in [('Bay-loss',198),('Pantry',357),('Nutrient-screen',42),('Room-review',82),('Reserve-sizing',21)]:
    assert len(rows('integration/'+tab))==n,(tab,len(rows('integration/'+tab)))
for r in rows('integration/Bay-loss'):assert float(r['gap_kg'])<1e-5
with zipfile.ZipFile(D/'Mission-traces.zip')as z:
    assert len(z.namelist())==28 and not z.testzip()
    for name in z.namelist():
        if name=='Cumulative-days.csv':assert len(z.read(name).splitlines())==13771;continue
        w,d,code=name[:-4].split('-')
        b=np.loadtxt(z.open(name),delimiter=',',skiprows=1)
        assert len(b)==2160 and np.allclose(b[:,1]+b[:,4]+b[:,6],b[:,2]+b[:,5]+b[:,7],atol=.00003)
        near(b[:,7].sum(),at(code,w,int(d))['unserved_kWh'],.01)
print('459 balances, 198 single-bay cases, 357 crop ledgers, 27 hourly traces and P11 gas references verified.')
