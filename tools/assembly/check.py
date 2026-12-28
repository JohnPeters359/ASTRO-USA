"""Exact solid overlap screen for unique part and placement pairs."""
import sys
sys.dont_write_bytecode=True
from model import *
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.TopTools import TopTools_ListOfShape
@lru_cache(None)
def solids(k):
    parts=[]
    for row in scenes[k]:
        t,g,x,y,z,a,lv,rx=row
        for i,(m,b)in enumerate(groups[g]):
            body=shape(g,i).moved(location(row));bb=body.BoundingBox()
            parts.append((bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax,t,g,m,i,row,body))
    return sorted(parts,key=lambda t:t[0])
def limits(p):return [q(f(x[j]for x in p)/1000)for j,f in enumerate([min,max]*3)]
def nested(t,u):
    if t[8] not in ('jacket','sleeve','join','trim')or not t[7].startswith(('NODE','SLIDE')):return False
    a,b=(2,3) if t[10][5]==0 else (0,1)
    v=1000*t[10][a//2+2];z=1000*t[10][4]+1324
    return math.hypot(max(abs(u[a]-v),abs(u[b]-v)),max(abs(u[i]-z)for i in (4,5)))<(1900 if t[8]in('join','trim')else 1780)-.001
def screen():
    seen={};errors=[]
    for k in scenes:
        p=solids(k)
        for i,t in enumerate(p):
            for u in p[i+1:]:
                if u[0]>=t[1]-.0001:break
                if any(min(t[j+1],u[j+1])-max(t[j],u[j])<.0001 for j in [0,2,4]):continue
                if nested(t,u)or nested(u,t):continue
                rel=(t[7],t[9],u[7],u[9],t[10][5],u[10][5],t[10][7],u[10][7],*coord(*(t[10][j]-u[10][j]for j in [2,3,4])))
                if rel in seen:continue
                op=BRepAlgoAPI_Common();arg,to=TopTools_ListOfShape(),TopTools_ListOfShape()
                arg.Append(t[-1].wrapped);to.Append(u[-1].wrapped)
                op.SetArguments(arg);op.SetTools(to);op.SetRunParallel(False);op.Build()
                assert op.IsDone(),rel
                vol=cq.Shape.cast(op.Shape()).Volume();seen[rel]=vol
                if vol>.1:
                    print('Overlap',t[6:10],u[6:10],vol,flush=True);errors.append(rel)
        print(k,limits(p),'unique tests so far',len(seen),'failures',len(errors),flush=True)
    assert not errors
    if 'LR2' not in scenes:return
    for part,dist in [('frame',.395),('foot',.16)]:
        p=solids('LR2')
        def select(t):return [a for a in p if a[6]==t and a[7]=='STACK' and a[8]==part and a[5]<5100]
        v=(min(a[0]for a in select('U-A4'))-max(a[1]for a in select('U-A3')))/1000
        assert abs(v-dist)<.0001
    print('Post and base gaps verified.')
if __name__=='__main__':screen()
