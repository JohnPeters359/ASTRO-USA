"""Export AP214 archives, tessellated standalone viewer data and control schedules."""
import sys
sys.dont_write_bytecode=True
from check import *
def viewer():
    info={};parts={};poses=[];nominal=[];materials=[]
    for g,entries in groups.items():
        items=parts[g]=[]
        for i,(m,b) in enumerate(entries):
            if isinstance(b,list):items.append([m,*b]);continue
            v,t=b.tessellate(.5,.32);unique={};ref=[]
            for p in v:ref.append(unique.setdefault(tuple(round(u/1000,5)for u in p.toTuple()),len(unique)))
            items.append([m,[x for pt in unique for x in pt],[ref[x]for tri in t for x in tri]])
    for k in scenes:
        count=Counter()
        for tag,g,x,y,z,a,lv,roll in scenes[k]:
            poses.append([k,tag,g,x,y,z,a,roll,lv,'P01'])
            count.update(m for i,(m,_)in enumerate(groups[g])for _ in shape(g,i).Solids())
            if k not in ('LR1','LR2')or g not in ('R','AL','HUB'):continue
            for sign,end in [(-1,'A'),(1,'B')]:
                u=x+sign*2.745 if g=='AL'else x
                v=y+sign*(2.15 if g=='HUB'else -4.25 if a==180 else 4.25)if g!='AL'else y
                nominal.append([k,tag+'-'+end,*coord(u,v,F+(lv-1)*GAP),1.2,2.1,'Nominal portal. Verify opening and transfer.'])
            if g=='HUB':
                for end,h in [('LOW',.60),('TOP',6.09)]:nominal.append([k,'HUB-'+end,0,0,h,1.2,.9,'Secured axial provision'])
        for m,n in count.items():
            options={'frame rail foot':'Steel or aluminium framing. Size by reaction, anchor and soil analysis.',
            'skin cap neck hub jacket sleeve rib bulkhead riser join':'Metal shell assembly. Compare formed aluminium, liner and thermal protection. Thickness and joining open.',
            'floor path deck bridge step':'Removable non-slip deck. Verify impact, cleaning and load.',
            'tray leaf rack access case seat':'Washable removable furnishings or crop proxy. Check containment.',
            'door lug':'Interface or restraint allowance. Rated hardware pending.'}
            note=next((v for t,v in options.items()if m in t.split()),'Envelope or finish allowance. Select at detailed design.')
            materials.append([k,m,n,note,'Solid count only. No procurement release.'])
        if k in ('LR1','LR2'):
            rows=[r for r in links if r[0]==k];units=[u for u in racks if u[0]==k]
            info[k]=dict(links=len(rows),tel=sum(r[3].startswith('SLIDE')for r in rows),farm=sum(u[4]=='farm'for u in units),dry=sum(u[4]=='dry'for u in units),area=q(sum(u[-2]for u in units)))
            for r in rows:
                assert not r[11]or (r[12]==0 and q(2*r[10]-.40)==r[9])
    print(info,flush=True)
    old={(r['Case'],r['Door']):r for r in csv.DictReader(open('primary-habitat/layout/End-doors.csv',encoding='utf-8-sig'))if r['Case']in scenes}
    assert len(old)==len(nominal)==120
    for k,t,x,y,*_ in nominal:
        row=old[k,t];assert (float(row['Door X m']),float(row['Door Y m']))==(x,y)
    write('Link-modules',['Model','ID','Level','Definition','Function','X m','Y m','Floor m','Yaw deg','Span m','Nested shell m','Overlap m','Side ports','Units'],links)
    write('Link-furnishings',['Model','Parent','ID','Level','Use','X m','Y m','Floor m','Yaw deg','Wall sign','Rack m','Depth m','Tiers','Nominal shelf m2','Restriction'],racks)
    write('Placement-register',['Model','Tag','Definition','X m','Y m','Z m','Yaw deg','Roll deg','Level','Issue'],poses)
    write('Material-study',['Model','Layer','Solids','Candidate','Status'],materials)
    write('Door-datums',['Model','Door','X m','Y m','Z m','Width m','Height or axial depth m','Note'],nominal)
    out=dict(info=info,parts=parts,scenes=scenes,colors=colors,z=[F,F+GAP],links=links)
    Path('website/assembly-data.js').write_text('const ASSEMBLY='+json.dumps(out,separators=(',',':'))+';\n')
@lru_cache(None)
def component(g):
    out=defaultdict(list)
    for i,(m,_)in enumerate(groups[g]):out[m].append(shape(g,i))
    return {m:cq.Compound.makeCompound(a)for m,a in out.items()}
def export():
    rows=[]
    with tempfile.TemporaryDirectory() as d:
        for k in scenes:
            top=cq.Assembly(name='ASTRO-USA-'+k)
            for row in scenes[k]:
                tag,g=row[:2];sub=cq.Assembly(name=tag+'__'+g)
                for m,obj in component(g).items():
                    rgb=[int(colors[m][i:i+2],16)/255 for i in [0,2,4]]
                    sub.add(obj,name=m,color=cq.Color(*rgb))
                top.add(sub,loc=location(row))
            p=Path(d)/('ASTRO-USA_'+k+'_P01.step');top.export(str(p))
            archive=p.stem+'.zip'
            with zipfile.ZipFile(D/archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
                z.write(p,p.name)
                z.writestr('READ-ME.txt','ASTRO-USA '+k+' P01 / AP214 / mm / Z up. Spatial study only. No construction, loading, occupancy, pressure or flight approval. Align ZC01 and LR2 at the same origin.')
            assert b'AUTOMOTIVE_DESIGN'in p.read_bytes()
            n=sum(len(t[-1].Solids())for t in solids(k));ext=limits(solids(k))
            read=cq.importers.importStep(str(p)).val()
            b=read.BoundingBox()
            actual=coord(*(x/1000 for x in [b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax]))
            assert len(read.Solids())==n and ext==actual,(actual,ext,n,len(read.Solids()))
            rows.append([k,len(scenes[k]),n,*ext,hashlib.sha256(p.read_bytes()).hexdigest(),archive])
            print('Reopened STEP',rows[-1][:-2],flush=True)
    write('Assembly-register',['Model','Groups','Solids','Min X m','Max X m','Min Y m','Max Y m','Min Z m','Max Z m','STEP SHA256','Archive'],rows)
if __name__=='__main__':
    if '--viewer'not in sys.argv:export()
    viewer()
