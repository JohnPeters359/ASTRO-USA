"""Generate P11 at unchanged P09 placement interfaces."""
from pathlib import Path
import subprocess,sys,shutil,tempfile
root=Path.cwd()
with tempfile.TemporaryDirectory()as d:
    t=Path(d);out=t/'primary-habitat/reinforce';out.mkdir(parents=True)
    for name in ('tools','primary-habitat/layout','primary-habitat/food'):
        (t/name).symlink_to(root/name,target_is_directory=True)
    (t/'website').mkdir()
    for file in (root/'website').glob('*.js'):
        if file.stem not in ('cad12','radial12'):(t/'website'/file.name).symlink_to(file)
    r=Path('tools/water/radial.py').read_text().replace('abs(y)==16.75','y==16.75').replace('P07','P11').replace('primary-habitat/water','primary-habitat/reinforce')
    r=r.replace('def path(start',"""p=(0,42.86)
# Split the lock centre line where the side portal branches.
G[0,38.75].pop((0,44.24));G[0,44.24].pop((0,38.75))
links.remove([0,38.75,0,44.24])
edge((0,38.75),p);edge(p,(0,44.24))
edge(p,(4.05,42.86));edge((4.05,42.86),(4.05,52.5));edge((4.05,52.5),(32.65,52.5))
def path(start""")
    (t/'radial.py').write_text(r)
    b=Path('tools/water/build.py').read_text().replace('P07','P11').replace('ZR7-placements','P11-placements').replace('ZR7-register','P11-register')
    b=b.replace("inst=m.scenes['ZR7']","sys.path.insert(0,'tools/solar')\nfrom port import install\ninstall(m)\nsys.path.insert(0,'tools/structure')\nfrom lock import revise\nrevise(m,D)\nsys.path.insert(0,'tools/reinforce')\nfrom plates import change\nchange(m,D)\nfrom upgrade import upgrade\nupgrade(m,D)\ninst=m.scenes['ZR7']")
    b=b.replace('ZC01 P03','ZC01 P05').replace('rover sleeve and apron','rover sleeve and apron, east EVA door sharing the existing outer lock and a three-run ramp to grade. Full divider, split services and external port frame envelope. P11 has 80 mm skin plus 40 mm radial rings on rooms, hub and lock, plus 170 mm end plates and a 170 mm lock divider. Assumed integral connection. Port courses are interrupted at doors. Covers and PV loads require independent verification')
    (t/'build.py').write_text(b)
    subprocess.run([sys.executable,'-B','-u','build.py'],cwd=t,check=True)
    for k in ['cad12']:shutil.copyfile(t/'website'/(k+'.js'),root/'website'/(k+'.js'))
    for file in out.glob('*'):
        if file.name in ('P11-register.csv','P11-closures.csv','P11-air.csv','P11-masses.csv','P11-rings.csv','P11-Sections.zip','ASTRO-USA_ZR7_P11.zip','Airlock-P11.zip'):
            shutil.copyfile(file,root/'primary-habitat/reinforce'/file.name)
        elif file.name=='P11-placements.csv':
            assert file.read_bytes()==(root/'primary-habitat/solar/P09-placements.csv').read_bytes()
