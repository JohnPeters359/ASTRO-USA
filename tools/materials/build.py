"""Run the issued P11 generator in isolation and install the fit-out before solid checks and export."""
from pathlib import Path
src=Path('tools/reinforce/habitat.py').read_text()
src=src[:src.index('    for k in [\'cad12\']')]
src=src.replace("    (t/'build.py').write_text(b)",'''    (t/'primary-habitat/operations').symlink_to(root/'primary-habitat/operations',target_is_directory=True)
    b=b.replace("inst=m.scenes['ZR7']", "sys.path.insert(0,'tools/materials')\\nfrom fit import install as outfit\\noutfit(m,D)\\ninst=m.scenes['ZR7']")
    b=b.replace('ASTRO-USA_ZR7_P11.step','ASTRO-USA_ZR7_M23.step').replace('ZR7 P11. AP214','ZR7 M23 on P11. The P11 pressure structure is retained. New furniture and equipment are unqualified space reservations. Do not stack this assembly over P11. AP214')
    (t/'build.py').write_text(b)''')
src+="""
    target=root/'primary-habitat/materials'
    for name in ('P11-placements.csv','P11-register.csv','Service-bays.csv','Portal-cameras.csv','ASTRO-USA_ZR7_P11.zip'):
        fname=name.replace('P11','M23')
        if name=='P11-register.csv':(target/fname).write_text((out/name).read_text().replace('P11.zip','M23.zip'))
        else:shutil.copyfile(out/name,target/fname)
    (root/'website/fit23.js').write_text('const FIT23='+(out/'fit.json').read_text()+';\\n')
"""
exec(compile(src,'<P11 materials build>','exec'))
