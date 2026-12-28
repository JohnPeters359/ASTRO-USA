"""ASTRO-USA Stage 06, common geometry P01. Metre inputs and millimetre STEP."""
from pathlib import Path
from functools import lru_cache
from collections import defaultdict,Counter
import cadquery as cq
import csv,hashlib,json,math,zipfile,tempfile
D=Path('primary-habitat/assembly')
D.mkdir(exist_ok=True)
def data(name):return json.loads(Path(name).read_text().split('=',1)[1].strip().rstrip(';'))
S=data('website/layout-data.js')['cases']
F,GAP,C=1.5308,5.10,2.75
def q(v):return round(v,6)
def coord(*v):return [q(t)for t in v]
def write(name,h,rows):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(h);w.writerows(rows)
colors=dict(skin='e3ebee',rib='95b1c5',band='355570',accent='e4a641',cap='c4d9df',door='eaad57',
 deck='899eaa',path='dce5e7',frame='425c75',foot='81919a',rack='2c746d',tray='92bdb7',leaf='6cab6b',
 light='fff1ca',case='68899e',display='78b7cf',seat='69988b',rail='748da1',duct='54728b',bridge='82a1b5',
 hub='cedbe0',reserve='ddab76',step='a2aac7',lug='dd783f',apron='657e91',guide='e2b957',floor='607e90',
 jacket='d7e6ec',sleeve='95b6c9',join='2d546b',trim='e7ac50',riser='a5b3d1',neck='a4bccb',bulkhead='698398',access='8daab9')
groups=defaultdict(list)
scenes={}
links=[];racks=[]
def box(x,y,z,w,d,h):
    return cq.Solid.makeBox(w*1000,d*1000,h*1000,((x-w/2)*1000,(y-d/2)*1000,(z-h/2)*1000))
def cyl(r,l,u,axis=1,inside=0):
    def core(R,L):
        vec=[0,0,0];vec[axis]=1;p=[0,0,0];p[axis]=(u-L/2)*1000
        return cq.Solid.makeCylinder(R*1000,L*1000,p,vec)
    b=core(r,l)
    return b.cut(core(inside,l+.002))if inside else b
def xbar(r,L,x=0,z=1.324,inner=0):return cyl(r,L,x,0,inner).translate((0,0,z*1000))
def begin(g):
    global group
    group=g
def add(m,*b):groups[group].append((m,coord(*b)))
def put(m,o):
    assert o.isValid()and o.Volume()>0,(group,m)
    groups[group].append((m,o))
def scene(k):
    global current
    current=scenes[k]=[]
def place(tag,k,x,y,z,yaw=0,lv=1,roll=0):current.append([tag,k,*coord(x,y,z),yaw,lv,roll])
@lru_cache(None)
def shape(k,i):
    b=groups[k][i][1]
    return box(*b)if isinstance(b,list)else b
def location(r):return cq.Location(cq.Vector(*[u*1000 for u in r[2:5]]),(r[7],0,r[5]))
def barrel(k,r,l):
    begin(k);h=l/2;f=-1.2192
    a=[0,h*.52,h*.52+.09,h-.38,h-.25,h-.16,h]
    for i,m in enumerate(['skin','rib','skin','band','accent','rib']):
        if not i:put(m,cyl(r,2*a[1],0,1,r-.12));continue
        for s in (-1,1):put(m,cyl(r,a[i+1]-a[i],s*(a[i]+a[i+1])/2,1,r-.12))
    for s in [-1,1]:
        t=s*(h-.06)
        put('cap',cyl(r-.12,.12,t).cut(box(0,t,f+1.05,1.2,.20,2.1)))
        add('door',0,t,f+1.05,1.2,.078,2.1)
        for j in [-1,1]:
            add('band',j*.646,s*(h-.138),f+1.055,.092,.036,2.09)
            add('door',-.39,t+j*.044,f+1,.085,.01,.36)
        add('band',0,s*(h-.138),f+2.16,1.384,.036,.12)
        add('light',0,s*(h-.165),f+2.17,.84,.018,.044)
    run=l-.24
    put('deck',box(0,0,f-.06,3.2 if k=='R'else 2.8,run,.12).intersect(cyl(r-.12,run+.004,0)))
    add('path',0,0,f+.002,1.16,run,.004)
    for j in [-1,1]:
        add('accent',j*.607,0,f+.003,.027,run,.006)
        add('duct',j*.55,0,1.345,.36,run-.15,.18)
        add('light',j*.55,0,1.238,.24,run-.16,.034)
    if k=='AL':
        put('bulkhead',cyl(r-.12,.08,0).cut(box(0,0,f+1.05,1.2,.16,2.1)).intersect(box(0,0,f+1.219,4,.15,2.418)))
        add('door',0,0,f+1.055,1.2,.048,2.09)
