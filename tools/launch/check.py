"""Verify the issued PDFs, model spaces, schedules and web data together."""
from pathlib import Path
import math,zipfile,csv,json
from collections import Counter
import fitz,ezdxf
D=Path('primary-habitat/launch')
def data(s):
    return json.loads(Path('website/launch-'+s+'.js').read_text().split(' = ',1)[1].strip().removesuffix(';'))
def rows(name):
    with (D/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.reader(f))[1:]
def near(x,y):assert math.isclose(float(x),y,abs_tol=.00001),(x,y)
def bounds(d):return [round(v,4) for v in d]
js=data('data')
pdf=fitz.open(D/'ASTRO-USA_Launch_Review.pdf')
assert len(pdf)==len(pdf.get_toc())==6
assert len(pdf[0].get_links())==5 and len(pdf[-1].get_links())==len(js['refs'])
dims=0
for i,p in enumerate(pdf):
    sheet='T-10'+str(i)
    text=p.get_text()
    assert sheet in text and 'PRELIMINARY' in text and 'P01' in text
    assert all(p.rect.contains(fitz.Rect(w[:4])) for w in p.get_text('words'))
    assert p.rect.width==2592 and p.rect.height==1728
    bars=[g for g in p.get_drawings() if abs(g['rect'].width-72)<.01 and abs(g['rect'].height-16)<.01]
    assert len(bars)==4
    if i not in (1,2,3):continue
    drawing=ezdxf.readfile(D/(sheet+'.dxf'))
    audit=drawing.audit()
    assert drawing.units==6 and not audit.errors and not audit.fixes
    m=drawing.modelspace()
    assert 'NO FABRICATION' in m.query('TEXT[layer=="REVIEW"]')[0].dxf.text
    measures=[round(q.get_measurement(),5)for q in m.query('DIMENSION')]
    dims+=len(measures)
    for target in {1:[8,17.24,6.2281,11.43,4.5,8.8],2:[3.6576,3.2,2.4384,2.55],3:[4.5,8.8,5,3.4,5.9,4.7]}[i]:
        assert target in measures,(sheet,measures,target)
    if i==2:
        assert sorted(round(c.dxf.radius*2,2)for c in m.query('CIRCLE'))==[4.06,4.06,4.3,4.3,4.46,4.7]
    if i==1:
        packs=m.query('LWPOLYLINE[layer=="PACK"]')
        assert len(packs)==2
        for q in packs:
            xs,ys=zip(*q.get_points('xy'))
            assert bounds((max(xs)-min(xs),min(ys),max(ys)))==[4.5,.4,9.2]
        # Verify the printed scale of the editable package, in points.
        points=72/(.0254*50)
        assert len([g for g in p.get_drawings() if abs(g['rect'].width-points*4.5)<.02 and abs(g['rect'].height-points*8.8)<.02])==2
variants=rows('Transport-register')
assert len(variants)==len(set(tuple(r[:2]) for r in variants))==58
assert Counter(r[0]for r in variants)==dict(pilot=19,expanded=39)
assert [r[:5] for r in variants]==js['tags']
assert sum(r[1].startswith('V-')for r in variants)==0
for r in variants:
    k=r[4];data0=js['baseline'][k];assert r[-1].startswith('OPEN')
    for i,key in enumerate(['d','length','top','ss','ng','m','ngMass','fh','ngTLI','lo','hi'],7):near(r[i],data0[key])
assert len(rows('Clearance-study'))==12
for r in rows('Clearance-study'):
    d,w,h,t,diag,inner,gap,pitch=map(float,r[:-1])
    near(diag,math.hypot(w,h));near(gap,500*(d-t*.002-math.hypot(w,h)));near(pitch,4.8-d)
for p in rows('Package-options'):
    if p[0]in ('W','E','S'):assert all(field=='' for field in p[14:21])
    else:near(p[15],float(p[14])*1.1)
assert all(r[-2]=='OPEN' for r in rows('Handover-checks'))
for name,size in data('files'):
    assert Path(name).stat().st_size==size
    assert Path(name).stem in Path('website/main.js').read_text()
with zipfile.ZipFile(D/'ASTRO-USA_Launch_Review.zip') as archive:
    assert archive.testzip() is None
    assert sorted(archive.namelist())==sorted(p.name for p in D.iterdir() if p.suffix!='.zip')
    for path in archive.namelist():assert archive.read(path)==(D/path).read_bytes()
print('Launch study verified. 6 sheets, 3 CAD files,',dims,'dimensions,',len(variants),'positions, calculations, references and archive.')
