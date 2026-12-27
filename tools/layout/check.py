"""Cross-check the model against issued tables, drawings and a separate routing implementation."""
import sys
sys.dont_write_bytecode=True
from model import *
import ezdxf, fitz, zipfile

def table(n):
    with (D/(n+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def data(key):
    return json.loads(Path('website/layout-'+key+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def match(a,b):
    assert abs(a-b)<1e-4,(a,b)
def norm(u,v):
    assert u[0]==v[0]or u[1]==v[1]
    return math.dist(u,v)
cases0=cases()
assert json.loads(json.dumps(cases0))==data('data')['cases']
assert len(cases0)==8
ports=table('End-doors')
assert len(ports)==len({(x['Case'],x['Door'])for x in ports})==488
routes0=table('Route-trials')
assert len(routes0)==1248
assert len(table('Module-positions'))==216
assert len(table('Wall-farms'))==64 and len(table('Exit-transitions'))==16
assert sum(int(t['Assigned ft2'])for t in table('Room-program'))==2100
assert len(table('Layout-comparison'))==8
num=0
for k,s in cases0.items():
    v=s['stats']; lower=s['levels'][0]
    assert len(s['bays'])==(37 if k[2]=='2' else 17)
    doors=[r for r in ports if r['Case']==k]
    assert len([r for r in doors if r['Module']!='HUB'])==2*(len(s['bays'])+1)
    assert all(r['Traffic'].startswith('Two-way ingress and egress')for r in doors)
    assert {r['Door'] for r in doors if r['Module']=='HUB'}>={'HUB-TOP','HUB-LOW','HUB-A','HUB-B'}
    assert v['canopy']>=v['target'] and v['coreNet']>v['coreNeed']
    for a in s['dual']:
        assert any(r['Optional aligned discharge']==a['id'] and r['Door']==a['tag']+'-B' for r in doors)
        assert all(overlap(span(*z,2.4),a['apron'])<1.e-5 for z in s['lines'][0])
        assert not any(overlap(a['apron'],t['box'])>1.e-5 for t in s['bays'])
    for lv in (1,2):
        group=[b for b in s['bays'] if b['level']==lv]
        goals={p:t for t,p in s['goals'][lv-1]}
        stubs=s['landings'] if lv==2 else [[pt(x-(H if x>0 else -H),y),(x,y)]for x,y in goals]
        for extra in ([False,True]if lv==1 else [False]):
            if extra:
                for c in s['dual']:
                    goals[c['outside']]=c['id']
                    stubs.append([next(b['ends'][1] for b in group if b['tag']==c['tag']),c['outside']])
            G0=net(s['lines'][lv-1]+stubs,{b['tag']:b['ends']for b in group},goals)
            edges={edge(i,j) for i in G0 for j in G0[i]}
            # Independently relax the distances from all goals, excluding each possible edge in turn.
            worst={b['tag']:0 for b in group}
            for cut in [None]+sorted(edges):
                d={i:(0 if i in goals else math.inf)for i in G0}
                for _ in range(len(G0)):
                    changed=False
                    for i,j in edges:
                        if (i,j)==cut:continue
                        w=norm(i,j)
                        if d[i]+w<d[j]:d[j]=d[i]+w;changed=True
                        if d[j]+w<d[i]:d[i]=d[j]+w;changed=True
                    if not changed:break
                for b in group:
                    dist0=[d.get(x,math.inf)+norm(b['mid'],x)for x in b['ends']]
                    nominal=min(dist0)
                    if not cut:
                        match(nominal,b['four']['m']if extra else b['routes']['short'])
                        # Either room door itself may fail, leaving only the other.
                        nominal=max(dist0)
                    worst[b['tag']]=max(worst[b['tag']],nominal)
                num+=len(group)
            for b in group:
                tag=b['tag'];r=b['routes']
                match(worst[tag],b['stress4'] if extra else r['worst']['m'])
                if extra:continue
                for i,pt0 in enumerate(b['doors']):
                    rr=next(t for t in doors if t['Door']==tag+'-'+'AB'[i])
                    assert tuple(float(rr['Door '+u+' m'])for u in 'XY')==pt0
                    assert tuple(float(rr['Gallery '+u+' m'])for u in 'XY')==b['ends'][i]
                    match(norm(pt0,b['mid']),4.25);match(norm(pt0,b['ends'][i]),1.2)
                a,z=r['pair']
                assert a['to']!=z['to'] and not set(a['path'][1:])&set(z['path'][1:])
                assert all(edge(u,w) in edges for rr in [a,z] for u,w in zip(rr['path'][1:],rr['path'][2:]))
                p=r['worst']['path']
                assert edge(*r['worst']['cut']) not in {edge(*seg) for seg in zip(p,p[1:])}
    if k[2]=='1':
        future=cases0[k[:2]+'2']
        for b in s['bays']:
            assert b['doors']==next(t['doors']for t in future['bays']if t['tag']==b['tag'])
        for c in s['dual']:
            outer=next(t for t in future['bays']if t['tag']==c['outer'])
            assert c['outside']==outer['doors'][0]
            assert overlap(c['apron'],outer['box'])>8.99
for row in routes0:
    p=json.loads(row['Ordered path m XY'])
    match(sum(norm(i,j)for i,j in zip(p,p[1:])),float(row['Length m']))
assert cases0['LR2']['stats']['opt']==5.55 and cases0['RR2']['stats']['opt']==-2.60
assert cases0['LR2']['stats']['worst4']==48.5 and cases0['LR2']['levels'][0]['worst']==77.2
print('8 variants, 488 interfaces, 1,248 paths and',num,'independent route comparisons passed.')
files=[(Path(p),n)for p,n in data('files')]
assert len(files)==27 and all(p.stat().st_size==n for p,n in files)
with zipfile.ZipFile(next(D.glob('*.zip')))as z:
    assert len(z.namelist())==26
    for p,n in files:
        if p.suffix!='.zip':assert z.read(p.name)==p.read_bytes()
pdf=fitz.open(next(D.glob('*.pdf')))
assert len(pdf)==len(pdf.get_toc())==19
for i,p in enumerate(pdf):
    t=p.get_text()
    assert p.rect.width==2592 and p.rect.height==1728
    assert 'PRELIMINARY' in t and 'A-'+str(200+i)in t
    assert all(30<=x0<x1<=2562 and 30<=y0<y1<=1698 for x0,y0,x1,y1,*_ in p.get_text('words'))
assert len(list(D.glob('*.dxf')))==15
for path in sorted(D.glob('*.dxf')):
    doc=ezdxf.readfile(path)
    assert doc.units==6 and not doc.audit().errors
    m=doc.modelspace()
    assert len(m.query('DIMENSION'))>=2 and len(m.query('TEXT[layer=="REVIEW"]'))==1
    k={'201':'LR2','202':'RR2','203':'LR1','204':'RR1','205':'LR2','206':'RR2','214':'LW2','215':'RW2'}.get(path.stem[2:])
    if k:
        centers=[[(u+x)/2,(v+y)/2]for obj in m.query('LWPOLYLINE[layer=="DOOR"]')for (u,v),(x,y)in [obj.get_points('xy')]]
        level=2 if path.stem in ['A-205','A-206']else 1
        for b in cases0[k]['bays']:
            if b['level']==level:assert all(any(math.dist(point,z)<.00001 for z in centers)for point in b['doors'])
print('Drawing boundaries, end-door coordinates, DXF units, dimensions, archive contents and sheet count passed.')
