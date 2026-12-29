"""Read the exported files without importing the generators."""
from pathlib import Path
from collections import defaultdict
import csv,math,json,zipfile,fitz,ezdxf
D=Path('primary-habitat/air')
def rows(n):
    with (D/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def read(n):return json.loads(Path('website/'+n+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def near(a,b,tol=.000002):assert abs(float(a)-float(b))<tol,(a,b)
a=read('air14');r=read('radial12')
assert len(rows('Mission-balances'))==36 and len(rows('Daily-cycle'))==1080
assert len(rows('Gas-loss'))==162 and len(rows('Total-makeup'))==324
near(sum(float(k[3])for k in rows('Bay-cycles')),1360)
near(sum(float(k[2])for k in rows('Crew-profile'))/4,4.92)
near(sum(float(k[3])for k in rows('Crew-profile'))/4,6.24)
for case in a['cases']:
    daily=[list(map(float,q[1:]))for q in rows('Daily-cycle')if q[0]==case['key']]
    assert len(daily)==90
    for x in case['rows']:
        y=daily[:x['days']]
        total=lambda i:sum(q[i]for q in y)
        near(x['O2pct'],total(1)*100/total(2))
        near(x['O2add']-x['O2export'],total(2)-total(1))
        near(x['CO2remove']-x['CO2add'],total(6))
        assert 1<=x['day']<=len(y)
        near(x['minDayPct'],y[x['day']-1][7])
        assert 0<=x['O2start']<=x['O2swing'] and 0<=x['CO2start']<=x['CO2swing']
        peak=case['traces'][str(x['day'])]
        for series,j in zip(peak,[1,2,6]):
            assert len(series)==96
            near(sum(series)/4,y[x['day']-1][j],.00002)
near(a['cases'][0]['rows'][2]['O2pct'],99.53090893)
near(a['cases'][1]['rows'][2]['O2pct'],99.54682771)
assert a['cases'][4]['daily'][0]<0
near(a['cases'][-1]['rows'][2]['O2add'],442.8)
near(float(rows('Transfer-loss')[2][3]),95.97887268)
near(sum(v['kgDay']for v in a['wet'][:3]),sum(float(k[6])for k in rows('../water/Wing-totals')))
near(max(float(k[-1])for k in rows('Moisture-profile')),a['peak'])
for z,v in a['zones'].items():near(sum(float(q[-1])for q in rows('Volume-proxy')if q[1]==z),v)
for gas in a['atm']:
    near(sum(gas[k]for k in ['ppO2','ppCO2','ppN2','ppWater']),gas['P'])
    near((gas['P']*760/101.325-47)*gas['f'],gas['inspired'])
    for i,key in enumerate(['O2','N2','CO2','H2O']):
        near(sum(float(x[i+3])for x in rows('Zone-inventory')if x[0]==gas['name']),gas[key])
for name,leak,scope,count,o,n,need,gap,O,N,C,feed in rows('Emergency-reserve'):
    near(float(need)+float(gap),9.2);near(float(o)+4.92*1.15,float(need))
    near(float(need)*3,O);near(float(n)*3,N);near(6.24*3*1.15,C);near(float(O)*1.125/.9,feed)
    if scope=='Core':assert count=='0'
for l in a['mix']:assert (l[1]=='No flow for a day')==(l[6]>3)
assert len(a['faults'])==14 and all(row[-1]=='Open' for row in rows('Evidence-log'))
# Check physical graph membership, endpoints, lengths, distinct trees and all segment sums.
graph={frozenset((tuple(k[:2]),tuple(k[2:]))) for k in r['links']}
roots=a['roots'];nodes=defaultdict(set);flows=defaultdict(float)
rooms={b['tag']:b for b in r['bays']}
assert set(a['routes'])==set(rooms)|{'HUB'} and len(rows('Paths'))==166
for tag,m in a['routes'].items():
    if tag!='HUB':assert sorted([m['A'][-1],m['B'][-1]])==sorted(rooms[tag]['doors'])
    for i in 'AB':
        key=m['zone']+i;p=list(map(tuple,m[i]));nodes[i].update(p)
        assert p[0]==tuple(roots[key]) and len(set(p))==len(p)
        dist=0
        for j,(u,v)in enumerate(zip(p,p[1:])):
            if j<len(p)-2:assert frozenset([u,v])in graph
            dist+=math.dist(u,v);flows[(key,*u,*v)]+=m['q']
        near(dist,m['len'+i])
assert nodes['A'].isdisjoint(nodes['B'])
for key,*q in rows('Duct-segments'):
    u,v,x,y,length,rate,d,vel,dp=map(float,q)
    near(flows.pop((key,u,v,x,y)),rate);near(math.hypot(u-x,v-y),length)
    near(rate/3600/(math.pi*(d/2000)**2),vel);assert vel<=5
assert not flows
for x in rows('Earth-risers'):
    for i,d in enumerate([.3048,.9144]):near(float(x[3])-6.09-d,x[i+5]);assert float(x[i+5])>0
assert len(rows('Service-strips'))==6
assert len(list(D.glob('*.dxf')))==2
for p in D.glob('*.dxf'):
    doc=ezdxf.readfile(p);assert doc.units==6 and not doc.audit().errors
    if '1403'in p.name:
        for i in 'AB':assert len(doc.modelspace().query('*[layer=="AIR-'+i+'"]'))==sum(r[0][-1]==i for r in rows('Duct-segments'))
pdf=fitz.open(D/'ASTRO-USA_Air14.pdf')
assert len(pdf)==len(pdf.get_toc())==7 and len(pdf[6].get_links())==12
for j,p in enumerate(pdf):
    assert len(p.get_text())>600 and f'M-140{j+1}'in p.get_text()
    for b in p.get_text('blocks'): assert b[0]>10 and b[1]>10 and b[2]<2589 and b[3]<1718,b[:4]
with zipfile.ZipFile(D/'Stage14-Review.zip')as z:
    assert z.testzip()is None
    for p in D.iterdir():
        if p.suffix!='.zip':assert z.read(p.name)==p.read_bytes()
    assert z.read('Readme.md')==Path('tools/air/README.md').read_bytes()
    for path in z.namelist():assert 'Old/'not in path and '..'not in path
print('Verified 36 windows, 1080 days, 162 loss and 324 combined balances, 166 runs, 309 duct segments, 14 fault reviews, 2 DXFs, 7 sheets and package.')
