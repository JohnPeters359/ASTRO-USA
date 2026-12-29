"""P06 single-floor food expansion. Reuse the reviewed P05 core without changing the archived files."""
import json,sys,runpy,tempfile,zipfile,csv
from pathlib import Path
sys.dont_write_bytecode=True
from design import D,write
sys.argv=['zucrow.py','--food','--annex']
with tempfile.TemporaryDirectory() as tmp:
    source=Path('tools/mockup/zucrow.py').read_text()
    # Run the P05 constructor in memory and redirect its schedules to scratch.
    source=source.split("schedule('Link-modules'")[0].replace("def write(name,head,rows):","out=Path("+repr(tmp)+")\ndef write(name,head,rows):")
    exec(compile(source,'tools/mockup/zucrow.py','exec'),globals())
from design import write,D
old=set(m.groups)
program={}
core=sorted(b['tag'] for b in zones if b['tag'].startswith('F-'))
for tag,i in zip(core,[0]*7+[1]*15+[2]*2+[3,4]):
    program[tag]=[i,3 if i==3 else 2,'Core']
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
m.scene('ZR6')
for r in inst:
    row=r[:]
    if r[1]=='T11' and program[r[0]][1]!=2:row[1]='T11x'+str(program[r[0]][1])
    m.scenes['ZR6'].append(row)
extra=[]
for bank,cx,side in [('W',-53.75,-1),('E',66.25,1)]:
    for j,y in enumerate((-25,-12.5,0,12.5,25)):
        for i,x in enumerate((-8.25,-2.75,2.75,8.25)):
            t='F-'+bank+str(j+1)+str(i+1)
            role=[5,6,5,6,5,5,6,5,6,2,5,7,5,6,5,6,5,5,6,8][4*j+i]
            if role==8 and bank=='W':role=3
            tiers=3 if role in (3,6,8) else 2
            program[t]=[role,tiers,bank]
            m.place(t,'R',cx+x,y,m.C)
            m.place(t,'T11' if tiers==2 else 'T11x3',cx+x,y,m.C)
            m.place(t,'SUPPORT',cx+x,y,0)
        for qx in (-12.75,12.75):
            m.place(bank+'-T'+str(j+1)+('L' if qx<0 else 'R'),m.node(8.50,(),'open','open'),cx+qx,y,m.F,-90)
    cuts=[-14.75,-10.50,-5.5,0,5.5,10.50,14.75]
    for j,y in enumerate((-31.25,-18.75,-6.25,6.25,18.75,31.25)):
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            x=(a+b)/2
            p=(-12.75,-8.25,-2.75,2.75,8.25,12.75)[i]
            ports=tuple((round(p-x,5),d) for d in [-1,1] if not (j==0 and d<0 or j==5 and d>0))
            def end(direction):
                if direction==side or j not in (0,2,3,5):return 'closed'
                m.place(bank+'-X'+str(j+1),'EXIT',cx+direction*16.25,y,m.F)
                return 'exit'
            node=m.node(round(b-a,5),ports,end(-1) if i==0 else None,end(1) if i==5 else None)
            m.place(bank+'-G'+str(j+1)+str(i+1),node,cx+x,y,m.F)
inst6=m.scenes['ZR6']
from collections import Counter
assert Counter(a[0]for a in program.values())==dict(enumerate([7,15,4,2,1,20,14,2,1]))
from allocation import assign
assign(program)
centers={a[0]:a[2:4]for a in inst6 if a[1]=='R'}
write('ZR6-placements','Tag,Group,X m,Y m,Z m,Yaw,Level,Roll',inst6)
parts={}
for name in sorted(set(m.groups)-old):
    entries=parts[name]=[]
    for i,(mat,b) in enumerate(m.groups[name]):
        if isinstance(b,list):entries.append([mat,*b]);continue
        v,t=b.tessellate(.5,.32);unique={};ref=[]
        for pt in v:ref.append(unique.setdefault(tuple(round(u/1000,5)for u in pt.toTuple()),len(unique)))
        entries.append([mat,[x for pt in unique for x in pt],[ref[x]for tri in t for x in tri]])
Path('website/food-campus.js').write_text('const CAMPUS11='+json.dumps(dict(scene=inst6,parts=parts,program=program,centers=centers),separators=(',',':'))+';\n')
# Browser meshing introduces a chord tolerance in OCC's cached bounding boxes.
# Discard only display triangulations. Compare bounds from analytic surfaces on both sides.
from OCP.BRepTools import BRepTools
for name in set(r[1] for r in inst6):
    for i in range(len(m.groups[name])):
        BRepTools.Clean_s(m.shape(name,i).wrapped)
check.scenes={'ZR6':inst6};check.screen()
with tempfile.TemporaryDirectory() as tmp:
    export.scenes=check.scenes;export.D=Path(tmp)
    def reg(_,h,rows):
        for r in rows:r[-1]=r[-1].replace('P01','P06')
        write('ZR6-register',','.join(h),rows)
    export.write=reg;export.export()
    with zipfile.ZipFile(Path(tmp)/'ASTRO-USA_ZR6_P01.zip')as z:
        step=z.read(z.namelist()[0])
    with zipfile.ZipFile(D/'ASTRO-USA_ZR6_P06.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
        z.writestr('ASTRO-USA_ZR6_P06.step',step)
        z.writestr('README.txt','Use instead of ZR1. One floor. Same hub datum as ZC01 P02. Three tiers for compact greens and dwarf rice and two for tall crops. Separate sealed annex envelopes need foundations, protected transfers and utilities. No construction or occupancy approval. AP214, millimetres.')