barrel('R',2.15,8.50);barrel('AL',2,5.49)
begin('HUB')
put('hub',cyl(2.15,5.49,2.745,2,2.03).cut(box(0,0,F-.60+1.05,1.2,4.50,2.1)))
for s in [-1,1]:add('door',0,s*2.005,F-.60+1.05,1.2,.082,2.1)
for z in [.06,5.43,F-.60-.055]:
    put('deck' if z<1 and z>.1 else 'cap',cyl(2.03,.11,z,2).cut(box(0,0,z,1.20,.9,.24)))
    add('deck' if z<1 and z>.1 else 'door',0,0,z,1.20,.90,.110)
for x in (-1.42,1.42):add('case',x,0,1.93,.50,1.46,1.98)
begin('BASE')
put('foot',cyl(1.86,.60,.30,2).cut(box(0,0,.30,1.4,1.1,.72)))
for s in [-1,1]:put('bridge',box(0,s*2.1,F-.0525,1.19,.30,.105).cut(cyl(2.15,2,1.1,2)))
for typ in ['FARM','MYCO','ROOM','SERVICE']:
    begin(typ);f=-1.2192
    for j in [-1,1]:
        if typ in ('FARM','MYCO'):
            for i in range(3):
                z=f+.32+.70*i
                add('tray',j*1.3,0,z,.60,6,.06)
                add('leaf'if typ=='FARM'else 'seat',j*1.30,0,z+.15,.53,5.96,.24)
                add('light',j*1.24,0,z+.56,.37,6,.04)
            for d in (-1,1):add('rack',j*1.27,d*3.03,f+1.14,.05,.06,2.28)
        else:
            for y in [-2.15,2.15]:
                add('case',j*1.254,y,f+.985,.64,1.91,1.97)
                add('display',j*.915,y,f+1.35,.03,1.56,.50)
                add('trim',j*.915,y,f+.80,.022,1.54,.02)
            if typ=='ROOM':
                add('band',j*1.46,0,f+1.51,.16,1.69,1.10)
                add('display',j*1.36,0,f+1.51,.039,1.51,.91)
                for a in [-1,1]:
                    add('cap',j*1.30,a*.80,f+1.51,.12,.08,1.09)
                    add('cap',j*1.30,0,f+1.51+a*.502,.12,1.52,.082)
for typ,r,h in [('SUPPORT',2.15,4.25),('SHORT',2,2.745)]:
    begin(typ)
    for sign in (-1,1):
        y=sign*h*.69
        for j in [-1,1]:
            add('foot',j*1.32,y,.095,.66,.68,.19);add('frame',j*1.32,y,.31,.34,.34,.24)
        add('rail',0,y,.515,3.85,.30,.17)
        if typ=='SHORT':add('rail',0,y,.675,3.52,.30,.15)
        put('frame',box(0,0,-r+.275,3.52,.28,.55).cut(cyl(r,.4,0)).translate((0,y*1000,C*1000)))
begin('STACK')
for s in [-1,1]:
    y=s*2.9325
    for j in [-1,1]:
        add('foot',j*2.43,y,.125,.48,.64,.25);add('frame',j*2.43,y,2.65,.245,.28,4.80)
    add('rail',0,y,5.23,5.12,.33,.36);add('frame',0,y,5.555,3.52,.30,.29)
    put('frame',box(0,0,-1.875,3.52,.28,.55).cut(cyl(2.15,.4,0)).translate((0,y*1000,7850)))
for typ,r,length in [('KR',2.15,8.50),('KA',2,5.49),('KH',2.15,5.49)]:
    begin(typ);w=r+.10
    put('frame',cyl(w,.4,.2,2))
    for z in [.475,length+.625]:put('lug',cyl(w,.15,z,2))
    for z in [.71,length+.39]:put('lug',cyl(w,.20,z,2,r))
    for i in range(4):
        x,y=math.cos(i*math.pi/2)*(r+.05),math.sin(i*math.pi/2)*(r+.05)
        add('rail',x,y,.55+length/2,.078,.078,length-.52)
begin('STAIR')
for z in [0,GAP]:put('step',cyl(2.14,.16,z-.08,2))
for h,z in [(.16,-.08),(GAP-.16,(GAP-.16)/2),(2.74,GAP+1.37)]:
    body=cyl(2.25,h,z,2,2.14)
    if h>1:body=body.cut(box(0,0,(0 if z<GAP else GAP)+1.05,1.20,4.6,2.1))
    put('riser',body)
put('step',cyl(2.25,.14,GAP+2.81,2))
begin('EXIT');add('reserve',0,0,-.10,3,4,.20)
begin('APRON');add('apron',0,0,.04,10,10,.08)
for j in [-1,1]:add('guide',0,j*3,.085,9.7,.09,.01)
begin('TUNNEL')
for i in range(3):put('sleeve'if i==1 else 'jacket',xbar(1.51-i*.09,1.4,.7+i*1.10,1.05,1.44-i*.09))
add('deck',1.80,0,-.02,3.60,1.2,.04)

