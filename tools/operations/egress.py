"""Check P11 inherited paths. Endpoints remain thresholds until discharge is engineered."""
from register import *
import heapq,sys
from itertools import combinations
sys.path.insert(0,'tools/structure')
from transport import ray
import numpy as np
def graph():
    g=defaultdict(list);edges=[];rooms={tuple(b['mid'])for b in R['bays']};ex={tuple(x):k for k,x in R['exits'].items()}
    for i,(x,y,u,v)in enumerate(R['links']):
        p,q=(x,y),(u,v);L=math.dist(p,q);edges.append((p,q))
        g[p].append((q,L,i));g[q].append((p,L,i))
    def walk(o,e,cut=-1,skip=()):
        todo=[(0,o,[])];seen=set(skip)
        while todo:
            d,p,h=heapq.heappop(todo)
            if p in seen:continue
            seen.add(p)
            if p in e:return d,ex[p],h+[p]
            for n,a,i in g[p]:
                if i!=cut and n not in rooms and n not in seen:heapq.heappush(todo,(d+a,n,h+[p]))
        return float('inf'),'NONE',[]
    out('Travel-edges','Segment,X1 m,Y1 m,X2 m,Y2 m,Length m',[[i+1,*p,*q,math.dist(p,q)]for i,(p,q)in enumerate(edges)])
    cases=[];pairs=[];routes={};roomtable=[];single=[];cuts=[]
    for b in R['bays']:
        o=tuple(b['mid']);id=b['tag'];zone=b['z'];local={q for q in ex if ex[q][0]==zone}
        base=walk(o,local);fail=[]
        for j in range(len(edges)):
            d,k,h=walk(o,local,j)
            assert math.isfinite(d)
            cases.append([id,j+1,k,d,d-base[0]])
            fail.append((d,k,h,j))
        worst=max(fail,key=lambda q:q[0]);j=worst[-1]
        assert base[0]==b['routes']['short']and worst[0]==b['routes']['worst']['m']
        alt=walk(o,local,skip=[tuple(R['exits'][base[1]])])
        assert alt[1]!=base[1]
        # Common-mode sensitivity. Block both local exit noses or an entire junction at a time.
        none=0;peak=0
        for q in g:
            if q in rooms:continue
            dd,kk,hh=walk(o,local,skip=[q])
            if not math.isfinite(dd):none+=1
            else:peak=max(peak,dd)
        for a,c in combinations(sorted(local),2):
            dd,kk,hh=walk(o,local,skip=[a,c])
            pairs.append([id,ex[a],ex[c],kk,dd if hh else '',bool(hh)])
        for q in b['routes']['pair']:
            h=list(map(tuple,q['path']));assert h[0]==o and not rooms.intersection(h[1:])
            assert abs(sum(math.dist(p,v)for p,v in zip(h,h[1:]))-q['m'])<1e-6
        a,c=b['routes']['pair'];assert not set(map(tuple,a['path'][1:]))&set(map(tuple,c['path'][1:]))
        span=math.dist(a['path'][-1],c['path'][-1])
        routes[id]={'normal':base,'edge':worst[:3],'cut':edges[j],'idx':j+1,'door':alt,'pair':[[u['m'],u['to'],u['path']]for u in (a,c)]}
        roomtable.append([id,zone,b['name'],base[1],base[0],j+1,worst[1],worst[0],worst[0]-base[0],alt[1],alt[0],round(span,3),peak,none,'Open beyond threshold'])
        for q in sorted(local):
            dd,kk,_=walk(o,local,skip=[q]);single.append([id,ex[q],kk,dd])
        if zone=='C':
            # Compare to a remote wing landing if the entire core pair is unavailable. Never counted as independent.
            dd,kk,hh=walk(o,set(ex)-local,skip=local)
            cuts.append([id,kk,dd if hh else '', 'Dependency on a farm tunnel and another fire area. No credit.'])
            routes[id]['remote']=[dd if hh else None,kk,hh]
    out('Room-egress','Room,Zone,Use,Closest,Base m,Lost segment,Alternate,Blocked m,Added m,Closest landing lost then,Landing lost m,Pair separation m,Junction loss maximum finite m,Junction losses with no local path,Grade',roomtable)
    out('Exit-pairs','Room,Closed one,Closed two,Remaining exit,Threshold m,Local option',pairs)
    out('Exit-loss','Room,Closed,Remaining exit,Threshold m',single)
    out('Core-common-loss','Room,Remote threshold,Distance m,Review',cuts)
    buf=io.StringIO();csv.writer(buf).writerows([['Room','Closed segment','Destination','Threshold m','Added m'],*cases])
    with zipfile.ZipFile(D/'Blocked-paths.zip','w')as z:add(z,'Blocked-paths.csv',buf.getvalue())
    sep=[]
    for z in 'CWES':
        local={q for q in ex if ex[q][0]==z}
        for a,b in combinations(sorted(local),2):sep.append([z,ex[a],ex[b],round(math.dist(a,b),3),'Straight plan distance only. Fire separation and discharge unresolved.'])
    out('Exit-spacing','Zone,A,B,Spacing m,Review',sep)
    print('Routes',len(cases),len(pairs),len(single),'junction losses',sum(q[-2]for q in roomtable),'crosswing',min(x[2]for x in cuts),max(x[2]for x in cuts))
    return routes
