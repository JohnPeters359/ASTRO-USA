"""Create a deterministic review ZIP and register Stage 25 site downloads."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json,csv,io
p=Path('primary-habitat/operating')
data=json.loads((p/'Operating-cases.json').read_text())
op=json.loads(Path('website/operating-data.js').read_text().split('=',1)[1].strip()[:-1])
def table(records):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=list(records[0]))
    w.writeheader()
    for r in records:
        w.writerow({k:round(n,8)if isinstance(n,float)else json.dumps(n)if isinstance(n,(dict,list))else n for k,n in r.items()})
    return out.getvalue().encode('utf-8-sig')
def add(key,content):
    i=ZipInfo(key,(2027,1,1,12,0,0));i.compress_type=ZIP_DEFLATED
    z.writestr(i,content)
sources=['operations/Staffing','water/Full-crops','reinforce/Brush-cycle','battery/Bank-options','worklists/03_Cost_Requests','mission/Control_equipment','mission/Field_equipment','controls/Instrumentation-BOM']
inputs=[]
for key,x in op['power'].items():
    depth,days,runs,watch,dim=map(int,key.split('/'))
    inputs.append(dict(cover_in=depth,mission_days=days,runs=runs,always=watch,dim=dim,**dict(zip(op['columns'],x))))
resources=[]
for key,x in op['resources'].items():
    depth,days=map(int,key.split('/'))
    resources.append(dict(cover_in=depth,mission_days=days,**x))
with ZipFile(p/'Stage25-Review.zip','w')as z:
    for n in ['ASTRO-USA_Operating25.pdf','Operating-cases.json']:add(n,(p/n).read_bytes())
    for c in data['cases']:
        for n in ['lines','assets','years','groups']:
            add(f"O25-{c['depth']}in-{n}.csv",table(c[n]))
    add('Energy.csv',table(inputs))
    add('Mission-resources.csv',table(resources))
    add('12in-scenarios.csv',table(data['sets']))
    add('Sources.csv',table([dict(topic=k,url=l,application=n)for k,l,n in data['sources']]))
    add('README.md',Path('tools/operating/README.md').read_bytes())
    for name in sources:
        rel='primary-habitat/'+name+'.csv';add(rel,Path(rel).read_bytes())
    for rel in ['tools/operating/build.py','tools/operating/calculate.cjs','website/capital-model.js','website/capital-data.js','website/operating-data.js','website/operating-model.js']:
        add(rel,Path(rel).read_bytes())
with ZipFile(p/'Stage25-Review.zip') as z:
    assert not z.testzip()
    assert len(z.namelist())==len(set(z.namelist()))
    def read(name):return list(csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig'))))
    assert len(read('Energy.csv'))==468 and len(read('Mission-resources.csv'))==9
    for c in data['cases']:
        lines=read(f"O25-{c['depth']}in-lines.csv")
        assert len(lines)==55
        for k in ['paid','student']:
            assert abs(sum(float(a[k])for a in lines)-c[k])<.001
        assert len(read(f"O25-{c['depth']}in-assets.csv"))==22
        assert len(read(f"O25-{c['depth']}in-years.csv"))==30
files=[[str(v),v.stat().st_size]for v in sorted(p.iterdir())if v.suffix in ('.pdf','.zip','.json')]
Path('website/operating-files.js').write_text('const OPERATING_FILES='+json.dumps(files)+';\n')
print(files)
