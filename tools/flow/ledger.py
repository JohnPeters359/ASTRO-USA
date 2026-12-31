"""Account for every air volume and terminal. Export proposed internal reference planes in global mm."""
from layout import *
from runs import cache
import tempfile
def lockcheck():
    import cadquery as cq
    audits=[]
    with tempfile.TemporaryDirectory()as d,zipfile.ZipFile(P/'reinforce/Airlock-P11.zip')as arc:
        for r in read('reinforce/P11-air'):
            t=r['Zone'];fn='P11-'+t+'-air.step';p=Path(d)/fn;p.write_bytes(arc.read(fn))
            m=cq.importers.importStep(str(p)).val();bounds=m.BoundingBox()
            assert len(m.Solids())==1 and m.isValid()
            v=m.Volume()/1e9
            assert abs(v-empty[t])<.00001
            for col,w in [('South y m',bounds.ymin),('North y m',bounds.ymax),('Floor z m',bounds.zmin)]:
                assert abs(float(r[col])-w*.001)<.00001
            audits.append(dict(Zone=t,Filename=fn,SHA256=sha(p.read_bytes()),STEP_m3=v,South_m=bounds.ymin*.001,North_m=bounds.ymax*.001,Floor_m=bounds.zmin*.001))
    save('Air-solid-check',audits)
def inventory():
    volumes=[];lookup={}
    for r in read('reinforce/P11-zones'):
        key=r['Tag'];prev=float(r['Proxy m3']);vol=prev;cells=''
        method='Stage 14 circulation proxy. No 3D solution here.'
        if key.startswith('AL-'):
            vol=empty[key[3:]];method='P11 STEP above deck before loose equipment and occupants.'
        if key in rooms or key=='HUB':
            kind=items.get(key,'HUB')
            if kind not in lookup:
                vs=[]
                for h in [.08,.055]:
                    _,f,leaf,isolated=mesh(key,h);vs.append(float(f.sum()*h**3))
                lookup[kind]=vs
            cells,vol=lookup[kind];method='P11 above deck. Fixed items as center-sampled boxes. Porous foliage. No loose equipment or occupants.'
        volumes.append({'Tag':key,'Zone':r['Zone'],'Use':r['Use'],'Old m3':prev,'Coarse m3':cells,'Working m3':vol,'Change m3':vol-prev,'Basis':method})
    save('Volumes',volumes)
    V=sum(a['Working m3']for a in volumes);V0=sum(a['Old m3']for a in volumes)
    vlock=empty['Outer'];old=next(a['Old m3']for a in volumes if a['Tag']=='AL-Outer')
    print('m3',V,V0,vlock,old,lookup,flush=True)
    inv=[];lost=[];make=[];lock=[]
    for i,row in enumerate(read('air/Atmospheres')):
        den=np.array([float(row[k])/V0 for k in ['O2','N2','CO2','H2O']])
        for zone in ['All',*'CWESTN']:
            area=sum(a['Working m3']for a in volumes if zone=='All'or a['Zone']==zone)
            inv.append(dict(zip(['Case','Zone','Volume m3','O2 kg','N2 kg','CO2 kg','H2O kg'],[row['name'],zone,area,*(den*area)])))
        for pct in [0,95,99]:
            for count in [0,1,2]:
                lostvol=vlock*(1-pct/100)*count
                lock.append(dict(zip(['Case','Recovery pct','Events','Stage14 lock m3 lost','P11 m3 lost','P11 O2 kg','P11 N2 kg','P11 CO2 kg','P11 H2O kg'],[row['name'],pct,count,old*(1-pct/100)*count,lostvol,*(den*lostvol)])))
                for leak in [.01,.1,.5]:
                    v=V*leak/100
                    o,n,c,w=den*(v+lostvol)
                    lost.append(dict(zip(['Case','Leak pct per day','Recovery pct','Events','Leak m3','Lock m3','O2 kg day','N2 kg day','CO2 kg day','Water kg day','O2 kg 90d','N2 kg 90d'],[row['name'],leak,pct,count,v,lostvol,o,n,c,w,o*90,n*90])))
                    if i<4:
                        for b in read('air/Transfer-loss'):
                            eff=float(b['Gas delivered pct'])
                            if eff not in [100,99,95]:continue
                            available=float(b['Delivered after process kg per day'])
                            need=4.92+o
                            make.append(dict(zip(['Case','Leak pct per day','Recovery pct','Events','Process delivered pct','O2 available kg day','O2 required kg day','Net cover pct','O2 makeup kg 90d','N2 makeup kg 90d','CO2 makeup kg 90d'],[row['name'],leak,pct,count,eff,available,need,100*available/need,max(0,need-available)*90,n*90,(float(b['CO2 feed gap kg per day'])+c)*90])))
    for n,b in [('Inventory',inv),('Loss',lost),('Makeup',make),('Exchange',lock)]:save(n,b)
    # Retain the same atmospheric and thermal sensitivities for a direct volume-only comparison.
    sens=[]
    for delta in [-200,-100,-50,0,50]:
        for pct in [0.,95.,99.]:
            f=.8*1.02*delta*(1-pct/100)/3600
            sens.append(dict(zip(['Makeup minus cabin K','Recovery pct','Stage 15 kWh per event','P11 kWh per event','Change kWh'],[delta,pct,f*20.092,f*vlock,f*(vlock-20.092)])))
    save('Exchange-heat',sens)
    return {'V':V,'V0':V0,'lock':vlock,'prior':old,'inner':empty['Inner'],'C':sum(a['Working m3']for a in volumes if a['Zone']=='C')}
