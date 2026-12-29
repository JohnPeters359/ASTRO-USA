"""Zucrow single deck ZR1. Keep the other stage 06 assemblies independent."""
import csv, sys, math, json, importlib.util, hashlib, zipfile, tempfile
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,'tools/assembly')
import model as m, check, export
spec=importlib.util.spec_from_file_location("network","tools/layout/model.py")
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
food='--food' in sys.argv
farm=food or '--farm' in sys.argv
quarters=farm or '--quarters' in sys.argv
flex=quarters or '--flex' in sys.argv
if quarters:
    sys.path.insert(0,'tools/controls')
    import quarters as q9
issue='P05' if food else 'P04' if farm else 'P03' if quarters else 'P02' if flex else 'P01'
out=Path('primary-habitat/food' if food else 'primary-habitat/farm' if farm else 'primary-habitat/controls' if quarters else 'primary-habitat/instruments' if flex else 'primary-habitat/mockup');out.mkdir(exist_ok=True)
def write(name,head,rows):
    if flex:name=name.replace('ZR1-','ZR1-'+issue+'-')
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(head.split(','));w.writerows(rows)
grid=[
 (23,'- F-C1 F-C2 F-C3 F-C4 F-C5 F-A8 F-C6 F-C7 -'),
 (10.5,'F-A7 F-A1 C-A3 C-A4 U-A3 U-A4 U-A6 F-A2 F-B1 F-B4'),
 (-10.5,'M-B8 F-B5 F-B6 U-A5 U-B4 U-B5 C-A5 C-A6 F-B7 F-B2'),
 (-23,'- F-D1 F-D2 F-D3 F-D4 F-C8 F-D5 F-D6 F-D7 F-D8')]
# P01 left three service pockets. P02 (--flex) assigns them to mission bays.
# F-D8 already occupies the east end of the south bank.
Y=[-29.25,-16.75,-4.25,4.25,16.75,29.25]
lines=[((-28.9,y),(28.9,y)) for y in Y]+[((x,-29.25),(x,29.25))for x in [-28.9,28.9]]+[((x,-4.25),(x,4.25))for x in [-11.55,11.55]]
exits={'X1':(-30.9,16.75),'X2':(30.9,-16.75),'X3':(-30.9,-16.75),'X4':(30.9,16.75)}
L=lines+[((28.9 if x>0 else -28.9,y),(x,y))for x,y in exits.values()]
zones=[];points=[];orig={b['tag']:b for b in m.S['LR2']['bays']}
flexes={(-24.75,23):'FX-01',(24.75,23):'FX-02',(-24.75,-23):'FX-03'}
if farm:
    sys.path.insert(0,'tools/farm')
    import installation
    flexes[(-24.75,23)]='CQ-03'
    flexes[(24.75,23)]='ECL-01'
    q9.names['CQ-03']=q9.names.pop('FX-01')
    q9.out=out
    if food:
        sys.path.insert(0,'tools/food')
        import fit11
        flexes[(-24.75,-23)]='PK-01'
for y,row in grid:
    for j,t in enumerate(row.split()):
        x=(j-4.5)*5.5
        if t=='-':
            if not flex:continue
            t=flexes[x,y]
        sign=1 if y>0 else -1
        ends=[(x,y+v*sign) for v in (-6.25,6.25)]
        doors=[(x,y+v*sign) for v in (-4.25,4.25)]
        zones.append(dict(tag=t,mid=(x,y),level=1,doors=doors,ends=ends,box=g.rect(x,y,4.3,8.5),axis='Y',use=('Crew quarters · '+str(q9.names[t][0])+'–'+str(q9.names[t][1])) if quarters and t in q9.names else 'ECLSS backup' if t=='ECL-01' else 'Clean food pack and release' if t=='PK-01' else 'Mission flex' if t.startswith('FX-') else g.describe(t)))
        for end,(u,v) in zip('AB',doors):points.append([t+'-'+end,u,v,1.5308,'Gallery'])
