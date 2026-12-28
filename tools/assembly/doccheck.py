"""Audit delivered drawings, module counts and compressed neutral files without rebuilding."""
from pathlib import Path
import csv, hashlib, zipfile
import fitz, ezdxf

root = Path('primary-habitat/assembly')
def rows(name):
    with (root / (name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
with fitz.open(root / 'ASTRO-USA_Assembly_Review.pdf') as doc:
    assert len(doc)==len(doc.get_toc())==13
    for i,p in enumerate(doc):
        assert doc.get_toc()[i][1].startswith(f'B-{300+i}')
        for x,y,r,b,*_ in p.get_text('words'):
            assert 30<x<r<2562 and 30<y<b<1698,(i,x,y,r,b)
            assert not (y<194 and b>194 or y<1564 and b>1564),(i,x,y,r,b)
plans=list(root.glob('*.dxf'))
assert len(plans)==9
for path in plans:
    d=ezdxf.readfile(path)
    assert d.units==6 and not d.audit().has_errors,path
    assert len(d.modelspace().query('DIMENSION'))>0,path
with zipfile.ZipFile(root/'Assembly-drawings.zip') as z:
    files=plans+list(root.glob('*.csv'))
    assert sorted(z.namelist())==sorted(p.name for p in files)
    for p in files:
        assert p.read_bytes()==z.read(p.name)
reg=rows('Assembly-register')
assert {r['Model']:int(r['Solids'])for r in reg}==dict(LR1=5699,LR2=7122,PACK=110,DEPLOY=116)
for r in reg+[{'Archive':'ASTRO-USA_ZC01_P01.zip'}]:
    with zipfile.ZipFile(root/r['Archive']) as z:
        assert z.testzip() is None
        step,=[n for n in z.namelist() if n.endswith('.step')]
        data=z.read(step)
        assert data.startswith(b'ISO-10303-21;') and data.rstrip().endswith(b'END-ISO-10303-21;')
        if 'STEP SHA256' in r:
            assert hashlib.sha256(data).hexdigest()==r['STEP SHA256']
for key,n,a in [('LR1',161,259.14),('LR2',133,213.24)]:
    objects=[r for r in rows('Link-furnishings')if r['Model']==key]
    wet=[r for r in objects if r['Use']=='farm']
    assert len(wet)==n and len(objects)==n+135
    assert all(int(r['Level'])==1 for r in wet)
    assert abs(sum(float(r['Nominal shelf m2']) for r in wet)-a)<1e-5
assert sum(float(r['Area m2']) for r in rows('ZC01-use') if r['Accounting']=='Top level')==68434
print('Assembly package OK. 13 sheets, 9 DXFs, 5 STEP archives, shelf counts and site area.')
