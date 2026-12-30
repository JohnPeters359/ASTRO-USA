"""P11 end closures and airlock. Replace end envelopes without moving room centers or changing door cutouts."""
import csv
from zipfile import ZipFile,ZIP_DEFLATED
import cadquery as cq
TH=.170
def change(m,D):
    density=2.7e-6;mass=[]
    for name,rad,length,count in [('RC',2.03,8.50,16),('RW',2.03,8.5,22),('RE',2.03,8.5,22),('RS',2.03,8.5,22),('AL',1.88,5.49,1)]:
        parts=m.groups[name];h=length/2;f=-1.2192
        mid=h-TH/2;stop=h-TH
        for j,(mat,obj)in enumerate(parts):
            if j<11:continue
            body=m.shape(name,j);b=body.BoundingBox()
            sign=1 if b.center.y>0 else -1
            if j<27:
                if mat=='cap':
                    new=m.cyl(rad,TH,sign*mid).cut(m.box(0,sign*mid,f+1.05,1.2,.20,2.10))
                    m.groups[name][j]=(mat,new)
                    mass.append([name,'End',sign,count,.120,TH,body.Volume()*density,new.Volume()*density])
                else:
                    shift=-sign*(.025 if mat=='door' else .050)
                    parts[j]=(mat,body.translate((0,1000*shift,0)))
            elif name=='AL' and mat=='bulkhead':
                new=m.cyl(rad,TH,0).cut(m.box(0,0,f+1.05,1.2,.20,2.1))
                parts[j]=(mat,new)
                mass.append([name,'Divider',0,count,.080,TH,body.Volume()*density,new.Volume()*density])
            elif name=='AL' and mat=='door'and abs(b.center.y)<1:
                parts[j]=(mat,m.box(0,0,f+1.05,1.2,TH,2.1))
            elif mat in ('deck','path','accent','duct','light')and b.ylen>3000:
                new=body.intersect(m.box(0,0,0,5,2*stop,5)) if b.ylen>2*stop*1000 else body
                if name=='AL':new=new.cut(m.box(0,0,0,5,TH,5))
                assert new.isValid()and new.Volume()>0
                parts[j]=(mat,new)
        # The solid end plate already provides the walking sill beneath the hatch.
        m.shape.cache_clear()
    for j,(mat,obj)in enumerate(m.groups['HUB']):
        body=m.shape('HUB',j);b=body.BoundingBox()
        if b.zlen>111 or mat not in ('door','cap')or 115<b.center.z<5374:continue
        sign=-1 if b.center.z<200 else 1
        mid=.005+TH/2 if sign<0 else 5.485-TH/2
        new=m.cyl(2.03,TH,mid,2).cut(m.box(0,0,mid,1.2,.9,.2)) if mat=='cap' else m.box(0,0,mid,1.20,.90,TH)
        if mat=='cap':mass.append(['HUB','End',sign,1,.110,TH,body.Volume()*density,new.Volume()*density])
        m.groups['HUB'][j]=(mat,new)
    m.shape.cache_clear()
    assert len(mass)==13
    with (D/'P11-closures.csv').open('w',encoding='utf-8-sig',newline='')as fh:
        out=csv.writer(fh);out.writerow('Part,Closure,Sign,Count,Former m,P11 m,Former kg,P11 kg'.split(','));out.writerows(mass)
    results=[]
    with ZipFile(D/'Airlock-P11.zip','w',compression=ZIP_DEFLATED,compresslevel=9)as z:
        for sign,key in [(-1,'Inner'),(1,'Outer')]:
            a=TH/2;b=2.745-TH
            solid=m.cyl(1.88,b-a,sign*(b+a)/2).intersect(m.box(0,0,f+2,6,6,4))
            if sign==1:solid=solid.fuse(m.box(1.65,1.365,f+1.05,.90,1.2,2.1))
            for j,(mat,obj)in enumerate(m.groups['AL']):
                if mat in ('duct','light','band'):solid=solid.cut(m.shape('AL',j))
            solid=solid.clean().translate((0,41495,2750))
            assert solid.isValid()and len(solid.Solids())==1
            fn=D/('P11-'+key+'-air.step');solid.exportStep(str(fn));z.write(fn,fn.name);fn.unlink()
            results.append([key,solid.Volume()/1e9,41.495+min(a*sign,b*sign),41.495+max(a*sign,b*sign),1.5308,0.,'Ideal end cuts at interior plate faces. Above floor only. Includes duct, header and light deductions.'])
        z.writestr('README.txt','P11 gas volumes for CFD setup only. Global mm. P11 mechanical lock is in P11-Sections.zip. Omit air solids from material and clash checks. Terminals, occupied equipment, gaps and leakage require separate treatment.')
    with (D/'P11-air.csv').open('w',encoding='utf-8-sig',newline='')as fh:
        out=csv.writer(fh);out.writerow('Zone,Occupied m3,South y m,North y m,Floor z m,Ideal bypass m2,Limit'.split(','));out.writerows(results)
    print('End plates revised',len(mass),results,flush=True)
