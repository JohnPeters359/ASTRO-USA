"""Rebuild the complete P08 habitat and continuous crest from the P07 generators.
Run from repository root. The issued studies remain available as dated references.
"""
import sys, subprocess as sp, tempfile, shutil, json
from pathlib import Path
root=Path.cwd()
out=root/'primary-habitat/power'
def adapt(src, dst, edits):
    s=(root/'tools'/src).read_text()
    for a,b in edits:
        assert a in s,(src,a)
        s=s.replace(a,b)
    dst.write_text(s)
with tempfile.TemporaryDirectory()as t:
    t=Path(t)
    d=t/'primary-habitat/power'
    d.mkdir(parents=True)
    for folder in ['tools','primary-habitat/layout','primary-habitat/food']:
        (t/folder).symlink_to(root/folder,target_is_directory=True)
    (t/'website').mkdir()
    for file in (root/'website').glob('*.js'):
        if file.stem not in ('cad12','cover13','radial12'):
            (t/'website'/file.name).symlink_to(file)
    adapt('water/radial.py', t/'radial.py', [('abs(y)==16.75','y==16.75'),('P07','P08'),('primary-habitat/water','primary-habitat/power')])
    adapt('water/build.py', t/'build.py',[('P07','P08'),('ZR7-placements','P08-placements'),('ZR7-register','P08-register')])
    adapt('waste/cover.py', t/'cover.py',[('primary-habitat/waste','primary-habitat/power'),('P07','P08'),('Cover-openings','P08-openings'),('ZR7-Level-Cover','ZR7-P08-Level-Cover'),('ZR7_level_','ZR7_P08_level_'),('assert len(top)==len(bottom)==1','assert len(top)==len(bottom)==1 and not top[0].innerWires() and not bottom[0].innerWires()')])
    for cmd in ('build','cover'):
        sp.run([sys.executable,'-B','-u',cmd+'.py'],cwd=t,check=True)
    for name in ['cad12','radial12','cover13']:
        shutil.copyfile(t/'website'/(name+'.js'),root/'website'/(name+'.js'))
    for p in d.iterdir():
        if p.name.startswith(('P08-','ZR7-P08-','ASTRO-USA_ZR7_P08')):
            shutil.copyfile(p,out/p.name)
