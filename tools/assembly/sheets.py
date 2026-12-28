"""Review drawings B-300 to B-312. Shared sheet style with A-200."""
import csv,sys,json
from pathlib import Path
D=Path("primary-habitat/assembly")
def data(path):return json.loads(Path(path).read_text().split("=",1)[1].strip().rstrip(";"))
def centered(x,y,w,h):return [x-w/2,y-h/2,w,h]
import ezdxf, zipfile
from ezdxf.enums import TextEntityAlignment as Align
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
logos=[ImageReader(Image.open('website/'+n+'.webp').convert('RGBA')) for n in ('astro-usa','search')]
W,H=2592,1728
ink='#142f49';teal='#006b62';blue='#225788';gold='#95631d';red='#a33e2e';gray='#48627a'
line='#b2c8d5';ice='#eff5f8';mint='#d4ede5';sand='#fbefcc';tint='#dcebf6';pink='#fbe7df';white='#ffffff'
stem='ASTRO-USA_Assembly_Review'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Habitat common assembly   •   06')
c.setAuthor('ASTRO-USA   /   Purdue SEARCH team review')
def word(x,y,t,s=24,f='r',col=ink,maxw=None,align='l',angle=0):
    t=str(t)
    if maxw and fm.stringWidth(t,f,s)>maxw:
        s*=maxw/fm.stringWidth(t,f,s)
    if s<10:raise ValueError((t,s))
    c.saveState();c.translate(x,y);c.rotate(angle);c.setFillColor(color(col));c.setFont(f,s)
    {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[align](0,0,t);c.restoreState()
def para(x,y,w,t,s=24,col=gray,f='r',h=None):
    k=''
    for a in t.split()+[None]:
        q=k+' '+a if k and a else a
        if a and fm.stringWidth(q,f,s)<=w:k=q;continue
        word(x,y,k,s,f,col);y-=h or s*1.40;k=a
    return y
def path(pts,col=ink,width=2,fill=None,dash=None,close=False):
    c.saveState();c.setLineWidth(width);c.setStrokeColor(color(col))
    if dash:c.setDash(dash)
    if fill:c.setFillColor(color(fill))
    p=c.beginPath();p.moveTo(*pts[0])
    for q in pts[1:]:p.lineTo(*q)
    if close:p.close()
    c.drawPath(p,stroke=1,fill=int(bool(fill)));c.restoreState()
def rect(x,y,w,h,fill=white,edge=None):
    c.setFillColor(color(fill));c.setStrokeColor(color(edge or fill))
    c.rect(x,y,w,h,stroke=int(bool(edge)),fill=1)
def title(j,code,name,typ,scale=0):
    c.bookmarkPage(code);c.addOutlineEntry(code+'   '+name,code)
    rect(32,32,W-64,H-64,white,ink)
    for i,l in enumerate(logos):c.drawImage(l,62+i*120,1559,112,116,mask='auto',preserveAspectRatio=True)
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     ASSEMBLY REVIEW',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,'06     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P01      /      27 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / 13',33,'m',ink,220,'r')
def note(x,y,w,head,body,n='',s=24):
    if n:word(x,y,n,21,'m',teal)
    word(x+(64 if n else 0),y,head,30,'h',ink,w-70)
    return para(x,y-44,w,body,s)
def table(x,y,widths,rows,height=65,s=23):
    for i,row in enumerate(rows):
        rect(x,y-height,sum(widths),height-1,ink if not i else ice if i%2 else white)
        xx=x
        for j,(width,t) in enumerate(zip(widths,row)):
            col=white if not i else red if str(t).startswith('−') else ink
            word(xx+14,y-height*.5-s*.33,t,s,'b' if not i or j==0 else 'r',col,width-28)
            xx+=width
        y-=height
    return y
class Plate:
    def __init__(self,code,scale):
        self.d=ezdxf.new('R2013',units=6,setup=True);self.d.header['$LUNITS']=2;self.d.header['$LUPREC']=4
        self.m=self.d.modelspace();self.k=72/(.0254*scale);self.code=code
        for name,ci in [('BAY',5),('UPPER',6),('RACK',3),('WALL',3),('REACH',8),('FREE',8),('POWER',4),('SPINE',30),('SERVICE',5),('RISER',4),('DOOR',1),('PORT',1),('EGRESS',3),('FUTURE',8),('YARD',30),('SHELL',5),('EXITS',1),('PAD',8),('PROFILE',5),('PACK',3),('CASE',4),('CLEAR',2),('HOLD',1),('NOTE',7),('DIMS',7),('AXIS',8)]:
            self.d.layers.add(name,color=ci)
        self.origin(70,234)
    def origin(self,x,y):self.x=x;self.y=y
    def xy(self,x,y):return self.x+x*self.k,self.y+y*self.k
    def poly(self,pts,lay='PROFILE',col=blue,fill=None,close=False,dash=None,weight=3):
        path([self.xy(*p)for p in pts],col,weight,fill,dash,close)
        self.m.add_lwpolyline(pts,close=close,dxfattribs={'layer':lay,'linetype':'DASHED' if dash else 'BYLAYER'})
    def box(self,x,y,w,h,lay='PACK',col=teal,fill=mint,dash=None):
        self.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],lay,col,fill,True,dash)
    def circ(self,x,y,r,lay,edge,fill):
        c.setStrokeColor(color(edge));c.setLineWidth(2.7);c.setFillColor(color(fill))
        c.circle(*self.xy(x,y),r*self.k,fill=1);c.setLineWidth(1)
        self.m.add_circle((x,y),r,dxfattribs={'layer':lay})
    def tx(self,x,y,t,size=20,col=ink,w=None,f='b'):
        a,b=self.xy(x,y);size=min(size,w*self.k/fm.stringWidth(t,f,1)) if w else size
        word(a,b-size*.34,t,size,f,col,None,'c')
        self.m.add_text(t.replace('×','x').replace('•','-').replace('−','-'),height=size*.68/self.k,dxfattribs={'layer':'NOTE'}).set_placement((x,y),align=Align.MIDDLE_CENTER)
    def dim(self,start,end,level,at,v=False,dec=2):
        def pt(a,b):return (b,a) if v else (a,b)
        k=self.k;sg=1 if at>=level else -1
        for z in (start,end):
            a,b=self.xy(*pt(z,at));path([self.xy(*pt(z,level+sg*3/k)),self.xy(*pt(z,at+sg*7/k))],gray,1)
            path([(a-6,b-6),(a+6,b+6)],blue,2)
        path([self.xy(*pt(z,at))for z in (start,end)],blue,1.4)
        x,y=self.xy(*pt((start+end)/2,at+12/k))
        word(x+5*v,y-4*(not v),f'{end-start:.{dec}f}',18,'m',blue,(end-start)*k-5,'c',90*v)
        self.m.add_linear_dim(base=pt(start,at),p1=pt(start,level),p2=pt(end,level),angle=v*90,
            override={'dimtxt':13/k,'dimasz':5/k,'dimdec':dec,'dimdsep':46,'dimzin':0,'dimexe':5/k,'dimexo':3/k,'dimgap':3/k,'dimtad':1},
            dxfattribs={'layer':'DIMS'}).render()
    def finish(self,note=(-38,-46)):
        from ezdxf import zoom
        self.d.layers.add('REVIEW',color=1)
        self.m.add_text('ASTRO-USA | '+self.code+' | P01 | METRES | STUDY ONLY - NO BUILD OR OCCUPANCY RELEASE',height=16/self.k,
                        dxfattribs={'layer':'REVIEW'}).set_placement(note)
        zoom.extents(self.m)
        assert not self.d.audit().errors
        self.d.saveas(D/(self.code+'.dxf'))
        c.showPage()

