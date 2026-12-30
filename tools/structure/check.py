"""Regression and equilibrium checks on the released CSV, STEP and website data."""
from common import *
import hashlib
def near(x,y,tol=.0001):assert abs(float(x)-float(y))<tol,(x,y)
def rows(k):return read('structure/'+k)
sha=lambda x:hashlib.sha256(x).hexdigest()
cases={(r['Exterior'],r['Case']):r for r in read('waste/Pressure-cases')if float(r['Hub cover m'])==0}
assert len(cases)==25 and len(rows('Pressure'))==100
for r in rows('Pressure'):
    src=cases[r['Exterior'],r['State']]
    p=float(src['Inside kPa abs'])-float(src['Outside kPa abs'])
    near(r['Delta kPa'],p)
    near(r['Closed door kN'],2.52*p)
    R=2.03 if r['Part']=='Bay'else 1.88
    near(r['End kN'],math.pi*R**2*p)
    near(r['Hoop kN per m'],R*p)
    if r['Part']=='Bay':near(src['Circular end kN'],r['End kN'])
for r in rows('Mesh'):
    assert float(r['Max free residual SI'])<.0001
    near(r['End N per kPa'],math.pi*(2.03 if r['Part']=='Bay' else 1.88)**2*1000)
for r in rows('Connections'):near(r['Net kN'],float(r['Delta kPa'])*float(r['Projected m2']))
for r in rows('Beam-loads'):
    near(float(r['Left kN'])+float(r['Right kN']),float(r['Span m'])*float(r['q kN per m'])+float(r['F kN']))
for k in ('Beam-convergence','Ring-convergence'):assert abs(float(rows(k)[-1]['Error pct']))<.001
assert len(rows('Layouts'))==18 and len(rows('Cover-FE'))==228 and len(rows('Farm-loads'))==198
pv=rows('Tables');top=[r for r in pv if r['Area'] not in ('PV1','PV2')]
assert len(pv)==412 and len(top)==108 and sum(int(r['Panels']) for r in top)==1530
assert len(rows('CFD-ports'))==166 and len(rows('CFD-zones'))==269
for r in rows('CFD-inputs'):
    v=(P/r['Path relative to primary-habitat']).read_bytes()
    assert len(v)==int(r['Bytes']) and sha(v)==r['SHA256']
reg=rows('P10-register')[0]
assert int(reg['Groups'])==465 and int(reg['Solids'])==19694
with zipfile.ZipFile(D/reg['Archive'])as z:
    raw=z.read('ASTRO-USA_ZR7_P10.step')
    assert sha(raw)==reg['STEP SHA256'] and raw.startswith(b'ISO-10303-21')
    del raw
with zipfile.ZipFile(D/'Airlock-P10.zip')as z:
    assert z.testzip() is None and 'P10-AL.step'in z.namelist()
    for r,v in zip(rows('P10-air'),[24.941714,25.778695]):
        near(r['Occupied m3'],v);near(r['P10 ideal bypass m2'],0)
        assert 'P10-'+r['Zone']+'-air.step' in z.namelist()
with zipfile.ZipFile(D/'Shell-fields.zip')as z:
    assert z.testzip() is None
    for r in rows('Mesh'):
        if float(r['Target h m'])!=.1:continue
        m=np.load(io.BytesIO(z.read(r['Part']+'-basis.npz')))
        assert m['nodes'].shape==(int(r['Elements']),4) and np.isfinite(m['displacement_per_kPa']).all()
for r in rows('Transport'):
    assert 0<=float(r['Primary fraction'])<=1 and 0<=float(r['Interaction opportunity'])<=1
    near(r['g per cm2'],float(r['m'])*float(r['kg per m3'])/10)
cycles=rows('Lunar-night');bat=data('battery-data18')['Moon']
for d,b in bat.items():
    for mode,ref in b['cases'].items():
        cyc=[r for r in cycles if r['Cover']==d and r['Case']==mode]
        assert len(cyc)==12 and sum(int(r['Hours'])for r in cyc)==8505
        near(sum(float(r['Gap kWh'])for r in cyc),ref['gap'],.01)
        assert max(float(r['Max kWh']) for r in cyc)<=b['use']+.001
        for r,period in zip(cyc,ref['periods']):
            for name,index in [('Min kWh',3),('End kWh',4),('Gap kWh',5)]:near(r[name],period[index],.01)
        near(sum(float(r['Discharge AC kWh']) for r in cyc),ref['discharge'],.01)
        near(float(cyc[-1]['End kWh']),ref['start'],.01)
        if d=='12'and mode=='Base':
            assert sum(int(r['Empty hours'])for r in cyc)==272
            near(ref['gap'],28166.314,.01)
            assert all(float(r['Min kWh'])==0 for r in cyc)
nights=[r for r in rows('Night-demand') if r['Cover']=='12' and r['Case']=='Base']
assert len(nights)==12
near(max(float(r['Full AC kWh'])for r in nights),112708.131)
near(max(float(r['Peak kW'])for r in nights),334.331)
for r in rows('Night-demand'):near(float(r['Full AC kWh'])/int(r['Dark hours']),r['Mean kW'])
print('Verified 100 pressures, equilibrium, ring and beam modes, P10 STEP and interfaces, 324 lunar periods and 72 dark intervals.')
