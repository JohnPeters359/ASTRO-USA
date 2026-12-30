"""Replace P10 spatial envelopes with P11 pressure skin and separate ribs in the active assembly."""
from section import *
from zipfile import ZipFile,ZIP_DEFLATED
import csv
def upgrade(m,D):
    import cadquery as cq
    weights=[];det=[]
    # shell entries in P10 are the first 11 items of a horizontal barrel, first item of hub
    for k,names in [('Room',['RC','RE','RS','RW']),('Lock',['AL']),('Hub',['HUB'])]:
        ri,low,hi,n=GEO[k];axis=2 if k=='Hub'else 1
        port={'Hub':(0,0,1.9808,1.2,4.50,2.1),'Lock':(1.96,1.365,-.1692,1.44,1.2,2.1)}.get(k)
        cutter=m.box(*port) if port else None
        def section(a,b,t1,t2):
            o=m.cyl(ri+t2,b-a,(a+b)/2,axis,ri+t1)
            if port and a<PORT[k][1]and b>PORT[k][0]:o=o.cut(cutter)
            assert o.isValid()and o.Volume()>0
            return o
        layers=[('hub' if k=='Hub'else 'skin',section(low,hi,0,T))]
        skin=layers[0][1].Volume()*2.7e-6
        equivalent=section(low,hi,0,.020).Volume()*2.7e-6
        hoop=course=0.
        for i,(a,b,label)in enumerate(ribs(k)):
            body=section(a,b,T,CAP);mass=body.Volume()*2.7e-6
            if label=='Hoop':
                assert len(body.Solids())==1 and abs(mass-(area(k,CAP)-area(k,T))*(b-a)*2700)<.001
                hoop+=mass
            else:course+=mass
            det.append([k,label,a,b,b-a,ri+T,ri+CAP,n,mass])
            layers.append(('rib',body))
        dry=skin+hoop+course
        weights.append([k,n,ri,ri+T,ri+CAP,len(RINGS[k]),skin,hoop,course,dry,equivalent,(dry-equivalent)*n,dry*n])
        for name in names:
            entries=m.groups[name]
            assert entries[0][0]==layers[0][0]
            if k!='Hub':assert entries[11][0]=='cap'
            m.groups[name]=layers+entries[1 if k=='Hub'else 11:]
        m.shape.cache_clear()
    def table(name,head,rows):
        with (D/(name+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
            w=csv.writer(f);w.writerow(head.split(','));w.writerows(rows)
    table('P11-rings','Part,Type,From m,To m,Width m,Inside m,Outside m,Instances,Each kg',det)
    table('P11-masses','Part,Count,Inside m,Skin outside m,Hoop outside m,Full rings,Skin kg,Full rings kg,Course kg,Each kg,20mm reference kg,Added all kg,Total all kg',weights)
    with ZipFile(D/'P11-Sections.zip','w',compression=ZIP_DEFLATED,compresslevel=9)as z:
        for k,name in [('Room','RC'),('Lock','AL'),('Hub','HUB')]:
            take=1+len(ribs(k))
            shell=cq.Compound.makeCompound([m.shape(name,i)for i in range(take)])
            out=D/('P11-'+k+'-shell.step');shell.exportStep(str(out))
            check=cq.importers.importStep(str(out)).val()
            assert check.isValid() and abs(check.Volume()-shell.Volume())<2.
            z.write(out,out.name);out.unlink()
        lock=cq.Compound.makeCompound([m.shape('AL',i)for i in range(len(m.groups['AL']))]).translate((0,41495,2750))
        out=D/'P11-Airlock.step';lock.exportStep(str(out));z.write(out,out.name);out.unlink()
        z.writestr('README.txt','P11 in mm. Individual reinforced pressure shells use local origins. Align using P09-placements.csv. Room and lock axes are local Y. Hub runs along Z. Airlock assembly is at global coordinates. Use the revised P11 gas domains. The thicker end plates and divider reduce axial clearances. Full rings and interrupted door courses are separate solids with an assumed integral connection. No pressure test, fabrication or occupancy approval.')
    print('P11 mass and geometry',weights,flush=True)
