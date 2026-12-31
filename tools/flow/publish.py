"""Static data for review. Browser samples the same cells as the VTK export."""
from runs import *
import base64
def table(name):return read('flow/'+name)
def reserves():
    geo=json.loads((cache/'flow-volumes.js').read_text().split('=',1)[1].strip(';\n'))
    out=[];names=list(read('air/Emergency-reserve')[0])
    for a in read('air/Atmospheres')[:4]:
        for leak in [.01,.1,.5]:
            for label,v,events in [('Whole',geo['V'],1),('Core',geo['C'],0)]:
                loss=leak/100*v+events*geo['lock']*.05
                o,n=[float(a[k])/geo['V0']*loss for k in ['O2','N2']]
                need=4.92*1.15+o
                out.append(dict(zip(names,[a['name'],leak,label,events,o,n,need,9.2-need,need*3,n*3,6.24*1.15*3,need*3*1.125/.9])))
    save('Reserve',out)
    geo['reserves']=[list(r.values())for r in out]
    Path('website/flow-inventory.js').write_text('const INVENT20='+json.dumps(geo,separators=(',',':'))+';\n')
def flowfield(key):
    c=load(key);s=np.load(cache/(key+'-s.npz'));u=c['velocity'];mask=c['mask']
    z=np.column_stack([u,c['T'],s['C'],s['rh'],s['tracer'],s['cross']])
    fields=[('Velocity_m_s',3),('Warmup_K',1),('CO2_hour_mmHg',1),('Vapor_pct22C',1),('Tracer_left_pct',1),('Outer_pulse_pct',1)]
    grid=c['xyz'];first=[g[0]for g in grid];h=c['h']
    header=['# vtk DataFile Version 3.0','P11 '+key+' local m, +Z above floor, fluid sites only','BINARY','DATASET STRUCTURED_POINTS','DIMENSIONS %i %i %i'%mask.shape,'ORIGIN %.8f %.8f %.8f'%tuple(first),'SPACING %.8f %.8f %.8f'%(h,h,h),'POINT_DATA %i'%mask.size,'SCALARS region unsigned_char 1','LOOKUP_TABLE default']
    region=np.zeros(mask.shape,'u1');region[mask]=c['canopy'].astype('u1')+1
    out=bytearray(('\n'.join(header)+'\n').encode()+region.T.tobytes()+b'\n')
    j=0
    for name,w in fields:
        a=np.zeros((*mask.shape,w),'>f4')
        a[mask]=z[:,j:j+w];j+=w
        out.extend((f'VECTORS {name} float\n' if w==3 else f'SCALARS {name} float 1\nLOOKUP_TABLE default\n').encode())
        out.extend(a.transpose(2,1,0,3).tobytes()+b'\n')
    # UI stores region plus eight bytes per voxel. Transparent outside fluid.
    m=np.empty((len(z),8),np.uint8);scales=[]
    for k in range(8):
        f=z[:,k]
        if k<3:
            hi=np.max(abs(f));lo=-hi
            m[:,k]=np.rint(127+127*np.sign(f)*np.sqrt(abs(f)/max(hi,1e-9)))
        else:
            lo=f.min();hi=f.max()
            m[:,k]=np.rint(255*(f-lo)/max(hi-lo,1e-10))
        scales.append([round(float(lo),8),round(float(hi),8)])
    box=np.zeros((*mask.shape,9),np.uint8)
    box[:,:,:,0]=region;box[mask,1:]=m
    return bytes(out),dict(dim=mask.shape,start=first,h=h,scale=scales,grid=base64.b64encode(box.tobytes()).decode(),ports=c['ports'])
def fields():
    records=table('Cases')
    menu={};pack={};directory=[]
    def export(g,data):
        name='Flow-'+g+'.zip'
        with zipfile.ZipFile(D/name,'w')as z:
            for k,v in data.items():
                arcwrite(z,k+'.vtk',v)
                menu[k]['file']=name
                directory.append({'Key':k,'Archive':name,'Member':k+'.vtk','SHA256':sha(v)})
            arcwrite(z,'README.txt','Open each .vtk as legacy structured points in ParaView. Use Threshold on region 1 to 2. 0 is solid or outside, 1 is free air, 2 is porous crop. Z is meters above deck. The open lock uses local Y relative to the divider. Velocity and temperature are the final-third average of the 90 second startup. Scalar transport then uses that frozen flow for one hour. Vapor percent is referenced to 22 C and has no condensation sink. Values beyond saturation are unmet drying demand. See Methods.md in Stage20-Review.zip.')
    for i,rec in enumerate(records[:core]):
        key=rec['Key'];body,ui=flowfield(key)
        kind='Farm' if rec['Room'].startswith('F-')else 'Lock'if rec['Room']in ['Inner','Outer','Open']else 'Crew'
        pack.setdefault(kind,{})[key]=body
        ui['r']=rec
        menu[key]=ui
    for g,data in pack.items():export(g,data)
    save('Field-index',directory)
    Path('website/flow-fields.js').write_text('const FIELDS20='+json.dumps(menu,separators=(',',':'),allow_nan=False)+';\n')
def package():
    with zipfile.ZipFile(D/'Stage20-Review.zip','w')as z:
        for p in sorted(D.iterdir()):
            if p.suffix in ('.csv','.pdf'):arcwrite(z,p.name,p.read_bytes())
        arcwrite(z,'Methods.md',Path('tools/flow/README.md').read_bytes())
    files=[[p.as_posix(),p.stat().st_size]for p in sorted(D.iterdir()) if p.is_file()]
    Path('website/flow-files.js').write_text('const FLOW_FILES='+json.dumps(files)+';\n')
if __name__=='__main__':
    for f in (sys.argv[1:]or ['reserves','fields','package']):globals()[f]()