# H is the drawing height in this file. Geometry constants stay in model.py.
P=data("website/layout-data.js")["cases"]
violet='#705592';lav='#eae3f5';teal2='#007360';orange='#af5427'
def sheet(i,head,cat,scale):
    code=f'B-{300+i}';title(i+1,code,head,cat,scale)
    return Plate(code,scale)
def col(x,y,w,notes,sz=21):
    for i,(name,t) in enumerate(notes,1):y=note(x,y,w,name,t,f'{i:02}',sz)-40
    assert y>102,(name,y)
def panel():
    path([(1670,214),(1670,1484)],line)
def box(a,b,layer,edge,fill=None,dash=None,lw=2):
    x,y,w,h=b
    a.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],layer,edge,fill,True,dash,lw)
def mid(b):return b[0]+b[2]/2,b[1]+b[3]/2
def label(a,b,t,sz=17,col=ink):
    a.tx(*mid(b),t,sz,col,b[2]-.25)
def band(a,b,c,lay,cl,w=1.7,dash=None):
    a.poly([b,c],lay,cl,dash=dash,weight=w)
def port(a,p,ax,w=1.2):
    x,y=p
    if ax=='Y':band(a,(x-w/2,y),(x+w/2,y),'DOOR',orange,5)
    else:band(a,(x,y-w/2),(x,y+w/2),'DOOR',orange,5)

art=Path(sys.argv[1]);F=1.5308
def pic(name,x,y,w):
    rect(x,y,w,w*.74,'#132e45')
    c.drawImage(ImageReader(str(art/(name+'.png'))),x,y,w,w*.74,mask='auto')
def cut(a,x,y,w,h,fill=tint,edge=blue,layer='SHELL',dash=None):
    box(a,centered(x,y,w,h),layer,edge,fill,dash,1.8)
