"""Read the actual release bytes. Run in the project root."""
import hashlib,json,csv,math,zipfile,ezdxf,fitz
from collections import Counter
from pathlib import Path
D=Path('primary-habitat/water')
def rows(name):return list(csv.reader((D/(name+'.csv')).open(encoding='utf-8-sig')))[1:]
def data(name):return json.loads(Path('website/'+name+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def near(a,b):assert abs(a-b)<1.e-5,(a,b)
R=data('radial12');site=data('site12');w=data('water12');H=data('farm12')
assert Counter(b['z']for b in R['bays'])=={'W':22,'E':22,'S':22,'C':16}
assert len(R['exits'])==16 and len(R['tunnels'])==4 and len(rows('P07-hatches'))==164
assert {t['z']:t['length']for t in R['tunnels']}=={'W':21,'E':21,'S':6.75,'N':7.5}
assert len(rows('Full-racks'))==660 and len(rows('Full-lots'))==1360 and len(rows('Full-survey'))==1360*9
assert len({r[0] for r in rows('Full-lots')})==1360
assert sum(x[2]for x in H['groups'])==1480 and sum(x[3]for x in H['groups'])==1360
for z in 'WES':
    group=[b for b in R['bays']if b['z']==z]
    assert {b['crop']for b in group}==set(range(7))
    assert sorted(Counter(b['mid'][int(z=='S')]for b in group).values())==[11,11]
edge={frozenset([tuple(p[:2]),tuple(p[2:])])for p in R['links']}
def route(points):
    for a,b in zip(points,points[1:]):assert frozenset([tuple(a),tuple(b)])in edge,(a,b)
    return sum(math.dist(a,b)for a,b in zip(points,points[1:]))
scene=data('cad12')['scene']
assert len(scene)==len(rows('ZR7-placements'))==465
for b in R['bays']:
    t=b['tag'];r=b['routes'];p,q=r['pair']
    assert p['to']!=q['to'] and set(map(tuple,p['path'][1:])).isdisjoint(map(tuple,q['path'][1:]))
    for obj in (p,q,r['worst']):
        assert obj['to'][0]==b['z'] and R['exits'][obj['to']]==obj['path'][-1]
        near(obj['m'],route(obj['path']))
    assert b['walk'][0]==[0,0] and b['walk'][-1]==b['mid']
    route(b['walk'])
    assert any(k==t and g=='R'+b['z']and [x,y]==b['mid'] and a==b['yaw'] for k,g,x,y,h,a,*_ in scene)
assert len(w['devices'])==72 and len(w['lines'])==13 and len(w['cases'])==24
for r,s in zip(w['lines'],w['runs']):
    near(r['L'],route(r['points']));near(s[7],(r['L']+3.4616)*1.15)
for r in w['cases']:
    near(r['external'],r['uncaptured']+r['rejected']+r['foodWater']+17.4+r['oxygenFeed'])
    near(r['mission'],r['external']*r['days'])
for t in w['tanks']:assert t[4]<=t[3]
near(w['baseline']['external'],173.77442672)
assert len(rows('Bay-outages'))==66 and min(float(a[13])for a in rows('Bay-outages'))>99
assert len(rows('P07-cameras'))==15
assert all(r[5:8]==['OFF']*3 and r[1]not in ['U-A3','U-A4','CQ-03','C-A3','C-A5']for r in rows('P07-cameras'))
assert all((D/r[3]).exists()for r in rows('Water-references')if not r[3].startswith('https'))
assert site['zones']['H']==[17,158,148,132]and site['origin']==[91,231]
assert min(a[7]for a in site['records'])>4.54
reg=rows('ZR7-register')[0];land=rows('ZC01-register')[0]
assert reg[2]=='19559' and land[2]=='639'
assert list(map(float,reg[3:7]))==[-65,65,-67,54.24]
for name,h in [(reg[-1],reg[-2]),('ASTRO-USA_ZC01_P03.zip',land[-1])]:
    with zipfile.ZipFile(D/name)as z:
        assert not z.testzip()
        assert hashlib.sha256(z.read(next(p for p in z.namelist() if p.endswith('.step')))).hexdigest()==h
assert len(list(D.glob('*.dxf')))==4
for p in D.glob('*.dxf'):
    d=ezdxf.readfile(p);assert not d.audit().errors and d.units==6
    assert len(d.modelspace().query('DIMENSION'))>=2
    if p.name.startswith('W'):assert len(d.modelspace().query('POLYLINE'))==13
with fitz.open(D/'ASTRO-USA_ZR7.pdf')as doc:
    assert len(doc)==8 and len(doc.get_toc())==8
    for i,p in enumerate(doc):
        assert str(901+i) in p.get_text()
        assert all(p.rect.contains(fitz.Rect(block[:4])) for block in p.get_text('blocks'))
with zipfile.ZipFile(D/'Stage12-Review.zip') as z:
    assert z.testzip() is None
    for f in D.iterdir():
        if f.suffix in ('.csv','.pdf','.dxf'):assert f.read_bytes()==z.read(f.name)
print('CAD archives, PDF, DXF, site, farm, route graph and water checks passed.')
