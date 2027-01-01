"""Build a deterministic packet with engineering inputs, rates and per-depth output."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,subprocess,csv,io
p=Path('primary-habitat/capital')
data=json.loads((p/'Capital-basis.json').read_text())
script="""const D=JSON.parse(require('fs').readFileSync('primary-habitat/capital/Capital-basis.json','utf8'));console.log(JSON.stringify(CapitalModel.run(D)))"""
cases=json.loads(subprocess.check_output(['node','-e',Path('website/capital-model.js').read_text()+script]))
def make(lines):
    f=io.StringIO()
    cols=['id','bom','quote','group','name','scope','n','unit','rate','purchases','tradeH','tradeCost','proH','proCost','prepH','prepCost','direct','risk','reserve','uplift','gross','eligible','donatedH','credit','mentorH','mentor','saved','source','note']
    out=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore')
    out.writeheader()
    for line in lines:out.writerow({k:round(n,8) if isinstance(n,float) else n for k,n in line.items()})
    return f.getvalue().encode('utf-8-sig')
def add(key,content):
    i=ZipInfo(key,(2026,12,31,12,0,0));i.compress_type=ZIP_DEFLATED
    z.writestr(i,content)
origins=['materials/Materials','materials/Cap-volume','reinforce/P11-masses','reinforce/P11-closures','reinforce/Top-force','solar/P09-passages','solar/ZC01-P05-use','battery/Bank-options','battery/Protection','thermal/Thermal-cases','thermal/Envelope','farm/Farm-sources','water/Full-partial-cost','controls/Instrumentation-BOM','controls/Evidence','worklists/03_Cost_Requests']
with ZipFile(p/'Stage24-Review.zip','w') as z:
    for n in ['ASTRO-USA_Capital24.pdf','Capital-basis.json','Capital-cases.json']:add(n,(p/n).read_bytes())
    for s in cases:add('C24-'+str(s['depth'])+'in-lines.csv',make(s['lines']))
    for name in origins:
        path='primary-habitat/'+name+'.csv';add(path,Path(path).read_bytes())
    add('README.md',Path('tools/capital/README.md').read_bytes())
    add('capital-model.js',Path('website/capital-model.js').read_bytes())
with ZipFile(p/'Stage24-Review.zip') as z:
    assert z.testzip() is None
    for s in cases:
        r=list(csv.DictReader(io.StringIO(z.read('C24-'+str(s['depth'])+'in-lines.csv').decode('utf-8-sig'))))
        assert abs(sum(float(k['gross'])-float(k['saved']) for k in r)-s['student'])<.01
files=[[str(f),f.stat().st_size] for f in sorted(p.glob('*')) if f.is_file()]
Path('website/capital-files.js').write_text('const CAPITAL_FILES='+json.dumps(files)+';\n')
print(files)