def notes(rows):col(1712,1450,804,rows,21)
def plate(i,title,category,k,x,y):
    a=sheet(i,title,category,k);panel();a.origin(x,y);return a
def linebox(x,y,w,h,t):
    rect(x,y,w,h,ice);para(x+22,y+h-40,w-44,t,22)
title(1,'B-300','Primary habitat   /   Cylindrical assembly','Spatial coordination')
pic('complete',78,307,1568)
word(96,1451,'LR2    /    SIX CREW    •    TWO LEVELS    •    39 PRIMARY POSITIONS',22,'m',white)
word(90,245,'Green rings mark food bays. Violet rings mark upper rooms. The telescoping links have blue sleeves and gold collars.',21,'r',gray,1540)
notes([('One geometry for three settings','Use the same cylindrical passage layout at Purdue and in the Moon and Mars studies. The Purdue mock-up tests fit, access and human factors. Space use needs independent pressure, thermal, life safety and structural verification.'),
 ('Start with the pilot','LR1 connects 19 primary positions. Add 20 growing bays to reach LR2. The revised 90 × 76 m Zucrow pad keeps clearance around the optional end landings. Confirm legal access and site compatibility.'),
 ('Read the model','The four habitat STEP packages and the Zucrow context use millimetres. Import LR2 and ZC01 together with coincident origins. Use metres for the DXFs and schedules.'),
 ('Inspect the links','B-310 covers circular cross sections. B-311 covers sliding sleeves, crops and lockers. B-312 shows the Zucrow site. The estimates represent fit only. No capacity, occupancy or fabrication approval follows.')])
c.showPage()
a=plate(1,'Transport   /   Three packed envelopes','PACK   •   separate samples',40,864,578)
for x,r,z,t in [(-5.75,2.25,9.20,'R'),(0,2.25,6.19,'HUB'),(5.65,2.10,6.19,'AL')]:
    cut(a,x,.20,r*2,.4,ice,gray)
    cut(a,x,z/2+.20,r*2,z-.40)
    for h in (.475,z-.075):cut(a,x,h,r*2,.15,sand,orange)
    a.tx(x,min(4,z*.55),t)
    a.dim(x-r,x+r,0,-.74);a.dim(0,z,x-r,x-r-.51,True)
pic('kit',1710,910,798)
col(1712,850,794,[('Envelope per sample','R is 4.50 × 8.80 m, the hub is 4.50 × 5.79 m and AL is 4.20 × 5.79 m before the 0.40 m adapter. Caps, circular restraints and four rail spaces are illustrative.'),
 ('Carrier review','Obtain measured mass, inertia, load paths and access for each item. These are separate packages. Frames, links, fit-out, propulsion and unloading equipment require additional allocations.')],21)
table(100,452,[336,385,419,373],[['Sample','Rigid body','With restraints','Pilot / expanded'],['Reference','4.30 × 8.50','4.50 × 8.80','17 / 37'],['Vertical hub','4.30 × 5.49','4.50 × 5.79','1 / 1'],['Lock','4.00 × 5.49','4.20 × 5.79','1 / 1']],56,21)
a.finish((-8,-1.5))
a=plate(2,'Deployed bay   /   Floor and connections','R   •   local longitudinal section',24,875,540)
for base in [0,5.1]:
    cut(a,0,base,8.5,4.3)
    cut(a,0,base,8.26,4.06,white,blue)
    for d in [-1,1]:
        if base:cut(a,0,base+d*1.3,6,.6,mint,teal,'RACK')
        port(a,(d*4.25,base if base else -.1692),'X')
    if not base:cut(a,0,-1.2792,8.26,.12,ice,gray,'PROFILE')
    a.tx(0,base,'PLAN     /     2.00 m rack aisle' if base else 'SECTION     /     floor at 1.5308 m above grade',20,teal)
    a.dim(-4.25,4.25,base+2.15,base+2.52)
a.dim(-1.2192,1.2192,4.25,4.84,True,4);a.dim(-3.60,3.60,-2.15,-2.50)
pic('set',1710,909,796)
col(1712,840,794,[('Set out A and B','A is the inboard end at local −4.25 m, B the outer end at +4.25 m. Both are opaque, bidirectional and connectable. End door offsets follow the handedness of each row.'),
 ('Support and maintain','Support stations are at 4.25 × 0.69 = 2.9325 m either side of centre. Confirm lifting access, hold-downs and a removal path. The 7.20 m usable room length excludes end zones.')],21)
