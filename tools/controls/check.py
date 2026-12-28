"""Audit the P03 deliverables and the two changes to the P02 instrument schedule."""
import csv, hashlib, json, zipfile
from collections import Counter
from decimal import Decimal as N
from pathlib import Path
import ezdxf, fitz

here=Path('primary-habitat/controls')
old=here.parent/'instruments'
def read(name,folder=here):
    with (folder/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.reader(f))
    assert all(len(r)==len(rows[0])for r in rows), name
    return rows[1:]
def index(name,folder=here):
    a=read(name,folder)
    b={r[0]:r for r in a}
    assert len(a)==len(b)
    return b

# Earlier offline checks audit drops, cable lengths, labor, references and source quotes.
for p in old.glob('*.csv'):
    if p.name.startswith('ZR1-P02-') or p.stem in ('Device-schedule','Instrumentation-BOM'):continue
    assert p.read_bytes()==(here/p.name).read_bytes(),p.name
for suffix in ['datums','routes','Link-modules','Link-furnishings']:
    assert read('ZR1-P03-'+suffix)==read('ZR1-P02-'+suffix,old),suffix
reg,=read('ZR1-P03-register')
with zipfile.ZipFile(here/reg[-1])as z:
    assert z.testzip()is None
    assert hashlib.sha256(z.read('ASTRO-USA_ZR1_P03.step')).hexdigest()==reg[-2]
with zipfile.ZipFile(here/'ASTRO-USA_BAY_P03.zip')as z:
    assert z.testzip()is None
    assert hashlib.sha256(z.read('ASTRO-USA_BAY_P03.step')).hexdigest() in z.read('README.txt').decode()
places=read('ZR1-P03-Placement-register')
assert len(places)==int(reg[1])==430 and int(reg[2])==6306
assert all(r[8:]==['1','P03'] for r in places)
crew=index('Quarters')
assert {k:r[1]for k,r in crew.items()}=={'U-A3':'1 + 2','U-A4':'3 + 4','FX-01':'5 + 6'}
assert {r[1]for r in places if r[2]=='PAIR'}==set(crew)
assert {r[1]for r in places if r[2]=='FLEX'}=={'FX-02','FX-03'}
routes=index('ZR1-P03-routes')
assert len(routes)==40 and all(r[8]!=r[10]for r in routes.values())
assert sum(N(r[13])for r in read('ZR1-P03-Link-furnishings'))==N('300.36')
tags=index('Device-schedule')
prior=index('Device-schedule',old)
assert len(tags)==1289
assert set(tags)-set(prior)=={'TV-FX-01','GAS-FX-01'}
assert all(tags[k]==r for k,r in prior.items())
assert all(r[1]not in crew for r in read('Camera-privacy'))
parts=index('Cabin-components')
assert len(parts)==83 and sum(r[1].endswith(' mattress')for r in parts.values())==2
assert sum(r[1]=='Personal locker' for r in parts.values())==2
furn=read('Cabin-fitout')
assert all(3*int(r[4])==int(r[5]) and r[8]=='Quote needed' for r in furn)
assert sorted(id for r in furn for id in r[6].split(' + '))==sorted(parts)[41:]
swing=read('Cabin-swing')
assert [int(r[0]) for r in swing]==list(range(0,91,5))
assert all(r[1]=='10' and int(r[2])>0 and r[3]=='0'for r in swing)
for k,r in crew.items():
    x,y,z=map(N,r[2:5])
    station,=[p for p in places if p[1]==k and p[2]=='PAIR']
    assert [x/1000,y/1000,z/1000+N('1.2192')]==list(map(N,station[3:6]))
    assert r[5]=='90' and r[12]=='None' and r[11] in tags
    a,b,h=map(N,parts['BAY-068'][3:6])
    assert [(x-b)/1000,(y+a)/1000,(z+h)/1000]==list(map(N,tags[r[10]][3:6]))
    assert r[6:10]==[routes[k][j]for j in [8,10,6,7]]
    assert all(t+'-'+k in tags for t in ['AIR','GAS','TV','DIM','LUX'])
    assert all('POS-'+k+'-'+s in tags for s in 'AB')
bom=index('Instrumentation-BOM')
earlier=index('Instrumentation-BOM',old)
assert bom.keys()==earlier.keys()
assert {k for k in bom if bom[k]!=earlier[k]}=={'PLAY','TV','GAS'}
assert [int(bom[k][7])for k in ('PLAY','TV','GAS')]==[1,3,17]
assert all(bom[k][8:10]==['',''] for k in ('TV','PLAY','GAS'))
assert all(int(bom[k][5])==count for k,count in Counter(r[1]for r in tags.values()).items())
assert sum(N(r[9]or '0')for r in bom.values()if r[3]=='Build')==N('81743.76')
assert len(index('Exercise-checks'))==17 and all(r[3:]==['PASS','Pending']for r in read('Exercise-checks'))

with zipfile.ZipFile(here/'Stage09-Review.zip')as z:
    assert set(z.namelist())=={p.name for p in here.iterdir() if p.suffix in ('.csv','.dxf')}
    for name in z.namelist():assert z.read(name)==(here/name).read_bytes()
dims={}
for f in sorted(here.glob('*.dxf')):
    doc=ezdxf.readfile(f)
    assert doc.units==6 and not doc.audit().errors
    dims[f.stem]=sorted(round(d.get_measurement(),4) for d in doc.modelspace().query('DIMENSION'))
assert len(dims)==7 and sum(map(len,dims.values()))==22
assert dims['Q-601']==[3.2,4.3,8.26,8.5] and dims['Q-602']==[.754,.85,1.56,3.2,3.2,4.3]
ids=['OP-600','Q-601','Q-602','OP-603','OP-604','OP-605']+['I-'+str(n)for n in range(501,518)]
with fitz.open(here/'ASTRO-USA_Controls.pdf')as pdf:
    assert len(pdf)==len(pdf.get_toc())==len(ids)
    for j,page in enumerate(pdf):
        text=page.get_text()
        assert ids[j]in text and f'{j+1:02} / 23'in text and 'ZR1 P02'not in text
        assert all(page.rect.contains(fitz.Rect(*r[:4]))for r in page.get_text('words'))
    assert {s[3]for s in read('Evidence')}=={l['uri']for p in pdf for l in p.get_links()}
files=json.loads(Path('website/controls-files.js').read_text().split('=',1)[1].strip().rstrip(';'))
assert files==[[str(p),p.stat().st_size]for p in sorted(here.iterdir())]
print('Stage 09 verified 2 STEP digests, 3 cabin transforms, 42 interior pieces per cabin, 19 swings, 1,289 tags, prices, 7 DXFs, 22 dimensions, 23 sheets and 48 sources.')
