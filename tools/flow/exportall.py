"""Global CFD and structural review exports."""
from fieldall import *
def vtk(c,s):
    h=c['h'];p=c['pos'];start=p.min(0);x,y,z=np.rint((p-start)/h).astype(int).T
    nx,ny,nz=x.max()+1,y.max()+1,z.max()+1
    out=io.BytesIO()
    def pr(a):out.write((a+'\n').encode())
    pr('# vtk DataFile Version 3.0\nP11 '+c['key']+' world x y m and z above deck m\nBINARY\nDATASET STRUCTURED_POINTS')
    pr(f'DIMENSIONS {nx} {ny} {nz}\nORIGIN {start[0]} {start[1]} {start[2]}\nSPACING {h} {h} {h}\nPOINT_DATA {nx*ny*nz}')
    for nm,a in [('TagID',c['own']+1),('Velocity_m_s',c['velocity']),('Startup_K',c['T']),('CO2_1h_mmHg',s['C']),('Vapor_pct22C',s['rh']),('Original_pct',s['original']),('West_pct',s['west'])]:
        kind='unsigned_short'if nm=='TagID'else 'float'
        pr('VECTORS '+nm+' float' if a.ndim>1 else 'SCALARS '+nm+' '+kind+' 1\nLOOKUP_TABLE default')
        arr=np.zeros((nz,ny,nx)+a.shape[1:],dtype='>u2' if nm=='TagID'else '>f4')
        arr[z,y,x]=a;out.write(arr.tobytes()+b'\n')
    with zipfile.ZipFile(D/('Assembly-'+c['key']+'.zip'),'w')as arc:
        arcwrite(arc,c['key']+'.vtk',out.getvalue())
        arcwrite(arc,'Assembly-tags.csv',(D/'Assembly-tags.csv').read_bytes())
        arcwrite(arc,'README.txt','Global P11 point fields. Filter to TagID > 0 before reading ranges. IDs are one-based in Assembly-tags.csv. Z above deck in metres. CO2 averaged first hour. Vapor and marker fields at 60 min. Velocity and heat averaged 30 to 45 s. Values over 100% RH22 are unmet drying demand. Grid labels carry no pressure or safety qualification.')
def rec(keys,vals):
    assert len(keys.split(','))==len(vals)
    return dict(zip(keys.split(','),vals))