assert {b['tag']for b in zones}==set(orig).union(flexes.values() if flex else []) and len(zones)==37+3*flex
ports={b['tag']:b['ends']for b in zones}
G=g.net(L,ports,exits.values())
travel=[];dest={xy:k for k,xy in exits.items()}
for b in zones:
    t=b['tag'];paths=g.routes(G,b['mid'],b['ends'],dest);a,h=paths['pair']
    assert a['to']!=h['to'] and not set(a['path'][1:]).intersection(h['path'][1:])
    b['routes']=paths
    travel.append([t,*b['mid'],orig[t]['level'] if t in orig else '',*orig.get(t,{'mid':['','']})['mid'],paths['short'],paths['worst']['m'],a['to'],a['m'],h['to'],h['m']])
worst=max(row[7] for row in travel);best=max(row[6] for row in travel)
write('ZR1-routes','Bay,X m,Y m,LR2 floor,LR2 X m,LR2 Y m,Nearest exit m,Worst one gallery or approach link lost m,A via,Bay A path m,B via,Bay B path m',travel)
s=dict(key='ZR1',lines=[lines],landings=[],bays=zones,goals=[list(exits.items())],j=28.9,
       stats=dict(width=80.29,depth=62.50,worst=worst,nearest=best),lockCentre=33.645)
baseline=set(m.groups)
m.scene('ZR1')
if flex:
    # The three mission bays use the same R shell. Distinguish their circumferential bands.
    m.groups['RFLEX']=[('rack' if mat=='band' else mat,shape) for mat,shape in m.groups['R']]
    m.begin('FLEX')
    # Empty deck with two short side rails and four capped mission service panels.
    # These are geometric reservations. No structural or utility rating.
    for side in (-1,1):
        m.add('case',side*1.54,0,-.17,.10,5.9,.22)
        for y in [-1.9,1.9]:
            m.add('frame',side*1.458,y,-.17,.064,.66,.40)
            m.add('trim',side*1.411,y,-.17,.03,.47,.22)

if quarters:
    cabin=q9.insert(m,zones)
    if farm:installation.bays(m)
    if food:fit11.define(m,zones)
for b in zones:
    x,y=b['mid'];t=b['tag'];a=180 if y<0 else 0
    pair=quarters and t in q9.names
    isflex=not pair and t.startswith('FX-')
    m.place(t,'RFLEX' if isflex else 'R',x,y,m.C,a)
    m.place(t,'T11' if food and t.startswith('F-') else 'PACK11' if food and t=='PK-01' else 'MY11' if food and t=='M-B8' else 'LAB11' if food and t=='U-A5' else 'ECLSS' if t=='ECL-01' else 'NFT10' if farm and t.startswith('F-') else 'PAIR' if pair else 'FLEX' if isflex else dict(F='FARM',M='MYCO',U='ROOM',C='SERVICE')[t[0]],x,y,m.C,a)
    m.place(t,'SUPPORT',x,y,0)
m.place('HUB','HUB',0,0,.6);m.place('HUB','BASE',0,0,0)
m.place('AL','AL',33.645,0,m.C,-90);m.place('AL','SHORT',33.645,0,0,-90)
m.place('TUNNEL','TUNNEL',36.39,0,m.F);m.place('APRON','APRON',41.39,0,0)
for k,(x,y)in exits.items():m.place(k,'EXIT',x+(1.5 if x>0 else -1.5),y,m.F)
m.gallery(s,1)
for e,x in [('A',30.90),('B',36.39)]:points.append(['AL-'+e,x,0,m.F,'AL'])
for e,y in [('A',-2.15),('B',2.15)]:points.append(['HUB-'+e,0,y,m.F,'Side'])
for e,z in [('TOP',6.09),('LOW',.60)]:points.append(['HUB-'+e,0,0,z,'Secured'])
write('ZR1-datums','Tag,X m,Y m,Z m,Use',points)
inst=m.scenes['ZR1']
assert all(r[6]==1 and r[1] not in ('STACK','STAIR')for r in inst)
units=[r for r in m.racks if r[0]=='ZR1'];links=[r for r in m.links if r[0]=='ZR1']
assert sum(v[12]for v in links)==len(zones)*2+2+2*(5*2+2)+1
def schedule(name,data):
    header=next(csv.reader((Path('primary-habitat/assembly')/(name+'.csv')).open(encoding='utf-8-sig')))
    write('ZR1-'+name,','.join(header),data)
