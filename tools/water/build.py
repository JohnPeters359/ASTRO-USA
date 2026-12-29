"""ZR7 P07 AP214 integrated concept. Inputs in meters. Outputs in mm."""
import sys,tempfile,zipfile
from pathlib import Path
from radial import D,write,js,bays,sections,sites,tunnels,links,at,math
for folder in ['farm','food','controls','assembly']:sys.path.insert(0,'tools/'+folder)
import model as m,check,export,quarters as cabins,installation,fit11
from OCP.BRepTools import BRepTools
m.scene('ZR7')
cabins.names['CQ-03']=cabins.names.pop('FX-01')
cabins.out=D
cabins.insert(m,bays)
fit11.define(m,[])
installation.bays(m)
def tower(n):
    m.begin('T11x'+str(n))
    dz=.766
    for side in [-1,1]:
        for j in range(-2,3):
            x,y=1.19*side,1.18*j
            for k in range(n):
                z=dz*k-1.2192
                for a in (-.3773,.3773):
                    for b in (-.5673,.5673):m.add('rack',x+a,y+b,z+dz/2,.0254,.0254,dz)
                root=.12 if n==3 else .085
                canopy=.43 if n==3 else .29
                m.add('tray',x,y,z+.085+root/2,.72,1.10,root)
                m.add('leaf',x,y,z+.085+root+canopy/2,.70,1.08,canopy)
                m.add('light',x,y,z+dz-.055,.72,1.10,.036)
            m.add('case',x,y,.036-1.2192,.65,1.05,.072)
for k in (3,):tower(k)
for kind in ['WET12','CLEAN12']:
    m.begin(kind)
    for j in [-1,0,1]:
        y=1.84*j;z=-1.2192
        m.add('frame',-1.20,y,z+.05,.72,1.56,.10)
        m.add('tray' if kind=='WET12'else 'path',-1.20,y,z+.71,.62,1.32,1.22)
        m.add('rail',-1.20,y,z+1.35,.66,1.36,.06)
        m.add('duct',-1.22,y,z+1.64,.10,.10,.52)
        m.add('display',-.88,y,z+1.04,.02,.48,.21)
        m.add('case',1.225,y,z+1,.65,1.72,2.0)
        m.add('frame',.88,y,z+1,.04,1.66,1.94)
        m.add('display',.85,y,z+1.35,.02,1.36,.63)
        m.add('trim',.85,y,z+.67,.02,1.2,.055)
        m.add('duct',1.18,y,z+2.09,.42,1.56,.18)
tints={'W':'5db293','E':'66a5d6','S':'d5a152','C':'45617d'}
for z,c in tints.items():
    m.colors['rim'+z]=c
    m.groups['R'+z]=[('rim'+z if k=='band' else k,v)for k,v in m.groups['R']]
for b in bays:
    x,y=b['mid'];a=b['yaw']
    for k,h in [('R'+b['z'],m.C),(b['part'],m.C),('SUPPORT',0)]:m.place(b['tag'],k,x,y,h,a)
m.place('HUB','HUB',0,0,.6);m.place('HUB','BASE',0,0,0)
for key,z,x,y,angle,L,ports,left,right in sections:
    m.place(key,m.node(L,tuple(ports),left,right),x,y,m.F,angle)
for tag,(x,y,a)in sites.items():m.place(tag,'EXIT',x,y,m.F,a)
for t in tunnels:
    A,B,L,angle=t['a'],t['b'],t['length'],t['yaw']
    span=L-4.4;count=math.ceil(span/5)
    lengths=[2.2]+[round(span/count,5)]*count+[2.2]
    u=0
    for j,v in enumerate(lengths):
        p=[a+(b-a)*(u+v/2)/L for a,b in zip(A,B)]
        group=m.node(v,(),'exit',None)if j==0 else m.node(v,(),None,'exit')if j==len(lengths)-1 else m.slide(v)
        m.place(t['tag']+'-'+str(j+1),group,*p,m.F,angle)
        u+=v
    assert abs(u-L)<1e-6
m.place('AL','AL',0,41.495,m.C);m.place('AL','SHORT',0,41.495,0)
m.place('DOCK','TUNNEL',0,44.24,m.F,90)
m.place('APRON','APRON',0,49.24,0,90)
inst=m.scenes['ZR7']
write('ZR7-placements','Tag,Group,X m,Y m,Z m,Yaw deg,Level,Roll deg',inst)
used=sorted(set(r[1]for r in inst))
parts={}
for name in used:
    entries=parts[name]=[]
    for i,(mat,b) in enumerate(m.groups[name]):
        if isinstance(b,list):entries.append([mat,*b]);continue
        v,t=b.tessellate(.5,.32);unique={};ref=[]
        for pt in v:ref.append(unique.setdefault(tuple(round(u/1000,5)for u in pt.toTuple()),len(unique)))
        entries.append([mat,[x for pt in unique for x in pt],[ref[x]for tri in t for x in tri]])
js('cad12','SOLIDS12',dict(scene=inst,parts=parts,colors=m.colors))
print('Packed',len(inst),len(used),'definitions')
for name in used:
    for i in range(len(m.groups[name])):BRepTools.Clean_s(m.shape(name,i).wrapped)
check.scenes={'ZR7':inst};check.screen()
with tempfile.TemporaryDirectory()as tmp:
    export.scenes=check.scenes;export.D=Path(tmp)
    def reg(_,h,rows):
        for r in rows:r[-1]=r[-1].replace('P01','P07')
        write('ZR7-register',','.join(h),rows)
    export.write=reg;export.export()
    with zipfile.ZipFile(Path(tmp)/'ASTRO-USA_ZR7_P01.zip')as z:step=z.read(z.namelist()[0])
    with zipfile.ZipFile(D/'ASTRO-USA_ZR7_P07.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
        z.writestr('ASTRO-USA_ZR7_P07.step',step)
        z.writestr('README.txt','ZR7 P07. AP214, millimeters, Z up. Insert with ZC01 P03 at the same origin. North is +Y in this local study. Three 22-bay farms, 16 service and crew rooms, hub, four tunnels, north airlock, rover sleeve and apron. Green blocks mark crop envelopes. See schedules for actual use. Supports, transfer hardware, foundations, exits to grade, seals and piping need separate design. No construction, occupancy, pressure or flight approval.')