a.finish((-4.5,-2.9))
a=plate(3,'Stack section   /   Independent supports','C-A3 and C-A4   •   end view',29,548,358)
for x,t in [(0,'A3'),(5.5,'A4')]:
    for j in [-1,1]:
        cut(a,x+j*2.43,.125,.48,.25,ice,gray,'PROFILE')
        cut(a,x+j*2.43,2.65,.245,4.80,lav,violet,'PROFILE')
        cut(a,x+j*1.32,.30,.48,.60,ice,gray,'PROFILE')
    cut(a,x,5.23,5.12,.36,lav,violet,'PROFILE')
    for z,head in [(2.75,'C-'),(7.85,'U-')]:
        a.circ(x,z,2.15,'SHELL',blue,tint);a.circ(x,z,2.03,'CLEAR',blue,white)
        band(a,(x-1.60,z-1.2192),(x+1.60,z-1.2192),'CLEAR',teal,3)
        a.tx(x,z,head+t)
band(a,(-3,0),(8.50,0),'PROFILE',ink,2)
a.dim(0,5.50,10,10.65);a.dim(0,10,-2.67,-3.24,True);a.dim(F,F+5.1,7.2,8.44,True)
a.dim(-2.43,2.43,0,-.60);a.dim(2.15,3.35,8.0,8.78)
notes([('Reserve independent load paths','Four posts at each upper bay flank the lower shell. The 0.80 m vertical interval includes 0.15 m between crown and beam, a 0.36 m beam and the 0.29 m seat envelope.'),
 ('Read the narrow gap','The 1.20 m barrel gap narrows to 0.395 m between adjacent posts and 0.16 m between their bases. Exclude both spaces from the personnel access plan. Verify inspection and servicing from an accessible side.'),
 ('Retain the usable room','A radial allowance of 0.120 m covers multiple layers. The room target is 3.20 × 2.4384 m in section. Lower supplies and vertical farming should stay out of the upper dry level.'),
 ('Before detailing','Obtain actual wet loads, live loads, reactions, sway, bracing, fire protection, connections, geotechnical data and removal clearances. No member rating or anchorage is assigned.')])
a.finish((-3,-1.2))
a=plate(4,'Two-way ends   /   A and B','Typical interface',27,871,927)
for d,t in [(-1,'A'),(1,'B')]:
    x=d*3.28
    a.circ(x,2.15,2.15,'SHELL',blue,tint);a.circ(x,2.15,2.03,'CLEAR',blue,white)
    cut(a,x,2.15-.1692,1.20,2.10,sand,orange,'DOOR')
    band(a,(x-1.60,.9308),(x+1.60,.9308),'CLEAR',teal)
    a.tx(x,2.15,t,28,orange)
    a.dim(x-.6,x+.6,3.0308,3.47);a.dim(.9308,3.0308,x+.6,x+1.13,True);a.dim(x-2.15,x+2.15,0,-.45)
cut(a,0,-3.58,4,4.44,ice,gray,'SPINE')
for d,t in [(-1,'F-A7     /     B'),(1,'A     /     F-C1')]:
    cut(a,d*4.39,-3.58,4.78,4.3);cut(a,d*4.44,-3.58,4.68,3.2,white,teal,'CLEAR')
    for j in [-1,1]:cut(a,d*5.00,-3.58+j*1.3,3.50,.60,mint,teal,'RACK')
    port(a,(d*2,-3.58),'X');a.tx(d*4.11,-3.58,t,21)
a.dim(-2,2,-5.8,-6.21);a.dim(2,3.25,-4.56,-5.34);a.tx(0,-3.58,'ROUND LINK',19,blue)
notes([('Read the partial plan','From F-A7-B cross 4.00 m to F-C1-A. The 3.80 m cylindrical connection and 0.10 m port stand-off per side share the same floor. Each branch passes through a 2.50 m nominal bore.'),
 ('Preserve both directions','A and B identify locations. Decide the leaf, travel, handing, controls, fit, latch force, assisted return and access after the mock-up. No swing direction is assumed.'),
 ('Keep the approach clear','A 6 m bank starts 4.25 − 3.00 = 1.25 m from the outer face. End posts start nearer the door. The bay’s 7.20 m usable length allows 0.60 m beyond each tray bank.'),
 ('Protect the exit during growth','F-C1 occupies the former X3 landing at F-A7. F-D8 similarly changes X4 at F-B7. Establish a verified alternate before retiring any existing route. Keep X1 and X2 independent.'),
 ('Check continuous containment','A cylinder requires reinforced port transitions, pressure closure, load paths and seals. The visible collar represents space for these features. No hermetic joint has been designed.')])
a.finish((-6,-6.8))

a=plate(5,'Assembly plan   /   Pilot to expanded build','LR2   •   lower plan',174,752,860)
s=P['LR2'];original={b['tag']for b in P['LR1']['bays']}
for (x,y),(u,v)in s['lines'][0]:cut(a,(x+u)/2,(y+v)/2,abs(u-x)+4,abs(y-v)+4,ice,line,'SPINE')
for j,b in enumerate(s['stairs']):
    a.circ(*mid(b),2.25,'RISER',violet,lav);label(a,b,'S'+str(j+1))
