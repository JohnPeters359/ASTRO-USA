"""Independent arithmetic, gas, build and drawing checks for ZR1 P04."""
import csv,json,hashlib,math,zipfile
from pathlib import Path
import fitz,ezdxf
D=Path('primary-habitat/farm')
def read(k):
    with (D/(k+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.reader(f))[1:]
def near(a,b,t=.00001):assert abs(float(a)-float(b))<t,(a,b)
for stem,key,col in [('ASTRO-USA_Tower','Tower-register',7),('ASTRO-USA_ZR1_P04','ZR1-P04-register',9)]:
    with zipfile.ZipFile(D/(stem+'.zip'))as z:
        files=[x for x in z.namelist() if x.lower().endswith(('.step','.stp'))]
        assert len(files)==1
        assert hashlib.sha256(z.read(files[0])).hexdigest()==read(key)[0][col]
assert len(read('Tower-parts'))==92
assert read('Tower-register')[0][2:5]==['1160.0','400.0','1900.0']
assert read('ZR1-P04-register')[0][1:3]==['430','8430']
assert len(read('ZR1-P04-Placement-register'))==430
assert len(read('ZR1-P04-routes'))==40
stations=read('Tower-locations')
assert len(set(r[0] for r in stations))==304
devices={r[0]:r for r in read('Device-schedule')}
assert len(devices)==1406
for row in stations:
    if row[2]=='Bay':
        device=devices['RACK-'+row[0]]
        assert device[2]==row[1] and device[7]=='BUS-'+row[1]
        for x,y in zip(row[3:6],device[3:6]):near(x,y,.001)
    else:assert 'RACK-'+row[0] not in devices
for j in range(6):
    r=devices['ECL-01-R'+str(j+1)]
    near(r[3],24.75+1.27*(-1 if j<3 else 1));near(r[4],23+(j%3-1)*1.8)
audit=read('Gallery-audit')
assert len(audit)==170 and len(set(r[5]for r in audit if r[5]))==135
assert len([r for r in audit if r[3]=='Sleeve'])==64
assert sum(int(r[8]) for r in audit)==44 and sum(r[7]=='hold' for r in audit)==35
for r in audit:
    if r[5]:assert r[8]=='0' and float(r[6])<=float(r[2])
    else:assert r[3]=='Fixed' and float(r[2])>=int(r[8])*1.18-.02-1e-6
transit=read('T10-transit')
assert len(transit)==728
for r in transit:
    a=math.radians(int(r[2]))
    near(r[3],400*math.cos(a)+1160*math.sin(a))
    assert (r[-1]=='Fits')==(int(r[2])<=35)
groups=read('Lighting-banks')
assert sorted(r[0] for r in groups)==sorted(set(x[1]for x in stations if x[2]=='Bay'))
power=read('Daily-loads')
assert len(power)==24
for row in power:
    lit=[r for r in groups if (int(row[0])-int(r[3]))%24<int(r[4])]
    assert sum(int(r[6])for r in lit if r[1]=='Air trial')==150 and len(lit)==19
    near(row[-1],52.34)
for r in read('Scenarios'):
    n,hi=map(int,r[1:3]);low=n-hi
    near(r[9],(low*96*16+hi*259.2*18+n*37*24)/1000)
    near(r[10],float(r[9])*365*.137)
    lines=[x for x in read('Tower-BOM')if x[0]==r[0]]
    near(r[11],sum(float(x[5]or 0) for x in lines[:-2]))
    near(r[12],float(r[11])+46.08*1.5*n)
    near(r[13],float(r[12])+31.87*4*n)
for r in read('Sizing-screen'):
    n,u,k,t,target=map(float,r[:5])
    assert float(r[9])>=target and float(r[9])-9.6*u<target
for r in read('Plant-air'):
    near(float(r[4])+float(r[8]),4.92)
    near(float(r[5])+float(r[9]),6.24)
    near(float(r[4])*44,32*float(r[5])*float(r[2]),.0002)
for r in read('Air-reserve'):
    days=float(r[0])/24
    near(r[6],days*4.92*1.15);near(r[7],days*6.24*1.15)
    near(r[8],days*4.92*1.15*1.125);near(r[9],days*17.4*1.15)
with fitz.open(D/'ASTRO-USA_Farm.pdf')as pdf:
    assert len(pdf)==len(pdf.get_toc())==8
    for j,p in enumerate(pdf):
        assert 'F-'+str(700+j)in p.get_text()
        assert all(p.rect.contains(fitz.Rect(*s[:4])) for s in p.get_text('words'))
    assert {r[-1]for r in read('Farm-sources')if r[-1].startswith('http')}=={l['uri'] for l in pdf[-1].get_links()}
for i in range(3):
    doc=ezdxf.readfile(D/f'F-{700+i}.dxf')
    assert doc.units==6 and not doc.audit().errors and len(doc.modelspace().query('DIMENSION'))>=3
with zipfile.ZipFile(D/'Stage10-Review.zip')as z:
    assert set(z.namelist())=={p.name for p in D.iterdir() if p.suffix in ('.pdf','.dxf','.csv')}
    assert all(z.read(n)==(D/n).read_bytes() for n in z.namelist())
manifest=json.loads(Path('website/farm-files.js').read_text().split('=',1)[1].strip().rstrip(';'))
assert manifest==[[str(p),p.stat().st_size] for p in sorted(D.iterdir())]
print('P04 verified. Two STEP digests, 304 placements, 728 transits, 54 sizing cases, air, lighting, labor, devices, references, 8 sheets and 3 DXFs.')
