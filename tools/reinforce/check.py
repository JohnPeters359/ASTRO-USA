"""Independent contract checks for the public pressure, CAD and cleaning data. Run from repo root."""
from pathlib import Path
import io,csv,zipfile,hashlib,math
import numpy as np
P=Path('primary-habitat');D=P/'reinforce'
def rows(name):
    with (D/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def near(a,b,t=1e-5):
    assert abs(float(a)-float(b))<t,(a,b)
def sha(b):return hashlib.sha256(b).hexdigest()
def total(a,col):return sum(float(t[col])for t in a)
assert not (D/'P11-Fields.zip').exists()
for f in D.glob('*.zip'):
    with zipfile.ZipFile(f)as z:
        assert z.testzip()is None
        assert not any('..' in s or s.startswith('/')for s in z.namelist())
        if f.name=='P11-Review.zip':
            for q in D.iterdir():
                if q.suffix in {'.csv','.pdf','.dxf'}:assert z.read(q.name)==q.read_bytes(),q
            assert z.read('Methods.md')==Path('tools/reinforce/README.md').read_bytes()
reg=rows('P11-register')[0];assert int(reg['Groups'])==465 and int(reg['Solids'])==19626
with zipfile.ZipFile(D/reg['Archive'])as z:
    assert reg['STEP SHA256']==sha(z.read(next(f for f in z.namelist()if f.endswith('.step'))))
for v in rows('P11-CFD'):
    u=(P/v['Path relative to primary-habitat']).read_bytes()
    assert len(u)==int(v['Bytes']) and sha(u)==v['SHA256'],v
assert len(rows('P11-zones'))==269
for a,q in zip(rows('P11-air'),[23.99835538,24.83533663]):
    near(a['Occupied m3'],q)
    near(next(b['New reference void m3']for b in rows('P11-zones')if b['Tag']=='AL-'+a['Zone']),q)
assert total([q for q in rows('P11-rings')if q['Type']=='Hoop'],'Instances')==751
assert total(rows('P11-closures'),'Count')==169
near(total(rows('P11-masses'),'Total all kg')+sum(float(t['P11 kg'])*int(t['Count'])for t in rows('P11-closures')),3106399.1,.1)
r=rows('P11-combined');v=rows('P11-vectors')
assert len(r)==len(v)==1452
assert {a['ID']for a in r if a['Flags']=='Uplift'}=={q['ID']for q in rows('Tilt-check')}
assert len(rows('Tilt-check'))==78 and len(rows('P11-ports'))==30
for q in rows('Tilt-check'):
    assert float(q['Fixed north kN'])<0<min(float(q[j])for j in ['Tilt south kN','Tilt north kN'])
for i,a in enumerate(r):
    assert int(a['ID'])==int(v[i]['ID'])==i+1
    near(a['Gas difference kPa'],float(a['Inside kPa'])-float(a['Outside kPa']))
    overhead=float(a['Overhead total kN'])
    near(overhead,sum(float(a[k])for k in ['Soil kN','PV kN','Water and snow kN']))
    near(float(a['First kN'])+float(a['Second kN']),overhead+float(a['Shell weight kN']),.001)
    if a['Path']in ['Bridge','Bridge wet','Open','Settle']:near(overhead,0)
    assert float(a['Motion mm'])<10 and float(a['Peak MPa'])<69
for k in ['Room','Lock','Hub']:
    a=[q for q in r if q['Part']==k]
    for env,p in [('Vacuum',0.),('Earth',101.325),('Site',99.2),('Mars',.6),('High Mars',1.)]:
        for d in ['0','12','36']:
            assert {float(q['Inside kPa']) for q in a if q['Cover in']==d and q['Environment']==env and float(q['Outside kPa'])==p}=={0,50.6625,56.5370074,70.3265214,101.325,202.65}
    assert any(x['Part']==k and float(x['Wall mm'])==80 and float(x['Ratio at 115 pct'])>1 for x in rows('Thickness'))
    with zipfile.ZipFile(D/('P11-'+k+'-FE.zip'))as z:
        assert z.read('P11-vectors.csv')==(D/'P11-vectors.csv').read_bytes()
        npz=np.load(io.BytesIO(z.read(k+'.npz')))
        sig=npz['stress_MPa'].astype(float);u=npz['U_m_rad'].astype(float)
        # Reconstruct the governing case and each pressure in the exposed lunar condition.
        cases=[max(a,key=lambda t:float(t['Peak MPa'])),*[q for q in a if q['Environment']=='Vacuum'and q['Path']=='Open']]
        for q in cases:
            b=np.array(list(v[int(q['ID'])-1].values())[2:],float)
            x,y,h=(sig@b).transpose(2,0,1)
            near(q['Peak MPa'],np.sqrt(x*x+y*y-x*y+3*h*h).max(),.001)
            near(q['Motion mm'],np.linalg.norm(u[:,:3]@b,axis=1).max()*1e3,.001)
assert all(float(q['Least tangent ratio'])>0 for q in rows('P11-ovality'))
assert len(rows('Refinement'))==90
with zipfile.ZipFile(D/'P11-Brush.zip')as z:
    for a in rows('Brush-STEP'):assert sha(z.read(a['STEP']))==a['SHA256']
    assert z.read('Brush-tables.csv')==(D/'Brush-tables.csv').read_bytes()
t=rows('Brush-tables');roof=[a for a in t if not a['Area'].startswith('PV')]
assert len(t)==412 and total(t,'Modules')==10042 and len(roof)==108 and total(roof,'Modules')==1530
near(total(roof,'Total kg'),8034.66);near(total(t,'Round trip Wh'),7786.072)
for a in t:
    near(float(a['West m'])-float(a['West home X m']),.12)
    near(float(a['East limit X m'])-float(a['West m'])-float(a['Glass span m']),.12)
    near(a['Brush m'],1.762);near(a['Stroke m'],float(a['Glass span m'])+.24)
    near(a['Total kg'],24+3*float(a['Each rail m']))
    near(a['Round trip Wh'],120*2*float(a['Stroke m'])/.1/3600)
for a in rows('Top-force'):
    g={'Earth':9.81,'Moon':1.624,'Mars':3.71}[a['World']]
    near(a['Upper PV dead kN'],g*(total(roof,'Total kg')+35*1530)/1000)
    near(a['Total down kN'],sum(float(a[k])for k in ['Soil kN','Upper PV dead kN','Wind vertical kN','Ponding kN','Snow kN','Deck kN']))
near(total(rows('Rack-posts'),'Dead kg'),61584.66,.001)
e=[0.]*12;tasks=rows('Brush-cycle')
assert len(tasks)==412 and {q['Table']for q in tasks}=={a['Table']for a in t}
for q in tasks:
    s=int(q['Drive slot'])-1
    near(e[s],q['Start s']);e[s]+=float(q['Cycle s']);near(e[s],q['Finish s'])
near(max(e),19587.36)
print('Validated loads, support equilibrium, mesh fields, CAD and airflow hashes, travel, drive energy and scheduling.')
