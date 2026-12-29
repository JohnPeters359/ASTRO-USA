"""Common geometry in hub-relative meters for ZR7 P07, plan, water and routes."""
from pathlib import Path
from collections import Counter,defaultdict
import heapq,math,sys,json,csv
D=Path('primary-habitat/water')
D.mkdir(parents=True,exist_ok=True)
def write(tag,cols,rows):
    with (D/(tag+'.csv')).open('w',encoding='utf-8-sig',newline='')as fp:
        w=csv.writer(fp);w.writerow(cols.split(','))
        for row in rows:w.writerow([round(x,8) if isinstance(x,float)else x for x in row])
def load(k):return json.loads(Path('website/'+k+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def js(k,var,data):Path('website/'+k+'.js').write_text('const '+var+'='+json.dumps(data,separators=(',',':'))+';\n')
m11=load('settlement11');foods=m11['rows']
origins={'C':(0,0,0),'W':(-38,0,90),'E':(38,0,-90),'S':(0,-40,180)}
def at(zone,x,y):
    a,b,v=origins[zone]
    return {0:(a+x,b+y),90:(a-y,b+x),-90:(a+y,b-x),180:(a-x,b-y)}[v]
arms={'W':([3,5,2,1,1,6,4],[52,94,34,25,9,118,116]),
      'E':([2,5,2,1,1,6,5],[36,95,33,25,9,118,144]),
      'S':([3,5,1,1,1,7,4],[52,94,17,25,10,138,116])}
rooms=[
 [('C-A3','Hygiene and laundry','SERVICE'),('U-A3','Crew quarters 1–2','PAIR'),('U-A4','Crew quarters 3–4','PAIR'),('CQ-03','Crew quarters 5–6','PAIR')],
 [('C-A5','Medical and exercise','SERVICE'),('U-B5','Lounge and dry storage','ROOM'),('U-B4','Galley and dining','ROOM'),('PK-01','Food inspection','PACK11')],
 [('ECL-01','Independent ECLSS','ECLSS'),('C-A6','Power, air and controls','SERVICE'),('U-A6','Crew terminal and supplies','ROOM'),('U-A5','Research lab and repair','LAB11')],
 [('C-A4','Wastewater collection','SERVICE'),('WT-01','Water recovery and isolation','WET12'),('PW-01','Clean water and reserves','CLEAN12'),('M-B8','Culinary mycoponics','MY11')]]
bays=[];sections=[];links=[];doors=[];exits={};tunnels=[];runs=[];sites={}
def addzone(z,tag,name,x,y,part,crop=-1,n=0):
    pos=at(z,x,y);ends=[at(z,x,y+d) for d in (-6.25,6.25)]
    portals=[at(z,x,y+d)for d in (-4.25,4.25)]
    bays.append(dict(tag=tag,z=z,name=name,mid=pos,ends=ends,doors=portals,yaw=origins[z][2],part=part,crop=crop,n=n,tiers=foods[crop]['tiers']if crop>=0 else 0))
    for k,p in zip(['A','B'],portals):doors.append([tag+'-'+k,*p,1.5308])
for row,y in zip(rooms,[23,10.5,-10.5,-23]):
    for (tag,name,part),x in zip(row,[-8.25,-2.75,2.75,8.25]):addzone('C',tag,name,x,y,part)
for j,(z,(counts,nums))in enumerate(arms.items()):
    assert sum(counts)==22
    ix=0
    for k,(count,total) in enumerate(zip(counts,nums)):
        for a in range(count):
            i=(ix*7+3*j)%22;ix+=1
            n=total//count+int(a<total%count)
            addzone(z,'F-'+z+str(i+1).zfill(2),foods[k]['name'],(i%11-5)*5.5,6.25+i//11*12.5,'T11' if foods[k]['tiers']==2 else 'T11x3',k,n)
bays.sort(key=lambda b:b['tag'])
for j,f in enumerate(foods):
    group=[b for b in bays if b['crop']==j]
    assert sum(b['n']for b in group)==f['tray']
    assert max(b['n'] for b in group)<=f['tiers']*10
    assert sum(b['n']for b in group)-max(b['n']for b in group)>=f['minimum']
G=defaultdict(dict)
def edge(u,v):
    assert u!=v
    G[u][v]=G[v][u]=math.dist(u,v)
    links.append([*u,*v])
def gallery(z,y,i,spine,ports,cap):
    xs=sorted(set(x for x,side in ports))
    for a,b in zip(xs,xs[1:]):edge(at(z,a,y),at(z,b,y))
    for j,x in enumerate(xs):
        a=(xs[j-1]+x)/2 if j else x-2
        b=(x+xs[j+1])/2 if j<len(xs)-1 else x+2
        cx=(a+b)/2
        port=[(q-cx,s)for q,s in ports if q==x]
        left=cap if not j else None;right=cap if j==len(xs)-1 else None
        sections.append([f'{z}-G{i+1}-{j+1:02}',z,*at(z,cx,y),origins[z][2],b-a,port,left,right])
        if cap=='exit' and x in (-spine,spine):
            sign=1 if x>0 else -1
            tag=z+'-X'+str(i+1)+('B' if sign>0 else 'A')
            pt=at(z,x+2*sign,y);exits[tag]=pt;edge(at(z,x,y),pt)
            sites[tag]=[*at(z,x+3.5*sign,y),origins[z][2]]
for z in origins:
    core=z=='C'
    ys=[-29.25,-16.75,-4.25,4.25,16.75,29.25] if core else [0,12.5,25]
    spine=13 if core else 32.25
    for i,y in enumerate(ys):
        ports=[]
        for side in [-1,1]:
            if (i==0 and side<0)or(i==len(ys)-1 and side>0):
                if core or i==0:ports.append((0,side))
                continue
            ports.extend([(x,side)for x in (-spine,spine)])
            if core and abs(y)==4.25 and side*y<0:ports.append((0,side))
            else:
                offsets=[-8.25,-2.75,2.75,8.25] if core else [j*5.5 for j in range(-5,6)]
                ports.extend((x,side)for x in offsets)
        gallery(z,y,i,spine,ports,'exit'if (core and abs(y)==16.75)or(not core and i in [0,2])else 'closed')
    for sign in [-1,1]:
        x=sign*spine
        for j,(a,b)in enumerate(zip(ys,ys[1:])):
            side=core and a==-b
            if side:edge(at(z,x,a),at(z,x,0));edge(at(z,x,0),at(z,x,b))
            else:edge(at(z,x,a),at(z,x,b))
            sections.append([z+'-S'+str(j+1)+('A'if sign<0 else 'B'),z,*at(z,x,(a+b)/2),origins[z][2]+90,b-a-4,[(0,-sign)] if side else [],'open','open'])
for b in bays:
    assert all(p in G for p in b['ends'])
    for v in b['ends']:edge(b['mid'],v)
for sign in [-1,1]:edge((0,0),(0,4.25*sign))
for z,p,dest,deg in [('W',(-13,0),(-38,0),180),('E',(13,0),(38,0),0),('S',(0,-29.25),(0,-40),-90),('N',(0,29.25),(0,38.75),90)]:
    length=math.dist(p,dest)
    def along(t):return tuple(a+(b-a)*t/length for a,b in zip(p,dest))
    end=length-(0 if z=='N'else 2)
    t=along(2);r=along(end)
    tunnels.append(dict(z=z,tag='TN-'+z,a=t,b=r,length=end-2,yaw=deg))
    edge(p,t);edge(t,r)
    if z!='N':edge(r,dest)
edge((0,38.75),(0,44.24));edge((0,44.24),(0,47.84))
def path(start,targets,ban=(),blocked=()):
    q=[(0,start,[])];seen=set(ban)
    while q:
        d,p,steps=heapq.heappop(q)
        if p in seen:continue
        seen.add(p);seq=steps+[p]
        if p in targets:return d,seq
        for v,c in G[p].items():
            if v not in seen and (p,v)not in blocked and (v,p)not in blocked:heapq.heappush(q,(d+c,v,seq))
    return math.inf,[]
allrooms={b['mid']for b in bays}
X={v:k for k,v in exits.items()}
for b in bays:
    start=b['mid'];ban=allrooms-{start}
    local={p:k for p,k in X.items()if k[0]==b['z']}
    best,way=path(start,local,ban)
    assert math.isfinite(best)
    worst,alternative,cut=max((*path(start,local,ban,[(a,h)]),[a,h])for a,h in zip(way,way[1:]))
    assert math.isfinite(worst)
    pairs=[]
    for j,p in enumerate(b['ends']):
        n,q=path(p,local,allrooms)
        w,r=path(b['ends'][1-j],local,allrooms.union(q))
        if r:
            pair=[dict(to=X[v[-1]],m=s+6.25,path=[start]+v)for s,v in [(n,q),(w,r)]]
            pairs.append(pair[::-1] if j else pair)
    assert pairs,b
    pair=min(pairs,key=lambda a:max(v['m']for v in a))
    for j,v in enumerate(pair):v['door']='AB'[j]
    b['routes']=dict(pair=pair,short=best,worst=dict(m=worst,path=alternative,cut=cut,to=X[alternative[-1]],door='AB'[b['ends'].index(alternative[1])]))
    b['walk']=path((0,0),[start],ban)[1]
    assert b['walk']
    runs.append([b['tag'],b['z'],best,worst,pair[0]['to'],pair[0]['m'],pair[1]['to'],pair[1]['m'],sum(math.dist(a,c) for a,c in zip(b['walk'],b['walk'][1:]))])
def emit():
    write('P07-rooms','Tag,Zone,Function,X m,Y m,Shell yaw deg,Deck m,Levels,Trays',[[b['tag'],b['z'],b['name'],*b['mid'],b['yaw'],1.5308,b['tiers'],b['n']]for b in bays])
    write('P07-routes','Bay,Zone,Closest m,Worst single edge loss m,Exit A,A m,Exit B,B m,From hub m',runs)
    write('P07-crossings','ID,From X,From Y,To X,To Y,Clear span m,Yaw deg',[[t['tag'],*t['a'],*t['b'],t['length'],t['yaw']]for t in tunnels])
    write('P07-hatches','Door,X m,Y m,Deck m',doors)
    write('P07-passages','ID,Zone,X m,Y m,Yaw deg,Length m,Ports,End A,End B',[[a,z,x,y,g,l,len(ps),h,k]for a,z,x,y,g,l,ps,h,k in sections])
    write('P07-exits','Tag,X m,Y m,Deck m',[[k,*p,1.5308]for k,p in exits.items()])
    js('radial12','RADIAL12',dict(bays=bays,links=links,exits=exits,tunnels=tunnels,origins=origins))
    print('Deck',len(bays),len(sections),len(exits),'egress max',max(r[3]for r in runs))
emit()
