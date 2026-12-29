"""Generate the local T11 envelope STEP from exactly the same routine used in ZR1."""
import sys,tempfile,csv,math,zipfile,hashlib
from pathlib import Path
from fit11 import tower
sys.path.insert(0,"tools/assembly")
import model as m
D=Path('primary-habitat/food')
m.begin('T11-UNIT')
tower(m.add)
top=m.cq.Assembly(name='T11')
records=[]
for i,(mat,b) in enumerate(m.groups['T11-UNIT']):
    obj=m.shape('T11-UNIT',i)
    assert obj.isValid()
    rgb=[int(m.colors[mat][j:j+2],16)/255 for j in (0,2,4)]
    top.add(obj,name=mat+'-'+str(i+1),color=m.cq.Color(*rgb))
    records.append([i+1,mat,*b])
    for _,_,*a in records[:-1]:
        assert any(abs(a[j]-b[j])+1e-8 >= (a[j+3]+b[j+3])/2 for j in range(3))
with tempfile.TemporaryDirectory() as td:
    step=Path(td)/'T11.step'
    top.export(str(step))
    sh=m.cq.importers.importStep(str(step)).val()
    bb=sh.BoundingBox()
    assert len(sh.Solids())==len(records) and [round(g,2)for g in (bb.xlen,bb.ylen,bb.zlen)]==[780,1160,2300]
    with zipfile.ZipFile(D/'ASTRO-USA_T11.zip','w',zipfile.ZIP_DEFLATED)as z:
        z.write(step,step.name)
        z.writestr('READ-ME.txt','T11 P05 / AP214 / millimetres. Vertical Z, centre of rack footprint at origin. Envelopes only. Each tier separates for access. See F-802 and T11-parts.csv for component boundaries. No fabrication release.')
    print('T11 reopened',len(records),hashlib.sha256(step.read_bytes()).hexdigest())
with (D/'T11-parts.csv').open('w',newline='',encoding='utf-8-sig')as f:
    w=csv.writer(f);w.writerow(['Index','Material key','X m','Y m','Z m','Width m','Length m','Height m']);w.writerows(records)
