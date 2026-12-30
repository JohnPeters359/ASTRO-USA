"""Derive P09 from the same released generators, substituting only the closed pockets and EVA branch."""
from pathlib import Path
import subprocess,sys,shutil,tempfile
root=Path.cwd()
with tempfile.TemporaryDirectory()as d:
    t=Path(d);out=t/'primary-habitat/solar';out.mkdir(parents=True)
    for name in ('tools','primary-habitat/layout','primary-habitat/food'):
        (t/name).symlink_to(root/name,target_is_directory=True)
    (t/'website').mkdir()
    for file in (root/'website').glob('*.js'):
        if file.stem not in ('cad12','radial12'):(t/'website'/file.name).symlink_to(file)
    r=Path('tools/water/radial.py').read_text().replace('abs(y)==16.75','y==16.75').replace('P07','P09').replace('primary-habitat/water','primary-habitat/solar')
    r=r.replace('def path(start',"""p=(0,42.86)
# Split the lock centre line where the side portal branches.
G[0,38.75].pop((0,44.24));G[0,44.24].pop((0,38.75))
links.remove([0,38.75,0,44.24])
edge((0,38.75),p);edge(p,(0,44.24))
edge(p,(4.05,42.86));edge((4.05,42.86),(4.05,52.5));edge((4.05,52.5),(32.65,52.5))
def path(start""")
    (t/'radial.py').write_text(r)
    b=Path('tools/water/build.py').read_text().replace('P07','P09').replace('ZR7-placements','P09-placements').replace('ZR7-register','P09-register')
    b=b.replace("inst=m.scenes['ZR7']","sys.path.insert(0,'tools/solar')\nfrom port import install\ninstall(m)\ninst=m.scenes['ZR7']")
    b=b.replace('ZC01 P03','ZC01 P05').replace('rover sleeve and apron','rover sleeve and apron, east EVA door sharing the existing outer lock and a three-run ramp to grade')
    (t/'build.py').write_text(b)
    subprocess.run([sys.executable,'-B','-u','build.py'],cwd=t,check=True)
    for k in ['cad12','radial12']:shutil.copyfile(t/'website'/(k+'.js'),root/'website'/(k+'.js'))
    for file in out.glob('*'):
        if file.name.startswith(('P09-','ASTRO-USA_ZR7_P09')):shutil.copyfile(file,root/'primary-habitat/solar'/file.name)