def deck(L,left=None,right=None):
    a=-L/2+.10*bool(left);b=L/2-.1*bool(right)
    add('floor',(a+b)/2,0,-.02,b-a,2.26,.04)
    add('path',(a+b)/2,0,.002,b-a,1.2,.004)
    for d,c in [(-1,left),(1,right)]:
        if c=='open':add('floor',d*(L/2-.05),0,-.02,.1,1.2,.04)
    add('duct',(a+b)/2,0,2.595,b-a,.40,.106)
    for j in [-1,1]:add('light',(a+b)/2,j*.31,2.505,b-a,.1,.03)
@lru_cache(None)
def node(L,ports,left,right):
    key='NODE'+str(node.cache_info().misses)
    begin(key)
    ext=xbar(1.90,L);body=xbar(1.9,L,inner=1.78)
    for x,side in ports:
        pt=(1000*x,0,1050)
        body=body.cut(cyl(1.25,2.08,side*1.04).translate(pt))
        put('neck',cyl(1.35,2,side,1,1.25).translate(pt).cut(ext))
        add('floor',x,side*1.565,-.02,1.2,.87,.04)
    put('jacket',body)
    for d,cap in [(-1,left),(1,right)]:
        if cap:
            u=(L/2-.05)*d
            end=xbar(1.78,.10,u)
            if cap=='open':end=end.cut(xbar(1.25,.18,u,1.05))
            if cap=='exit':
                end=end.cut(box(u,0,1.05,.15,1.20,2.10));add('door',u,0,1.05,.08,1.2,2.1)
            put('bulkhead',end)
        if not any(abs(x-d*L/2)<1.49 for x,_ in ports):
            put('join',xbar(1.938,.09,d*(L/2-.045),inner=1.90))
            put('trim',xbar(1.925,.026,d*(L/2-.108),inner=1.90))
    deck(L,left,right)
    return key
@lru_cache(None)
def slide(L):
    name='SLIDE'+str(round(L*100));begin(name)
    reach=(L+.40)/2;u=(L-reach)/2
    put('jacket',xbar(1.90,reach,-u,inner=1.835))
    put('sleeve',xbar(1.825,reach,u,inner=1.78))
    put('join',xbar(1.948,.18,.11,inner=1.90))
    put('trim',xbar(1.94,.038,-.012,inner=1.90))
    deck(L)
    return name
@lru_cache(None)
def cassette(side,mode,w):
    name='TRAY'+str(side)+mode+str(round(w*100));begin(name)
    if mode=='farm':
        for i in range(3):
            z=.36+.65*i
            add('tray',0,side*1.2,z,w,.4,.05)
            add('leaf',0,side*1.2,z+.14,w-.05,.346,.23)
            add('light',0,side*1.2,z+.55,w,.22,.03)
        for j in (-1,1):add('rack',j*(w-.05)/2,side*1.433,1.29,.05,.046,1.61)
    else:
        for z in (.805,1.625):
            add('access',0,side*1.22,z,w,.36,.797)
            add('case',0,side*1.026,z,w-.055,.025,.73)
            add('trim',0,side*1.010,z+.23,.18,.006,.035)
    return name
