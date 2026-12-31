"""Common P11 topology. Centreline geometry and fluid ownership by inventory tag."""
from layout import *
from scipy.spatial import cKDTree
from collections import defaultdict,Counter
from dataclasses import dataclass
@dataclass
class Member:
    tag:str
    zone:str
    typ:str
    x:float
    y:float
    angle:float
    L:float
    R:float
    wall:float
    def __post_init__(self):
        self.c=np.array([self.x,self.y])
        self.d=np.rint([math.cos(math.radians(self.angle)),math.sin(math.radians(self.angle))])
        self.n=np.array([-self.d[1],self.d[0]])
        self.z={'Hall':2.8548,'Spine':2.8548,'Tunnel':2.8548,'Dock':2.5808}.get(self.typ,2.75)
    def at(self,s):return self.c+self.d*s
    def uv(self,p):return (p-self.c)@self.d,(p-self.c)@self.n
members=[]
def add(*args):members.append(Member(*args))
for k,a in rooms.items():
    x,y,th=coord(k);add(k,a['Zone'],'Room',x,y,th+90,8.5,2.03,.08)
add('HUB','C','Hub',0,0,90,4.5,2.03,.08)
for a in read('solar/P09-passages'):
    k=a['ID'];typ='Hall' if '-G' in k else 'Spine'
    add(k,a['Zone'],typ,*[float(a[c])for c in ['X m','Y m','Yaw deg','Length m']],1.78,.12)
for a in read('solar/P09-crossings'):
    x,y,u,v,L,th=[float(a[c]) for c in list(a)[1:]]
    add(a['ID'],'T','Tunnel',(x+u)/2,(y+v)/2,th,L,1.78,.045)
for i,k in enumerate(['Inner','Outer']):add('AL-'+k,'N','Lock',0,41.495+(2*i-1)*2.745/2,90,2.745,1.88,.08)
add('DOCK','N','Dock',0,46.04,90,3.6,1.26,.07)
bytag={a.tag:a for a in members}
assert set(bytag)=={r['Tag']for r in read('flow/Volumes')} and len(members)==269
def connections():
    ties=[];pts=defaultdict(set)
    for m in members:
        pts[m.tag].update([-m.L/2,0,m.L/2])
        if m.typ=='Hall':continue
        for sign in (-1,1):
            s=sign*m.L/2;p=m.at(s);d=m.d*sign
            if m.tag=='DOCK'and sign>0:continue
            found=[]
            for h in members:
                if h is m:continue
                u,b=h.uv(p)
                t=np.clip(u,-h.L/2,h.L/2)
                off=h.at(t)-p;dist=np.linalg.norm(off)
                if dist<1e-6 or (dist<2.31 and d@off>dist-1e-6 and h.typ in ('Hall','Spine')):
                    found.append((dist,h.tag,t))
            if not found:raise ValueError((m.tag,p))
            dist,k,t=min(found)
            pts[k].add(float(t))
            if dist>1e-6:ties.append((m.tag,s,k,t))
    return pts,ties
if __name__=='__main__':
    pts,ties=connections()
    print(Counter(m.typ for m in members),len(ties),Counter(round(np.linalg.norm(bytag[k].at(a)-bytag[l].at(b)),3) for k,a,l,b in ties))
    print([i for i in ties if i[0]in ['HUB','TN-S','TN-W','TN-N']])
