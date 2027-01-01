"""Package public design review and verify the issued schedule references."""
from takeoff import *
import hashlib
# Keep the accompanying text at the same revision without altering the STEP export.
def align_note():
    p=D/'ASTRO-USA_ZR7_M23.zip'
    with zipfile.ZipFile(p)as z:
        note=z.read('README.txt')
        if b'Insert with ZC01 P05'not in note:return
        items=[(k,z.read(k))for k in z.namelist()]
    with zipfile.ZipFile(p,'w')as z:
        for k,v in items:
            add(z,k,v.replace(b'Insert with ZC01 P05',b'Insert with ZC01 M23') if k=='README.txt'else v)
align_note()
for prefix,reg,key in [('ASTRO-USA_ZR7_M23','M23-register','STEP SHA256'),('ASTRO-USA_ZC01_M23','ZC01-M23-register','SHA256'),('Mission-Control-M23','','')]:
    with zipfile.ZipFile(D/(prefix+'.zip'))as z:
        assert z.testzip() is None
        h=hashlib.sha256(z.read(prefix+'.step')).hexdigest()
        if key:assert h==rows('materials/'+reg)[0][key]
        else:assert h in z.read('Datum.txt').decode() and z.read('Control-building.csv')==(D/'Control-building.csv').read_bytes()
bill=idx('materials/Materials','Line');basis=Counter(v['Basis'] for v in bill.values())
assert basis==dict(Allowance=215,Counted=97,Reference=98,Option=2,Open=31)
watch=idx('materials/Watch-mounts','ID')
assert set(watch)==set(idx('operations/Watch-register','ID'))and set(v['Line'] for v in watch.values()).issubset(bill)
for k,n in Counter(v['Line']for v in watch.values()).items():assert n==float(bill[k]['Quantity'])
assert Counter(t['M23 fit plane']for t in rows('materials/Terminal-check'))=={'Clear plane':592,'Outside room check':32}
assert {q['Station']for q in rows('materials/Portal-cameras')}.isdisjoint({'U-A3','U-A4','U-A6','U-B5','C-A3','C-A5','CQ-03'})
assert len({r['Room']for r in rows('materials/Room-index')})==82
with zipfile.ZipFile(D/'Stage23-Review.zip','w') as z:
    for f in sorted(D.iterdir()):
        if f.suffix in ['.csv','.dxf','.pdf','.png']or f.name=='Mission-Control-M23.zip':add(z,f.name,f.read_bytes())
    add(z,'Read-me.md',Path('tools/materials/README.md').read_bytes())
    add(z,'CAD-links.txt',('\n'.join('https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'+str(k)for k in sorted(D.glob('*.zip'))if not k.name.startswith('Stage'))+'\n').encode())
    for src in sorted(set(i['Source'] for i in bill.values())):
        if not src.startswith('materials/'):
            add(z,'Sources/'+src+'.csv',(P/(src+'.csv')).read_bytes())
with zipfile.ZipFile(D/'Stage23-Review.zip')as z:assert z.testzip()is None
js('materials-files','MATERIAL_FILES',[[str(f),f.stat().st_size]for f in sorted(D.iterdir())])
print('Verified all source references, watch IDs, STEP digests and archives.',len(bill),'lines')
