"""Check the issued layouts and model registers against each other without moving any equipment."""
from winter import rows,table,js,P,run
from collections import Counter
from itertools import combinations
from pathlib import Path
import ezdxf, json, math, hashlib, csv
from zipfile import ZipFile
OUT=P/'handover'
def near(x,y,e=.0001):assert abs(x-y)<e,(x,y)
def fields(r,s):return [float(r[k])for k in s.split('|')]
def xy(r):return fields(r,'X m|Y m')
def box(x,y,w,h):return [[x,y],[x+w,y],[x+w,y+h],[x,y+h]]
def corners(b):return box(b[0],b[1],b[2]-b[0],b[3]-b[1])
def bounds(p):return [*(min(k)for k in zip(*p)),*(max(k)for k in zip(*p))]
def edges(p):return list(zip(p,p[1:]+p[:1]))
def area(p):return abs(sum(x*v-y*u for (x,y),(u,v) in edges(p)))/2
def within(p,poly):
    x,y=p
    return sum((b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a for (a,b),(c,d) in edges(poly))%2==1
def seg(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
    return math.dist(p,(a[0]+dx*t,a[1]+dy*t))
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def gap(p,q):
    for a,b in edges(p):
        for c,d in edges(q):
            if cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0:return 0
    return min(min(seg(x,a,b)for x in t for a,b in edges(u))for t,u in [(p,q),(q,p)])
def same(p,q,tol=.0001):
    assert len(p)==len(q)
    for a,b in zip(p,q):near(math.dist(a,b),0,tol)
def dx(file):
    doc=ezdxf.readfile(P/(file+'.dxf'))
    assert doc.units==6
    return doc.modelspace()
def pol(ms,layer):
    return [[[round(float(v),7)for v in u]for u in e.get_points('xy')]for e in ms if e.dxftype()=='LWPOLYLINE' and e.dxf.layer==layer]
def match(a,b):
    def norm(p):return tuple(sorted(tuple(round(float(v),4)for v in u)for u in p))
    assert Counter(map(norm,a))==Counter(map(norm,b)),(len(a),len(b))
def margin(b,outer):
    x,y,u,v=b;a,c,d,e=outer
    return [round(t,5) for t in [x-a,d-u,y-c,e-v]]
def analyze():
    c=dx('solar/C-1701');a=dx('materials/A-2301');m=dx('materials/A-2302')
    site=rows('solar/ZC01-P05-use')
    boundary=rows('solar/ZC01-P05-boundary')
    trace=[fields(r,'Hub-relative X m|Hub-relative Y m')for r in boundary]
    same(trace,pol(c,'FENCE-PLANNING')[0])
    same(trace,[[x-91,y-231]for x,y in map(xy,boundary)])
    cad=rows('handover/STEP-register')
    assert len(cad)==10
    for r in cad:
        with ZipFile(P/r['Archive']) as z:
            assert hashlib.sha256(z.read(r['Member'])).hexdigest()==r['SHA256']
    hab,base=cad[:2]
    same([bounds(trace)],[fields(base,'Min X|Min Y|Max X|Max Y')])
    near(area(trace),114404.638036925)
    zones={};survey=[]
    for row in site:
        k=row['Zone'];x,y,w,h=fields(row,'Hub-relative X m|Hub-relative Y m|Width m|Depth m')
        near(x+91,float(row['Site X m']));near(y+231,float(row['Site Y m']))
        poly=box(x,y,w,h);g=gap(poly,trace)
        assert all(within(q,trace)for q in poly) and g>0
        near(g,float(row['Trace gap m']))
        near(area(poly),float(row['Area m2']))
        zones[k]=[x,y,w,h]
        survey.append(dict(id=k,use=row['Use'],x=x,y=y,width=w,depth=h,m2=w*h,gap=round(g,5),surveyed='No'))
    table('Site-zones',survey)
    match([box(*b)for b in zones.values()],pol(c,'LOT'))
    for p,q in combinations(zones.values(),2):
        x,y,w,h=p;u,v,r,s=q
        assert min(x+w,u+r)<=max(x,u) or min(y+h,v+s)<=max(y,v)
    zone=lambda k:box(*zones[k])
    links=[]
    for j,k in [('H','T'),('T','PV1'),('T','PV2'),('H','N'),('N','RV'),('H','L'),('L','Y'),('L','MC'),('MC','MA'),('Y','MA'),('Y','PV2')]:
        d=gap(zone(j),zone(k))
        links.append(dict(first=j,second=k,separation_m=round(d,5),observation='Edges meet' if d==0 else 'Gap between assigned zones',
            check='Verify access, turn, level, width, drainage and obstructions. No route credit.'))
    table('Interfaces',links)
    rooms=rows('materials/Room-index');register=rows('materials/M23-placements')
    rad=js('radial12');cover=js('cover13')
    assert len(register)==540 and all(r['Level']=='1'for r in register)
    paths=[[float(r[k+' m'])for k in ['X1','Y1','X2','Y2']]for r in rows('operations/Travel-edges')]
    for ms,layer in [(c,'ROUTES'),(a,'ROUTE')]:
        match([[l[:2],l[2:]]for l in paths],[p for p in pol(ms,layer)if len(p)==2][:len(paths)])
    assert len(paths)==363
    shapes=[];bays=[];checks=[];ids=Counter()
    for r in rooms:
        tag=r['Room'];x,y=xy(r);w,h=(4.3,8.5)if float(r['Yaw deg'])%180==0 else(8.5,4.3)
        b=next(b for b in rad['bays']if b['tag']==tag)
        same([[x,y]],[b['mid']]);near(float(r['Yaw deg']),b['yaw'])
        pl=[z for z in register if z['Tag']==tag and z['Group'] in ['RC','RE','RW','RS']]
        assert len(pl)==1 and xy(pl[0])==[x,y]
        wing=tag[2] if tag.startswith('F-') else 'C'
        assert wing==b['z']
        ids[wing]+=1
        poly=box(x-w/2,y-h/2,w,h);shapes.append(poly)
        bays.append([tag,x,y,w,h,wing,r['Use'],int(r['Active trays']or 0)])
        checks.append(dict(room=tag,wing=wing,role=r['Use'],hubX_m=x,hubY_m=y,plotX_m=x+91,plotY_m=y+231,yaw_deg=b['yaw'],
            active=int(r['Active trays']or 0),match='M23 placement, A-2301 & C-1701 envelopes'))
    assert ids=={'C':16,'W':22,'E':22,'S':22} and sum(b[-1]for b in bays)==1360
    match(shapes,pol(c,'FARM')+pol(c,'CORE'))
    match(shapes,[g for g in pol(a,'SHELL') if abs(area(g)-4.3*8.5)<.001])
    table('Room-match',checks)
    for t in rad['tunnels']:
        near(math.dist(t['a'],t['b']),t['length'])
        group=[r for r in register if r['Tag'].startswith(t['tag']+'-')]
        assert group and all(seg(xy(r),t['a'],t['b'])<.0001 for r in group)
    cuts=rows('power/P08-openings')[:14];access=rows('operations/Discharge-review')
    folds={};exits=[]
    for x in access:
        k=x['Exit'];t=rad['exits'][k];u=next(r for r in cuts if r['Tag']==k)
        same([t],[fields(x,'Threshold X|Threshold Y')])
        cut=box(*fields(u,'Cut X min|Cut Y min|Width m|Depth m'))
        region=fields(x,'Fold X min|Fold Y min|Fold X max|Fold Y max')
        assert min(margin(region,bounds(cut)))>=0 and float(x['Short m'])>0
        folds[k]=region
        exits.append([k,*t,*region,float(x['Short m'])])
    conflicts=[]
    for (j,(x,y,r,s)),(k,(u,v,w,h))in combinations(folds.items(),2):
        b=[max(x,u),max(y,v),min(r,w),min(s,h)]
        if b[2]>b[0] and b[3]>b[1]:
            conflicts.append(dict(first=j,second=k,west=b[0],south=b[1],east=b[2],north=b[3],m2=round(area(corners(b)),4)))
    assert [(r['first'],r['second'],r['m2'])for r in conflicts]==[(r['Exit one'],r['Exit two'],float(r['Overlap m2']))for r in rows('operations/Discharge-conflicts')]
    table('Ramp-conflicts',conflicts)
    eva=rows('solar/EVA-profile')
    ramp=pol(c,'RAMP')
    for i,r in enumerate(eva):
        x,u,y,w,z,t=fields(r,'Start X m|End X m|Y m|Width m|Start Z m|End Z m')
        same(ramp[i+2],box(x,y-w/2,u-x,w))
        if i:near(z,float(eva[i-1]['End Z m']))
        near(100*(z-t)/(u-x),float(r['Grade pct']))
    near(t,0)
    mc=rows('materials/Control-building')
    assert len(mc)==130 and int(cad[-1]['Solids'])==len(mc)
    for r in mc:
        xx,yy,px,py=fields(r,'Local west m|Local south m|Hub west m|Hub south m');near(px-xx,147);near(py-yy,-46)
    same(pol(m,'SHELL')[0],box(0,0,8,6));same(zone('MC'),[[u+147,v-46]for u,v in pol(m,'SHELL')[0]])
    assert gap(zone('MC'),zone('MA'))==0
    pad=bounds(zone('H'));bb=fields(hab,'Min X|Min Y|Max X|Max Y')
    toe=pol(c,'TOE')[0];rim=pol(c,'RIM')[0]
    for g in cover:
        same(toe,g['foot'][0]);same(rim,g['rim'][0]);near(area(rim),g['area'],.01)
    near(area(toe),cover[0]['base'],.01)
    tables=rows('solar/Rack-layout');brush=rows('reinforce/Brush-tables')
    modules=Counter();racks=[];sweeps=[];gaps=[];by={}
    for r,u in zip(tables,brush,strict=True):
        k=r['Area'];n=int(r['Modules']);x,y,w,h=fields(r,'Hub X west m|Hub Y south m|Span m|Depth m')
        assert (k,r['Row'],r['Bank'],n)==(u['Area'],u['Row'],u['Bank'],int(u['Modules']))
        by.setdefault(k,[]).append(box(x,y,w,h));modules[k]+=n
        sw=fields(u,'West envelope m|South envelope m|East envelope m|North envelope m')
        target=zone(k) if k.startswith('PV')else rim
        assert all(within(v,target)for v in corners(sw))
        clearance=gap(corners(sw),target)
        assert clearance>0
        gaps.append(dict(table=u['Table'],region=k,modules=n,clearance_m=round(clearance,5),boundary='Pad' if k.startswith('PV')else 'Rim'))
        racks.append([k,x,y,w,h,n]);sweeps.append([k,*sw])
    for k,rs in by.items():match(rs,pol(c,k))
    assert len(racks)==412 and modules['PV1']==modules['PV2']==4256 and sum(modules.values())==10042
    table('Sweep-margins',gaps)
    envelope=[]
    for d in [0,12,36]:
        active=[r for r in cad if r['Case'] in ('All',str(d))]
        top=max(float(r['Max Z'])for r in active)
        if d:
            cap=next(r for r in active if r['Role']=='Level cover')
            pv=next(r for r in active if r['Role']=='Upper array')
            same([fields(cap,'Min X|Min Y|Max X|Max Y')],[bounds(toe)])
            near(float(cap['Max Z']),float(hab['Max Z'])+d*.0254)
            near(float(cap['Max Z']),float(pv['Min Z']))
            assert int(cap['Solids'])==0 and int(cap['Faces'])==232
        l,r,b,t=margin(bounds(toe)if d else bb,pad)
        envelope.append(dict(depth=d,files=len(active),west=l,east=r,south=b,north=t,
            topSite=top,topCover=float(cap['Max Z'])if d else 0,
            topPV=float(pv['Max Z']) if d else 0,deckSensitivity=round(top+.92,6) if d else None))
    table('Extents',envelope)
    return dict(trace=trace,area=area(trace),acre=area(trace)/4046.8564224,perimeter=sum(math.dist(u,v)for u,v in edges(trace)),
        site=survey,links=links,bb=bb,toe=toe,rim=rim,bays=bays,paths=paths,tunnels=rad['tunnels'],exits=exits,conflicts=conflicts,
        rover=pol(c,'ROVER'),lock=pol(c,'AL'),eva=ramp,modules=modules,racks=racks,sweeps=sweeps,extent=envelope,
        minSweep={k:min(r['clearance_m']for r in gaps if r['boundary']==k)for k in ['Pad','Rim']},cad=cad)
if __name__=='__main__':
    g=analyze()
    print(g['extent'],g['minSweep'],g['perimeter'],g['acre'])