def grade():
    # Compare fit only. Reserve three straight flights or fold the same runs inside a candidate rectangle.
    rise=1.5308
    runs=math.ceil(rise/.762);flat=1.524
    straight=rise*12+(runs+1)*flat
    depth=rise/3*13+4.;width=4.4
    foot={};info=[]
    ends=R['exits'];op=rows('power/P08-openings')
    for r in op[:14]:
        k=r['Tag'];x,y=ends[k]
        rx,ry,w,h=map(float,[r[q]for q in ('Cut X min','Cut Y min','Width m','Depth m')])
        dx,dy=rx+w/2-x,ry+h/2-y
        if abs(dx)>abs(dy):
            length=w;across=h;a=x if dx>0 else x-depth;b=y-width/2;u=a+depth;v=b+width
        else:
            length=h;across=w;a=x-width/2;b=y if dy>0 else y-depth;u=a+width;v=b+depth
        foot[k]=[a,b,u,v]
        assert length<straight and length>depth and across>width
        info.append([k,x,y,rise,round(length,3),across,round(straight,4),round(straight-length,4),round(depth,4),width,round(across-width,3),round(min(a+74,b+73,74-u,59-v),3)])
    def overlap(p,q):return max(0,min(p[2],q[2])-max(p[0],q[0]))*max(0,min(p[3],q[3])-max(p[1],q[1]))
    pairs=[(k,t,round(overlap(foot[k],foot[t]),3))for k,t in combinations(foot,2)if overlap(foot[k],foot[t])>1e-6]
    boxes=[]
    for r in info:
        a,b,u,v=foot[r[0]]
        boxes.append([*r,' '.join(t if k==r[0] else k for k,t,A in pairs if r[0]in(k,t))or 'None in rectangle test',*[round(y,3)for y in (a,b,u,v)],'No discharge credit'])
    out('Discharge-review','Exit,Threshold X,Threshold Y,Rise m,Opening length m,Opening width m,Straight m,Short m,Folded study m,Study width m,Total width left m,Pad min margin m,Conflict with,Fold X min,Fold Y min,Fold X max,Fold Y max,Status',boxes)
    out('Discharge-conflicts','Exit one,Exit two,Overlap m2',pairs)
    ramp=[]
    for r in rows('solar/EVA-profile'):
        name,x1,x2,y,w,z1,z2,s=list(r.values());L=float(x2)-float(x1);dz=abs(float(z2)-float(z1))
        ramp.append([name,round(L,5),round(dz,6),round(100*dz/L,4),round(math.hypot(L,dz),6),float(w),'Check rail clearance, wet surface, thresholds and approach. No exit credit.'])
    out('EVA-check','Section,Horizontal m,Drop m,Grade percent,Travel m,Nominal width m,Disposition',ramp)
    print('Straight',straight,'fold',depth,'collisions',pairs,'min pad',min(r[-1]for r in info))
    return dict(foot=foot,pairs=pairs,straight=straight,depth=depth,width=width)
def shield():
    rim=data('cover13')[0]['rim'][0];rays=[];summary=[]
    sites={b['tag']:[*b['mid'],3.1]for b in R['bays']}
    sites.update({k:[*v,3.1]for k,v in R['exits'].items()})
    sites.update(HUB=[0,0,3.1],EVA=[2.14,42.86,2.58],DOCK=[0,44.24,2.58],RAMP=[15,52.5,1.5])
    for depth in [12,36]:
        series={}
        for tag,(x,y,z)in sites.items():
            vals=[]
            for frac in [1,.75]:
                col=ray(rim,x,y,z,1500,7.01,.0254*depth*frac,n=24)
                vals.append([round(100*(col<1e-8).mean(),3),round(np.percentile(col,10),3),round(np.median(col),3)])
            rays.append([tag,depth,x,y,z,*vals[0],*vals[1]]);series[tag]=vals[0][0]
        b=max(R['bays'],key=lambda q:series[q['tag']])
        print('Sky',depth,b['tag'],series[b['tag']],series['HUB'],series['EVA'],series['DOCK'],series['RAMP'])
        summary.append(series)
    out('Cover-screen','Station,Inches,X m,Y m,Z m,Open sky pct,P10 g cm-2,Median g cm-2,Open sky after erosion pct,P10 after erosion g cm-2,Median after erosion g cm-2',rays)
    return summary
if __name__=='__main__':
    a=graph();b=grade();c=shield();js('route-data','ROUTES22',dict(rooms=a,grade=b,sky=c))
