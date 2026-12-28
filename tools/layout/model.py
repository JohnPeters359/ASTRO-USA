"""Stage 05. Cylindrical links with port allowances in metres. No construction authority."""
import csv, json, math, heapq, itertools
from collections import defaultdict, deque, Counter
from pathlib import Path
D=Path('primary-habitat/layout')
D.mkdir(exist_ok=True)
SITE=Path('primary-habitat/site/drawings')
def write(name,head,rows):
    with (D/(name+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)
def q(x):return round(x,5)
def pt(x,y):return q(x),q(y)
def rect(x,y,w,h):return list(map(q,(x-w/2,y-h/2,w,h)))
def span(a,b,g):
    return rect((a[0]+b[0])/2,(a[1]+b[1])/2,abs(b[0]-a[0])+g,abs(b[1]-a[1])+g)
def overlap(b,t):
    x,y,w,h=b;u,v,m,n=t
    return max(0,min(x+w,u+m)-max(x,u))*max(0,min(y+h,v+n)-max(y,v))
def extent(boxes):
    return [q(f) for f in [min(b[0]for b in boxes),min(b[1]for b in boxes),
                          max(b[0]+b[2]for b in boxes),max(b[1]+b[3]for b in boxes)]]
def area(boxes):
    # Plane sweep sums the union, so gallery intersections count once.
    events=sorted(set(v for x,y,w,h in boxes for v in (x,x+w)))
    total=0
    for l,r in zip(events,events[1:]):
        last=-1e9
        for b,t in sorted((y,y+h) for x,y,w,h in boxes if x<(l+r)/2<x+w):
            total+=max(0,t-max(b,last))*(r-l);last=max(t,last)
    return q(total)
def dist(a,b):return q(abs(a[0]-b[0])+abs(a[1]-b[1]))
def on(p,a,b):return abs(dist(a,b)-dist(a,p)-dist(p,b))<.00001
def edge(a,b):return tuple(sorted((a,b)))
def net(lines,ports,targets):
    nodes=set(itertools.chain.from_iterable(lines))|set(targets)
    for ends in ports.values():nodes.update(ends)
    for (a,b),(c,d) in itertools.combinations(lines,2):
        for z in [(a[0],c[1]),(c[0],a[1])]:
            if on(z,a,b)and on(z,c,d):nodes.add(z)
    links=set()
    for a,b in lines:
        path=sorted(n for n in nodes if on(n,a,b))
        links.update(zip(path,path[1:]))
    G=defaultdict(dict)
    for a,b in links:G[a][b]=G[b][a]=dist(a,b)
    assert set(G)==nodes,(set(G)^nodes)
    return G
def shortest(G,src,goals,off=None):
    Q=[(0,src,[])];seen=set()
    while Q:
        d,x,path=heapq.heappop(Q)
        if x in seen:continue
        path=path+[x];seen.add(x)
        if x in goals:return dict(m=q(d),path=path,to=goals[x])
        for y,r in G[x].items():
            if y not in seen and (off is None or edge(x,y)!=off):heapq.heappush(Q,(d+r,y,path))
    raise AssertionError(('lost route',src,off))
def separate(G,s,t):
    # Two units of min-cost flow. Split every gallery node to enforce vertex capacity.
    n=list(sorted(G));ids={v:2*i for i,v in enumerate(n)}
    dest=len(n)*2;src=dest+1
    cap=defaultdict(dict);original=set()
    def add(x,y,cost):
        cap[x][y]=[1,round(cost*1000)];cap[y][x]=[0,-round(cost*1000)];original.add((x,y))
    for x in G:
        i=ids[x];add(i,i+1,0)
        for y,r in G[x].items():add(i+1,ids[y],r)
    for v in s:add(src,ids[v],0)
    for v in t:add(ids[v]+1,dest,0)
    for run in range(2):
        prev={};best={src:0};todo=deque([src])
        while todo:
            i=todo.popleft()
            for j,(c,m) in cap[i].items():
                if c and best[i]+m<best.get(j,1e10):
                    best[j]=best[i]+m;prev[j]=i;todo.append(j)
        if dest not in best:return []
        k=dest
        while k!=src:
            i=prev[k];cap[i][k][0]-=1;cap[k][i][0]+=1;k=i
    nxt={i:j for i,j in original if i!=src and not cap[i][j][0]}
    pair=[]
    for v in s:
        route=[];i=ids[v]
        while i!=dest:
            if i%2==0:route.append(n[i//2])
            i=nxt[i]
        pair.append(route)
    assert not set(pair[0])&set(pair[1])
    return pair
def routes(G,mid,ends,goals):
    # Neither route may pass through another cylinder, the hub or AL.
    def via(end,off=None):
        a=ends[end];s=shortest(G,a,goals,off);s['path']=[mid]+s['path'];s['m']=q(s['m']+dist(mid,a));s['door']='AB'[end];return s
    one=[via(0),via(1)]
    for t in one:assert len(t['path'])==len(set(t['path']))
    base=min(one,key=lambda j:j['m'])
    pair=separate(G,ends,goals);assert len(pair)==2
    pairs=[dict(path=[mid]+r,door='AB'[i],to=goals[r[-1]],m=q(dist(mid,r[0])+sum(map(dist,r,r[1:]))))for i,r in enumerate(pair)]
    # Removing any link outside a shortest route cannot worsen that distance.
    stress=[]
    for a,b in zip(base['path'],base['path'][1:]):
        off=edge(a,b)
        det=min([via(j,off) for j in (0,1)if edge(mid,ends[j])!=off],key=lambda j:j['m'])
        stress.append(dict(**det,cut=[a,b]))
    return dict(pair=pairs,via=one,short=base['m'],worst=max(stress,key=lambda j:j['m']))
# A-101 identifiers retained. The following assignments are new in P01.
# Each quartet follows a bank viewed in local plan coordinates, not true north.
BANKS={
 'N':[['F-A7','C-A3','C-A4','F-A1'],['F-C1','F-C2','F-C3','F-C4']],
 'E':[['F-B4','F-B6','F-A2','F-B1'],['F-C5','F-A8','F-C6','F-C7']],
 'W':[['M-B8','F-B5','V-B3','F-B2'],['F-D1','F-D2','F-D3','F-D4']],
 'S':[['F-D7','C-A5','C-A6','F-B7'],['F-C8','F-D5','F-D6','F-D8']]}
# On the linear option, N and E form the top bank, W and S the bottom bank.
# Translate a bay's stable identifier rather than inferring its location from its name.
with (SITE/'Bay-register.csv').open(encoding='utf-8-sig')as f:old=list(csv.DictReader(f))
TAGS={k:{r['Tag'] for r in old if r['Option']==k}for k in ['pilot','expanded']}
UPPER={t[1:]:t for t in TAGS['expanded']if t[0]=='U'}
G=4.;H=G/2;L=8.5;STEP=L+G
PROGRAM={
 'C-A3':('Hygiene and laundry','A160',160),
 'C-A4':('Water and waste','D170',170),
 'C-A5':('Medical and exercise','B170',170),
 'C-A6':('Power, air and controls','D170',170),
 'U-A3':('Cabins 1–3 + linen','A150 E15',165),
 'U-A4':('Cabins 4–6 + linen','A150 E15',165),
 'U-A5':('Dry lab and repair','C170',170),
 'U-A6':('Crew terminal and dry support','B130 C10 D30',170),
 'U-B4':('Meal station and seating','B170',170),
 'U-B5':('Lounge, stores and dry spares','B70 E90 D10',170)}
def describe(tag):
    if tag in PROGRAM:return PROGRAM[tag][0]
    return dict(F='Hydroponics',M='Isolated mycoponics',V='Access study void')[tag[0]]
def layout(form,wide,expanded):
    linear=form=='L';suffix='W' if wide else 'R'
    phase='expanded' if expanded else 'pilot';key=form+suffix+('2' if expanded else '1')
    d=4.7 if wide else 4.3;p=q(d+1.2);J=q((4 if linear else 2)*p+1.4)
    B=4.25 if linear else J
    def tr(bank,t,r):
        if linear:return pt(t+(-2*p if bank in 'NW' else 2*p),r if bank in 'NE' else -r)
        return pt(*(dict(N=(t,r),S=(t,-r),E=(r,t),W=(-r,t))[bank]))
    bays=[];future=[];void=None
    for bank,group in BANKS.items():
        for row,items in enumerate(group):
            for i,tag in enumerate(items):
                t=(i-1.5)*p
                z=B+STEP*row;mid=tr(bank,t,z+STEP/2)
                axis='Y' if linear or bank in 'NS' else 'X'
                box=rect(*mid,*((d,L) if axis=='Y' else (L,d)))
                ends=[tr(bank,t,z+u)for u in (0,STEP)]
                doors=[tr(bank,t,z+u)for u in (H,STEP-H)]
                b=dict(tag=tag,bank=bank,row=row+1,slot=i+1,mid=mid,axis=axis,box=box,ends=ends,doors=doors,
                       use=describe(tag),level=1)
                if tag[0]=='V':void=b
                elif tag in TAGS[phase]:
                    bays.append(b)
                    if tag[1:]in UPPER:
                        u=UPPER[tag[1:]]
                        bays.append(dict(b,tag=u,level=2,use=describe(u)))
                else:future.append(b)
    assert {b['tag']for b in bays+[void]}==TAGS[phase]
    # AL stays fixed. East end farm F-A8 activates one expansion gallery in the pilot.
    def segset(upper):
        seg=[]
        def add(x,y,u,v):seg.append([pt(x,y),pt(u,v)])
        if linear:
            top=B+STEP*(1 if upper else 2)
            low=-B-STEP*(2 if expanded and not upper else 1)
            for y in [-B,B,-B-STEP,B+STEP]+([] if upper else [top])+([low]if expanded and not upper else []):
                add(-J,y,J,y)
            for x in (-J,J):add(x,low,x,top)
            for x in (-2.1*p,2.1*p):add(x,-B,x,B)
        else:
            for sign in (-1,1):
                add(-J,sign*J,J,sign*J);add(sign*J,-J,sign*J,J)
            for name in BANKS:
                n=1 if upper or (not expanded and name!='E') else 2
                for r in range(1,n+1):seg.append([tr(name,-J,B+STEP*r),tr(name,J,B+STEP*r)])
                for v in [-J,J]:seg.append([tr(name,v,B),tr(name,v,B+n*STEP)])
        return seg
    lines=[segset(False),segset(True)]
    # Bypass paths avoid the central 4.30 m node. Only the ground level uses it.
    hubLinks=[[(0,0),(0,B)],[(0,0),(0,-B)]]
    if not linear:hubLinks.extend([[(0,0),(J,0)],[(0,0),(-J,0)]])
    last=J+H if linear else B+2*STEP+H
    al=[q(last),-2,5.49,4];ap=[q(last+5.49),-5,10,10]
    stair=[];exitboxes=[];goals=[{},{}];landings=[]
    for i,s in enumerate([-1,1],1):
        y=-s*(B+STEP)
        pt1=pt(s*J,y);target=pt(s*(J+H),y)
        goals[0][target]='X'+str(i)
        exitboxes.append(rect(s*(J+H+1.5),y,3,4))
        if linear:
            x=s*3.16*p
            stair.append(rect(x,0,6,4.5));landing=pt(x,-s*B);st=pt(x,-s*(B-H))
        else:
            v=-s*(J-H-3)
            stair.append(rect(s*(J-H-2),v,4,6));landing=pt(s*J,v);st=pt(s*(J-H),v)
        goals[1][st]='S'+str(i);landings.append([landing,st])
    # Gallery limits exclude the final 2.0 m face-to-centre stubs.
    # Racks are paired in four two-metre alcove runs at grade.
    racks=[]
    for s in (-1,1):
        for side in (-1,1):
            x=side*(p+1.2 if linear else J/2-1.93)
            for j in (-1,1):
                tx=x+j*1.02
                racks.append(dict(id='W'+str(len(racks)+1),box=rect(tx,s*(B-H-1.35),2,.45),
                    reach=rect(tx,s*(B-H-.55),2,1.10)))
    # Two candidate terminal connections. Cross the gallery in line with door B.
    dual=[]
    for i,(inner,outer,s) in enumerate([('F-A7','F-C1',1),('F-B7','F-D8',-1)],3):
        tag=outer if expanded else inner
        b=next(m for m in bays if m['tag']==tag)
        x,y=b['doors'][1];outside=pt(x,y+s*G)
        dual.append(dict(id='X'+str(i),tag=tag,inner=inner,outer=outer,door=(x,y),outside=outside,
                     apron=rect(x,y+s*(G+1.5),3,3),future=rect(x,y+s*(G+L/2),d,L)))
    runs=[span(a,b,G)for a,b in lines[0]+hubLinks];upRuns=[span(a,b,G)for a,b in lines[1]]
    base=[b['box']for b in bays if b['level']==1];upper=[b['box']for b in bays if b['level']==2]
    service=[r[k]for r in racks for k in ('box','reach')]
    reserved=base+stair+service+[void['box'],al,ap]+exitboxes
    for m,n in itertools.combinations(reserved,2):assert overlap(m,n)<1e-5,(key,m,n)
    for m in reserved:
        for r in runs:assert overlap(m,r)<1e-5,(key,m,r)
    for m in upper+stair:
        for r in upRuns:assert overlap(m,r)<1e-5,(key,m,r)
    for t in dual:
        for m in reserved:assert overlap(m,t['apron'])<1e-5,(key,m,t)
    ext=extent(reserved+runs)
    build=extent(base+runs+stair+[al])
    # Fixed placement for both phases centers the final installation in the 90 x 70 m pad.
    padx=q((last+15.49-(J+H+3 if linear else B+STEP*2+H))/2)
    PAD=[q(padx-45),-35,90,70]
    margins=list(map(q,(ext[0]-PAD[0],PAD[0]+90-ext[2],ext[1]+35,35-ext[3])))
    # Include X1 / X2 landings and AL / rover in the footprint. Extra edge strip is a scenario.
    levels=[]
    for level in (1,2):
        lev=[b for b in bays if b['level']==level]
        ends={b['tag']:b['ends']for b in lev}
        stubs=landings if level==2 else [[pt(x-(H if x>0 else -H),y),(x,y)]for x,y in goals[0]]
        graph=net(lines[level-1]+stubs,ends,goals[level-1])
        for b in lev:b['routes']=routes(graph,b['mid'],b['ends'],goals[level-1])
        length=sum(sum(nei.values())for nei in graph.values())/2-2*H
        levels.append(dict(length=q(length),links=sum(map(len,graph.values()))//2,
            worst=max(b['routes']['worst']['m'] for b in lev),normal=max(b['routes']['short']for b in lev),
            critical=max(lev,key=lambda b:b['routes']['worst']['m'])['tag']))
    # Additional terminal exits are a separate scenario. No credit in the base graph.
    more=dict(goals[0]);additional=[]
    for item in dual:
        b=next(b for b in bays if b['tag']==item['tag'])
        more[item['outside']]=item['id']
        additional.append([b['ends'][1],item['outside']])
    terminals=[(pt(x-(H if x>0 else -H),y),(x,y)) for x,y in goals[0]]
    lower=[b for b in bays if b['level']==1]
    graph=net(lines[0]+terminals+additional,{b['tag']:b['ends']for b in lower},more)
    for b in lower:
        mid=b['mid'];end=b['ends']
        def detour(off=None):
            choices=[]
            for i,e in enumerate(end):
                if edge(e,mid)==off:continue
                path=shortest(graph,e,more,off)
                choices.append(dict(m=q(dist(mid,e)+path['m']),door='AB'[i],path=[mid]+path['path'],to=path['to']))
            return min(choices,key=lambda path:path['m'])
        best=detour()
        b['four']=best
        b['stress4']=q(max(detour(edge(x,y))['m'] for x,y in zip(best['path'],best['path'][1:])))
    def left(extra):
        u,v,m,n=extent(reserved+runs+extra)
        return q(min(u-PAD[0],PAD[0]+90-m,v+35,35-n))
    opt=left([c['apron']for c in dual])
    futureSpace=left([c['future']for c in dual])
    role=Counter(b['tag'][0]for b in bays)
    target=561 if expanded else 129.43;deck=3.6576 if wide else 3.2
    f=role['F'];area1=2*6*.60*3*f
    stats=dict(opt=opt,extension=futureSpace,near4=max(b['four']['m']for b in lower),worst4=max(b['stress4']for b in lower),width=q(ext[2]-ext[0]),depth=q(ext[3]-ext[1]),bbox=q((ext[2]-ext[0])*(ext[3]-ext[1])),
        buildW=q(build[2]-build[0]),buildD=q(build[3]-build[1]),margin=min(margins),
        gradeGallery=area([span(a,b,G)for a,b in lines[0]]),upperGallery=area(upRuns),
        coreNet=q(10*deck*7.2*.70),coreNeed=q(1680*.09290304),deck=deck,aisle=q(deck-1.2),
        roof=q(len(base)*d*L),lo=len(base),hi=len(upper),farm=f,canopy=q(area1),target=target,peak=q(2*d+1.40),
        frame=q(.6+d/2),levelGap=q(d+.80),farmEnds=sum(1 for b in bays if b['tag'][0]=='F'and b['row']==2))
    return dict(key=key,kind=form,size=suffix,phase=phase,d=d,p=p,j=J,b=B,bays=bays,void=void,future=future,
      lines=lines,hubLinks=hubLinks,lock=al,apron=ap,stairs=stair,landings=landings,exits=exitboxes,
      goals=[[[name,xy]for xy,name in go.items()]for go in goals],dual=dual,racks=racks,pad=PAD,margins=margins,
      ext=ext,build=build,levels=levels,stats=stats)
def cases():
    return {s['key']:s for s in (layout(*f)for f in itertools.product(('L','R'),(False,True),(False,True)))}
if __name__=='__main__':
    for k,s in cases().items():print(k,s['stats']['width'],s['stats']['depth'],s['margins'],s['levels'])
