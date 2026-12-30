"""P10 changes inside the P09 airlock group. CAD uses millimetres and placement inputs in m."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import csv
def revise(m,D):
    import cadquery as cq
    y=42.86-41.495;f=-1.2192
    full=m.cyl(1.88,.08,0)
    aperture=m.box(0,0,f+1.05,1.2,.12,2.10)
    bridge=m.box(0,0,0,5,.08,5)
    parts=m.groups['AL'];old=next(b for mat,b in parts if mat=='bulkhead')
    bypass=(full.Volume()-old.Volume()-1200*2100*80)/80000000
    assert 0<bypass<8
    for j,(mat,b) in enumerate(parts):
        body=m.shape('AL',j);bb=body.BoundingBox()
        if mat=='bulkhead':parts[j]=(mat,full.cut(aperture))
        elif mat=='door'and abs(bb.center.y)<1:
            parts[j]=(mat,m.coord(0,0,f+1.05,1.2,.08,2.10))
        elif mat in ('deck','path','light','duct','accent') and bb.ymin<0<bb.ymax:
            parts[j]=(mat,body.cut(bridge))
    # External space claim around the clearance throat. Keep the nominal aperture and deck fixed.
    collar=m.box(1.60,y,f+1.05,1,1.60,2.50).cut(m.cyl(2.,5.49,0)).cut(m.box(1.60,y,f+1.05,1.2,1.40,2.30))
    m.begin('AL');m.put('frame',collar)
    # Occupied air only. Idealize trim, lights and floor finishes. Cap other ports at inner face.
    occ=m.box(0,0,f+2,6,6,4)
    results=[]
    with ZipFile(D/'Airlock-P10.zip','w',compression=ZIP_DEFLATED,compresslevel=9)as z:
        for sign,key in [(-1,'Inner'),(1,'Outer')]:
            solid=m.cyl(1.88,2.585,sign*1.3325).intersect(occ)
            if sign==1:solid=solid.fuse(m.box(1.65,y,f+1.05,.90,1.2,2.1))
            for i,(mat,b)in enumerate(parts):
                if mat in ('duct','light'):solid=solid.cut(m.shape('AL',i))
            solid=solid.clean().translate((0,41495,2750))
            assert solid.isValid()and len(solid.Solids())==1
            fn=D/('P10-'+key+'-air.step');solid.exportStep(str(fn));z.write(fn,fn.name);fn.unlink()
            results.append([key,solid.Volume()/1e9,41.495+min(.04*sign,2.625*sign),41.495+max(.04*sign,2.625*sign),1.5308,bypass,0.,'Closed mid-plane. Ideal end cuts. Floor plenum excluded. Resolve terminals in CFD.'])
        lock=cq.Compound.makeCompound([m.shape('AL',j)for j in range(len(parts))]).translate((0,41495,2750))
        fn=D/'P10-AL.step';lock.exportStep(str(fn));z.write(fn,fn.name);fn.unlink()
        z.writestr('Readme.txt','P10 airlock detail and two separate gas domains in global mm. Import each independently. P10-AL is already present in ZR7 P10. Air solids are CFD references only. Model terminals, clearances, leaks and moving doors separately. No pressure rating.')
    with open(D/'P10-air.csv','w',encoding='utf-8-sig',newline='')as h:
        r=csv.writer(h);r.writerow('Zone,Occupied m3,South y m,North y m,Floor z m,P09 uncovered disk m2,P10 ideal bypass m2,Limit'.split(','));r.writerows(results)
    print('P10',results,flush=True)
