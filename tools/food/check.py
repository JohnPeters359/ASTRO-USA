"""Check P06 against the independent registers, diagrams and release bundle."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
from zipfile import ZipFile
import csv, math, json, fitz, ezdxf
D=Path('primary-habitat/food')
def read(tag):
    with (D/(tag+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def same(x,y,eps=1e-5):
    assert abs(float(x)-float(y))<eps,(x,y)
campus=json.loads(Path('website/food-campus.js').read_text().split('=',1)[1].strip().rstrip(';'))
for tag,groups,solids in [('ZR6',650,21137),('ZR1-P05',430,10017)]:
    reg=read(tag+'-register')[0]
    assert list(map(int,reg[1:3]))==[groups,solids]
    with ZipFile(D/reg[10]) as archive:
        step,=[k for k in archive.namelist() if k.endswith('.step')]
        digest=sha256()
        with archive.open(step) as f:
            for block in iter(lambda:f.read(1048576),b''):digest.update(block)
        assert digest.hexdigest()==reg[9]
assert len(campus['scene'])==len(read('ZR6-placements'))==650
for pose,row in zip(campus['scene'],read('ZR6-placements')):
    assert pose[:2]==row[:2]
    for x,y in zip(pose[2:],row[2:]):same(x,y)
bays={r[0]:r for r in read('Full-bays')}
assert len(bays)==66 and set(bays)==set(campus['program'])
assert [k for k,b in bays.items() if int(b[3])==0]==['F-E14']
assert sum(int(r[3])+int(r[4]) for r in bays.values())==1490
racks={r[0]:r for r in read('Full-racks')}
assert len(racks)==660
for key,zone,tiers,x,y,z,*_ in racks.values():
    tag,side=key.rsplit('-',1)
    X,Y=campus['centers'][tag]
    assert [int(tiers),zone]==campus['program'][tag][1:]
    sign=-1 if zone=='Core' and Y<0 else 1
    same(x,X+sign*1.19*(-1 if side[0]=='L' else 1))
    same(y,Y+sign*(int(side[1])-3)*1.18)
    same(z,1.5308)
lots=read('Full-lots')
assert len(lots)==len(set(r[0]for r in lots))==1360
bybay=Counter()
for loc,crop,start,first,end,kg in lots:
    rack,tier=loc.rsplit('-',1)
    bay=rack.rsplit('-',1)[0]
    assert 1<=int(tier)<=int(racks[rack][2]) and bays[bay][1]==crop
    assert int(first)>=0 and int(end)-int(first)==int(first)-int(start)
    bybay[bay]+=1
assert all(bybay[k]==int(b[3])for k,b in bays.items())
assert Counter(r[0]for r in read('Full-survey'))==Counter({r[0]:9 for r in lots})
crops=read('Full-crops')
assert len(crops)==7
same(sum(float(r[4]) for r in crops),1077.12)
for r in crops:
    n=int(r[3]);m=int(r[7]);k=int(r[5])
    assert n-math.ceil(n/k)>=m and n-1-math.ceil((n-1)/k)<m
    same(float(r[18])-float(r[20]),r[21])
runs=read('Bay-outages')
assert len(runs)==66 and {r[0] for r in runs}==set(bays)
assert all(float(r[3])>=18210 and float(r[4])>=1 and int(r[5])==1 and float(r[13])>=99 for r in runs)
power=[float(r[-1])for r in read('Full-power')]
assert len(power)==24
same(sum(power),5183.541,0.001)
same(max(power),225.566,0.001)
assert len(read('Full-nutrition'))==42
same(read('Iron-feasibility')[1][2],9.20286)
for name in ['F-801','F-802','F-803']:
    doc=ezdxf.readfile(D/(name+'.dxf'))
    assert doc.units==ezdxf.units.M and not doc.audit().errors and len(doc.modelspace().query('DIMENSION'))>0
with fitz.open(D/'ASTRO-USA_Food.pdf') as pdf:
    assert len(pdf)==10
    for i,page in enumerate(pdf):assert 'F-'+str(800+i) in page.get_text()
with ZipFile(D/'Stage11-Review.zip') as archive:
    files={f.name:f for f in D.iterdir()if f.suffix in ('.csv','.dxf','.pdf')}
    files.update({'inputs/'+n:Path('tools/food')/n for n in ('diet-basis.json','nutrient-inputs.csv')})
    assert set(archive.namelist())==set(files)
    assert all(archive.read(n)==p.read_bytes()for n,p in files.items())
print('P06 verified 650 groups, both STEP digests, 660 racks, 1,360 lots, 12,240 survey points, 66 outages, lighting, menu, 3 DXFs, 10 sheets and archive.')