def summary():
    areas=[[j+1,m.tag,m.typ,m.zone,m.x,m.y,m.angle,m.L,m.R] for j,m in enumerate(members)]
    save('Assembly-tags',[rec('ID,Tag,Type,Zone,X m,Y m,Axis deg,Length m,Radius m',r)for r in areas])
    rr=[];zz=[];hist=[];it=[];bals=[];doors=[];gr=[]
    for key,(h,mode,world)in runs.items():
        c=loadflow(key);s=np.load(cache/('Result-'+key+'.npz'));u=c['velocity'];speed=np.linalg.norm(u,axis=1)
        n=len(u);own=c['own'];sat=s['sat'];step=s['history']
        if key in ['Duty','West']:vtk(c,s)
        for x0 in step:hist.append(rec('Key,s,Mean CO2 mmHg,Peak CO2 mmHg,Mean RH22 pct,Peak RH22 pct,Zones crossing saturation,Original pct,Mean west marker in core pct,Peak west marker in core pct,Removed kg',[key,*x0]))
        for x0 in c['history']:it.append(rec('Key,s,Step,Max cell imbalance m3s,Velocity L2 change,Peak face mps,Peak rise K,Mean rise K,Heat residual K m3',[key,*x0]))
        for unit,b0 in zip(['CO2 mmHg m3','Vapor kg','Original tracer m3','West tracer m3'],s['balance'].T):bals.append(rec('Key,Basis,Start,Added,Removed,End,Relative error',[key,unit,*b0]))
        for a in c['ports']:gr.append(rec('Key,Tag,Type,Flow m3h,Supply cell,Return cell,Supply offset m,Return offset m',[key,*a]))
        # Net and counterflow through every open connection on one projected velocity field.
        aa=own[c['a']].astype(int);bb=own[c['b']].astype(int);act=aa!=bb
        aa=aa[act];bb=bb[act];flux=c['v'][act]*h*h*3600
        code=np.minimum(aa,bb)*1000+np.maximum(aa,bb)
        flux*=np.sign(bb-aa)
        assert len(np.unique(code))==len(c['openings'])==362
        net=np.zeros(269)
        for (i,j),(p,d,slot) in c['openings'].items():
            y=flux[code==(i*1000+j)]
            assert len(y)==c['counts'][i,j]
            net[i]+=y.sum();net[j]-=y.sum()
            doors.append(rec('Key,From,To,Opening,Area m2,Forward m3h,Reverse m3h,Net m3h',[key,members[i].tag,members[j].tag,slot,len(y)*h*h,y.clip(min=0).sum(),-y.clip(max=0).sum(),y.sum()]))
        assert max(abs(net))<.001
        co=s['C'];rh=s['rh'];original=s['original'];west=s['west']
        for j,m in enumerate(members):
            g=np.flatnonzero(own==j)
            zz.append(rec('Key,Tag,Mean speed mps,Peak 1h CO2 mmHg,Peak RH22 pct,Mean original pct,Peak rise K,First saturation min,Mean 1h CO2 mmHg,Air m3,Mean west pct,Flow imbalance m3h,Source vapor kgph,Net CO2 gph',[key,m.tag,speed[g].mean(),co[g].max(),rh[g].max(),original[g].mean(),c['T'][g].max(),sat[j]/60 or '',co[g].mean(),len(g)*h**3,west[g].mean(),abs(net[j]),c['vap'][g].sum()*3600,c['co'][g].sum()*3.6e6]))
        tag=lambda j:members[own[j]].tag
        rr.append(rec('Key,World,Train,Pitch m,Cells,Air m3,Open interfaces,Supply m3h,Dry m3h,Lit bays,Vapor kgph,Dried kg,Mean speed mps,Peak rise K,Mean 1h CO2 mmHg,Peak 1h CO2 mmHg,CO2 tag,Peak RH22 pct,Moisture tag,First saturation min,Zones crossing saturation,Mean original pct,Final velocity change,Max cell imbalance m3s,Max zone imbalance m3h,Max scalar residual',[key,world,mode,h,n,n*h**3,362,c['inj'].sum()*3600,c['ds'].sum()*3600,c['lit'],c['vap'].sum()*3600,s['dry'],speed.mean(),c['T'].max(),co.mean(),co.max(),tag(co.argmax()),rh.max(),tag(rh.argmax()),sat[sat>0].min()/60 if sat.any()else '',sum(sat>0),original.mean(),c['history'][-1][3],c['div'],max(abs(net)),s['balance'][-1].max()]))
    for k,r in [('CFD',rr),('zone-CFD',zz),('history',hist),('iteration',it),('balance',bals),('links',doors),('ports',gr)]:save('Assembly-'+k,r)
    a=np.load(cache/'Result-Duty.npz');b=np.load(cache/'Results-half.npz')
    save('Assembly-step',[rec('Variable,Max absolute change,Mean absolute change',[k,abs(a[k]-b[k]).max(),abs(a[k]-b[k]).mean()]) for k in ('C','rh','original','west')])
    data={'tags':[r[1:]for r in areas]}
    def numeric(s):
        try:return round(float(s),5)
        except:return s
    for k,length in [('FEA',4),('CFD',6)]:
        results={r['Key']:{'r':{a:numeric(b) for a,b in r.items()},'z':[None]*269}for r in read('flow/Assembly-'+k)}
        for r in read('flow/Assembly-zone-'+k):
            results[r['Key']]['z'][idx[r['Tag']]]=[numeric(a)for a in list(r.values())[2:2+length]]
        assert all(all(u['z'])for u in results.values())
        data[k]=results
    Path('website/whole-data.js').write_text('const ASSEMBLY20='+json.dumps(data,separators=(',',':'),allow_nan=False)+';\n')
if __name__=='__main__':summary()
