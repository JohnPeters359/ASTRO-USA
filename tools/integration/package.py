from run import *
review=D/'Stage21-Review.zip'
with zipfile.ZipFile(review,'w') as z:
    for f in sorted(D.iterdir()):
        if f!=review:add(z,f.name,f.read_bytes())
    add(z,'Methods.md',Path('tools/integration/README.md').read_bytes())
files=[[str(f),f.stat().st_size]for f in sorted(D.iterdir())]
Path('website/sim-files.js').write_text('const SIM_FILES='+json.dumps(files,separators=(',',':'))+';\n')
