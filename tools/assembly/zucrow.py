"""ZC-01. Site context STEP with the same origin as LR2."""
import cadquery as cq, json,csv,zipfile,tempfile
from pathlib import Path
D=Path('primary-habitat/assembly')
def table(s):
    with Path('primary-habitat/site/drawings/Zucrow-'+s+'.csv').open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
zone={a['ID']:[float(a[t+' m'])for t in ['X','Y','Width','Height']]for a in table('zones')}
trace=[(float(a['Local X m']),float(a['Local Y m']))for a in table('tract')if a['Line']=='ZC-01']
zone['H']=[46,166,90,76]
hx,hy=84.755,204
colors=dict(grass='839d72',edge='bfcea0',pad='b3c4c8',sand='c58358',dust='e3b481',pv='20537c',sky='70b7d6',track='636f77',road='c5cbca',mc='e6e9e5',sun='ecae40',glass='245c76',bank='72896d',field='9da789',metal='919c9e',roofmc='f3d6a4',mark='f5e5a5')
solids={};parts={}
def keep(tag,m,obj,cuboid=None):
    assert obj.isValid()
    solids.setdefault((tag,m),[]).append(obj)
    if cuboid:rec=[m,*cuboid]
    else:
        v,t=obj.tessellate(.5,.25)
        rec=[m,[round(k/1000,5)for a in v for k in a.toTuple()],[i for u in t for i in u]]
    parts.setdefault('Z-'+tag,[]).append(rec)
def tile(tag,m,x,y,z,w,d,h):
    keep(tag,m,cq.Solid.makeBox(w*1000,d*1000,h*1000,((x-hx)*1000,(y-hy)*1000,z*1000)),[round(x-hx+w/2,6),round(y-hy+d/2,6),z+h/2,w,d,h])
def flat(tag,m,z,t):x,y,w,d=zone[tag];tile(tag,m,x,y,z,w,d,t)
keep('ZC','grass',cq.Workplane('XY').polyline([((x-hx)*1000,(y-hy)*1000)for x,y in trace]).close().extrude(700).val().translate((0,0,-800)))
flat('H','pad',-.1,.1)
for name in ['L','T']:flat(name,'road',-.1,.15)
for name in ['PV1','PV2']:
    flat(name,'bank'if name=='PV1'else 'field',-.1,.1)
    x,y,w,d=zone[name]
    for i in range(19):
        for j in range(4):
            xx=x+3+32.5*j;yy=y+3.1+6.87*i
            if name=='PV1':
                tile(name,'pv',xx,yy,1.2,30.5,4.45,.16);tile(name,'sky',xx,yy,1.36,30.5,.14,.04)
                for k in [3,15,27]:tile(name,'metal',xx+k,yy+2,0,.18,.18,1.2)
            else:tile(name,'edge',xx,yy,0,30.5,.27,.04)
flat('RV','track',-.1,.14);tile('RV','field',29,276,.04,84,94,.04)
for k in range(10):
    for a in (22.3,119.6):tile('RV','mark',a,272+10*k,.04,.45,4,.02)
    for a in (269.35,376.2):tile('RV','mark',23+10*k,a,.04,4,.45,.02)
tile('RV','mc',20.75,318,.55,3.1,4.9,1.65);tile('RV','glass',21,319,2.20,2.6,2.6,.44)
for x in (20.32,23.86):
    for y in (319,322):tile('RV','track',x,y,.04,.42,1,1)
flat('Y','sand',-.1,.14)
for x,y,r in [(183,176,6),(199,187,5),(188,201,8),(212,211,4),(209,173,4),(182,216,3)]:
    keep('Y','dust',cq.Solid.makeCone(r*1000,r*500,r*350,((x-hx)*1000,(y-hy)*1000,40)))
for x in [198,218]:
    for y in [195,217]:tile('Y','metal',x,y,.04,.55,.55,7)
    tile('Y','mc',x,195.55,7.04,.55,21.45,.42)
for y in [195,217]:tile('Y','mc',198,y,7.04,20.55,.55,.42)
tile('Y','sun',207,195,7.46,.70,22.55,.42)
flat('MC','mc',-.1,3.3);tile('MC','roofmc',237.7,184.7,3.2,8.6,6.6,.28)
tile('MC','glass',237.91,186,1,.09,4,1.38);tile('MC','glass',239,184.90,0,1.3,.1,2.3)
tile('MC','road',235.5,178,-.1,13,6.9,.13)
assy=cq.Assembly(name='ZC01-context')
for (tag,m),items in solids.items():
    assy.add(cq.Compound.makeCompound(items),name=tag+'_'+m,color=cq.Color(*[int(colors[m][i:i+2],16)/255 for i in (0,2,4)]))
with tempfile.TemporaryDirectory()as d:
    path=Path(d)/'Zucrow-context.step';assy.export(str(path))
    assert len(cq.importers.importStep(str(path)).val().Solids())==sum(map(len,solids.values()))
    with zipfile.ZipFile(D/'ASTRO-USA_ZC01_P01.zip','w',zipfile.ZIP_DEFLATED)as out:
        out.write(path,path.name)
        out.writestr('READ-ME.txt','Import Zucrow-context.step and LR2 or LR1 STEP at the same origin in millimetres. Hub origin = 84.755, 204 m on C-108 local grid. Pad extends 6 m toward the rover field. Site context only. Field rows, rover, yard, building and course are representative. No capacity, survey or approval is implied.')
def inside(x,y):
    return sum(1 for (a,b),(c,d)in zip(trace,trace[1:]+trace[:1])if (b>y)!=(d>y)and x<a+(y-b)*(c-a)/(d-b))%2
for k,(x,y,w,d)in zone.items():
    assert all(inside(x+w*i/40,y+b*d)and inside(x+b*w,y+i*d/40)for i in range(41)for b in (0,1)),k
for a,(x,y,w,d)in zone.items():
    for b,(u,v,r,s)in zone.items():
        if b==a or 'D'in(a,b):continue
        assert min(x+w,u+r)<=max(x,u)or min(y+d,v+s)<=max(y,v),(a,b)
assert all(zone['D'][i]<=zone['H'][i]and sum(zone['H'][i::2])<=sum(zone['D'][i::2])for i in (0,1))
with (D/'ZC01-use.csv').open('w',newline='')as out:
    csv.writer(out).writerows([['Zone','Local X m','Local Y m','Width m','Depth m','Area m2','Accounting']]+[[k,*v,v[2]*v[3],'Inside D'if k in ('T','H','PV1')else 'Top level']for k,v in zone.items()])
Path('website/assembly-site.js').write_text('const ZC_SITE='+json.dumps(dict(parts=parts,colors=colors,scene=[[k[2:],k,0,0,0,0,1,0]for k in parts],trace=trace,zones=zone,origin=[hx,hy]),separators=(',',':'))+';\n')
print(len(solids),'groups.',sum(map(len,solids.values())),'site solids. STEP readback, sampled outline, zone overlap and pad checks passed.')