def terminals(geo):
    import cadquery as cq
    out=[];ref=cq.Assembly(name='P11_air_planes');shapes={};history=set()
    def place(key,t,train,kind,q,s,r,w,d,origin,yaw):
        # A one millimeter wafer identifies the equivalent opening in a separate overlay.
        name=f'{key}-{train}-{kind}';assert name not in history;history.add(name)
        az=math.radians(yaw);C=math.cos(az);S=math.sin(az)
        values=[];conflicts=[]
        for lab,pt in [('S',s),('R',r)]:
            center=[origin[0]+C*pt[0]-S*pt[1],origin[1]+S*pt[0]+C*pt[1],1.5308+pt[2]]
            values+=center
            if t:
                for mat,p,dim in fixtures(t):
                    if (np.abs(p-pt)<.5*(dim+np.array([w,.001,d]))-1e-6).all():conflicts.append(lab+' '+mat)
                assert abs(pt[0])+w/2<2.03
            size=(w,d)
            if size not in shapes:shapes[size]=cq.Solid.makeBox(w*1000,1,d*1000,(-w*500,-.5,-d*500))
            loc=cq.Location(cq.Vector(*[p*1000 for p in center]),cq.Vector(0,0,1),yaw)
            ref.add(shapes[size],loc=loc,name=name+'-'+lab,color=cq.Color(.05,.55,.88) if lab=='S'else cq.Color(.96,.53,.11))
        sign=np.sign(r[1]-s[1])
        out.append(dict(zip(['Room','Train','Circuit','Flow m3h','Width m','Height m','Face mps','Supply X','Supply Y','Supply Z','Return X','Return Y','Return Z','Jet X','Jet Y','Jet Z','Box check','Disposition'],[key,train,kind,q,w,d,q/3600/w/d,*values,-S*sign,C*sign,0,' / '.join(conflicts)or ('No intersection'if t else 'Route only'),'Equivalent internal plane only. Verify duct path, mounting, throw, service and egress. No shell cuts.'])))
    for r in read('structure/CFD-ports'):
        k=r['Room'];train=r['Train'];x,y,a=coord(k)
        for c in ['main','dry']if k in cycles else ['main']:
            b=port(k,train[-1],c)
            if c=='main':assert abs(b[0]-float(r['Trial m3 per h']))<.0001
            place(k,k,train,c,*b,(x,y),a)
    for k in local:
        key=k[:-1];train=k[-1]
        if key.startswith('AL-'):
            t=key[3:];place(key,t,train,'local',*port(t,train),(0.,41.495),0)
        else:
            x,y,a,L={'TN-W':(-25.5,0,90,21),'TN-E':(25.5,0,-90,21),'TN-N':(0,35,0,7.5),'TN-S':(0,-34.625,180,6.75),'DOCK':(0,46.04,0,3.6)}[key]
            q=local[k];i=1 if train=='A'else -1;z=1.75 if key=='DOCK'else 2.0
            place(key,None,train,'local',q,[-.34*i,-i*(L/2-.65),z],[.34*i,i*(L/2-.65),.45],.40,.30,(x,y),a)
    assert len(out)==312
    print('Plane checks',len(out),{r['Box check']for r in out},flush=True)
    save('Terminals',out)
    with tempfile.TemporaryDirectory()as tmp,zipfile.ZipFile(D/'P11-Flow-planes.zip','w')as z:
        f=Path(tmp)/'P11-Flow-planes.step';ref.export(str(f))
        m=cq.importers.importStep(str(f)).val()
        assert len(m.Solids())==624
        arcwrite(z,f.name,f.read_bytes());arcwrite(z,'Terminals.csv',(D/'Terminals.csv').read_bytes())
        arcwrite(z,'README.txt','STEP in global mm, at P11 origin. Remove before interference or mass calculations. 624 reference planes are represented by 1 mm indicators. S blue supply, R orange return. A and B are alternatives. They specify air model boundaries, not hardware, pressure openings or installation approval. Recheck service spaces, ducts and clear routes before modifying the assembly.')
        geo['plane_sha']=sha(f.read_bytes())
if __name__=='__main__':
    cache.mkdir(parents=True,exist_ok=True);verify();lockcheck();geo=inventory();terminals(geo)
    (cache/'flow-volumes.js').write_text('const VOL20='+json.dumps(geo)+';\n')
