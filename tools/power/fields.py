"""Purdue ground-field layout. +Y points to study north. Work in metres until final STEP export."""
import json,math,csv,io,zipfile,shutil,sys,tempfile,subprocess
from pathlib import Path
D=Path('primary-habitat/power')
root=Path.cwd()
def save(k,h,rows):
    with open(D/(k+'.csv'),'w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(h.split(','))
        w.writerows([[round(x,6) if isinstance(x,float) else x for x in row] for row in rows])
def load(k):return json.loads(Path('website/'+k+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def lines(f):return list(csv.DictReader(io.StringIO(f.read().decode('utf-8-sig'))))
W,L,T=1.134,1.762,.030
DX=W+.02
SPAN=26*DX-.02
angle=math.radians(34)
rise=L*math.sin(angle)
dy=L*math.cos(angle)
# Plan of module centre planes. Match P03 site origins and keep an extra aisle after row 15.
def fields():
    grids=load('site12')['zones']
    tables=[]
    for k in ['PV1','PV2']:
        x0,y0,w,d=grids[k]
        assert (w,d)==(134,134)
        for i in range(30):
            for j in range(4):
                x=x0+(w-(4*SPAN+3*2.25))/2+j*(SPAN+2.25)
                y=y0+(d-(29*4.3+dy+1.5))/2+i*4.3+(i>=15)*1.5
                assert x-x0>=3 and x0+w-(x+SPAN)>=3 and y-y0>=3 and y0+d-(y+dy)>=3
                tables.append([k,i+1,j+1,x,y,SPAN,dy,rise,26,440])
    return tables
def revise(tables):
    # Reuse the site's envelope and site intersection checks. Only change the two fields.
    src=Path('tools/water/terrain12.py').read_text()
    a=src.index('    x,y,w,d=zone[name]');b=src.index('# Separate rover',a)
    # One rack block per table, not a design for its supports or foundations.
    src=src[:a]+'''import json
for k,i,j,x,y,w,d,r,n,wp in json.loads(Path('tables.json').read_text()):
    rack=cq.Solid.makeBox(1000*w,1762,30,(0,0,-15)).rotate((0,0,0),(1,0,0),34)
    keep(k,'pv',rack.translate(((x-hx)*1000,(y-hy)*1000,680)))
    for offset in (2.5,15,27.5):
        tile(k,'metal',x+offset,y+d/2-.08,0,.16,.16,.68+r/2-.08)
''' + src[b:]
    src=src.replace('P03','P04').replace('P07','P08').replace('Stage 12','Stage 16').replace('ZC01-register','ZC01-P04-register').replace('Solar expansion reserve','Proposed second solar field').replace('Primary solar field','Proposed primary solar field').replace('Study outline and parking proxy only.', 'Each of the 240 table envelopes allows for 26 modules at 440 W. Proposed ground fields only. Supports are symbolic. Leave the crest empty.').replace('primary-habitat/water','primary-habitat/power')
    with tempfile.TemporaryDirectory()as t:
        t=Path(t);d=t/D;d.mkdir(parents=True)
        (t/'primary-habitat/site').symlink_to(root/'primary-habitat/site',target_is_directory=True)
        (t/'website').mkdir()
        (t/'tables.json').write_text(json.dumps(tables))
        (t/'site.py').write_text(src)
        (t/'radial.py').write_text("""from pathlib import Path
import csv,json
D=Path('primary-habitat/power')
def write(tag,h,data):
    with open(D/(tag+'.csv'),'w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(h.split(','));w.writerows(data)
def js(k,v,data):Path('website/'+k+'.js').write_text('const '+v+'='+json.dumps(data,separators=(',',':'))+';\\n')
""")
        subprocess.run([sys.executable,'-B','site.py'],cwd=t,check=True)
        for p in d.glob('*'):shutil.copyfile(p,root/D/p.name)
        shutil.copyfile(t/'website/site12.js',root/'website/site12.js')
def comparison(tables):
    count=sum(t[8]for t in tables)
    perfield=int(count/2)
    assert count==6240
    pv=perfield*.44
    stats=[];months=[];summary={}
    # Ground PV source proxy. The alternative socket proxy applies to end loads only.
    for d in [0,12,36]:
        with zipfile.ZipFile(D/('Earth-%din-Full.zip'%d))as arc:
            vals=lines(arc.open(arc.namelist()[0]))
        assert len(vals)==8760
        with open(D/'Periods.csv','rb')as f:
            periods=[t for t in lines(f) if (t['World'],t['Cover in'],t['Mode'])==('Earth',str(d),'Full')]
        pos=0
        for p in periods:
            mon=int(p['Period']);h=int(p['Hours']);run=vals[pos:pos+h];pos+=h
            current=sum(float(v['source kW'])for v in run)
            terminal=sum(float(v['load kW'])for v in run)
            assert abs(current-float(p['Period MWh'])*1000)<.12
            y=months34[mon-1]
            months.append([d,mon,h/24,current/1000,terminal/1000,y,pv*y*h/24000,2*pv*y*h/24000,(2*pv*y*h/24-current)/1000])
        assert mon==12 and pos==8760
        src=sum(float(v['source kW'])for v in vals)
        winter=current/31;outs=terminal/31
        a=math.ceil(src/1406/.44);b=math.ceil(winter/2.27/.44);c=math.ceil(outs*.52/.44)
        summary[d]=dict(year=src/1000,day=winter,socket=outs,minAnnual=a,minDec=b,lossDec=c,one=pv,per=perfield)
        for n in [1,2]:
            panels=perfield*n
            stats.append([d,'PV1' if n==1 else 'PV1 + PV2',panels,n*pv,src/1000,n*pv*1.406,n*pv*1.406-src/1000,winter,n*pv*2.27,winter-n*pv*2.27,outs,n*pv/.52,outs-n*pv/.52,max(0,a-panels),max(0,b-panels),max(0,c-panels)])
    save('PV-demand','Hub in,Ground proposal,440 W modules,kWp DC,Annual input MWh,Annual yield MWh,Balance MWh,Dec input kWh per day,Dec yield kWh per day,Input gap kWh per day,Dec end use kWh per day,Socket proxy kWh per day,Socket gap kWh per day,Extra for year,Extra for December source,Extra for December socket',stats)
    save('PV-months','Hub in,Month,Days,Input MWh,End loads MWh,Daily 34 deg kWh per kWp,PV1 MWh,Both MWh,Both minus input MWh',months)
    print(summary[12],stats[3])
    return summary
months34=[2.65,3.39,3.95,4.40,4.40,4.66,4.72,4.63,4.47,3.68,2.99,2.27]
# Three planning envelopes only. No panel count assigned, no penetrations.
reserve=[['West',-62,-30,24,60,0],['East',38,-30,24,60,0],['South',-30,-64,60,24,0]]
if __name__=='__main__':
    t=fields()
    save('PV-tables','Field,Row from south,Bank from west,Site X west m,Site Y south m,Span m,Plan depth m,Rise m,Modules,Watts each',t)
    save('Crest-reserve','Farm,Hub X min m,Hub Y min m,Width m,Depth m,Modules planned',reserve)
    s=comparison(t)
    data=dict(summary=s,areas=reserve,tables=[[r[0],round(r[3],4),round(r[4],4),round(r[5],4),round(r[6],4)] for r in t])
    Path('website/solar16.js').write_text('const SOLAR16='+json.dumps(data,separators=(',',':'))+';\n')
    if '--quick' not in sys.argv:revise(t)
