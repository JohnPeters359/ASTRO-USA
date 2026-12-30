"""P05 site, independent 12 in / 3 ft surface solar overlays. All STEP files use millimetres."""
from plan import *
import shutil,subprocess,tempfile,sys
root=Path.cwd()
def build():
    t=rows17()
    src=Path('tools/water/terrain12.py').read_text()
    a=src.index('    x,y,w,d=zone[name]');b=src.index('# Separate rover',a)
    src=src[:a]+'''import math
tables=json.loads(Path('tables.json').read_text())
def rack(tag,x,y,w,d,angle,z):
    # (x,y) is the southwest corner of the plan envelope. Slope rises north.
    ang=math.radians(angle)
    panel=cq.Solid.makeBox(1000*w,1762,30,(0,0,0)).rotate((0,0,0),(1,0,0),angle)
    keep(tag,'pv',panel.translate((x*1000,y*1000+30*math.sin(ang),z*1000)))
    for off in (1.,w/2,w-1):
        pt=y+.03*math.sin(ang)+.5*1.762*math.cos(ang)
        top=z+1.762/2*math.sin(ang)-.045*math.tan(ang)
        tile(tag,'metal',x+hx+off-.045,pt+hy-.045,0,.09,.09,top)
for k,i,j,x,y,w,d,n,angle,z in tables:
    if k.startswith('PV'):rack(k,x,y,w,d,angle,z)
''' +src[b:]
    src=src.replace('PV1=[24,16,134,134]', 'PV1=[20,8,142,142],PV2=[170,10,142,142]').replace('P03','P05').replace('Stage 12','Stage 17').replace('ZR7 P07','ZR7 P09').replace('ZC01-register','ZC01-P05-register').replace('Solar expansion reserve','Eastern ground array').replace('Primary solar field','Western ground array').replace('primary-habitat/water','primary-habitat/solar').replace('Study outline and parking proxy only.', 'Use with ZR7 P09. 38 rows of four 28-module table envelopes per field, 440 W, 67 degrees. Posts are layout markers. Add a matching cover skin and solar overlay only when covered.')
    src+="""
solids.clear();parts.clear()
for k,i,j,x,y,w,h,n,ang,z in tables:
    if not k.startswith('PV'):rack(k,x,y,w,h,ang,z)
js('roof17','ROOF17',dict(parts=parts,scene=[[k[2:],k,0,0,0,0,1,0]for k in parts],colors=colors))
register=[]
with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(D/'ZR7-Solar-Overlays.zip','w',zipfile.ZIP_DEFLATED)as arc:
    for label,Z in [('12in',6394.8),('3ft',7004.4)]:
        assy=cq.Assembly(name='ZR7-solar-'+label)
        for (tag,m),items in solids.items():
            assy.add(cq.Compound.makeCompound(items).translate((0,0,Z)),name=tag+'_'+m,color=cq.Color(*[int(colors[m][i:i+2],16)/255 for i in (0,2,4)]))
        f=Path(tmp)/('ASTRO-USA_ZR7_P09_PV_'+label+'.step');assy.export(str(f))
        a=cq.importers.importStep(str(f)).val();h=a.BoundingBox()
        assert len(a.Solids())==432 and abs(h.zmin-Z)<.01
        arc.write(f,f.name);register.append([f.name,len(a.Solids()),Z,h.zmax,hashlib.sha256(f.read_bytes()).hexdigest()])
    arc.writestr('README.txt','Insert ONE overlay with the matching level cover, ZR7 P09 and ZC01 P05 at the shared origin in mm. W and E are outboard banks. IW and IE flank the core. S is above the south farm. 108 table envelopes, 1530 proposed modules. Posts are space allowances only. Do not anchor in loose soil. Loads, support, retaining design, weather, waterproofing, access and rescue need verification. No build or occupancy approval.')
write('Overlay-register','Name,Solids,Base mm,Top mm,SHA256',register)
"""
    with tempfile.TemporaryDirectory()as tmp:
        tmp=Path(tmp);od=tmp/D;od.mkdir(parents=True)
        (tmp/'primary-habitat/site').symlink_to(root/'primary-habitat/site',target_is_directory=True)
        (tmp/'website').mkdir()
        (tmp/'tables.json').write_text(json.dumps(t))
        (tmp/'site.py').write_text(src)
        (tmp/'radial.py').write_text("""from pathlib import Path
import csv,json
D=Path('primary-habitat/solar')
def write(tag,h,data):
    with open(D/(tag+'.csv'),'w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(h.split(','));w.writerows(data)
def js(k,v,data):Path('website/'+k+'.js').write_text('const '+v+'='+json.dumps(data,separators=(',',':'))+';\\n')
""")
        subprocess.run([sys.executable,'-B','-u','site.py'],cwd=tmp,check=True)
        for p in od.glob('*'):shutil.copyfile(p,root/D/p.name)
        for p in (tmp/'website').glob('*.js'):shutil.copyfile(p,root/'website'/p.name)
    st=data('stations12')
    for tag,x,y in [('PV1',0,-152),('PV2',150,-150)]:
        st['centers'][tag]=[x,y]
        for a in st['tags']:
            if a[2]==tag:a[3:5]=[x,y]
    Path('website/stations12.js').write_text('const STATIONS12='+json.dumps(st,separators=(',',':'))+';\n')
    save('P09-instruments','Tag,Type,Station,Reference X m,Reference Y m,Reference Z m,Role,Review',st['tags'])
    save('P09-cameras','Tag,Station,View,Type,Scope,Record,Stream,Audio,Notes',st['cameras'])
if __name__=='__main__':build()