for j,b in enumerate(s['exits']):
    box(a,b,'EXITS',red,pink);label(a,b,'X'+str(j+1),16,red)
for b in s['bays']:
    x,y=b['mid'];t=b['tag'];new=t not in original
    if b['level']==2:cut(a,x,y,3.92,8.08,None,violet,'UPPER',[6,4]);continue
    cut(a,x,y,4.3,8.5,mint if new else tint,teal if new else blue,'BAY');a.tx(x,y,t,17,ink,3.9)
    for j,p in enumerate(b['doors']):port(a,p,'Y');a.tx(x,p[1]+(y-p[1])*.22,'AB'[j],13,orange)
for t in s['dual']:box(a,t['apron'],'EXITS',orange,sand,[5,4]);label(a,t['apron'],t['id'],15,red)
a.circ(0,0,2.15,'SHELL',blue,tint);a.tx(0,0,'HUB',15)
box(a,s['lock'],'SHELL',orange,pink);label(a,s['lock'],'AL',17)
box(a,s['apron'],'YARD',gray,ice);label(a,s['apron'],'APRON',16,gray)
a.dim(-28.4,40.89,-31.25,-37);a.dim(-31.25,31.25,-25.4,-32,True)
a.dim(-25.40,25.40,31.25,37);a.dim(25.40,30.89,2,7);a.dim(30.89,40.89,5,7)
notes([('Use one datum','The hub axis at grade is the origin. Blue bays stay in place. Green bays are new. Purple dashes indicate upper dry rooms. Pale strips reserve the round carriers and their branches.'),
 ('Pilot configuration','Set 11 lower and six upper bays plus the vertical hub and airlock. Include outer F-A8 and the northern farm row connection. The pilot omits the far southern row and two side extensions.'),
 ('Growth to 39 primary positions','Add 20 farm bays. Remove or relocate the passage racks where new doors open. Support each new bay before relying on it. Recheck routes, isolation and controls after each change.'),
 ('Reserve a larger service strip','The expanded footprint with both optional end landings is 68.50 m deep. A 70 m pad leaves 0.75 m at either end. B-312 proposes 76 m, leaving 3.75 m each. Neither margin establishes required fire or vehicle clearance.'),
 ('Follow the interfaces','See A-213 for blocked links, B-306 for the parked rover and B-310 to B-311 for the modules between bays. Verify the final connection to the terrain yard.')])
a.finish((-32,-39))
a=plate(6,'Hub, lock and parked rover','Plan details',28,880,476)
a.circ(0,6.58,2.15,'SHELL',blue,tint);a.circ(0,6.58,2.03,'SHELL',blue,white)
cut(a,0,6.58,1.2,.90,sand,orange,'PORT')
for d in [-1,1]:
    cut(a,d*1.42,6.58,.50,1.46,ice,blue,'SERVICE');cut(a,0,6.58+d*2.14,1.19,.22,mint,teal,'SPINE')
    port(a,(0,6.58+d*2.15),'Y')
a.dim(-.6,.6,7.03,7.73);a.dim(6.13,7.03,.6,.99,True)
a.dim(4.43,8.73,-2.15,-2.85,True);a.dim(-2.15,2.15,4.43,3.86)
a.tx(-4.88,7.24,'VERTICAL HUB',22,teal);a.tx(-4.88,6.65,'Secured axial pair',19,gray)
a.tx(4.03,7.24,'+Y     /     B',20,teal);a.tx(4.03,6.65,'−Y     /     A',20,teal)
cut(a,-5.75,.70,4,4.14,ice,gray,'SPINE');cut(a,-1.005,.70,5.49,4,tint,blue)
cut(a,-1.005,.70,5.25,2.8,white,teal,'CLEAR')
for z,t in [(-3.75,'A'),(-1.005,'MID'),(1.74,'B')]:
    port(a,(z,.70),'X');a.tx(z-.36,.79,t,17,orange)
