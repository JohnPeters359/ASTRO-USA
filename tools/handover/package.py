"""Pack the Zucrow coordination set. Preserve the public archives as separate downloads."""
from pathlib import Path
import json, io, csv, hashlib
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
P=Path("primary-habitat")
out=P/'handover'
base="https://astro-usa-purdue-search.resilientgull10.chatgpt.site/primary-habitat/"
records={p.name:p.read_bytes() for p in sorted(out.iterdir()) if p.suffix in ('.csv','.pdf','.dxf')}
records['README.md']=Path('tools/handover/README.md').read_bytes()
def rows(name):
    return list(csv.DictReader(io.StringIO(records[name+'.csv'].decode('utf-8-sig'))))
for k,n in [('Evidence-register',24),('Open-materials',31),('Room-match',82),('Sweep-margins',412),
            ('Winter-days',540),('STEP-register',10),('Drawing-index',3),('Ramp-conflicts',2)]:
    assert len(rows(k))==n
assert all(r['status']=='Open' for r in rows('Evidence-register'))
assert {k for k in records if k.endswith('.dxf')}=={r['file']for r in rows('Drawing-index')}
for src in ('solar/ZC01-P05-use','solar/ZC01-P05-boundary','solar/EVA-profile','solar/EVA-interfaces',
    'operations/Discharge-review','air/Earth-risers','materials/Room-index','flow/Assembly-FEA',
    'flow/Assembly-CFD','reinforce/Top-force','integration/Nutrient-screen'):
    records['basis/'+src+'.csv']=(P/(src+'.csv')).read_bytes()
csvtext=io.StringIO()
w=csv.writer(csvtext)
w.writerow(['Case','Role','Archive URL','Extract member','Member SHA256'])
for r in rows('STEP-register'):
    with ZipFile(P/r['Archive']) as z:
        assert hashlib.sha256(z.read(r['Member'])).hexdigest()==r['SHA256']
    w.writerow([r['Case'],r['Role'],base+r['Archive'],r['Member'],r['SHA256']])
records['CAD-downloads.csv']=csvtext.getvalue().encode('utf-8-sig')
records['SHA256SUMS']=''.join(hashlib.sha256(records[k]).hexdigest()+'  '+k+'\n' for k in sorted(records)).encode()
name=out/'Stage27-Review.zip'
with ZipFile(name,'w') as z:
    for k in sorted(records):
        info=ZipInfo(k,(2027,1,1,12,0,0))
        info.external_attr=0o100644<<16
        z.writestr(info,records[k],compress_type=ZIP_DEFLATED,compresslevel=9)
with ZipFile(name) as z:
    assert z.testzip() is None and all(z.read(k)==v for k,v in records.items())
files=[[str(v),v.stat().st_size] for v in sorted(out.iterdir()) if v.suffix in ('.pdf','.zip','.dxf','.csv')]
Path('website/handover-files.js').write_text('const HANDOVER_FILES='+json.dumps(files)+';\n')
print(len(records),'verified ZIP members,',name.stat().st_size,'bytes,',len(files),'individual downloads')
