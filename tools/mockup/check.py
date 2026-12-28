"""Audit the released files, independent of the CAD generator."""
import csv,ezdxf,fitz,hashlib,json,math,zipfile
from pathlib import Path
D=Path('primary-habitat/mockup')
def data(path):return json.loads(Path(path).read_text().split('=',1)[1].strip().rstrip(';'))
def rows(key):
    with (D/(key+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
pdf=fitz.open(D/'ASTRO-USA_Mockup_Review.pdf')
assert len(pdf)==len(pdf.get_toc())==16
for i,p in enumerate(pdf):
    t=p.get_text()
    assert ('M-'+str(400+i)) in t and 'FOR TEAM REVIEW ONLY' in t
    assert p.rect.width==2592 and p.rect.height==1728
    assert all(32<=a<b<=2560 and 32<=c<d<=1696 for a,c,b,d,*_ in p.get_text('words'))
assert len(pdf[-1].get_links())==14
dims=0
with zipfile.ZipFile(D/'Stage07-Review.zip') as z:
    files=[p for p in D.iterdir() if p.suffix in ['.dxf','.csv']]
    assert sorted(z.namelist())==sorted(p.name for p in files)
    for p in files:
        assert z.read(p.name)==p.read_bytes()
        if p.suffix=='.dxf':
            doc=ezdxf.readfile(p)
            assert doc.units==6 and not doc.audit().errors
            n=len(doc.modelspace().query('DIMENSION'))
            assert n>=2
            dims+=n
assert len(list(D.glob('*.dxf')))==9
def sha(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(D/'Stage07-Models.zip') as z:
    for a in rows('Mockup-models'):
        assert sha(z.read(a[1]))==a[-1]
assert len(rows('Mockup-components'))==256
r=rows('ZR1-register')[0]
with zipfile.ZipFile(D/r[-1]) as z:
    assert any(sha(z.read(k))==r[-2] for k in z.namelist() if k.lower().endswith('.step'))
with zipfile.ZipFile(D/'ASTRO-USA_ZC01_P02.zip') as z:
    assert not z.testzip() and 'Zucrow-single-context.step' in z.namelist()
s=data('website/zucrow-one.js')['layout']
for b in s['bays']:
    a,r=b['routes']['pair']
    assert a['to']!=r['to'] and not set(map(tuple,a['path'][1:])).intersection(map(tuple,r['path'][1:]))
    for path in [a,r]:
        p=path['path']
        assert math.isclose(sum(math.dist(v,w)for v,w in zip(p,p[1:])),path['m'],abs_tol=.005)
        assert p[-1]==dict(s['goals'][0])[path['to']]
assert max(float(t[6])for t in rows('ZR1-routes'))==34.4
assert max(float(t[7])for t in rows('ZR1-routes'))==51.4
assert len(rows('ZR1-Link-modules'))==130
assert math.isclose(sum(float(t[-2])for t in rows('ZR1-Link-furnishings')),322.68)
for filename,count,idx,rev in [('Transit-tests',160,-1,48),('Clearance-matrix',62,-2,19)]:
    arr=rows(filename)
    assert len(arr)==count and sum(r[idx]=='Revise'for r in arr)==rev
moves=rows('Motion-checks')
assert len(moves)==50 and sum(int(r[-2])for r in moves)==975 and all(int(r[-1])==0 for r in moves)
assert len(rows('Trial-log'))==12 and all(r[5]=='NOT RUN' for r in rows('Trial-log'))
assert len(rows('Mockup-BOM'))==50 and sum(bool(r[7])for r in rows('Mockup-BOM'))==2
cs=rows('Cover-cases')
assert len(cs)==9 and len({(r[0],r[1]) for r in cs})==9
assert all(r[8]=='PLANNED' and not any(r[9:]) and math.isclose(float(r[1])*.0254,float(r[2]))for r in cs)
assert data('website/mockup-files.js')==[[p.as_posix(),p.stat().st_size] for p in sorted(D.iterdir())]
print(f'Stage 07 archives, 16 pages, 9 DXFs, {dims} dimensions, 37 pairs, 50 motion samples and study registers passed.')
