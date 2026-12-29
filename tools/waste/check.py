"""Audit the exported deliverables as independent files from the repository root."""
from pathlib import Path
import csv,json,zipfile,math,tempfile,fitz,ezdxf
D=Path('primary-habitat/waste')
def rows(key):
    with (D/(key+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def close(a,b):assert abs(float(a)-float(b))<1e-6,(a,b)
m=rows('Daily-balances')
for r in m:
    a=lambda k:float(r[k])
    close(a('uptake')+a('removeCO2'),sum(a(k) for k in ['cropReturned','makeupCO2','solidsCO2','liquidCO2','crewCO2']))
    close(a('uptake'),sum(a(k) for k in ['menuEq','foodHeldEq','foodLostEq','available']))
    close(a('grossO2')-a('processO2'),a('netO2'))
close(m[0]['makeupCO2'],.79346639);close(m[0]['netO2'],4.89692072)
assert len(rows('Recovery-grid'))==144 and len(rows('Mission-stocks'))==84
assert len(rows('Outage-tests'))==48
assert all(float(a['Spare after one failed'])>0 for a in rows('Collection'))
assert not rows('Gas-log')and not rows('Stock-log')
assert len(rows('Gas-points'))==18
p=rows('Pressure-cases')
assert len(p)==75
for v in p:
    diff=float(v['Inside kPa abs'])-float(v['Outside kPa abs'])
    close(diff,v['Delta kPa']);close(diff*math.pi*2.03**2,v['Circular end kN'])
    close(diff*2.52,v['Closed 1.2 x 2.1 m opening kN'])
for val in [.5,1,2]:
    q=[v for v in p if v['Exterior']=='Vacuum'and float(v['Inside atm abs'])==val]
    assert len(q)==3
    for v in q:close(v['Delta kPa'],val*101.325)
assert max(float(v['Absolute error percent'])for v in rows('Load-checks')if v['Facets']=='512')<.003
for path in D.glob('*.dxf'):
    model=ezdxf.readfile(path);assert model.units==6 and not model.audit().errors
pdf=fitz.open(D/'ASTRO-USA_Review13.pdf')
assert len(pdf)==7 and len(pdf.get_toc())==7
for i,page in enumerate(pdf):
    assert len(page.get_text())>480
    for b in page.get_text('blocks'):
        assert b[0]>10 and b[1]>10 and b[2]<2589 and b[3]<1718,b[:4]
with zipfile.ZipFile(D/'Stage13-Review.zip')as z:
    assert z.testzip()is None
    for p in D.iterdir():
        if p.name!='Stage13-Review.zip':assert p.read_bytes()==z.read(p.name)
with zipfile.ZipFile(D/'ZR7-Level-Cover.zip')as z:
    assert z.testzip()is None and len([n for n in z.namelist()if n.endswith('.step')])==2
assert len(rows('Cover-openings'))==19
print('Passed gas, food, inventory, 75 loads, three vacuum pressures, 2 DXFs, 7 review sheets and both archives.')
