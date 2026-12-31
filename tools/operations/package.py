from register import *
bundle=D/'Stage22-Review.zip'
with zipfile.ZipFile(bundle,'w')as z:
    for p in sorted(D.iterdir()):
        if p.is_file() and p!=bundle:add(z,p.name,p.read_bytes())
    add(z,'Methods.md',Path('tools/operations/README.md').read_bytes())
with zipfile.ZipFile(bundle)as z:assert z.testzip()==None
js('ops-files','OPS_FILES',[[str(p),p.stat().st_size]for p in sorted(D.iterdir())if p.is_file()])
