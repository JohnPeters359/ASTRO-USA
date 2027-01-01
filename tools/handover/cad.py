"""Read every active STEP with Open Cascade. Retain original origins and units."""
from pathlib import Path
from zipfile import ZipFile
import csv, hashlib, tempfile, gc, math
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_FACE
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
root=Path('primary-habitat')
def rows(name):
    return list(csv.DictReader((root/(name+'.csv')).open(encoding='utf-8-sig')))
def inspect(path):
    rdr=STEPControl_Reader()
    assert rdr.ReadFile(str(path))==IFSelect_RetDone and rdr.TransferRoots()>0
    shp=rdr.OneShape()
    bbox=Bnd_Box()
    BRepBndLib.AddOptimal_s(shp,bbox,False,False)
    xyz=[round(v/1000,6) for v in bbox.Get()]
    solids=TopExp_Explorer(shp,TopAbs_SOLID)
    count=0
    while solids.More():
        count+=1
        solids.Next()
    faces=TopExp_Explorer(shp,TopAbs_FACE)
    fc=0
    while faces.More():
        fc+=1
        faces.Next()
    assert fc>0 and (count>0 or "level" in path.name)
    return count,fc,xyz
expected={a['STEP']:a for a in rows('reinforce/Brush-STEP')}
expected.update({a['Name']:a for a in rows('solar/Overlay-register')})
h=rows('materials/M23-register')[0]
expected['ASTRO-USA_ZR7_M23.step']={'Solids':h['Solids'],'SHA256':h['STEP SHA256']}
expected['ASTRO-USA_ZC01_M23.step']=rows('materials/ZC01-M23-register')[0]
archives=[
 ('materials/ASTRO-USA_ZR7_M23','Habitat'),('materials/ASTRO-USA_ZC01_M23','Site with ground PV and control building'),
 ('reinforce/P11-Brush','Sweep drives'),('power/ZR7-P08-Level-Cover','Level cover'),
 ('solar/ZR7-Solar-Overlays','Upper array'),('materials/Mission-Control-M23','Separate control detail')]
out=[]
for arc,desc in archives:
    with ZipFile(root/(arc+'.zip')) as z:
        for n in z.namelist():
            if not n.lower().endswith('.step') or n.startswith('OneTable'):continue
            kind='Detail' if 'Mission-Control' in n else '12' if '12' in n else '36' if '36' in n or '3ft' in n else 'All'
            buf=z.read(n)
            digest=hashlib.sha256(buf).hexdigest()
            with tempfile.TemporaryDirectory() as td:
                f=Path(td)/Path(n).name
                f.write_bytes(buf)
                count,fc,bb=inspect(f)
                gc.collect()
            if n in expected:
                assert digest==expected[n]['SHA256'] and count==int(expected[n]['Solids']),n
            shift=[147,-46,0] if kind=='Detail' else [0,0,0]
            out.append([kind,desc,arc+'.zip',n,count,fc,*bb,*shift,digest])
            print(n,count,fc,bb,flush=True)
with (root/'handover/STEP-register.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp)
    w.writerow('Case,Role,Archive,Member,Solids,Faces,Min X,Min Y,Min Z,Max X,Max Y,Max Z,Offset X,Offset Y,Offset Z,SHA256'.split(','))
    w.writerows(out)
