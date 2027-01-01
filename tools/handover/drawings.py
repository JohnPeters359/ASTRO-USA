"""Editable metre-based coordination overlays. Drawing coordinates are hub coordinates."""
from analyze import *
import ezdxf.zoom
from ezdxf.enums import TextEntityAlignment as Align
g=js('handover-data')
reg=[]
for no,title,scope in [
 ('C-2701','ZUCROW SITE','M23 land allocation, boundary trace and access checks'),
 ('A-2702','HABITAT AND DISCHARGE','ZR7 room and threshold envelopes with conceptual folded ramps'),
 ('C-2703','COVER AND SOLAR','Upper maintenance envelopes, air points and vertical references')]:
    doc=ezdxf.new('R2010',units=ezdxf.units.M);ms=doc.modelspace()
    layers={'ID':7,'NOTE':7,'REF':8,'LIMIT':30,'BOUNDARY':3,'ROVER':40,'CTRL':4,'PV':151,'UPPER':165,'BRUSH':5,'RIM':94,'TOE':33,'AIR':1,'HUB':2,
        'FARM':4,'CORE':3,'ROUTE':8,'LOCK':5,'EVA':6,'RAMP-STUDY':30,'CONFLICT':1,'DIM':143,'GAP':1,'ZONES':7}
    for l,i in layers.items():doc.layers.add(l,color=i)
    def line(k,u,v):ms.add_line(u,v,dxfattribs={'layer':k})
    def poly(k,p,closed=True):ms.add_lwpolyline(p,close=closed,dxfattribs={'layer':k})
    def rect(k,*b):poly(k,box(*b))
    def txt(s,x,y,h=1,k='ID',angle=0,center=True):
        ms.add_text(s,height=h,rotation=angle,dxfattribs={'layer':k}).set_placement((x,y),align=Align.MIDDLE_CENTER if center else Align.MIDDLE_LEFT)
    def badge(x,y,r,s):
        ms.add_circle((x,y),r,dxfattribs={'layer':'GAP'})
        txt(s,x,y,r*.7,'GAP')
    def dim(x,y,x2,y2,off,vertical=False):
        if vertical:
            u=(off,y);v=(off,y2);a=ms.add_linear_dim(base=u,p1=(x,y),p2=(x2,y2),angle=90,override={'dimtxt':1.12,'dimasz':.8,'dimdec':2,'dimexo':.4},dxfattribs={'layer':'DIM'})
        else:
            u=(x,off);v=(x2,off);a=ms.add_linear_dim(base=u,p1=(x,y),p2=(x2,y2),angle=0,override={'dimtxt':1.12,'dimasz':.8,'dimdec':2,'dimexo':.4},dxfattribs={'layer':'DIM'})
        a.render()
    def loop(radius):
        return [[-29+radius*math.cos(t),121+s+radius*math.sin(t)]for s,a0 in [(13.5,0),(-13.5,math.pi)]for t in [a0+j*math.pi/64 for j in range(65)]]
    site=no=='C-2701'
    if site:
        poly('BOUNDARY',g['trace'])
        for i,(x,y)in enumerate(g['trace']):txt('V'+str(i+1),x+1,y+4,2.1,'BOUNDARY')
        for z in g['site']:
            x,y,w,h=[z[k]for k in ('x','y','width','depth')]
            rect('CTRL' if z['id']in ['MC','MA']else 'ZONES',x,y,w,h)
            if z['id']not in ['N','H','RV','PV1','PV2']:txt(z['id'],x+w/2,y+h/2,1.45)
        for k in (30,34,38):poly('ROVER',loop(k))
        rect('ROVER',*g['track']['approach']);rect('ROVER',-3,54.24,6,6.76)
        txt('RV',-29,121,3.5);txt('H',0,-10,2.5)
        for i,x in enumerate((0,150)):txt('PV'+str(i+1)+' / 4256',x,-229+i*2,2.6)
        for i,p in enumerate([(74,4,75,4),(155,-40,155,1),(110,-7,110,1),(67,-81,79,-81)]):
            x,y,u,v=p;line('GAP',(x,y),(u,v));badge((x+u)/2,(y+v)/2,2.55,str(i+1))
        notes=['PROPOSED PLOT ONLY / SITE RIGHTS AND BOUNDARY OPEN','V1-V7  Image trace and proposed outer fence. No internal fence.',
            'H  148 x 132 m pad  /  T  transfer  /  Y  50 x 60 m crew yard',
            'RV  110 x 120 m course  /  8 m lane  /  R34 centre line',
            'MC  8 x 6 m control building  /  MA  south apron',
            '1  Pad to response strip  1 m   |   2  MC to strip  41 m',
            '3  Yard to strip  8 m   |   4  Transfer to PV2  12 m',
            'Red marks show gaps between zones, not approved paths.',
            'Confirm gates, access, fire routes, laydown and battery plant.']
        dim(-74,59,74,59,65);dim(-74,-73,-74,59,-80,True)
    else:
        rect('ZONES',-74,-73,148,132)
        dim(-74,59,74,59,64);dim(-74,-73,-74,59,-80,True)
    for k in ('toe','rim'):poly(k.upper(),g[k])
    if no!='A-2702':
        for (k,x,y,w,h,n),(_,a,b,c,d)in zip(g['racks'],g['sweeps']):
            if k.startswith('PV')and not site:continue
            rect('PV' if k.startswith('PV') else 'UPPER',x,y,w,h)
            if not site or k.startswith('PV'):rect('BRUSH',a,b,c-a,d-b)
    if no=='A-2702':
        poly('LIMIT',corners(g['bb']))
        dim(-65,-67,65,-67,-78);dim(65,-67,65,54.24,80,True)
        for x,y,u,v in g['paths']:line('ROUTE',(x,y),(u,v))
        for tag,x,y,w,h,z,*_ in g['bays']:
            rect('CORE' if z=='C'else 'FARM',x-w/2,y-h/2,w,h)
            txt(tag,x,y,.55,'ID',90 if h>w else 0)
        for t in g['tunnels']:
            (x,y),(u,v)=t['a'],t['b']
            txt(t['tag'],(x+u)/2+.55,(y+v)/2+.55,.58,'ID',90 if x==u else 0)
        for k,x,y,i,j,u,v,w in g['exits']:
            poly('RAMP-STUDY',corners([i,j,u,v]));txt(k,x,y,.43,'RAMP-STUDY')
        for i,r in enumerate(g['conflicts']):
            x,y,u,v=[r[t]for t in ['west','south','east','north']]
            poly('CONFLICT',corners([x,y,u,v]));line('CONFLICT',(x,y),(u,v));line('CONFLICT',(x,v),(u,y))
            badge((x+u)/2,-48,1.45,'X'+str(i+1))
        notes=['82 ROOMS / 3 x 22 FARM BAYS + 16 CENTRAL ROOMS','A-2301 for equipment and doors. Keep only one ZR7 M23.',
          'North lock serves separate rover and EVA ports.',
          'No independent exit credit for either port.',
          'Orange footprints show folded ramp studies only.',
          'X1  W-X1A / S-X1B     X2  E-X1B / S-X1A',
          'Each pair overlaps by 19.36 m2. Redesign required.',
          'All 14 discharges beyond threshold remain open.',
          'Limit line = STEP extent. Dimensions refer to envelopes.']
    for k,t in [('ROVER','rover'),('EVA','eva'),('LOCK','lock')]:
        for p in g[t]:poly(k,p,len(p)>2)
    if no=='C-2703':
        for tag,x,y,h,_ in g['risers']:
            ms.add_circle((x,y),.47,dxfattribs={'layer':'AIR'})
            txt(tag+' +'+str(h),x,y+1.3,.58,'AIR')
        notes=['PLAN APPLIES TO BOTH COVERED OPTIONS / NO OPEN ROOF PV',
            'UPPER  1530 x 440 W   |   BRUSH  108 moving envelopes',
            'Ground brush travel is on C-2701.',
            '12 in   crest +6.3948   PV +8.7085   brush +8.8068 m',
            '36 in   crest +7.0044   PV +9.3181   brush +9.4164 m',
            'The cover STEP is an open skin. No support steel is shown.',
            'A separate trial deck adds 0.92 m. Re-coordinate heights.',
            'The five service axes are references only. Check airflow.',
            'Toe margin S / W / E  0.50 m. Resolve drainage and access.']
    line('HUB',(-1.3,0),(1.3,0));line('HUB',(0,-1.3),(0,1.3))
    x,y,h=(172,231,2.25)if site else(89,59,.95)
    txt(no+'   /   '+title,x,y,h*1.52,'NOTE',center=False)
    for i,s in enumerate(['ASTRO-USA    SEARCH    /    ZR7 M23 + ZC01 M23    /    2027-01-01','COORDINATION ONLY   /   NOT FOR CONSTRUCTION',
                         'Metres. +Y study north. Hub (0,0) = plot (91,231).','Multiply DXF by 1000 to align with STEP millimetres.','',*notes]):
        txt(s,x,y-(i+1)*h*2.6,h,'NOTE' if i!=1 else 'GAP',center=False)
    k=50 if site else 10
    line('DIM',(x,y-42*h),(x+k,y-42*h))
    for u in [0,k/2,k]:line('DIM',(x+u,y-42.5*h),(x+u,y-41.5*h))
    txt(str(k)+' m',x+k/2,y-44*h,h,'DIM')
    ezdxf.zoom.extents(ms,factor=1.06);path=OUT/(no+'.dxf');doc.saveas(path)
    saved=ezdxf.readfile(path);audit=saved.audit();assert not audit.errors and not audit.fixes
    reg.append(dict(file=path.name,purpose=scope,units='m',datum='Hub XY, study north +Y',entities=len(saved.modelspace()),status='Coordination only'))
table('Drawing-index',reg)
print(reg)