def gallery(s,lv):
    lines=s['lines'][lv-1]
    wide=s.get('key')=='ZR1'
    tip=30.90 if wide else 25.40
    rows=sorted(a[1]for a,b in lines if a[1]==b[1])
    ties=[(a[0],min(a[1],b[1]),max(a[1],b[1]))for a,b in lines if a[0]==b[0]]
    z=F+(lv-1)*GAP;k=s['key']
    def station(t,x,y,yaw,L,ports=(),left=None,right=None,slip=False,turn=False):
        assert not(slip and ports)
        g=slide(L) if slip else node(L,tuple(sorted(ports)),left,right)
        place(t,g,x,y,z,yaw,lv);n=0
        for side in (-1,1):
            if turn:continue
            blocks=[(q(u-1.95),q(u+1.95))for u,d in ports if d==side]
            if slip:blocks.append((-.70,.70))
            lo=-L/2+.35;hi=L/2-.35
            for a,b in sorted(blocks+[(hi,hi)]):
                extent=q(min(a,hi)-lo)
                if extent>=.80:
                    num=math.ceil(extent/2.40)
                    w=math.floor(((extent-.05*(num-1))/num+.000001)*20)/20
                    for j in range(num):
                        u=q(lo+w/2+j*(w+.05));n+=1
                        tx,ty=(x+u,y)if yaw==0 else(x,y-u)
                        mode='farm' if lv==1 else 'dry'
                        ident=t+'-'+str(n)
                        assert all(abs(u-v)-w/2>=1.94999 for v,d in ports if d==side)
                        place(ident,cassette(side,mode,w),tx,ty,z,yaw,lv)
                        racks.append([k,t,ident,lv,mode,*coord(tx,ty,z),yaw,side,w,.4,3 if lv==1 else 0,q(w*1.2)if lv==1 else 0,'Remove before retraction. Fit only.'])
                lo=max(lo,b)
        duty='Transfer node'if turn else 'Farm link'if n and lv==1 else 'Storage link'if n else 'Clear link'
        links.append([k,t,lv,g,duty,*coord(x,y,z),yaw,L,q((L+.4)/2) if slip else L,.4 if slip else '',len(ports),n])
    for i,y in enumerate(rows):
        ports=[]
        for x,a,b in ties:
            if a<y<=b:ports.append((x,-1))
            if a<=y<b:ports.append((x,1))
        for b in s['bays']:
            if b['level']==lv:
                for x0,y0 in b['doors']:
                    if abs(abs(y0-y)-2)<.001:ports.append((x0,1 if y0>y else -1))
        if abs(y)==4.25:
            if lv==1:ports.append((0,-1 if y>0 else 1))
            for a,b in s['landings']:
                if a[1]==y:ports.append((a[0],-1 if y>0 else 1))
            cuts=[-25.4,-20.85,-15.15,-6.65,-4.35,-1.375,1.375,4.35,6.65,15.15,20.85,25.4]
        else:cuts=[-25.4,-20.85]+[q(j*5.5+v)for j in range(-3,4)for v in (-1.15,1.15)]+[20.85,25.4]
        if wide:cuts=[-tip,-26.35,*cuts[1:-1],26.35,tip]
        for n,(a,b)in enumerate(zip(cuts,cuts[1:])):
            x=(a+b)/2
            ps=[(q(u-x),d)for u,d in ports if a<u<b]
            assert all(min(u-a,b-u)>=1.34999 for u,d in ports if a<u<b)
            def cap(sign):return 'exit'if lv==1 and any(abs(v-sign*tip)<.01 and abs(w-y)<.01 for _,(v,w)in s['goals'][0])else 'closed'
            station(f'G{lv}-{i+1}-{n+1:02}',x,y,0,q(b-a),ps,cap(-1)if n==0 else None,cap(1)if b==tip else None,q(b-a)==2.30,n==0 or b==25.4)
    for i,(x,low,high)in enumerate(ties):
        n=0
        for a,b in zip(rows,rows[1:]):
            if not low<=a<b<=high:continue
            spans=[.65,7.20,.65]if q(b-a-4)==8.50 else [4.5]
            assert sum(spans)==q(b-a-4)
            hi=b-2
            for j,L in enumerate(spans):
                n+=1;y=hi-L/2
                station(f'T{lv}-{i+1}-{n:02}',x,y,-90,L,[(0,1)]if abs(y)<.001 and x>22 and lv==1 else [],
                        'open'if not j else None,'open'if j==len(spans)-1 else None,L==7.2,L!=7.2)
                hi-=L
for k in ('LR1','LR2'):
    s=S[k];scene(k)
    for b in s['bays']:
        x,y=b['mid'];lv=b['level'];t=b['tag']
        w=(x,y,C+(lv-1)*GAP,180 if y<0 else 0,lv)
        place(t,'R',*w);place(t,dict(F='FARM',C='SERVICE',M='MYCO',U='ROOM')[t[0]],*w)
        place(t,'SUPPORT'if lv==1 else 'STACK',x,y,0,0,lv)
    place('HUB','HUB',0,0,.6);place('HUB','BASE',0,0,0)
    place('AL','AL',28.145,0,C,-90);place('AL','SHORT',28.145,0,0,-90)
    place('TUNNEL','TUNNEL',30.89,0,F);place('APRON','APRON',35.89,0,0)
    for i,b in enumerate(s['stairs']):place('S'+str(i+1),'STAIR',b[0]+3,0,F)
    for i,b in enumerate(s['exits']):place('X'+str(i+1),'EXIT',b[0]+1.5,b[1]+2,F)
    for lv in (1,2):gallery(s,lv)
scene('PACK')
for tag,part,x in [('R','KR',-6),('HUB','KH',0),('AL','KA',6)]:
    place(tag,part,x,0,0);place(tag,tag,x,0,dict(R=4.8,HUB=.55,AL=3.295)[tag],0,1,0 if tag=='HUB'else 90)
scene('DEPLOY')
place('R','R',-6,0,C);place('R','SUPPORT',-6,0,0)
place('HUB','HUB',0,0,.60);place('HUB','BASE',0,0,0)
place('AL','AL',6,0,C);place('AL','SHORT',6,0,0)