for i in range(3):cut(a,2.44+i*1.1,.70,1.4,3.02-i*.18,sand,orange,'PORT')
a.tx(3.54,.70,'SLEEVE',18,orange);a.tx(-5.75,.70,'LINK',18,gray)
a.dim(-3.75,1.74,-1.30,-1.93);a.dim(1.74,5.34,-.60,-1.93)
a.dim(-1.30,2.70,1.74,6.0,True);a.tx(3.52,2.66,'ROVER SIDE',18,gold)
notes([('Secure the axial doors','The hub runs from Z 0.60 to 6.09 m. The upper and lower provisions are 1.20 × 0.90 m. A deck cover protects the lower location. No open pit, ladder path or roof exit is assumed.'),
 ('Resolve the thresholds','The hub exterior reaches Y ±2.15 m. The link port faces sit at ±2.25 m. Check the short bridge, edge protection, support, tolerances and assisted turning.'),
 ('Two-zone airlock','Centre the lock at X 28.145 m. A sits at 25.40 m and B at 30.89 m. The study uses a 2.80 m usable width proxy. Test the divider, rescue path and suit clearances before detailing interlocks.'),
 ('Stationary rover interface','Three 1.40 m cylinders with 0.30 m overlap at two joints reach 3.60 m. X ends at 34.49 m. The remaining 6.40 m of apron precedes turning, vehicle and safety allowances. No motion or pressure operation is authorized.'),
 ('Next review','Check a physical connection template, port fit, emergency release and vehicle envelope. Coordinate the yard and separate vehicle course with campus operations.')])
a.finish((-7,-2.45))
title(8,'B-307','Walkthrough   /   Bay to working passage','CAD views')
for i,(name,headline,desc) in enumerate([
 ('farm','01    /    Isolate F-C1','Inspect the 6 m rack banks and end posts. Reserve space for trays, drains and inspection without losing access.'),
 ('inside','02    /    Face door B','The virtual eye is 1.58 m above the deck. Walk to either opening. The mock-up must test turning and assisted return.'),
 ('floor','03    /    Walk the link','This is the lower side connection T1-1-02. Lower racks are removable. Upper links show lockers to keep wet loads downstairs.')]):
    x=78+i*820;pic(name,x,875,786);word(x,810,headline,30,'h',ink,761);para(x,760,760,desc,22)
linebox(78,263,2430,246,'In the CAD viewer select Walk inside and focus the model. Use WASD to move and drag to look. Change floor jumps between the nearest stair entries and omits the vertical journey. The movement mask assumes open hatches. It cannot establish accessibility, evacuation capacity, door motion, pressure cycles or safe occupancy. Outdoor walking and rover driving belong to the later game stage.')
c.showPage()
title(9,'B-308','Calculation appendix   /   Dimensions and fit','P01   •   arithmetic')
rows=[['Model','Groups','Solids','X span','Y span','Z span','Basis']]
for row in csv.reader((D/'Assembly-register.csv').open(encoding='utf-8-sig')):
    if row[0]=='Model':continue
    rows.append(row[:3]+[f'{float(row[j+1])-float(row[j]):.3f}'for j in [3,5,7]]+[{'LR1':'Pilot solids','LR2':'Expanded solids','PACK':'Three separate samples','DEPLOY':'Three supported samples'}[row[0]]])
table(85,1479,[279,268,232,315,315,319,698],rows,62,22)
col(88,1064,1130,[
 ('Build the transport envelope','Packed R diameter = 4.30 + 2 × 0.10 = 4.50 m. Packed length = 8.50 + 2 × 0.15 = 8.80 m. The 0.40 m base raises the top to 9.20 m. Use 5.49 + 0.30 + 0.40 = 6.19 m for the hub and lock.'),
 ('Set the levels','Floor = 0.60 + 4.30 / 2 − 1.2192 = 1.5308 m. Upper floor = 1.5308 + 5.10 = 6.6308 m. Crown = 0.60 + 2 × 4.30 + 0.80 = 10.00 m. Ideal corner gap = 2.15 − 0.12 − √(1.60² + 1.2192²) = 0.0184 m.'),
 ('Check the supports','Post gap = 5.50 − 2 × 2.43 − 0.245 = 0.395 m. Footing gap = 5.50 − 2 × 2.43 − 0.48 = 0.16 m. Use the narrower gaps when deciding where to place service access.')],22)
col(1328,1064,1160,[
 ('Count the end doors','LR1 uses 17 horizontal bays and a lock, giving 2 × 18 = 36 doors. LR2 uses 37 bays and a lock, giving 2 × 38 = 76. Add two side portals and a secured axial pair at the hub for 40 or 80 nominal interfaces.'),
 ('Count rack area once','Farm aisle = 3.20 − 2 × 0.60 = 2.00 m. Each bay has 2 banks × 3 tiers × 6.00 × 0.60 = 21.60 m². LR1 has 6 × 21.60 = 129.60 m². LR2 has 26 × 21.60 = 561.60 m². B-311 calculates the additional link areas.'),
 ('Round up for planning','Width = 40.89 − (−28.40) = 69.29 m. LR2 solids span 2 × 31.198 = 62.396 m. Reserve 62.50 m for port faces. LR1 runs from −18.75 to +31.198 m. Reserve 50 m. X3 and X4 would add 3 m per end to LR2.')],22)
