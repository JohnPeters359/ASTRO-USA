"""Cross-check the published plans against the 3D data, paths and source archives."""
from fields import load, D, math, zipfile, lines
from hashlib import sha256
import fitz,ezdxf
def csv(name):
    with open(D/(name+'.csv'),'rb')as f:return lines(f)
r=load('radial12');cover=load('cover13');cad=load('cad12');station=load('stations12')
fld=load('site12');solar=load('solar16')
ex=r['exits']
assert len(ex)==14 and len(r['bays'])==82
assert set(ex)=={row[0]for row in cad['scene'] if row[1]=='EXIT'}=={row['Tag']for row in csv('P08-exits')}
assert len([a for a in csv('P08-passages')if a['ID'].startswith('C-G2-')and 'closed'in(a['End A'],a['End B'])])==2
assert len(station['tags'])==2958 and len(station['cameras'])==15
for tag in ['C-X2A','C-X2B']:
    assert all(tag not in str(a)for a in [station,r,cad,csv('P08-openings')])
for b in r['bays']:
    pair=b['routes']['pair']
    assert len(pair)==2 and pair[0]['to']!=pair[1]['to']
    assert not set(map(tuple,pair[0]['path'][1:])).intersection(map(tuple,pair[1]['path'][1:]))
    for path in pair+[b['routes']['worst']]:
        g=path['path'];assert g[-1]==ex[path['to']] and g[0]==b['mid']
        assert abs(sum(math.dist(x,y) for x,y in zip(g,g[1:]))-path['m'])<1.e-6
        if path==b['routes']['worst']:assert not any(sorted([x,y])==sorted(path['cut']) for x,y in zip(g,g[1:]))
assert max(b['routes']['worst']['m']for b in r['bays'])==64.5
for f in cover:
    assert len(f['rim'])==len(f['foot'])==1 and f['area']==10603.07
    g=f['rim'][0]
    def inside(x,y):
        return sum(1 for (a,b),(c,d)in zip(g,g[1:]+g[:1]) if (b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b))%2
    # Screen the four edges at 0.1 m spacing with 2 m extra clearance.
    for _,x,y,w,h,n in solar['areas']:
        assert n==0
        for i in range(10*(w+4)+1):
            assert inside(x-2+i/10,y-2) and inside(x-2+i/10,y+h+2)
        for i in range(10*(h+4)+1):
            assert inside(x-2,y-2+i/10) and inside(x+w+2,y-2+i/10)
        for tag,a,b,*_ in load('air14')['stacks']:
            assert not (x-1<a<x+w+1 and y-1<b<y+h+1),tag
        for s in csv('../air/Service-strips'):
            a=float(s['X m']);b=float(s['Y north m']);c=float(s['Y south m'])
            assert x+w<a-.6 or x>a+.6 or y>b or y+h<c
assert sum(w*h for _,x,y,w,h,n in solar['areas'])==4320
for tag in ['PV1','PV2']:
    rec=[t for t in solar['tables']if t[0]==tag]
    assert len(rec)==120 and len([v for v in fld['parts']['Z-'+tag]if v[0]=='pv'])==120
    u,v,du,dv=fld['zones'][tag]
    for i,(_,x,y,w,h)in enumerate(rec):
        assert x>=u+3 and y>=v+3 and x+w<=u+du-3 and y+h<=v+dv-3
        for _,a,b,c,d in rec[:i]:assert x+w<=a or x>=a+c or y+h<=b or y>=b+d
for d,q in solar['summary'].items():
    assert q['one']==3120*.44
    assert q['minAnnual']==math.ceil(q['year']*1000/1406/.44)
    assert q['minDec']==math.ceil(q['day']/2.27/.44)
    assert q['lossDec']==math.ceil(q['socket']*.52/.44)
    assert q['one']*1.406<q['year']<2*q['one']*1.406
    assert 2*q['one']*2.27<q['day']
for name,reg in [('ZR7_P08','P08-register'),('ZC01_P04','ZC01-P04-register')]:
    base='ASTRO-USA_'+name
    with zipfile.ZipFile(D/(base+'.zip'))as arc:
        body=arc.read(base+'.step')
        assert sha256(body).hexdigest() in csv(reg)[0].values()
        assert b'C-X2A' not in body and b'C-X2B' not in body
with zipfile.ZipFile(D/'ZR7-P08-Level-Cover.zip')as f:
    assert not f.testzip() and len([p for p in f.namelist()if p.endswith('.step')])==2
pdf=fitz.open(D/'ASTRO-USA_Site16.pdf');assert len(pdf)==3
for p in pdf:
    for x,y,u,v,*_ in p.get_text('blocks'):assert x>=0 and y>=0 and u<=p.rect.width and v<=p.rect.height
drawing=ezdxf.readfile(D/'C-1601.dxf')
assert not drawing.audit().has_errors
for layer,n in [('FUTURE-NO-PV',3),('PV1',120),('PV2',120),('LANDING',14)]:
    assert len([e for e in drawing.modelspace()if e.dxf.layer==layer])==n
print('Verified 82 pairs, 82 detours, 14 thresholds, 2 uninterrupted surfaces, 3 reserves, 240 ground tables, 3 STEP archives and layout sheets.')
