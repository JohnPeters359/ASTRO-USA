"""Rebuild the P05 parcel at the same transform and replace its Mission Control placeholders."""
from pathlib import Path
import sys,subprocess,tempfile,json,shutil,csv,math
sys.path.insert(0,'tools/solar')
from plan import rows17
root=Path.cwd();D=root/'primary-habitat/materials'
def facility():
    boxes=[]
    def add(what,key,x,y,z,w,d,h):
        boxes.append([what,key,x,y,z,w,d,h])
    add('Slab','mc',0,0,-.1,8,6,.13)
    add('Roof','roofmc',-.3,-.3,3.2,8.6,6.6,.28)
    add('East wall','mc',7.86,0,.03,.14,6,3.17)
    for y in [0,5]:add('West pier','mc',0,y,.03,.14,1,3.17)
    add('Sill wall','mc',0,1,.03,.14,4,.97)
    add('West lintel','mc',0,1,2.38,.14,4,.82)
    for y in (1,3):
        add('West window','glass',.02,y,1,.10,1.96,1.38)
        add('West frame','metal',0,y+1.96,1,.14,.04,1.38)
    add('North wall','mc',.14,5.86,.03,7.72,.14,3.17)
    for x,w in [(.14,.86),(2.30,5.56)]:add('Entry wall','mc',x,0,.03,w,.14,3.17)
    add('Lintel','mc',1,0,2.33,1.3,.14,.87)
    add('Entrance','glass',1,.02,.03,1.3,.08,2.3)
    # 2.6 m gross service strip on east side, clear opening each side of center partition.
    for y,d in [(.14,.62),(1.86,2.17),(5.13,.73)]:add('Amenity wall','mc',5.3,y,.03,.10,d,3.17)
    for y in [.76,4.03]:
        add('Divider header','mc',5.3,y,2.23,.10,1.10,.97)
        add('Privacy leaf','wood',5.33,y,.03,.04,1.10,2.2)
    add('Divider','mc',5.4,2.95,.03,2.46,.10,3.17)
    for y in [.76,4.03]:
        for x in [5.265,5.37]:add('Handle','brass',x,y+.81,1.04,.065,.16,.035)
    add('Restroom WC','mc',7.1,2.04,.03,.51,.75,.47)
    add('Restroom basin','wash',7.16,.29,.03,.60,.81,.84)
    add('Break counter','wood',7.16,3.24,.03,.61,2.42,.9)
    add('Break sink','wash',7.21,4.95,.93,.51,.54,.07)
    add('Chiller','glass',6,5.18,.03,.78,.63,.82)
    add('Break seat','metal',5.73,3.21,.03,.55,.54,.46)
    add('Shared wall','ink',1.08,5.70,.91,3.42,.15,1.91)
    for x in [1.125,2.81]:
        for z in [.955,1.895]:
            add('Video tile','slate',x,5.665,z,1.645,.035,.88)
            add('Status stripe','mint',x+.05,5.653,z+.735,1.54,.012,.036)
            for j in range(4):add('Telemetry','blue' if j<3 else 'brass',x+.05,5.653,z+.13+.13*j,.22+.16*((j+int(4*x)+int(3*z))%6),.012,.042)
    for x in [.98,3.65,6.52]:
        for y in [1.1,4.05]:add('Ceiling light','lamp',x,y,3.13,.27,1.32,.07)
    add('Floor band','blue',1.01,.1,.03,1.28,.075,.004)
    for x in [.82,2.91]:
        add('Console','wood',x,3.58,.69,1.78,.86,.075)
        for t in [.06,1.62]:add('Console frame','metal',x+t,3.62,.03,.095,.77,.66)
        add('Computer','ink',x+.17,3.77,.03,.24,.52,.45)
        add('Keyboard','ink',x+.48,3.68,.765,.62,.2,.026)
        add('Radio console','slate',x+1.34,3.75,.765,.31,.21,.11)
        for dx in [.12,.93]:
            add('Display stand','metal',x+dx+.31,4.18,.765,.11,.10,.09)
            add('Desk screen','ink',x+dx,4.18,.855,.72,.10,.44)
            add('Screen glass','blue',x+dx+.023,4.165,.88,.674,.015,.385)
            for j in range(3):add('Data strip','mint',x+dx+.06,4.16,.93+j*.106,.20+j*.136,.005,.022)
        add('Task chair','slate',x+.57,2.73,.46,.64,.65,.09)
        add('Chair post','metal',x+.835,2.99,.11,.11,.11,.35)
        add('Chair base','ink',x+.59,2.77,.03,.60,.54,.08)
        add('Back support','glass',x+.57,2.73,.55,.64,.11,.51)
    add('IT cabinet','metal',4.35,.30,.03,.78,.8,2.07)
    add('Backup supply','metal',3.33,.30,.03,.8,.8,1.14)
    for j in range(9):
        add('Cabinet front','ink',4.392,1.10,.2+.18*j,.7,.023,.151)
        add('Network status','mint',4.464,1.123,.26+.18*j,.12,.012,.025)
    for i,box in enumerate(boxes):
        for other in boxes[:i]:
            assert not all(min(box[j]+box[j+3],other[j]+other[j+3])-max(box[j],other[j])>1e-6 for j in [2,3,4]),(box,other)
    return boxes
