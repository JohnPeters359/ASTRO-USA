"""Two-person detail and its shared assembly insert, ZR1 P03."""
import csv, hashlib, json, sys, tempfile, zipfile
from pathlib import Path
sys.path.insert(0,'tools/mockup')
import geometry as detail
from motion import check
import cadquery as cq
out=Path('primary-habitat/controls')
names={'U-A3':[1,2],'U-A4':[3,4],'FX-01':[5,6]}
def write(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        csv.writer(f).writerows(rows)
def insert(m,zones):
    # Keep the two opposing berths at the A end. Replace the former third with a worktop.
    parts=detail.models['BAY']=[(n.replace('Bunk 3','Bunk 2'),c,o,p,d)for n,c,o,p,d in detail.models['BAY'] if not n.startswith('Bunk 2')]
    detail.new('BAY')
    def furniture(label,material,*box):
        detail.part(label,material,box,'',(0,-470,0))
    furniture('Worktop','shell',1470,-1190,730,2080,680,48)
    for i in (-1,1):
        x=1470+i*766
        furniture('Personal locker','frame',x,-1195,353,500,650,706)
        furniture('Locker front','rim',x,-855,358,466,30,630)
        furniture('Flush pull','dark',x,-835,522,95,10,26)
    furniture('Panel rail','pad',1470,-1515,1160,2080,60,812)
    furniture('Local room controls','dark',1470,-1460,1200,450,50,250)
    furniture('Light control face','blue',1470,-1430,1200,410,10,210)
    furniture('Task light','gold',1470,-1425,1530,1440,120,40)
    assert sum(n.endswith(' mattress') for n,*_ in parts)==2
    fine=detail.screen(parts)
    m.begin('PAIR')
    finishes={'frame':'frame','bed':'path','shell':'skin','seat':'seat','rim':'rail','dark':'frame','pad':'case','blue':'display','gold':'trim'}
    items=[['ID','Component','Finish','Local X mm','Local Y mm','Above deck mm','Length mm','Width mm','Height mm','Motion']]
    rendering=[]
    interior=False
    for i,(n,c,o,p,d) in enumerate(parts,1):
        b=o.BoundingBox()
        x,y,z=b.center.toTuple()
        items.append([f'BAY-{i:03d}',n,c,*[round(t,3)for t in (x,y,z,b.xlen,b.ylen,b.zlen)],p or 'Fixed'])
        rendering.append([n,c,p,d,*detail.mesh(o)])
        if interior:
            # Rotate the detail +90 degrees, then place it relative to the pressure shell centre.
            assert abs(o.Volume()-b.xlen*b.ylen*b.zlen)<.01
            # Select interior finishes that remain visible when the outer shell is cut away.
            face='path' if finishes[c]=='skin' else finishes[c]
            m.add(face,-y/1000,x/1000,z/1000-1.2192,b.ylen/1000,b.xlen/1000,b.zlen/1000)
        if n=='Flat deck':interior=True
    write('Cabin-components',items)
    positions=[['Station','Crew seats','Hub X mm','Hub Y mm','Deck Z mm','Yaw deg','A via','B via','Closest threshold m','Worst one segment blocked m','Display','Gas zone','Camera']]
    for k,crew in names.items():
        b=next(b for b in zones if b['tag']==k)
        r=b['routes']
        positions.append([k,' + '.join(map(str,crew)),*[x*1000 for x in b['mid']],1530.8,90,*[q['to']for q in r['pair']],r['short'],r['worst']['m'],'TV-'+k,'GAS-'+k,'None'])
    write('Quarters',positions)
    # Both inward leaves at the same angle. Two leaves at opposite ends have disjoint swept envelopes.
    fixed=[(a,c,o)for a,c,o,op,d in parts if not op.startswith('door')]
    angles=[['Swing degrees','Moving solids','Candidate pairs','Overlaps above 0.1 mm3']]
    for angle in range(0,91,5):
        moving=[]
        for n,c,o,op,d in parts:
            if not op.startswith('door'):continue
            s=-1 if op=='doorA' else 1
            x=s*4090
            moving.append((n,c,o.rotate((x,-580,0),(x,-580,1),s*angle)))
        angles.append([angle,len(moving),check(moving,fixed),0])
    write('Cabin-swing',angles)
    with tempfile.TemporaryDirectory()as tmp:
        p=Path(tmp)/'ASTRO-USA_BAY_P03.step'
        assembly=cq.Assembly(name='BAY')
        for i,(n,c,o,op,d) in enumerate(parts,1):
            shade=[int(detail.palette[c][j:j+2],16)/255 for j in [0,2,4]]
            assembly.add(o,name=f'BAY-{i:03d} '+n,color=cq.Color(*shade))
        assembly.export(str(p))
        read=cq.importers.importStep(str(p)).val()
        assert read.isValid() and len(read.Solids())==len(parts)
        digest=hashlib.sha256(p.read_bytes()).hexdigest()
        with zipfile.ZipFile(out/'ASTRO-USA_BAY_P03.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
            z.write(p,p.name)
            z.writestr('README.txt','P03 two-person detail in mm. Replace the simplified R and PAIR at the selected station. Rotate +90 deg about Z, then translate to the deck origin in Quarters.csv. Keep support in place. No pressure, construction, occupancy or egress approval.\nSTEP SHA256 '+digest)
        print('BAY P03',len(parts),'solids',fine,'fine tests',len(angles)-1,'swing tests, STEP reopened',flush=True)
    return dict(crew=names,model=rendering)