c.showPage()
title(10,'B-309','Review limits   /   Evidence still needed','Issue register')
checks=[['01','End faces','120 nominal records across LR1 and LR2.','Fit, assist, close, latch and reopen at full scale.'],
 ['02','Hub axial pair','Protected central deck and end covers.','Check rescue access, seals and the load-bearing cover.'],
 ['03','Frame','Outboard posts, beams and support seats.','Size connections, bracing, ground supports and anchors.'],
 ['04','Rover','Nested sleeve and apron space.','Check motion, isolation, release and departure routes.'],
 ['05','Access','Two reserved stairs and two base landings.','Prove independent routes and protected discharge to grade.'],
 ['06','Racks','Removable banks and dry cabinets.','Verify water mass, spill containment, power and hygiene.'],
 ['07','Pressure','Continuous round runs with branch openings.','Resolve closures, local stresses, fatigue, dust and leakage.'],
 ['08','Transport','Caps, rail and adapter volumes.','Weigh complete packages and validate carrier limits.']]
table(82,1478,[97,323,890,1116],[['ID','Interface','Scope','Required evidence']]+checks,67,21)
word(85,792,'What was checked',30,'h',teal)
para(86,741,2380,'The static geometry screen rejects separated bounding boxes and components wholly inside the minimum circular bore. Open CASCADE evaluates the remaining unique relative placements. The reporting threshold is 0.1 mm³ of common volume. The screen covers the four habitat configurations. It excludes mechanism travel, tolerances, pressure containment, structural analysis, test equipment and the separate site placeholders.',22)
word(85,549,'Technical sources and project records',30,'h',teal)
for i,(t,url)in enumerate([
 ('01   NASA TM-2008-215112, Fig. 4    /    membrane loading and bending of flat panels','https://ntrs.nasa.gov/citations/20080012497'),
 ('02   ESA, What is Node 2?    /    cylindrical interconnecting module precedent','https://www.esa.int/ro/articles/what-is-node-2'),
 ('03   NASA, Harmony Module    /    internal passageway and utility distribution','https://www.nasa.gov/international-space-station/harmony-module/'),
 ('04   SEARCH    /    Stage 03 C-108, Stage 04 T-102, Stage 05 P02 and Stage 06 sources','https://github.com/JohnPeters359/ASTRO-USA/tree/main/tools/assembly')]):
    y=485-i*56;word(85,y,t,22,'b',blue,2380);c.linkURL(url,(80,y-8,1840,y+27),relative=0,thickness=0)
word(86,227,'All new sizes and fit-out arrangements are design hypotheses. No certification or allowance for a specific launch provider is implied.',21,'r',red)
c.showPage()

a=plate(10,'Working passage   /   Round shell, flat deck','Typical link   •   section',13,830,563)
a.circ(0,1.324,1.90,'SHELL',blue,tint);a.circ(0,1.324,1.78,'CLEAR',blue,white)
cut(a,0,-.02,2.26,.04,gray,gray,'PROFILE')
for j in (-1,1):
    for i in range(3):
        z=.36+.65*i
        cut(a,1.20*j,z,.40,.05,teal,teal,'RACK')
        cut(a,1.20*j,z+.14,.346,.23,mint,teal,'RACK')
        cut(a,1.20*j,z+.55,.22,.03,sand,gold,'SERVICE')
cut(a,0,2.595,.40,.106,ice,gray,'SERVICE')
cut(a,0,1.05,1.20,2.10,None,orange,'DOOR',[7,5])
a.tx(0,1.22,'FLAT DECK',20,teal);a.tx(0,1.03,'PORT SHOWN DASHED',14,orange)
a.dim(-1.90,1.90,1.324,3.61);a.dim(-1,1,0,-.86);a.dim(0,2.1,.60,.79,True);a.dim(-1.13,1.13,0,-1.13)
notes([('Keep the load path round','A cylindrical shell carries uniform internal pressure mainly through membrane tension in an uninterrupted section. Wide flat exterior panels bend. Place the flat walking surface inside the curved envelope. See B-309, references 01–03.'),
 ('Test the section','Nominal outer diameter is 3.80 m. Allow 0.120 m per side for the fixed envelope, giving 3.56 m inside. A 2.26 m deck leaves 2.00 m between rack fronts. The assumed 1.20 × 2.10 m passage needs a diagonal of 2.419 m through the 2.50 m bore.'),
 ('Use the straight walls','Install 0.40 m deep removable trays on available lower link sides. Above, keep lockers dry. Test growth lighting, water, connectors, contamination and safe turning in a physical mock-up. Keep transfer nodes and joints accessible.'),
 ('Hold pressure credit','Ports disrupt membrane loading. Treat hatch corners, end closures, stepped diameters, lock reactions and seals as separate problems. No structural wall thickness, materials, operating pressure or pressure test procedure is specified.')])
