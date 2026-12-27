"""Run from repository root. Check the issued files, not just intermediate values."""
from pathlib import Path
import math, json, csv, zipfile, hashlib
import fitz,ezdxf
root=Path('primary-habitat/site/drawings')
pdf=fitz.open(root/'ASTRO-USA_Site_Review.pdf')
def csvread(name):
    with (root/(name+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def near(a,b,tol=.0001):assert abs(a-b)<tol,(a,b)
def web(name):return json.loads(Path('website/site-'+name+'.js').read_text().split(' = ',1)[1].strip().strip(';'))
d=web('geometry')
assert d==json.loads((root/'geometry.json').read_text())
assert len(pdf)==14 and len(pdf.get_toc())==14
assert len(pdf[-1].get_links())==5
sheets=csvread('Drawing-register')[:14]
geometry={}
dims=0
for page,row in zip(pdf,sheets):
    tag=row['Sheet']
    t=page.get_text()
    assert tag in t and 'NOT FOR CONSTRUCTION' in t and 'P02' in t
    assert all(page.rect.contains(fitz.Rect(w[:4]))for w in page.get_text('words'))
    assert page.rect.width==2592 and page.rect.height==1728
    if tag.startswith('G-'):continue
    assert 'Bar = 4 in' in t
    # Four one-inch bar segments at full size.
    boxes=[g['rect']for g in page.get_drawings() if abs(g['rect'].width-72)<.01 and abs(g['rect'].height-11)<.01]
    assert len(boxes)==4 and max(b.x1 for b in boxes)-min(b.x0 for b in boxes)==288
    doc=ezdxf.readfile(root/(tag+'.dxf'))
    a=doc.audit();assert not a.errors and not a.fixes
    assert doc.units==2 and doc.dxfversion=='AC1027'
    m=doc.modelspace()
    assert any('NOT FOR CONSTRUCTION' in v.dxf.text for v in m.query('TEXT[layer=="G-HOLD"]'))
    geometry[tag]=[[(round(x*.3048,4),round(y*.3048,4)) for x,y in e.get_points('xy')]for e in m.query('LWPOLYLINE') if e.closed]
    assert len(m.query('DIMENSION'))>0
    for dim in m.query('DIMENSION'):
        mt=[e.plain_text() for e in dim.virtual_entities() if e.dxftype()=='MTEXT']
        assert len(mt)==1 and mt[0].endswith("'")
        near(float(mt[0][:-1]),dim.get_measurement(),.0051)
        assert mt[0] in t,(tag,mt)
        dims+=1
def inside(b,tag):
    x,y,w,h=b
    v=[(round(i,4),round(j,4))for i,j in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]]
    assert v in geometry[tag],(tag,v)
for k,tag,used in [('pilot','C-102',1678.83),('expanded','C-103',2676.31)]:
    case=d['cases'][k]
    near(case['occupied'],used)
    near(sum(b['box'][2]*b['box'][3]for b in case['blocks']),used)
    assert not any(b['id']=='M'for b in case['blocks'])
    for b in case['blocks']+case['modules']:inside(b['box'],tag)
    assert case['pads']==math.ceil((case['lights']*.52-9.576)/30.4)
    assert sum(q['upper']for q in case['modules'])==6
for k,tag,ac,used in [('tract','C-106',23.46,51754),('zucrow','C-108',28.27,68434)]:
    site=d[k];near(site['area'],ac*d['acre'])
    near(site['occupied'],used);near(site['left'],site['area']-used)
    near(sum(g['box'][2]*g['box'][3] for g in site['blocks'] if g['id'] not in ['PV1','H','T']),used)
    for g in site['blocks']:
        inside(g['box'],tag)
        if g['id']in ['RV','Y','L']:inside(g['box'],'C-109')
        if g['id']=='MC':assert g['box'][2]*g['box'][3]==48
    blocks={g['id']:g['box']for g in site['blocks']}
    main,mc=blocks['D'],blocks['MC']
    assert mc[2:]==[8,6]
    assert mc[0]+8<main[0] or mc[0]>main[0]+main[2] or mc[1]+6<main[1] or mc[1]>main[1]+main[3]
    if k=='zucrow':
        yard,solar,rv=blocks['Y'],blocks['PV2'],blocks['RV']
        inside(mc,'C-109')
        assert yard[2:]==[50,60] and yard[0]==solar[0] and yard[1]-sum(solar[1::2])==12
        assert mc[0]-sum(yard[::2])==14
        assert yard[1]<=mc[1]<mc[1]+mc[3]<=yard[1]+yard[3]
        near(rv[2]*rv[3]/9600-1,.375)
near(sum(float(r['Quantity']) for r in csvread('Mission-Control')[2:5]),48)
assert all(v['Status']=='OPEN' for v in csvread('Field-verification'))
assert len(geometry)==12
for path,n in web('files'):
    assert Path(path).stat().st_size==n
    assert Path(path).stem in Path('website/main.js').read_text(),path
with zipfile.ZipFile(root/'ASTRO-USA_Site_Review.zip')as z:
    assert z.testzip()is None
    names={p.name for p in root.iterdir()if p.suffix!='.zip'}
    assert set(z.namelist())==names|{'SHA256SUMS'}
    for l in z.read('SHA256SUMS').decode().splitlines():
        h,f=l.split('  ')
        assert z.read(f)==(root/f).read_bytes()
        assert hashlib.sha256(z.read(f)).hexdigest()==h
print(f'{len(pdf)} sheets, {len(geometry)} DXFs, {dims} native dimensions, 4 site cases, plot scales, registers, web manifest and ZIP verified.')
