"""Audit Stage 08 against the checked-in P02 layout and the published schedules."""
import csv, hashlib, zipfile
from collections import Counter
from decimal import Decimal as N
from pathlib import Path
import ezdxf, fitz

root=Path('primary-habitat/instruments')
def read(name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.reader(f))
    assert all(len(r)==len(rows[0]) for r in rows)
    return rows[1:]
reg,=read('ZR1-P02-register')
with zipfile.ZipFile(root/reg[-1]) as f:
    assert f.testzip() is None
    assert hashlib.sha256(f.read('ASTRO-USA_ZR1_P02.step')).hexdigest()==reg[-2]
places=read('ZR1-P02-Placement-register')
assert len(places)==int(reg[1])==430 and int(reg[2])==6238
assert all(r[8:]==['1','P02'] for r in places)
routes=read('ZR1-P02-routes')
assert len(routes)==40 and all(r[8]!=r[10] for r in routes)
assert [max(N(r[i]) for r in routes) for i in (6,7)]==[N('34.4'),N('51.4')]
tags=read('Device-schedule')
points={r[0]:r for r in read('ZR1-P02-datums')}
assert len(points)==86
for unit in ('FX-01','FX-02','FX-03'):
    assert {r[2]for r in places if r[1]==unit}=={'RFLEX','FLEX','SUPPORT'}
    for side in 'AB':
        key=unit+'-'+side
        contact,=[r for r in tags if r[0]=='POS-'+key]
        assert list(map(N,contact[3:5]))==list(map(N,points[key][1:3]))
racks=read('ZR1-P02-Link-furnishings')
assert len(racks)==170 and sum(N(r[13]) for r in racks)==N('300.36')
assert len(read('ZR1-P02-Link-modules'))==130
keys={r[0]for r in tags}
assert len(keys)==len(tags)==1287
by_part=Counter(r[1]for r in tags)
assert (by_part['EDGE'],by_part['POS'],by_part['REL'])==(49,90,88)
bom={r[0]:r for r in read('Instrumentation-BOM')}
assert all(n==int(bom[k][5]) for k,n in by_part.items())
assert set(bom)-set(by_part)==set('ISO CU JACK PATCH OUT PHREF ECREF DOREF STORE CAL OPS TEST REPL'.split())
sources={r[0]:r for r in read('Evidence')}
assert len(sources)==48
assert all(r[3].startswith('https://')for r in sources.values())
for k,r in bom.items():
    assert int(r[7])==int(r[5])+int(r[6])
    if r[8]:
        assert N(sources[r[10]][2])==N(r[8])
        assert N(r[9])==N(r[8])*N(r[7])
    else:
        assert not r[9]
for period,n,priced,total in [('Build',72,35,'81743.76'),('Annual',8,4,'1147.17')]:
    part=[r for r in bom.values() if r[3]==period]
    assert len(part)==n and sum(bool(r[8])for r in part)==priced
    assert sum(N(r[9]or '0')for r in part)==N(total)
labor=read('Integration-labor')
assert all(N(r[1])*N(r[2])==N(r[3]) and N(r[3])*N(r[5])==N(r[6]) for r in labor)
assert [sum(N(r[i])for r in labor) for i in [6,7]]==[N('6155.68'),N('2833.92')]
assert len(read('Mission-crosswalk'))==25
demo=read('Demo-map')
assert len(demo)==12 and all(r[4] in keys for r in demo)
service=read('Service-log')
assert {r[0]for r in service}==set(bom) and all(r[4]=='Not run'for r in service)
cams=read('Camera-privacy')
assert len(cams)==15 and sum(r[3]=='Inside' for r in cams)==6
assert all(r[0] in keys and r[5:8]==['OFF']*3 for r in cams)
drops=read('Copper-drops')
assert len(drops)==len({(r[1],r[2])for r in drops})==76
assert all(r[0]in keys for r in drops)
assert sum(int(r[3]) for r in drops if r[4]=='Indoor')==2011
links=read('Fiber-links')
assert len(links)==len({r[2] for r in links})==8
assert max(int(r[5]) for r in links)==301
for k,x,y,*nums in read('Cabinet-budget'):
    used,ports,free,power,rating,margin=map(int,nums)
    children=[r for r in drops if r[1]==k]
    assert used==len(children)==ports-free and free>=0
    assert power==sum(int(r[5])for r in children)==rating-margin and margin>=12
    assert len([r for r in links if r[0]==k])==1
with zipfile.ZipFile(root/'Stage08-Review.zip')as zf:
    assert set(zf.namelist())=={p.name for p in root.iterdir()if p.suffix in ('.csv','.dxf')}
    for p in zf.namelist():assert zf.read(p)==(root/p).read_bytes()
dims=[]
for f in sorted(root.glob('*.dxf')):
    doc=ezdxf.readfile(f)
    assert doc.units==6 and not doc.audit().errors
    dims.append(len(doc.modelspace().query('DIMENSION')))
assert dims==[2,4,2,2,2]
with fitz.open(root/'ASTRO-USA_Instrumentation.pdf')as pdf:
    assert len(pdf)==18
    for j,page in enumerate(pdf):
        assert 'I-'+str(500+j) in page.get_text()
        assert all(page.rect.contains(fitz.Rect(*r[:4]))for r in page.get_text('words'))
    assert {s[3]for s in sources.values()}=={l['uri']for p in pdf for l in p.get_links()}
print('Stage 08 files passed. STEP digest, 40 route pairs, spares and prices, privacy defaults, copper and optical budgets, 5 DXFs, 12 dimensions and 18 PDF sheets.')
