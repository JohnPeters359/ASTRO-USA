"""Two independent route reservations per bay. Test vertex separation on P07."""
from inventory import *
from heapq import heappush,heappop
def world(z,x,y):
    a,b,v=R['origins'][z]
    return {0:(a+x,b+y),90:(a-y,b+x),-90:(a+y,b-x),180:(a-x,b-y)}[v]
def xy(z,p):
    a,b,v=R['origins'][z];x=p[0]-a;y=p[1]-b
    return {0:(x,y),90:(y,-x),-90:(-y,x),180:(-x,-y)}[v]
roots={};net={};paths={};routes={};use=defaultdict(Counter);served=Counter()
clean={'C-A3','C-A4','U-A5','M-B8','WT-01','PK-01'}
def allowed(z,i,p):
    x,y=xy(z,p)
    if z=='C':
        return (x==-13 and -29.25<=y<=16.75 or -13<=x<=8.25 and y in (-29.25,-4.25,16.75)) if i=='A'else (
            x==13 and -16.75<=y<=29.25 or -8.25<=x<=13 and y in (-16.75,4.25,29.25))
    return (x==-32.25 and 0<=y<=25 or -32.25<=x<=27.5 and y in (0,25))if i=='A'else -27.5<=x<=32.25 and y==12.5
def shortest(g,start):
    queue=[(0,start,[start])];walk={}
    while queue:
        d,j,path=heappop(queue)
        if j in walk:continue
        walk[j]=path
        for v in g[j]:
            if v not in walk:heappush(queue,(d+math.dist(j,v),v,path+[v]))
    return walk
def diameter(q):
    return 25*math.ceil(1000*math.sqrt(4*q/3600/5/math.pi)/25)
def spans(path):return list(zip(path,path[1:]))
def length(path):return sum(math.dist(a,b)for a,b in spans(path))
for z in 'CWES':
    for i in 'AB':
        n=z+i
        roots[n]=world(z,*(((-8.25,-4.25) if i=='A' else (-2.75,-16.75))if z=='C'else((-32.25 if i=='A'else 32.25),12.5)))
        g=defaultdict(list)
        for x,y,X,Y in R['links']:
            p=(x,y);q=(X,Y)
            if allowed(z,i,p)and allowed(z,i,q):g[p].append(q);g[q].append(p)
        net[n]=shortest(g,roots[n])
    assert not (net[z+'A'].keys()&net[z+'B'].keys())
for b in bays+[dict(tag='HUB',name='Central hub',z='C',ends=[[0,-4.25],[0,4.25]],doors=[[0,-2.15],[0,2.15]])]:
    z=b['z'];k=b['tag'];q=flows.get(k,math.ceil(vol[k]*2/10)*10)
    boundary='Local containment' if k in clean else 'Wing only' if z!='C' else 'Core'
    a=routes[k]=dict(q=q,zone=z,name=b['name'],diam=diameter(q),boundary=boundary)
    for i in 'AB':
        n=z+i
        idx,=[j for j,p in enumerate(b['ends']) if tuple(p) in net[n]]
        pts=net[n][tuple(b['ends'][idx])]+[tuple(b['doors'][idx])]
        paths[(k,i)]=pts;served[n]+=q
        for e in spans(pts):use[n][e]+=q
        a[i]=pts;a['len'+i]=length(pts)
    assert set(a['A']).isdisjoint(a['B'])
    if k in moist:
        a['local']=max(moist[k])/.004
# Reserve a pair of equal diameters per path for supply and return. Conservative full coincident branch sum.
edges=[];branches=[];reserved={};rho=1.19
for n in roots:
    for (a,b),q in use[n].items():
        L=math.dist(a,b);d=diameter(q)/1000;v=q/3600/(math.pi*d*d/4)
        loss=.025*L/d*rho*v*v/2
        reserved[n,a,b]=loss
        edges.append([n,*a,*b,L,q,round(d*1000),v,loss])
for k,r in routes.items():
    for i in 'AB':
        n=r['zone']+i;path=r[i]
        r['drop'+i]=2*sum(reserved[n,a,b]for a,b in spans(path))
        branches.append([k,n,r['boundary'],*path[0],*path[-1],r['len'+i],r['q'],r['diam'],r['drop'+i],r.get('local',0),' / '.join(f'{x},{y}' for x,y in path)])
write('Paths','Room,Loop,Boundary,Origin X,Origin Y,Terminal X,Terminal Y,Length m,Supply m3 per h,Branch ID mm,Supply plus return friction Pa,Local drying m3 per h,Route m XY',branches)
write('Duct-segments','Loop,From X,From Y,To X,To Y,Length m,Flow per duct m3 per h,Pair ID each mm,Velocity m per s,Friction one way Pa',edges)
# Earth only. Test centers and a straight 1.20 m service strip along each north/south corridor on both level surfaces.
stacks=[['IA',-8.25,16.75,9,'Outdoor A'],['IB',8.25,29.25,9,'Outdoor B'],['EA',-8.25,-29.25,10.5,'Discharge A'],['EB',8.25,-16.75,10.5,'Discharge B'],['SG',0,-23,10.5,'Subgrade gas']]
walks=[[(x,33),(x,y)] for x,y in [(-9.45,-29.25),(9.45,-16.75),(1.2,-23)]]
def inside(p,ring):
    x,y=p
    return sum(1 for (a,b),(c,d) in spans(ring+[ring[0]])if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a)%2==1
def onrim(p,rim):return inside(p,rim[0])and not any(inside(p,h) for h in rim[1:])
rims=[s['rim']for s in load('cover13')if s['depth']>0]

access=[]
for r,level in zip(rims,[6.3948,7.0044]):
    for name,x,y,*_ in stacks:assert onrim((x,y),r),name
    for (x,y),(_,end) in walks:
        tests=[onrim((x+d,Y),r) for Y in np.linspace(y,end,math.ceil((y-end)*10)+1) for d in [-.6,0,.6]]
        assert all(tests),(level,x)
        access.append([level,x,y,end,1.2,len(tests),'Inside rim only. External access, support and fall protection open'])
write('Service-strips','Cover elevation m,X m,Y north m,Y south m,Width m,Stations incl both edges,Limit',access)
for s in stacks:
    s.extend([s[3]-6.3948,s[3]-7.0044,min(math.dist(s[1:3],r[1:3]) for r in (stacks[2:]if s[0][0]=='I'else stacks[:2]))])
write('Earth-risers','Tag,X,Y,Opening Z m,Air service,Clear above 12 in m,Clear above 3 ft m,Nearest opposite stream m plan',stacks)