boxes=facility()
s=Path('tools/solar/site.py').read_text()
# Reuse the P05 table definition exactly, without writing into an earlier release.
code=s[s.index("    src=Path("):s.index('    src+=""')].replace('\n    a=src','\n    a=src')
def extract():
    import textwrap
    scope={'Path':Path}
    exec("def build():\n"+code+"    return src\nsrc=build()",scope)
    return scope['src']
s=extract()
s=s[:s.index("flat('MC'")]+"""colors.update(wood='ba8b5d',wash='59c2bd',mint='50e6bf',brass='fabf58',ink='192e44',slate='30516c',blue='3072a2',lamp='fff2c1')
for what,mat,x,y,z,w,d,h in json.loads(Path('house.json').read_text()):
    tile('MC',mat,238+x,185+y,z,w,d,h)
"""+s[s.index("tile('MC','road'"):]
s=s.replace("D=Path('primary-habitat/water')","D=Path('primary-habitat/materials')").replace("D=Path('primary-habitat/solar')","D=Path('primary-habitat/materials')").replace('P05','M23').replace('ZR7 P09','ZR7 M23')
# The P05 plate stopped 300 mm short of the 13 x 7 m apron zone.
s=s.replace("tile('MC','road',235.5,178,-.1,13,6.7,.13)","tile('MC','road',235.5,178,-.1,13,7,.13)")
with tempfile.TemporaryDirectory() as t:
    p=Path(t);o=p/'primary-habitat/materials';o.mkdir(parents=True)
    (p/'primary-habitat/site').symlink_to(root/'primary-habitat/site',target_is_directory=True)
    (p/'site.py').write_text(s);(p/'tables.json').write_text(json.dumps(rows17()));(p/'house.json').write_text(json.dumps(boxes))
    (p/'radial.py').write_text("""from pathlib import Path
import csv,json
D=Path('primary-habitat/materials')
def write(k,h,r):
 with (D/(k+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(h.split(','));w.writerows(r)
def js(k,name,d):Path('parcel.json').write_text(json.dumps(d))
""")
    subprocess.run([sys.executable,'-B','site.py'],cwd=p,check=True)
    land=json.loads((p/'parcel.json').read_text())
    old=json.loads(Path('website/site12.js').read_text().split('=',1)[1].strip(';\n'))
    assert old['records']==land['records']
    assert all(v==land['parts'][k]for k,v in old['parts'].items()if k!='Z-MC')
    assert land['parts']['Z-MC'][-1][2:3]==[-49.5] and land['parts']['Z-MC'][-1][5]==7
    for f in o.glob('*'):
        if f.suffix=='.zip' or f.name.endswith('register.csv'):shutil.copyfile(f,D/f.name)
    with (D/'Control-building.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['Element','Material key','Local west m','Local south m','Base m','Width m','Depth m','Height m','Hub west m','Hub south m'])
        for b in boxes:w.writerow([*b,round(147+b[2],5),round(-46+b[3],5)])
    Path('website/ground23.js').write_text('const GROUND23='+json.dumps(dict(parts=land['parts']['Z-MC'],colors=land['colors'],boxes=boxes),separators=(',',':'))+';\n')
# A portable stand-alone model uses the southwest building corner as the XY datum.
import cadquery as cq,zipfile,hashlib
assembly=cq.Assembly(name='MC-M23')
for i,(name,mat,x,y,z,w,d,h)in enumerate(boxes):
    v=cq.Solid.makeBox(1000*w,1000*d,1000*h,(1000*x,1000*y,1000*z))
    assembly.add(v,name=str(i+1)+'_'+name.replace(' ','_'),color=cq.Color(*[int(land['colors'][mat][k:k+2],16)/255 for k in (0,2,4)]))
with tempfile.TemporaryDirectory()as tmp:
    output=Path(tmp)/'Mission-Control-M23.step'
    assembly.export(str(output))
    model=cq.importers.importStep(str(output)).val()
    assert model.isValid() and len(model.Solids())==len(boxes)
    assert abs(model.Volume()*1e-9-sum(q[5]*q[6]*q[7]for q in boxes))<1e-6
    with zipfile.ZipFile(D/'Mission-Control-M23.zip','w',zipfile.ZIP_DEFLATED)as z:
        z.write(output,output.name)
        z.write(D/'Control-building.csv','Control-building.csv')
        z.writestr('Datum.txt','Local model in mm. Add (147000, -46000, 0) to align with ZR7 at the hub. This building is already part of the M23 site. Do not add it twice. Proposed space study only.\nSTEP SHA256 '+hashlib.sha256(output.read_bytes()).hexdigest())
print('Control building',len(boxes),'solids')
