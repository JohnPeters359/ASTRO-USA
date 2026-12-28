"""Zucrow single deck ZR1. Keep the other stage 06 assemblies independent."""
import csv, sys, math, json, importlib.util, hashlib, zipfile, tempfile
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,'tools/assembly')
import model as m, check, export
spec=importlib.util.spec_from_file_location("network","tools/layout/model.py")
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
out=Path('primary-habitat/mockup');out.mkdir(exist_ok=True)
def write(name,head,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(head.split(','));w.writerows(rows)
grid=[
 (23,'- F-C1 F-C2 F-C3 F-C4 F-C5 F-A8 F-C6 F-C7 -'),
 (10.5,'F-A7 F-A1 C-A3 C-A4 U-A3 U-A4 U-A6 F-A2 F-B1 F-B4'),
 (-10.5,'M-B8 F-B5 F-B6 U-A5 U-B4 U-B5 C-A5 C-A6 F-B7 F-B2'),
 (-23,'- F-D1 F-D2 F-D3 F-D4 F-C8 F-D5 F-D6 F-D7 F-D8')]
# Three positions remain open. Keep the three pockets clear for servicing.
# F-D7 inserted into the east end of the south bank.
Y=[-29.25,-16.75,-4.25,4.25,16.75,29.25]
lines=[((-28.9,y),(28.9,y)) for y in Y]+[((x,-29.25),(x,29.25))for x in [-28.9,28.9]]+[((x,-4.25),(x,4.25))for x in [-11.55,11.55]]
exits={'X1':(-30.9,16.75),'X2':(30.9,-16.75),'X3':(-30.9,-16.75),'X4':(30.9,16.75)}
L=lines+[((28.9 if x>0 else -28.9,y),(x,y))for x,y in exits.values()]
zones=[];points=[];orig={b['tag']:b for b in m.S['LR2']['bays']}
for y,row in grid:
    for j,t in enumerate(row.split()):
        x=(j-4.5)*5.5
        if t=='-':continue
        sign=1 if y>0 else -1
        ends=[(x,y+v*sign) for v in (-6.25,6.25)]
        doors=[(x,y+v*sign) for v in (-4.25,4.25)]
        zones.append(dict(tag=t,mid=(x,y),level=1,doors=doors,ends=ends,box=g.rect(x,y,4.3,8.5),axis='Y',use=g.describe(t)))
        for end,(u,v) in zip('AB',doors):points.append([t+'-'+end,u,v,1.5308,'Gallery'])
assert {b['tag']for b in zones}==set(orig) and len(zones)==37
ports={b['tag']:b['ends']for b in zones}
G=g.net(L,ports,exits.values())
travel=[];dest={xy:k for k,xy in exits.items()}
for b in zones:
    t=b['tag'];paths=g.routes(G,b['mid'],b['ends'],dest);a,h=paths['pair']
    assert a['to']!=h['to'] and not set(a['path'][1:]).intersection(h['path'][1:])
    b['routes']=paths
    travel.append([t,*b['mid'],orig[t]['level'],*orig[t]['mid'],paths['short'],paths['worst']['m'],a['to'],a['m'],h['to'],h['m']])
worst=max(row[7] for row in travel);best=max(row[6] for row in travel)
write('ZR1-routes','Bay,X m,Y m,LR2 floor,LR2 X m,LR2 Y m,Nearest exit m,Worst one gallery or approach link lost m,A via,Bay A path m,B via,Bay B path m',travel)
s=dict(key='ZR1',lines=[lines],landings=[],bays=zones,goals=[list(exits.items())],j=28.9,
       stats=dict(width=80.29,depth=62.50,worst=worst,nearest=best),lockCentre=33.645)
baseline=set(m.groups)
m.scene('ZR1')
for b in zones:
    x,y=b['mid'];t=b['tag'];a=180 if y<0 else 0
    m.place(t,'R',x,y,m.C,a)
    m.place(t,dict(F='FARM',M='MYCO',U='ROOM',C='SERVICE')[t[0]],x,y,m.C,a)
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
assert sum(v[12]for v in links)==74+2+2*(5*2+2)+1
def schedule(name,data):
    header=next(csv.reader((Path('primary-habitat/assembly')/(name+'.csv')).open(encoding='utf-8-sig')))
    write('ZR1-'+name,','.join(header),data)
schedule('Link-modules',links);schedule('Link-furnishings',units)
schedule('Placement-register',[[k,*row[:6],row[7],row[6],'P01'] for row in inst for k in ['ZR1']])
parts={}
for name in sorted(set(m.groups)-baseline):
    entries=parts[name]=[]
    for i,(mat,b) in enumerate(m.groups[name]):
        if isinstance(b,list):entries.append([mat,*b]);continue
        v,t=b.tessellate(.5,.32);unique={};ref=[]
        for p in v:ref.append(unique.setdefault(tuple(round(u/1000,5)for u in p.toTuple()),len(unique)))
        entries.append([mat,[x for pt in unique for x in pt],[ref[x]for tri in t for x in tri]])
info=dict(links=len(links),tel=sum(a[3].startswith('SLIDE')for a in links),farm=len(units),dry=0,area=round(sum(a[-2]for a in units),3))
print(info,s['stats'],sum(t['tag'][0]=='F'for t in zones),'hydroponic bays',flush=True)
doc={'layout':s,'info':info,'parts':parts,'scene':inst,'links':links}
Path('website/zucrow-one.js').write_text('const ZUCROW_ONE='+json.dumps(doc,separators=(',',':'))+';\n')
if '--check' in sys.argv:
    check.scenes={'ZR1':inst};check.screen()
if '--export' in sys.argv:
    with tempfile.TemporaryDirectory()as d:
        export.scenes={'ZR1':inst}
        export.write=lambda _,h,rows:write('ZR1-register',','.join(h),rows)
        export.D=out
        export.export()
        p=out/'ASTRO-USA_ZR1_P01.zip'
        with zipfile.ZipFile(p)as z:
            f=z.namelist()[0];step=z.read(f)
        with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
            z.writestr(f,step)
            z.writestr('READ-ME.txt','One deck. Millimetres. Insert with ZC01 P02 at same origin. This replaces LR2 for Zucrow only. No pressure, construction or occupancy rating. See Stage 07 drawing set for details.')