a.finish((-3,-1.5))
a=plate(11,'Telescope   /   Removable farm module','T1-1-02   •   axial study',17,834,883)
for y,xt,t in [(1.68,0,'NESTED    /    fit-out removed'),(-1.75,3.4,'EXTENDED    /    covers and support omitted')]:
    x=-3.60
    a.tx(0,y+1.05,t,21,teal)
    for j in [-1,1]:
        cut(a,x+1.90,y+j*.48,3.80,.15,tint,blue,'SHELL')
        cut(a,x+1.90+xt,y+j*.25,3.80,.14,mint,teal,'PROFILE')
    a.dim(x,x+3.8+xt,y-.57,y-.93);a.dim(x,x+3.80,y+.56,y+.80)
    if xt:a.dim(-.2,.2,y-.57,y-1.3)
a.tx(0,-3.50,'RADIAL THICKNESSES EXAGGERATED     /     AXIAL DIMENSIONS ONLY',18,gray)
pic('passage',1720,915,786)
col(1710,858,790,[
 ('Read the two spans','Long span = 2 × 3.80 − 0.40 = 7.20 m. Travel = 3.40 m. Short = 2 × 1.35 − 0.40 = 2.30 m. Travel = 0.95 m. The illustrated overlap is an assumption. No seals, bearings or qualified locks are modeled.'),
 ('Measure the trays','Sum scheduled lengths × 0.40 m × 3 tiers. LR1 gives 215.95 × 1.20 = 259.14 m². LR2 gives 177.70 × 1.20 = 213.24 m². New doors displace racks. Combined with the dedicated farms the two geometric totals are 388.74 and 774.84 m².'),
 ('Reserve the joints','Remove interiors during movement. The schedule excludes 0.35 m at each end, 0.70 m each side of the sliding midpoint and 1.95 m each side of a port on that wall. No crop or utility credit is assumed.')],19)
a.finish((-3.8,-3.9))
a=plate(12,'Zucrow   /   Habitat, arrays and rover course','ZC-01   •   local metres',1300,210,282)
site=data('website/assembly-site.js')
a.poly(site['trace'],'PAD',gray,'#f0f6ee',True)
for k,b in site['zones'].items():
    if k=='D':box(a,b,'PAD',gray,None,[4,3]);continue
    box(a,b,'YARD',teal if k=='H'else blue,{'PV1':tint,'H':mint,'RV':lav,'Y':sand,'MC':orange}.get(k,ice))
    if k in ['L','T']:continue
    if k=='MC':
        band(a,(246,188),(269,212),'AXIS',orange,1.8);a.tx(275,221,'MC',19,orange);continue
    label(a,b,k,22)
a.dim(46,136,242,252);a.dim(166,242,46,31,True);a.dim(24,158,24,5);a.dim(174,308,18,5)
a.tx(74,478,'LOCAL +Y',18,gray)
pic('zucrow',1018,814,650)
para(1005,728,625,'ZC-01 uses the team’s Google Earth trace from 14 July 2023. The site STEP places the hub at X 84.755, Y 204 m on C-108. Import LR2 at the same origin. The yard lies above PV2 and the rover course stays separate.',21)
notes([('Use space inside D','The 150 × 225 m block contains PV1, transfer and habitat. Increase H from 90 × 70 to 90 × 76 m, using 540 m² of existing reserve toward the course. H spans Y 166 to 242. The block ends at 243 m.'),
 ('Check the edge','Combined depth = 62.50 + 2 × 3.00 = 68.50 m. Edge = (76 − 68.50) / 2 = 3.75 m. Side margin = (90 − 69.29) / 2 = 10.355 m. The rover interface faces +X.'),
 ('Keep the operations building separate','MC is an 8 × 6 m building beside the 50 × 60 m yard. Allow a control room, break room and restroom per A-103. The 110 × 120 m vehicle area is independent of the overhead rig.'),
 ('Avoid counting the same land twice','D + PV2 + MC + course + yard + response = 33,750 + 17,956 + 48 + 13,200 + 3,000 + 480 = 68,434 m². The reported 114,404.63 m² leaves 45,970.63 m² unassigned.'),
 ('Obtain campus review','Check ownership, research conflicts, airport and propulsion operations, glare, drainage, utility access, vehicle separation and emergency response. The second field is a reserve. No energy autonomy or land approval is claimed.')])
a.finish((0,-10))
c.save()
with zipfile.ZipFile(D/'Assembly-drawings.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(D.iterdir()):
        if p.suffix in ('.csv','.dxf'):z.write(p,p.name)
Path('website/assembly-files.js').write_text('const ASSEMBLY_FILES='+json.dumps([[p.as_posix(),p.stat().st_size]for p in sorted(D.iterdir())],indent=1)+';\n')