if farm: installation.plan(m,units,links,write)
schedule('Link-modules',links);schedule('Link-furnishings',units)
schedule('Placement-register',[[k,*row[:6],row[7],row[6],issue] for row in inst for k in ['ZR1']])
parts={}
for name in sorted(set(m.groups)-baseline):
    entries=parts[name]=[]
    for i,(mat,b) in enumerate(m.groups[name]):
        if isinstance(b,list):entries.append([mat,*b]);continue
        v,t=b.tessellate(.5,.32);unique={};ref=[]
        for p in v:ref.append(unique.setdefault(tuple(round(u/1000,5)for u in p.toTuple()),len(unique)))
        entries.append([mat,[x for pt in unique for x in pt],[ref[x]for tri in t for x in tri]])
info=dict(links=len(links),tel=sum(a[3].startswith('SLIDE')for a in links),farm=len(units),dry=0,area=round(sum(a[-2]for a in units),3))
print(info,s['stats'],sum(t['tag'].startswith('F-')for t in zones),'hydroponic bays',flush=True)
doc={'layout':s,'info':info,'parts':parts,'scene':inst,'links':links}
if quarters:doc['cabin']=cabin
if farm:info.update(farm=35,dry=135,area=42.24,installed=260,optional=44)
Path('website/zucrow-food.js' if food else 'website/zucrow-farm.js' if farm else 'website/zucrow-crew.js' if quarters else 'website/zucrow-flex.js' if flex else 'website/zucrow-one.js').write_text('const ZUCROW_ONE='+json.dumps(doc,separators=(',',':'))+';\n')
if '--check' in sys.argv:
    check.scenes={'ZR1':inst};check.screen()
if '--export' in sys.argv:
    with tempfile.TemporaryDirectory()as d:
        export.scenes={'ZR1':inst}
        def register(_,h,rows):
            for r in rows:r[-1]=r[-1].replace('P01',issue)
            write('ZR1-register',','.join(h),rows)
        export.write=register
        export.D=Path(d)
        export.export()
        p=Path(d)/'ASTRO-USA_ZR1_P01.zip'
        with zipfile.ZipFile(p)as z:
            f=z.namelist()[0];step=z.read(f)
        with zipfile.ZipFile(out/('ASTRO-USA_ZR1_'+issue+'.zip'),'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
            z.writestr(f.replace("P01",issue),step)
            z.writestr('READ-ME.txt',('ZR1 P05 / 26 twin-tier crop bays. Permanent PK-01 food release, M-B8 isolated mycoponics, U-A5 research, CQ-03 quarters and ECL-01 backup. No gallery production credit. Read Stage 11 sheets. ' if food else 'ZR1 P04, CQ-03 is permanent crew quarters. ECL-01 reserves backup equipment. FX-03 remains assignable. Gallery tower placements are conditional only. ' if farm else 'ZR1 P03, six berths in U-A3, U-A4 and FX-01. See Stage 09 for the two-person detail. ' if quarters else 'ZR1 P02 with three mission flex bays. Refer to Stage 08 for current layout. ' if flex else '')+'One deck. Millimetres. Insert with ZC01 P02 at same origin. This replaces LR2 for Zucrow only. No pressure, construction or occupancy rating. See Stage 07 drawing set for details.')
