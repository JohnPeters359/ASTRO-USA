"""Plot the P02 study set. Use metres internally and international feet in DXF.
Run at repository root after geometry.py. Drawing issue is restricted to study use.
"""
import csv,json,math,zipfile,hashlib,textwrap
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment as Align
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from PIL import Image
D=Path('primary-habitat/site/drawings')
data=json.loads((D/'geometry.json').read_text())
B=data['base']
P,X=data['cases'].values()
F=.3048
W,H=2592,1728
left=57
ink='#153551'; muted='#435f76';blue='#1a557c';teal='#00675f';red='#a13926';gold='#95601a'
soft='#eff5f8'; line='#a9bdca'; light='#e1eaef';white='#ffffff'
# Label colors and independent fills allow a monochrome review by tag.
pal={'building':('#24567a','#e9f1f7'),'access':('#976115','#fcf0cf'),'control':('#6a4a8d','#f0e8fa'),'entry':('#914727','#ffeadf'),'yard':('#766242','#f2efde'),'solar':('#2c6283','#d5ebfa'),'C':('#1a4767','#ccdeef'),'F':('#09685a','#d1efe5'),'M':('#6a4a8d','#e9dcf5'),'V':('#62686e','#ffffff')}
fonts=Path('/usr/share/fonts/truetype/artifacts')
for nm,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:fm.registerFont(TTFont(nm,str(fonts/path)))
logos=[ImageReader(Image.open('website/'+n+'.webp').convert('RGBA'))for n in ('astro-usa','search')]
doc=Canvas(str(D/'ASTRO-USA_Site_Review.pdf'),pagesize=(W,H),invariant=1,pageCompression=1)
doc.setTitle('ASTRO-USA  /  ADM site and module study   P02   •   Budget review only')
doc.setAuthor('ASTRO-USA  /  SEARCH   •   Project study')
def box(x,y,w,h,c=None,s=None,lw=1):
    if c:doc.setFillColor(HexColor(c))
    if s:doc.setStrokeColor(HexColor(s));doc.setLineWidth(lw)
    doc.rect(x,y,w,h,stroke=bool(s),fill=bool(c))
def path(pts,s=ink,lw=1,fill=None,closed=False,dash=None):
    doc.saveState()
    if dash:doc.setDash(dash)
    doc.setStrokeColor(HexColor(s));doc.setLineWidth(lw)
    if fill:doc.setFillColor(HexColor(fill))
    p=doc.beginPath();p.moveTo(*pts[0])
    for q in pts[1:]:p.lineTo(*q)
    if closed:p.close()
    doc.drawPath(p,stroke=True,fill=bool(fill));doc.restoreState()
def tx(x,y,t,size=19,c=ink,f='r',align='l',w=None,ang=0):
    t=str(t);doc.saveState();doc.translate(x,y);doc.rotate(ang)
    if w:size=min(size,w/max(.001,fm.stringWidth(t,f,1)))
    doc.setFillColor(HexColor(c));doc.setFont(f,size)
    dict(l=doc.drawString,r=doc.drawRightString,c=doc.drawCentredString)[align](0,0,t);doc.restoreState()
def para(x,y,t,w=770,size=20,c=muted,leading=1.37,font='r'):
    for paragraph in t.split('\n'):
        ln=''
        for wd in paragraph.split():
            if fm.stringWidth(ln+' '+wd,font,size)>w and ln:
                tx(x,y,ln,size,c,font);y-=size*leading;ln=''
            ln=(ln+' '+wd).strip()
        tx(x,y,ln,size,c,font);y-=size*leading
    return y
def head(x,y,num,title,w=750):
    tx(x,y,num,19,teal,'m');tx(x+67,y,title,29,ink,'h',w=w-70)
    path([(x,y-16),(x+w,y-16)],line,1.6)
    return y-51
def table(x,y,rows,widths,sz=18,row=49):
    for i,cols in enumerate(rows):
        box(x,y-row,sum(widths),row,ink if not i else (soft if i%2 else white))
        xx=x
        for j,(v,w) in enumerate(zip(cols,widths)):
            tx(xx+12,y-.63*row,v,sz if i else sz-1,white if not i else (ink if not j else muted),'b' if not i or not j else 'r',w=w-19);xx+=w
        y-=row
    path([(x,y),(x+sum(widths),y)],line)
    return y
pages=[
 ('G-001','Site feasibility and drawing index',0,'PROJECT BASIS'),
 ('C-101','Existing context and study limits',20,'CIVIL  /  REFERENCE'),
 ('C-102','Pilot habitat and service access',20,'CIVIL  /  OPTION 01'),
 ('C-103','Expanded habitat and service access',20,'CIVIL  /  OPTION 02'),
 ('A-101','Cylinder bays and circulation',10,'ARCHITECTURE  /  PLAN'),
 ('A-102','Shell clearance and stacking',4,'ARCHITECTURE  /  SECTION'),
 ('C-104','Separate solar field allowance',30,'CIVIL  /  ENERGY'),
 ('C-105','Larger site alternative',50,'CIVIL  /  ALTERNATIVE'),
 ('C-106','Discovery Park  /  full 23.46-acre tract',80,'CIVIL  /  WHOLE TRACT'),
 ('C-107','Discovery Park  /  historical core of DP-01',60,'CIVIL  /  IMAGE TEST'),
 ('C-108','Zucrow area  /  candidate ZC-01',120,'CIVIL  /  WHOLE TRACT'),
 ('C-109','Rover course and terrain yard',50,'CIVIL  /  ZUCROW AREA'),
 ('A-103','Mission Control building',2,'ARCHITECTURE  /  SUPPORT'),
 ('G-601','Verification and drawing release',0,'COORDINATION  /  HOLDS')]
def scale(k):return '1" = '+str(k)+"'-0\"  /  1:"+str(12*k) if k else 'NTS   /   SCHEDULES'
def page(n):
    tag,title,k,kind=pages[n];doc.bookmarkPage(tag);doc.addOutlineEntry(tag+'   '+title,tag)
    box(33,32,W-66,H-64,None,ink,2.3)
    doc.drawImage(logos[0],54,1578,100,100,mask='auto',preserveAspectRatio=True)
    doc.drawImage(logos[1],162,1578,104,100,mask='auto',preserveAspectRatio=True)
    tx(297,1655,'ASTRO-USA     /     PURDUE SEARCH     /     WEST LAFAYETTE, IN',19,teal,'m')
    tx(295,1591,title,51,ink,'h')
    tx(2524,1651,kind,20,muted,'m','r')
    tx(2524,1599,'P02   /   FEASIBILITY + BUDGET REVIEW',29,blue,'h','r')
    path([(33,1558),(2559,1558)],ink,2)
    path([(33,147),(2559,147)],ink,2)
    for x in [1160,1710,2095,2300]:path([(x,32),(x,147)],ink,1.5)
    tx(60,105,'PRELIMINARY    /    NOT FOR CONSTRUCTION',28,red,'b')
    tx(60,62,'No staking, procurement, fabrication, occupied use or permit release. All survey and design checks open.',18,ink,'r',w=1070)
    tx(1185,108,'ADM AREA   /   EARTH ANALOG',19,muted,'m')
    tx(1185,61,'AU–03     •     27 DEC 2026     •     P02',23,ink,'b')
    tx(1730,108,'ARCH D    /    36 × 24 IN',18,muted,'m')
    tx(1730,61,scale(k),23,ink,'b')
    tx(2197,107,'SHEET',17,muted,'m','c')
    tx(2197,60,f'{n+1:02} / {len(pages):02}',24,ink,'m','c')
    tx(2429,71,tag,54,ink,'h','c')
    if k:
        box(56,244,1615,1284,'#fbfdfe',line,1.7)
        # Four-inch plotted ruler. Units are international feet.
        for j in range(4):
            box(80+72*j,205,72,11,ink if j%2==0 else white,ink)
        for j in range(5):tx(80+72*j,180,str(k*j),16,ink,'m','c')
        tx(394,195,'ft   /   Bar = 4 in at 100% on ARCH D. Verify before reading scale. Use figured dimensions for study only.',18,muted,w=1240)
    return k
def end():doc.showPage()
def notes(items,y=1490):
    doc.restoreState()
    for i,(title,t) in enumerate(items):
        y=head(1712,y,'%02d'%(i+1),title,808)
        if isinstance(t,str):y=para(1712,y,t,805,20)-32
        else:y=table(1712,y+9,*t)-58
    if y<125:print('check notes',doc.getPageNumber(),y)
    doc.saveState()
    p=doc.beginPath();p.rect(57,245,1613,1282);doc.clipPath(p,stroke=0)
# Shared CAD / plotted model. A plotted symbol is sized in points. Its CAD equivalent is scaled into model space.
class Map:
    def __init__(self,n,cx,cy):
        self.k=page(n);self.tag=pages[n][0];self.cx=cx;self.cy=cy
        self.s=72/(F*self.k)
        self.d=ezdxf.new("R2013",units=2);self.d.header['$MEASUREMENT']=0
        self.d.header['$LUNITS']=2;self.d.header['$LUPREC']=3
        self.m=self.d.modelspace()
        for name,c in [('REF-ROAD',8),('REF-RAIL',8),('REF-ADM',8),('REF-GRASS',3),('REF-PATCH',30),('PLAN-LIMIT',5),('A-BAY',4),('A-FARM',3),('A-CIRC',2),('A-STACK',6),('A-SHELL',5),('C-ACCESS',30),('C-PAD',4),('E-PV',5),('G-TEXT',7),('G-DIMS',7),('G-HOLD',1)]:
            self.d.layers.add(name,color=c,lineweight=30 if name.startswith('A-')else 20)
        doc.saveState();p=doc.beginPath();p.rect(57,245,1613,1282);doc.clipPath(p,stroke=0)
        for i in range(-10,11):
            for j in (0,1):
                a=(863+i*72,245)if not j else (57,886+i*72)
                b=(a[0],1527)if not j else (1670,a[1])
                path([a,b],'#e5edf1',.7)
    def pos(self,x,y):return (863+(x-self.cx)*self.s,886+(y-self.cy)*self.s)
    def raw(self,x,y):return x/F,y/F
    def poly(self,p,l,s=ink,w=2,fill=None,close=False,dash=None):
        path([self.pos(*q)for q in p],s,w,fill,close,dash)
        self.m.add_lwpolyline([self.raw(*q)for q in p],close=close,dxfattribs={'layer':l})
    def rect(self,b,l,s=ink,fill=None,w=2,dash=None):
        x,y,a,h=b;self.poly([(x,y),(x+a,y),(x+a,y+h),(x,y+h)],l,s,w,fill,True,dash)
    def circle(self,x,y,r,l,s=blue,w=2,fill=None):
        doc.setStrokeColor(HexColor(s));doc.setLineWidth(w)
        if fill:doc.setFillColor(HexColor(fill))
        doc.circle(*self.pos(x,y),r*self.s,fill=bool(fill))
        self.m.add_circle(self.raw(x,y),r/F,dxfattribs={'layer':l})
    def word(self,x,y,t,sz=17,c=ink,mw=0,f='b',ang=0,layer='G-TEXT'):
        if mw:sz=min(sz,mw*self.s/fm.stringWidth(t,f,1))
        a,b=self.pos(x,y);tx(a+.34*sz*(ang==90),b-.34*sz*(ang==0),t,sz,c,f,'c',ang=ang)
        self.m.add_text(t.replace('×','x').replace('•','-').replace('–','-').replace('²','2'),height=sz*.68/self.s/F,rotation=ang,dxfattribs={'layer':layer}).set_placement(self.raw(x,y),align=Align.MIDDLE_CENTER)
    def dim(self,a,b,origin,offset,vertical=False):
        def pt(t,u):return (u,t)if vertical else(t,u)
        u=1 if offset>=origin else -1
        c=blue;s=self.s
        for d in (a,b):
            p,q=self.pos(*pt(d,origin+u*3/s)),self.pos(*pt(d,offset+u*7/s))
            path([p,q],c,1)
            x,y=self.pos(*pt(d,offset));path([(x-5,y-5),(x+5,y+5)],c,2)
        path([self.pos(*pt(d,offset))for d in (a,b)],c,1.5)
        x,y=self.pos(*pt((a+b)/2,offset+11/s))
        label=f"{(b-a)/F:.2f}'"
        tx(x+5*(vertical),y-3*(not vertical),label,16,c,'m','c',w=(b-a)*s-4,ang=90 if vertical else 0)
        e=self.k/72
        self.m.add_linear_dim(base=self.raw(*pt(a,offset)),p1=self.raw(*pt(a,origin)),p2=self.raw(*pt(b,origin)),angle=90 if vertical else 0,override={'dimtxt':e*10,'dimasz':4*e,'dimdec':2,'dimdsep':46,'dimzin':0,'dimexe':5*e,'dimexo':3*e,'dimgap':e*3,'dimpost':"<>'",'dimtad':1},dxfattribs={'layer':'G-DIMS'}).render()
    def done(self,north=True):
        if north:
            tx(1594,1400,'N',22,ink,'b','c')
            path([(1594,1386),(1579,1343),(1594,1352),(1609,1343)],ink,2,ink,True)
            tx(1594,1316,'APPROX.',14,ink,'m','c')
        # Defer restoring clipping until the CAD title has been added.
        self.word(self.cx,self.cy+689/self.s,'ASTRO-USA  /  '+self.tag+'   P02     STUDY ONLY - NOT FOR CONSTRUCTION OR STAKING     1 UNIT = 1 INTERNATIONAL FOOT',19,red,1480/self.s,layer='G-HOLD')
        doc.restoreState()
        self.d.set_modelspace_vport(height=1570/self.s/F,center=self.raw(self.cx,self.cy))
        audit=self.d.audit();assert not audit.errors and not audit.fixes,(audit.errors,audit.fixes)
        self.d.saveas(D/(self.tag+'.dxf'));end()

page(0)
box(57,1085,2459,440,'#edf4f7')
tx(92,1464,'03    /    PRIMARY HABITAT      •      WEST OF THE ADM AGRICULTURAL INNOVATION CENTER',22,teal,'m')
tx(90,1368,'Keep Mission Control separate.',75,ink,'h')
para(93,1304,'Carry the pilot into a survey and a Purdue feasibility review. P02 moves ground operations outside both larger habitat pads and expands rover testing at Zucrow. Both options fit an assumed acre on paper, but neither fits the original outline as drawn. The full solar field needs a separate land decision.',1540,27)
for i,(label,value) in enumerate([('PILOT RESERVATIONS','1,679 m²'),('EXPANDED RESERVATIONS','2,676 m²'),('EXPANDED PV FIELD','4.44 ac')]):
    x=94+i*520;tx(x,1148,value,42,blue,'h');tx(x,1112,label,18,muted,'m')
# Two footprints drawn on the same schematic scale.
for i,s in enumerate([P,X]):
    xx=1660+426*i;yy=1145
    path([(xx+4.05*a,yy+4.05*b)for a,b in B['nominal']],teal,2,white,True)
    for g in s['blocks']:
        x,y,w,h=g['box'];c,f=pal[g['cat']];box(xx+4.05*x,yy+4.05*y,w*4.05,h*4.05,f,c,1)
    tx(xx+174,1118,['PILOT','EXPANDED'][i]+'   /   NTS',17,ink,'m','c')
y=head(60,1018,'01','Sheet index and native files',1170)
y=table(60,y,[['Sheet','Drawing title','Scale at full size','Source']]+[[t,title,scale(k),'DXF + PDF' if k else 'PDF']for t,title,k,_ in pages],[147,530,280,213],19,36)
y=head(60,y-68,'02','Coordinate convention',1170)
para(60,y,'Use the PDF as the plot reference. Each DXF is a 1:1 model in international feet. Set import units manually if your viewer ignores the header. C-101 to C-103 and A-101 share a local origin. C-108 and C-109 share the Zucrow frame. Other views use independent origins. Geometry and schedules use metres. Decimal feet are rounded for display. No geodetic datum is implied.',1160,21)
y=head(1300,1018,'03','Compare the alternatives',1210)
for name,body in [
 ('ADM pilot    /    Request a field walk','Check the rail corridor, access, buried services and emergency routes before selecting a bay grid. Keep food production at grade. The six upper dry bays require an independent support, access and rescue study.'),
 ('Existing high bay    /    Request facility plans','Test a clear plan of at least 38.29 × 23.15 m for the pilot or 47.89 × 42 m for expansion, including the lock. Add working aisles, egress, structure, overhead clearance and rigging. Two 4.3 m shells alone span 8.60 m vertically. Check delivery doors, slab, sprinklers, moisture and overnight use.'),
 ('Larger serviced site    /    Keep as fallback','C-106 fits the C-105 block and an optional second field inside the 23.46-acre Discovery Park outline. Confirm land availability and underground conditions along the former road. Compare the same area at the Zucrow-area candidate on C-108.'),
 ('Builder review    /    Request allowances only','Return quantities and exclusions by ID using Estimate-return.csv. Price the two options separately. Flag unclear interfaces and list assumptions. Keep foundations, connections, utilities and code work open for the responsible designers.')]:
    tx(1300,y,name,25,ink,'b');y=para(1300,y-38,body,1200,21)-26
end()
def context(a,patch=True):
    a.poly(B['road'],'REF-ROAD','#cad6dd',22)
    a.poly(B['rail'],'REF-RAIL',muted,3,dash=[13,6])
    a.poly(B['adm'],'REF-ADM',muted,2,light,True)
    a.word(96,44,'ADM',22,muted)
    a.word(96,40.5,'ROOF ONLY',15,muted)
    if a.tag!='C-101':a.word(96,36.5,'MC INSIDE  /  TBD',15,teal)
    a.word(35,97.5,'RAIL TRACE   /   RIGHT OF WAY UNKNOWN',18,muted)
    a.word(6,2,'CURVED ROAD',16,muted)
    a.poly(B['trace'],'REF-GRASS',teal,3,'#edf7f1',True)
    a.poly(B['nominal'],'PLAN-LIMIT',blue,3,white,True,[13,6])
    if patch:a.poly(B['patch'],'REF-PATCH',red,3,'#fcf0ea',True,[16,6,4,6])
def guide(a):
    for i,(name,cl,ds) in enumerate([('Grass trace',teal,None),('One-acre test',blue,[13,6]),('Team outline',red,[16,6,4,6])]):
        x=99+314*i
        path([(x,267),(x+87,267)],cl,3,dash=ds)
        tx(x+107,261,name,18,ink,'b')
a=Map(1,43,44);context(a)
for i,(x,y) in enumerate(B['trace']):
    a.circle(x,y,.43,'REF-GRASS',teal,1,teal)
    dx,dy=(x-42)/42,(y-44)/44
    a.word(x+dx*3.4,y+dy*3.2,f'{i+1:02}',15,teal,f='m')
a.word(51,58,'ORIGINAL TEAM OUTLINE',24,red)
a.word(51,53.5,'1,977.64 m²',28,red)
a.word(51,49,'178.06 m reported perimeter',17,red,f='r')
a.word(51,42,'Single-point alignment',16,red,f='r')
a.word(17.6,56,'ACRE',21,blue)
a.word(17.6,52.6,'TEST',21,blue)
a.word(55,21,'4,046.86 m² nominal',22,blue)
a.dim(0,max(x for x,y in B['trace']),60.75,88)
a.dim(0,max(y for x,y in B['trace']),1.711,-17,True)
guide(a)
notes([('What the drawing can establish',([['Evidence','Area (m²)','Use'],['Grass trace','5,308.29','Gross estimate'],['Inset test','4,046.86','Assumed usable'],['Team outline','1,977.64','Historic measure'],['Shared area','1,725.45','Inset × outline']],[308,185,315],19,52)),
 ('Trace and location','Google Earth view, 14 July 2023 imagery. Each 187-pixel scale bar spans 80 m. In the 1,363 × 936 capture, set x = (u − 369) × 80 / 187 and y = (547 − v) × 80 / 187. Connect 16 vertices in order. Trace-register.csv gives local points. Overall dimensions are trace extents only.'),
 ('One-acre test','Inset the polygon uniformly by 4.6595 m until its area equals 43,560 ft². This arbitrary offset carries no setback or clearance authority. Verify every limit with a survey.'),
 ('Image alignment','Use the separate 2,048 × 1,022 team image. Match polygon area at 0.23912 m/pixel and tie ADM roof pixel (502,448) to (568,418) in the first view. Rotation, roof parallax and different image dates can move the outlines. Road and track lines give context only.'),
 ('Levels and drainage','The marked polygon reports 176.03–179.30 m with a 176.52 m median. The 97.55 m profile extends beyond it. Confirm benchmarks, contours, outfalls and flood constraints. No proposed elevations or fill quantities are issued.')])
a.done()
def bays(a,s,detail=False,dx=0,dy=0):
    def R(b,*args):a.rect([b[0]+dx,b[1]+dy,*b[2:]],*args)
    def T(x,y,*args):a.word(x+dx,y+dy,*args)
    expanded=s['grade']==31
    bx,by,bw,bh=s['blocks'][0]['box']
    R([39.2,25.5,4,bh],'A-CIRC',gold,'#fff2d5',1.1)
    for y in ([34,56.4]if expanded else[34]):R([bx,y,bw,2.6],'A-CIRC',gold,'#fff2d5',1.1)
    for m in s['modules']:
        x,y,w,h=m['box'];k=m['code'];c,fill=pal[k]
        R(m['box'],'A-FARM' if k in 'FM'else'A-BAY',c,fill,1.6)
        if m['upper']:R([x+.21,y+.21,w-.42,h-.42],'A-STACK','#823f76',None,2,[7,4])
        if detail:
            T(x+w/2,y+4.72,k+'-'+m['bay'],18,c,3.8)
            T(x+w/2,y+3.55,{'C':'CORE','V':'VOID','F':'GROW','M':'FUNGI'}[k],14,c,3.6,'m')
            if m['upper']:T(x+w/2,y+1.1,'+ U-'+m['bay'],14,'#823f76',3.6,'m')
        else:T(x+w/2,y+4.25,k,15,c,3.1)
    a.circle(41.2+dx,46.5+dy,2.15,'A-BAY',ink,2,white)
    T(41.2,46.5,'HUB',15,ink,3.6)
    if detail:
        T(31,35.3,'2.60 m  /  CROSS LINK',16,gold,15,'m')
        T(51.5,57.7,'2.60 m  /  CROSS LINK',16,gold,15,'m')
        T(41.2,40.2,'4.00 m',15,gold,7,'m',90)
        T(41.2,51.7,'SPINE',15,gold,7,'m',90)
def plan(a,s,dx=0,dy=0,compact=False):
    for g in s['blocks']:
        i=g['id'];x,y,w,h=g['box'];x+=dx;y+=dy
        c,f=pal[g['cat']]
        a.rect([x,y,w,h],'C-ACCESS' if g['cat']=='access' else 'E-PV' if i=='P' else 'C-PAD',c,f,1.8)
        if i=='H' or i=='S3':continue
        title={'P':'P   /   PV TEST','R':'R  /  ROVER','M':'M  /  GROUND','Y':'Y  /  YARD','S2':'S2   /   DELIVERY + RESCUE'}.get(i,i)
        if compact:title=i
        a.word(x+w/2,y+h/2,title,14 if compact else 16,c,w*.85)
    bays(a,s,False,dx,dy)
    if not compact:
        a.poly([(41.2,25),(41.2,19),(33,14)],'G-TEXT',gold,1.3);a.word(31.5,12.5,'S3',15,gold)
        for p,q in [((15,35),(5,29)),((72,14),(72,-5)),((77,56),(87,59))]:
            a.poly([p,q],'G-HOLD',red,2,dash=[7,6]);a.word(*q,'?',25,red)
for n,s in [(2,P),(3,X)]:
    a=Map(n,43,44);context(a,False);plan(a,s)
    a.poly(B['patch'],'REF-PATCH',red,1.8,None,True,[14,6,3,6])
    x,y,w,h=s['blocks'][0]['box']
    a.dim(x,x+w,y+h,81.4)
    a.dim(y,y+h,x,-15,True)
    a.dim(30.3,40.3,77.89,81.9,True)
    a.dim(46,67,11,2)
    a.dim(7.5,17.5,62,66.5)
    a.word(50,87.2,'H   /   HABITAT ENVELOPE',18,blue)
    guide(a)
    entries=[['Reservation','Quantity','Area (m²)'],['H   Envelope',f'{w:g} × {h:g} m',f'{w*h:,.2f}'],['AL   Lock','5.49 × 4 m','21.96'],['Y + R   Yard and apron','150 + 100 m²','250.00'],['U   Services','4 × 8 m','32.00'],['P   Solar trial','21 × 6 m','126.00'],['Access paths','S / W / E',f'{s["occupied"]-s["core"]-408:.2f}'],['All reservations','1 acre test',f'{s["occupied"]:,.2f}'],['Unassigned','No PV credit',f'{s["left"]:,.2f}']]
    notes([('Exclusive land allowances',(entries,[385,214,209],18.5,45)),
       ('Ground bays and upper overlays',f'At grade, {s["slots"]["F"]} hydroponic (F), four core (C), one fungal (M) and one void (V). Six dashed outlines indicate upper dry bays. Mission Control uses space inside ADM, room TBD. See A-101 and A-103.'),
       ('Access study','S1 feeds S2 and rover apron R. S3 links to the central spine. W1 and W2 reserve a western path. '+('Keep W3 open until a replacement is reviewed. 'if n==2 else 'Replace the pilot link W3 before adding bays. ')+'E1 approaches the north side. Red question marks identify missing connections. Verify pedestrian separation, emergency turning, unloading and winter access.'),
       ('Edges to verify',f'Only {s["insidePatch"]:,.0f} m² of H lies in the original outline. The closest reserved edge is {s["minGrass"]:.2f} m from the grass trace, about {s["minGrass"]-B["offset"]:.2f} m beyond the assumed inset. Neither establishes legal clearance.'),
       ('Decision', 'Keep the lock, rover and utility interfaces under review. Test the pilot before committing to expansion.' if n==2 else 'Hold the enlarged farm until rescue routes, utility capacity and the separate solar parcel are confirmed.')])
    a.done()

a=Map(4,44,46.5)
a.rect(X['blocks'][0]['box'],'C-PAD',blue,'#edf3f8',2.5)
bays(a,X,True)
a.rect([62.4,33.3,5.49,4],'A-CIRC',red,'#ffede2')
a.word(65.145,35.85,'AL',22,red);a.word(65.145,34.6,'RESERVE',14,red)
a.rect(P['blocks'][0]['box'],'G-HOLD',red,None,2.3,[20,8,3,8])
a.word(65.9,46.7,'PILOT',16,red);a.poly([(65.9,47.4),(65.9,48.65),(62.4,48.65)],'G-HOLD',red)
for l,u in [(20,39.2),(39.2,43.2),(43.2,62.4)]:a.dim(l,u,67.5,69.8)
a.dim(20,62.4,67.5,72)
a.dim(25.5,67.5,20,14,True)
for l,u in [(25.5,34),(34,36.6),(36.6,45.1),(45.1,47.9),(47.9,56.4),(56.4,59),(59,67.5)]:a.dim(l,u,20,17,True)
for l,u in [(20.25,24.55),(29.6,62.4),(62.4,67.89)]:a.dim(l,u,33.3 if l==62.4 else 25.5,22.9)
a.dim(33.3,37.3,67.89,70,True)
a.word(41.2,20.8,'TYPICAL CUT  /  SEE A-102       •       PILOT LIMIT IN RED       •       U = UPPER DRY BAY',17,muted,55,'m')
notes([('Stable bay IDs',([['Function','Pilot','Expanded'],['C   Ground core','4','4'],['F   Hydroponic','6','26'],['M   Isolated fungal','1','1'],['V   Void at B3','1','1'],['U   Upper dry','6','6'],['Hub and lock','1 each','1 each']],[416,165,227],19,49)),
 ('Read the grid','Rows A–D run south to north. The pilot uses columns 3–8 of A and B. Expansion adds two western columns and two northern rows. Dashed magenta outlines show level 2 over A3–A6 and B4–B5. Do not add these to land area.'),
 ('Envelope arithmetic','Across the short axis, two banks of four 4.80 m pitches plus a 4 m spine give 42.40 m. Each 4.30 m diameter projection leaves a nominal 0.50 m between adjacent shells. These are gaps, not service aisles. The long axis uses four lengths of 8.50 m plus links of 2.60, 2.80 and 2.60 m.'),
 ('Central conflict','The 4.30 m hub extends beyond the edges of the 4 m spine zone by 0.15 m on each side. Identify a bypass, hatch swings, shafts and vertical escape routes in the next layout review. Verify link widths after liners, ducts and supports.'),
 ('Drawing limits','These are space reservations. The lock lies east of H on the first cross link. Its 5.49 × 4 m allowance has no door or structural design. Compare other plan arrangements before fixing bay locations or foundations.')])
a.done()
a=Map(5,0,0)
def sec(x,y,w,cl,t):
    h=8*F
    a.circle(x,y,2.15,'A-SHELL',blue,3.4,'#eff5fa')
    a.poly([(x-2.4,y),(x+2.4,y)],'A-SHELL',muted,1,dash=[10,5,2,5])
    a.poly([(x,y-2.4),(x,y+2.4)],'A-SHELL',muted,1,dash=[10,5,2,5])
    a.rect([x-w/2,y-h/2,w,h],'A-BAY',cl,None,3)
    a.poly([(x-w/2,y-h/2),(x+w/2,y+h/2)],'A-BAY',cl,1.5,dash=[10,4])
    for k in [1,-1]:
        for j in [1,-1]:a.circle(x+j*w/2,y+k*h/2,.043,'A-BAY',cl,1,cl)
    a.dim(x-w/2,x+w/2,y+h/2,y+2.85)
    a.dim(y-h/2,y+h/2,x+w/2,x+2.8,True)
    a.word(x,y-2.94,t,19,cl,6.5)
for x,w,t,c in [(-8.7,12*F,'01    /    ORIGINAL CLEAR BOX',red),(0,3.2,'02    /    NARROWER TEST',teal)]:sec(x,2.9,w,c,t)
x=8.2
for y in [-2.15,2.15]:
    a.circle(x,y,2.15,'A-STACK',blue,3,'#ecf3f9')
    a.poly([(x-2.5,y),(x+2.5,y)],'A-SHELL',muted,1,dash=[10,4])
    a.word(x,y+.36,'UPPER DRY' if y>0 else 'LOWER CORE',18,blue)
a.dim(-4.3,4.3,8.2,11.6,True);a.dim(6.05,10.35,2.15,5.75)
a.word(8.2,-5.09,'03    /    STACK LOWER BOUND',19,blue,7.1)
a.word(8.2,-5.77,'Supports and gaps excluded',16,muted,7,'r')
# Enlarged design conflict in text only. Section circles retain the full plotted scale.
for x,heading,labels,col in [(-8.7,'CORNER OUTSIDE SHELL',['Clear width  3,657.6 mm','Clear height  2,438.4 mm','Diagonal  4,395.9 mm','Radial shortfall  47.9 mm'],red),(0,'IDEAL LIMIT ONLY',['Clear width  3,200 mm','Clear height  2,438.4 mm','Diagonal  4,023.2 mm','Radial balance  138.4 mm'],teal)]:
    a.word(x,-1.55,heading,19,col,7.8)
    for i,t in enumerate(labels):a.word(x,-2.37-i*.65,t,18,muted,7.6,'m')
a.word(0,9.12,'A   /   HORIZONTAL CYLINDERS      •      TRANSVERSE SECTIONS      •      4.30 m REFERENCE OUTSIDE DIAMETER',21,blue,24)
a.word(0,-8.76,'ENVELOPE TEST ONLY     /     NO SHELL THICKNESS, JOINT, FLOOR OR SUPPORT HAS BEEN SELECTED',20,red,24)
notes([('Work plan conflict','The team work plan, page 3, calls for a 12 × 8 ft clear rectangle. The mission study uses 4.3 m external cylinder diameter. Even a perfectly centered empty section is too small for that full rectangle.'),
 ('Check the corners','Convert both sides using 0.3048 m/ft. A circle enclosing a rectangle must have diameter at least √(width² + height²). For 12 × 8 ft this is √(3.6576² + 2.4384²) = 4.3959 m. The deficit is 95.9 mm across the diameter before allowing for any shell or equipment.'),
 ('Narrower plan test','At 3.20 m clear width, an 8 ft high box has a diagonal of 4.0232 m. Ideal concentric radial allowance is (4.3000 − 4.0232) / 2 = 0.1384 m. This value applies at the corners. Offset floors, framing and linings reduce it.'),
 ('Stack check','Two tangent 4.30 m cylinders occupy 8.60 m vertically even without supports. Reserve height for foundation, independent supports, deflection, services, access and lifting. The tangent diagram gives a dimensional lower bound only. No direct shell bearing is proposed.'),
 ('Resolve before detail design','Compare launch and handling envelopes, deployable sections and a narrower interior. Model the floor, insulation, framing, racks, ducts and TV recesses. Verify clear paths with actual replacement parts, crew equipment and assisted egress. Keep the outer envelope opaque.')])
a.done(False)
def pv(a,s,dx=0,dy=0,compact=False):
    a.rect([dx,dy,*s['field']],'E-PV',blue,'#fff3d8',2.8)
    for m in s['solar']:
        x,y,w,h=m['box'];x+=dx;y+=dy
        t=m['id'];clr=blue if t.startswith('P')else muted
        a.rect([x,y,w,h],'E-PV',clr,'#deeff8' if t.startswith('P')else white,1.6)
        a.word(x+w/2,y+h/2,t,15 if compact else 20,clr,18,'m')
    a.word(dx+67,dy+33,'6 m  /  ACCESS',14,gold,44,'m',90)
a=Map(6,67,67);pv(a,X)
a.dim(0,134,134,142);a.dim(0,134,0,-9,True)
for l,u in [(4,24),(24,44),(44,64),(70,90),(90,110),(110,130)]:a.dim(l,u,4,-6)
a.dim(0,48,134,144,True)
a.poly([(0,48),(134,48)],'G-HOLD',red,2.3,dash=[15,6])
a.word(67,67,'6 m CROSS AISLE   /   EXPANDED ONLY',16,gold)
a.word(67,1.85,'PILOT LIMIT AT RED LINE   /   P12 BECOMES SERVICE   /   KEEP 4 m EXTERNAL MARGIN',15,red,120)
notes([('Lamp-only winter comparison',([['Assumption','Pilot','Expanded'],['Lamp demand (kWh/day)','613.81','1,978.60'],['DC proxy (kWp)','319.18','1,028.87'],['Test strip share','3.00%','0.93%'],['Remaining cell area (m²)','4,074','13,412'],['20 × 20 m cells','11','34'],['Parcel with lanes (m²)','6,432','17,956'],['Parcel plus ADM (ac)','2.59','5.44']],[390,182,236],18.5,43)),
 ('Calculate cell count','Stage 02 uses 0.52 kWp per daily lamp kWh as a December proxy. At 0.19 kWp per panel m² and 40% ground coverage, P yields 126 × 0.19 × 0.40 = 9.576 kWp. Each gross cell allows 400 × 0.076 = 30.4 kWp. Round (proxy − 9.576) / 30.4 up to a whole cell.'),
 ('Columns and lanes','Six columns plus a central aisle and perimeter give 6 × 20 + 6 + 2 × 4 = 134 m. The pilot uses 2 × 20 + 8 = 48 m of depth. For expansion move the pilot service area out of P12 and reserve the final two cells.'),
 ('No system sizing credit','Only P on C-102 and C-103 earns on-site credit. Stage 02 assigned all unreserved grass after a 600 m² allowance, so its percentages are more optimistic. Roof PV stays at zero pending maintenance and safety review.'),
 ('Land search inputs','Heating, controls, pumps, storage losses and winter reliability remain open. Check tilt, shadows, snow, cleaning, leads, fire access and setbacks. The grid represents land, not panel rows. No adjacent parcel has been secured.')])
a.done()
a=Map(7,75,112.5)
a.rect([0,0,150,225],'PLAN-LIMIT',ink,'#f0f7f4',3)
a.rect([30,148,90,70],'C-PAD',teal,white)
a.rect([8,140,134,8],'C-ACCESS',gold,'#fff1ce')
pv(a,X,8,6,True);plan(a,X,30,140,True)
a.word(75,-22,'MC reserved separately on C-106 and C-108',16,teal,130)
a.word(75,144,'8 m   /   TRANSFER AND UTILITY STUDY',16,gold)
a.word(75,212.5,'EXPANDED HABITAT   /   90 × 70 m RESERVE',15,ink,87)
a.dim(0,150,225,238);a.dim(0,225,0,-13,True)
a.dim(8,142,6,-11);a.dim(6,140,142,162,True);a.dim(148,218,120,162,True)
a.word(75,229,'ILLUSTRATIVE PARCEL',15,teal)
notes([('One-site comparison',([['Planning block','Dimensions (m)','Area (m²)'],['Search rectangle','150 × 225','33,750'],['Habitat reserve','90 × 70','6,300'],['Transfer strip','134 × 8','1,072'],['Solar reserve','134 × 134','17,956'],['Other space','Unallocated','8,422']],[343,261,204],19,49)),
 ('How to read this alternative','This 8.34-acre rectangle is a hypothetical test, with no parcel address. Origin is the southwest corner. Place the field at (8, 6) m, transfer strip at (8, 140) m and support area at (30, 148) m. Add (30, 140) m to the C-103 block coordinates.'),
 ('Why leave space','Keep the field south of the taller modules for a first shadow study. Allow for service entry, lifting, soil and drainage constraints, grading, cables, maintenance and fire access. Surplus area in the diagram carries no electrical credit.'),
 ('Compare with ADM','Two separate parcels total 5.44 acres under the lamp-only expanded case. The single search rectangle allows additional working space. Neither number establishes minimum site area for independent operation. A serviced high bay remains an alternative for the first build.'),
 ('Final campus search','Use the complete hourly power and storage model and coordinated footprint at Stage 27. Start with the full Discovery Park tract, then screen other Purdue sites in Google Earth for contiguity, access, grade, solar exposure and future uses. Record imagery dates and field checks. Do not infer availability from vacant-looking grass.')])
a.done()


a=Map(8,232,135);full=data['tract']
a.poly(full['trace'],'REF-GRASS',teal,3.5,'#edf6ed',True)
for g in full['blocks'][:5]:
    x,y,w,h=g['box'];k=g['id'];c,f=pal[{'D':'building','H':'building','PV1':'solar','T':'access','PV2':'solar'}[k]]
    a.rect(g['box'],'C-PAD' if k in ('D','H')else'E-PV'if k!='T'else'C-ACCESS',c,white if k in ('PV2','D') else f,2.5,[12,7]if k=='PV2'else None)
    if k=='D':continue
    if k=='T':a.word(x+4,y+67,'8 m TRANSFER',15,gold,118,'m',90);continue
    if k.startswith('PV'):
        for i in range(6):
            for j in range(6):
                a.rect([x+4+20*i+6*(i>=3),y+4+20*j+6*(j>=3),20,20],'E-PV',line,None,.95)
for pts in full['road']:a.poly(pts,'REF-ROAD',red,2.2,dash=[10,6])
for x,y,t,sub in [(180,177,'PV1  /  CENTRAL','134 × 134 m'),(70,176,'H  /  PAD','70 × 90 m'),(355,106,'PV2  /  RESERVE','134 × 134 m')]:
    a.word(x,y+4,t,18,ink,66 if x==70 else 118)
    a.word(x,y-7,sub,16,muted,f='m')
a.rect(full['blocks'][5]['box'],'C-PAD',teal,white,2)
a.poly([(100,86),(100,51),(59,51)],'G-TEXT',teal)
a.word(58,43,'MC  /  A-103',15,teal)
a.word(140,256,'D   /   ROTATED C-105',19,ink)
a.word(135,318,'PURDUE VILLAGE PRESCHOOL   /   IMAGE CONTEXT',17,muted)
a.word(393,236,'ROAD AND ADMINISTRATION',16,muted)
a.word(393,226,'BUILDING TO IMAGE RIGHT',16,muted)
a.dim(28,253,248,295);a.dim(98,248,28,-22,True)
a.dim(288,422,32,-14);a.dim(32,166,422,490,True)
a.word(223,-40,'DASHED RED   /   OLD INTERNAL ROAD AS SEEN IN 2023     •     REMOVAL REPORTED BY TEAM',18,red)
a.word(223,-52,'LOCAL IMAGE AXES     /     NO SURVEY CONTROL OR ESTABLISHED RIGHT TO BUILD',16,muted,f='m')
notes([('Full DP-01 search area',([['2023 image','Area (m²)','Acres'],['Whole outline','94,939','23.46'],['D   Combined','33,750','8.34'],['PV2   Optional','17,956','4.44'],['MC   Freestanding','48','0.01'],['D + PV2 + MC','51,754','12.79'],['Unallocated','43,185','10.67']],[395,228,185],18,44)),
 ('Controlling image','The second team outline replaces the smaller one on C-107. The 14 July 2023 view reports 1,364.77 m perimeter and 186.14 / 187.35 / 189.24 m minimum, median and maximum elevation. The team reports road removal. Check former utilities, rights and subgrade.'),
 ('Reproduce the trace','Use 13 main vertices from Discovery-tract.csv. Match 23.46 × 4,046.8564 m² using 0.62509 m/px. Map (u,v) to (u − 566, 669 − v) times that scale. Perimeter checks at 1,363.81 m. Different image axes apply on C-107.'),
 ('Check two reservations','Rotate C-105 by +90°. Set (x′,y′) = (253 − y, 98 + x) m. D and PV2 start at (28,98) and (288,32) m. Minimum trace distances are 20.46 and 19.67 m respectively. These are geometric margins only. PV1, H and T sit inside D. H avoids the old road, PV1 crosses it. MC stands outside D at (96,86) m. See A-103.'),
 ('Candidate for the final comparison','The shaded field tests lamp demand only. Keep PV2 uncredited until winter, heat, backup and storage are modeled. Check solar orientation, trees, access and nearby uses. Screen this entire tract first at Stage 27 and compare other Purdue options.')])
a.done(False)
a=Map(9,156,90);dp=data['discovery']
a.poly(dp['trace'],'REF-GRASS',teal,4,'#e4f1e6',True)
for i,m in enumerate(dp['slots']):
    c,fc=[pal['solar'],pal['access'],pal['building']][i]
    a.poly(m['points'],'E-PV' if i==0 else 'C-PAD',c,2.7,fc,True)
    center=[sum(q[k] for q in m['points'])/4 for k in (0,1)]
    if i==1:a.word(*center,'8 × 70 m',17,gold,55,'m',90)
    else:
        x,y=center
        a.word(x,y+5,['LAMP FIELD','','HABITAT'][i],24,c)
        a.word(x,y-5,['134 × 134 m','','90 × 70 m'][i],23,c,f='m')
a.poly(dp['large'],'G-HOLD',red,3,None,True,[16,7])
a.word(163,213,'PURDUE VILLAGE PRESCHOOL    /    ACROSS ROAD IN TEAM IMAGE',19,muted)
a.word(159,201,'IMAGE UP    •    LOCAL AXES ONLY    •    TRUE NORTH UNVERIFIED',16,muted,f='m')
for i,(x,y) in enumerate(dp['trace']):
    a.circle(x,y,1.12,'REF-GRASS',teal,2,teal)
    a.word(x+(-6 if i in [0,7]else 6),y+(5 if i<4 else -6),str(i+1),16,teal)
a.dim(0,dp['trace'][4][0],18.8,-21)
a.word(155,-39,'DASHED RED   /   ROTATED C-105 SEARCH BOX CROSSES THE TRACE',21,red)
a.word(155,-51,'CONCEPT ONLY     •     VISIBLE TREES AND BELOW-GRADE CONDITIONS UNRESOLVED',17,ink,f='m')
notes([('Evidence from team image',([['Google Earth','Reported','Trace check'],['Gross area','9.82 ac','39,740 m²'],['Perimeter','831.63 m','830.75 m'],['Elevation range','186.72–189.24 m','2.52 m spread'],['Median','188.14 m','No datum']],[298,260,250],18,48)),
 ('Trace and orientation','Use the supplied 2,048 × 938 view, imagery dated 14 July 2023. Trace eight large handles, omit midpoints and match the reported area. Pixel scale = √(39,740.13 / 238,064.5) = 0.40857 m/px. Use (552,654) as the local origin, right and up positive. The visible scale bar suggests some distortion.'),
 ('Test the simple rectangle','For each rotation, translate the C-105 rectangle to maximize its smallest signed edge clearance. Scan 360° by 0.5°, then ±0.5° by 0.02°. The best sample gives −9.71 m at −10.66° with about 3,421 m² outside. An area comparison alone misses this conflict.'),
 ('Repack the same blocks','Place the 134 m field at (0,0), the 8 × 70 m link at (134,48) and the 90 × 70 m pad at (142,48). Rotate −3.14° and translate by (22.25,22.83) m. Combined area is 24,816 m². Minimum traced edge distance is 6.70 m. The narrower link changes the access concept.'),
 ('Hold for Stage 27','For current planning use the full 23.46-acre team outline on C-106. The 9.82-acre test is retained to show how parcel shape affects fit. Never add the two areas or overlay their local axes. Verify visible trees and all access routes.')])
a.done(False)
sources=[
 ('Purdue University  /  IV.B.4  •  Facilities authorization','https://www.purdue.edu/vpec/policies/facilities-safety/ivb4/'),
 ('Purdue Operations  /  Project and study requests','https://www.purdue.edu/operations/operations-maintenance/home/requesting-work-orders-and-projects/'),
 ('Indiana DHS  /  Building plan review and modular programs','https://www.in.gov/dhs/building-plan-review/'),
 ('Indiana DHS  /  Structural submittal checklist','https://secure.in.gov/dhs/files/structural-submittal-checklist.pdf'),
 ('Purdue EHS  /  Excavation safety and utility locates','https://www.purdue.edu/operations/ehs/safety/compliance-programs/excavation/')]
holds=[
('01','Use and ownership','Purdue sponsor and facilities','Obtain written land limits, approved use, occupancy, research hours, overnight decision and site authorization.'),
('02','Control and easements','Surveyor and property team','Confirm both ADM traces and rail rights. Verify DP-01 beyond the old road and ZC-01 with airport and lab staff. Confirm easements, utilities, tree limits, projects and survey control.'),
('03','Subsurface and drainage','Civil and geotechnical team','Survey contours, outfalls, utilities and groundwater. Obtain geotechnical recommendations, stormwater strategy and permitted disturbance limits.'),
('04','Service capacity','Campus utilities and IT','Identify legal tie-ins, metering, outage requirements and isolation. Check electrical, water, sanitary, data, backup and service routes.'),
('05','Access and staging','Facilities and responders','Demonstrate delivery turning, crane and outriggers, accessible approaches, emergency access, two escape options, winter clearance and assembly area.'),
('06','Building review','Architect and fire reviewer','Determine occupancy, code path, accessibility, travel distances, windowless use, smoke detection, egress, separation and rescue requirements.'),
('07','Shell and foundations','Structural designer','Establish load cases, supports, stacking, anchors, foundation and settlement. Verify field joints, tolerances and independent yard load paths.'),
('08','Services and performance','Discipline engineers','Coordinate equipment, routing, penetrations, controls, safe isolation, ventilation, sanitation, lighting and inspection access with the drawings.'),
('09','Fabrication and release','Responsible design professionals','Resolve conflicts, issue calculations, drawings and specifications. Obtain required signatures, seals, campus approvals, reviews and releases before work.'),
('10','Inspection and turnover','Facilities and operators','Record testing, inspection, commissioning, corrective action, record drawings, training, emergency plans and explicit occupancy authorization.')]
planned=[
 ('C-2xx','Civil and survey','03, 17, 27','Survey base, demolition, grading, erosion controls, utility profiles, drainage, site access and restoration.','01–05'),
 ('L-1xx','Handling and deployment','04, 06','Packed and deployed views, mass and center of gravity, lifting envelope and handling interfaces.','05, 07'),
 ('A-2xx','Architectural plans','05, 06, 22','Dimensioned levels, roof, elevations, longitudinal and transverse sections, room finishes, door and hatch schedules, accessibility and egress.','01, 06'),
 ('A-5xx','Details and assemblies','06, 07','Joint sections, seals, fastening, thermal breaks, liners, TV recesses, access panels, tolerances, removable interfaces and mock-up inspections.','06–08'),
 ('S-1xx','Structure and supports','06, 20','Foundation, frame, shell, supports, anchors, connections, reactions, material grades, joint schedules, deferred items and inspections.','02, 03, 07'),
 ('I-1xx','Controls and low voltage','08, 09','Device plans, equipment schedules, data pathways, camera coverage, alarm matrix, points and loop diagrams.','04, 08'),
 ('Q-1xx','Research equipment','07, 10, 11, 20','Tower assemblies, isolated services, containment, airlock, rover and yard interface drawings. Require specialist release for rigging or occupant support.','06–08'),
 ('P-1xx','Water and waste','12, 13','Plan, risers, drainage, fixtures, clean separation, shutoffs, containment and test schedules.','03, 04, 08'),
 ('M-1xx','Mechanical','14, 15, 19','Plans, sections, duct and pipe routings, condensation control, equipment schedules, air balance and commissioning.','04, 06, 08'),
 ('E-1xx','Electrical and energy','16–18','Single-line, load and panel schedules, feeders, branch layout, grounding, solar, batteries, isolation, emergency supplies.','04, 06, 08'),
 ('FP-1xx','Life safety','05, 18, 22','Fire strategy, separation, detection, alarms, suppression, emergency access and lighting.','05, 06, 08'),
 ('G-7xx','Specifications and turnover','23–27','Keyed takeoffs, specifications, alternates, revision history, inspections, record updates, approvals, commissioning and maintenance handover.','01–10')]
def register(name,rows):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(rows)
register('Field-verification',[['ID','Hold','Suggested lead','Evidence required','Status','Assigned to','Evidence link','Reviewer and date']]+[[*row,'OPEN','','','']for row in holds])
register('Drawing-register',[['Sheet','Scope','Stage references','Deliverable','Verify first','Status','Release authority']]+[[t,title,'03','PDF + model-space DXF'if k else'PDF','Open checks per G-601','P02 feasibility only','None']for t,title,k,_ in pages]+[[*r,'PLANNED','Pending applicable reviews']for r in planned])
register('References',[['Title','Source or path']]+sources+[
 ('ASTRO-USA work plan, pp. 2–3','primary-habitat/ASTRO-USA_Primary_Habitat_Work_Plan.pdf'),
 ('Mission study, pp. 3–6 and land assumptions','primary-habitat/mission/ASTRO-USA_Mission_Basis.pdf'),
 ('Mission study, area and lamps','primary-habitat/mission/Site_scenarios.csv'),
 ('ADM vertices','primary-habitat/mission/Boundary_points.csv'),
 ('Team ADM map images','primary-habitat/site/adm-site-outline.webp, adm-site-profile.webp, adm-site-overview.webp'),
 ('Purdue Engineering, Zucrow Labs research and airport context','https://engineering.purdue.edu/ME/Research/Labs/People/HVAC'),
 ('FAA, solar projects on airports. Confirm applicability and property with airport staff.','https://www.faa.gov/newsroom/faa-issues-policy-solar-projects-airports'),
 ('ZC-01 area supplied by team','Google Earth image dated 2023-07-14, 28.27 ac measured by team. See Zucrow-tract.csv and C-108.'),
 ('DP-01 full tract supplied by team','Google Earth image dated 2023-07-14, 23.46 ac measured by team. See Discovery-tract.csv and C-106.'),
 ('DP-01 historical core supplied by team','Google Earth image dated 2023-07-14, 9.82 ac polygon. Team reports subsequent removal of the inner road. Stage 27 to check land use. See Discovery-check.csv.'),
 ('Study assumptions','All spatial reservations, grid, transfers, margins and search dimensions are ASTRO-USA P02 proposals, subject to field verification.')])
rows=[['Option (separate alternatives)','Ref','Scope','Qty','Unit','Basis or exclusions','Supplier and date','Materials USD','Equipment USD','Required professional and licensed work USD','Other paid labor USD','Approved donated hours','Avoidable paid labor USD','Other costs USD','All-paid total USD','Student-assisted cash USD','Excluded scope / validity']]
for key,s in [('Pilot',P),('Expanded',X)]:
    for m in s['blocks']:
        x,y,w,h=m['box']
        rows.append([key,m['id'],m['name'],round(w*h,3),'reserved m2','Use as zoning reference only. '+m['note']]+['']*11)
    for i,n,q,unit,details in [('SUR','Survey and geotechnical allowance',1,'study','Confirm limits before assigning unit costs.'),('PRO','Professional reviews and permitting',1,'study','Keep professional tasks in both labor cases.'),('PV','External solar study',s['fieldArea'],'reserved m2','Exclude P. Lamp proxy only. List service routes separately.'),('ALT','High bay survey',1,'alternate','Price separately from ADM.'),('ALT2','Alternate site survey',1,'alternate','Exclude from ADM total.')]:
        rows.append([key,i,n,q,unit,details]+['']*11)
for k,label,qty,unit,detail in [
    ('ADM','Mission Control',1,'existing room review','Use inside ADM. Confirm existing restroom and break facilities. No separate building.'),
    ('DP-01 or ZC-01','Mission Control',48,'gross m2','One building per selected site. See A-103. Equipment in MC11–MC25 is separate.'),
    ('ZC-01','RV',13200,'reserved m2','No grading or paving quantities.'),
    ('ZC-01','Y',3000,'reserved m2','Includes offload study. Independent specialist design.'),
    ('ZC-01','L',480,'reserved m2','Response planning. No road connection assumed.')]:
    rows.append([k,label,'Option-specific allowance',qty,unit,detail]+['']*11)
register('Estimate-return',rows)
register('Mission-Control',[['Site','Item','Quantity','Unit','Basis','To confirm']]+[
 ['ADM','Ground operations',1,'existing room','Inside ADM building','Assignment, shared restroom, break access and services'],
 ['DP-01 or ZC-01','Support building',48,'gross m2','A-103. One per selected site','Freestanding outside D and H. Confirm site and service runs.'],
 ['DP-01 or ZC-01','Operations and entry',29.4,'gross m2','4.90 x 6.00 m','Two desks, four monitors, shared six-tile wall, cabinet, UPS and voice'],
 ['DP-01 or ZC-01','Break room',10.385,'gross m2','3.10 x 3.35 m','Sink, counter, cold storage, table and two seats'],
 ['DP-01 or ZC-01','Restroom',8.215,'gross m2','3.10 x 2.65 m','WC, basin, drainage, exhaust, privacy and access review'],
 ['All','Services and lifecycle',1,'allowance','Control_equipment.csv MC11 through MC25','Coordinate cabinet, power, network, cooling, maintenance, consumables, utilities and staffing']])
register('Campus-comparison',[['Case','Land basis m2','Main reservation m2','Optional second PV m2','MC footprint m2','Additional test areas m2','All included m2','Unassigned m2','Mission Control','Scope']]+[[k,round(data['acre'],2),round(d['occupied'],2),0,0,0,round(d['occupied'],2),round(d['left'],2),'Inside ADM, room TBD','Separate PV land excluded. See C-104.']for k,d in data['cases'].items()]+[[k,round(v['area'],2),33750,17956,48,v.get('extra',0),v['occupied'],round(v['left'],2),'8 x 6 m detached outside D, location provisional','PV2 held for expansion only. Check access, services, solar, airport and campus constraints.']for k,v in [('DP-01',data['tract']),('ZC-01',data['zucrow'])]])

a=Map(10,148,255);zc=data['zucrow']
a.poly(zc['trace'],'REF-GRASS',teal,3.5,'#edf6ed',True)
for g in zc['blocks'][:5]:
    x,y,w,h=g['box'];k=g['id'];c,f=pal[{'D':'building','H':'building','PV1':'solar','T':'access','PV2':'solar'}[k]]
    a.rect(g['box'],'C-PAD' if k in ('D','H')else'E-PV'if k!='T'else'C-ACCESS',c,white if k in ('PV2','D') else f,2.5,[12,7]if k=='PV2'else None)
    if k=='D':continue
    if k=='T':a.word(x+67,y+4,'8 m TRANSFER',13,gold,112,'m');continue
    if k.startswith('PV'):
        for i in range(6):
            for j in range(6):a.rect([x+4+20*i+6*(i>=3),y+4+20*j+6*(j>=3),20,20],'E-PV',line,None,.95)
for x,y,t,sub in [(91,91,'PV1  /  LAMPS','134 × 134 m'),(91,201,'H  /  PAD','90 × 70 m'),(241,85,'PV2  /  RESERVE','134 × 134 m')]:
    a.word(x,y+6,t,19,ink,90);a.word(x,y-6,sub,16,muted,f='m')
a.rect(zc['blocks'][5]['box'],'C-PAD',teal,white,2)
a.poly([(246,188),(290,188)],'G-TEXT',teal)
a.word(328,188,'MC  /  A-103',16,teal)
for g in zc['blocks'][6:]:
    x,y,w,h=g['box']
    a.rect(g['box'],'C-ACCESS' if g['id']=='L'else'C-PAD',gold,'#fff1d1',2)
    a.word(x+w/2,y+h/2,g['id'],15 if h>8 else 9,gold)
a.word(54,414,'RV + Y   /   SEE C-109',17,ink)
a.word(254,403,'ZC-01   /   28.27 ac',24,teal)
a.word(254,387,'IMAGE AXES ONLY',17,muted,f='m')
a.dim(16,166,243,253);a.dim(18,243,16,-20,True)
a.dim(174,308,18,-14);a.dim(18,152,308,352,True)
a.word(153,-44,'EXISTING OPERATIONS AND ADJACENT LAND USE REQUIRE CAMPUS REVIEW',18,muted)
notes([('Zucrow-area candidate',([['2023 image','Area (m²)','Acres'],['Whole outline','114,405','28.27'],['D   Combined','33,750','8.34'],['PV2   Optional','17,956','4.44'],['MC   Freestanding','48','0.01'],['RV + Y + L','16,680','4.12'],['Total held','68,434','16.91'],['Unallocated','45,971','11.36']],[395,228,185],18,44)),
 ('Geometry and fit','Use the seven large markers in the supplied 14 July 2023 image. Scale to 28.27 acres at 0.91550 m/px with origin (783,747). Reported perimeter is 1,480.57 m versus 1,477.66 m traced. Image elevations span 182.52–185.43 m with a 184.53 m median. Verify all levels.'),
 ('Compare the same land budget','Add (16,18) m to C-105. Place PV2 at (174,18) m. Margins are 13.34 m for D and 12.41 m for PV2. C-109 reserves 16,680 m² for trials. The 48 m² Mission Control building stands outside D, beside the yard. See A-103.'),
 ('Isolation and access','Controlled entry is a research goal. Verify actual pedestrian use, access authority, responder routes, emergency exits, visitor check-in, accessible drop-off and delivery timing. Compare noise, vibration and operational restrictions before selecting a location.'),
 ('Coordination required','Purdue describes Zucrow propulsion research near its airport. Confirm site identity, ownership, permitted uses and testing compatibility. Consult airport staff on glare, height and any aviation reviews. Do not assume on-airport rules apply. See References.csv. No power from nearby arrays is credited.')])
a.done(False)

# Zucrow mobility study. Only exclusive reservations enter the land schedule.
a=Map(11,139,268)
a.poly(zc['trace'],'REF-GRASS',teal,3,'#eaf5ed',True)
a.rect([16,18,150,225],'C-PAD',blue,'#dbe6f1')
a.word(82,192,'D   /   HABITAT AND SOLAR',17,blue)
a.rect([174,18,134,134],'E-PV',blue,'#dfedf2',2,[10,6])
a.word(236,144,'PV2   /   OPTIONAL FIELD',16,blue)
a.rect([238,185,8,6],'C-PAD',teal,white,2)
a.poly([(246,188),(278,188)],'G-TEXT',teal)
a.word(282,195,'MC   /   A-103',15,teal)
for tag,code in [('RV','building'),('Y','yard'),('L','access')]:
    b=next(g['box']for g in zc['blocks']if g['id']==tag)
    a.rect(b,'C-ACCESS'if tag=='L'else'C-PAD',*pal[code],2)
a.rect([24,271,94,104],'C-PAD',blue,white,2,[12,6])
a.word(71,379,'RV   /   ROVER TEST RESERVE',17,blue)
a.word(71,328,'94 × 104 m',27,blue)
a.word(71,320,'INTERIOR STUDY BOX',18,blue)
a.word(71,312,'ROUTE TBD',17,muted)
a.word(71,267,'8 m REVIEW BAND',15,blue)
a.word(206,235,'L   /   RESPONSE',14,gold,58)
a.rect([181,192,30,20],'A-BAY',gold,white,2,[10,5])
a.word(196,204,'OFFLOAD',16,gold)
a.word(196,200,'STUDY',16,gold)
a.word(199,179,'Y   /   TERRAIN',18,ink)
a.word(199,173,'NO ROVER TRAFFIC',14,red)
a.dim(16,126,383,394);a.dim(263,383,16,6,True)
a.dim(174,224,164,158);a.dim(164,224,174,169,True)
a.dim(181,211,212,219);a.dim(192,212,211,218,True)
a.dim(224,238,185,182)
a.word(74,254,'NO DIRECT DRIVE FROM ROVER APRON',15,red)
notes([('Separate research areas',([['ID   /   Use','Size (m)','Land (m²)'],['RV   Rover driving','110 × 120','13,200'],['Y   Moon / Mars yard','50 × 60','3,000'],['L   Response corridor','6 × 80','480'],['Extra footprint','4.12 acres','16,680'],['With D, PV2 and MC','16.91 acres','68,434']],[412,190,206],18,47)),
 ('Rover program','Reserve a separate area for braking, visibility, handling, docking approach and remote recovery trials. The 8 m interior band is a space allowance, not a safe stopping distance. Select a vehicle and establish speeds, turning envelopes, containment, protection and clear zones with qualified reviewers.'),
 ('Terrain and offload','The yard is twenty times the 10 × 15 m ADM reserve. The smaller area inside D may serve as staging at ZC-01. The 30 × 20 m study box within Y is a placeholder for an independently supported XY system. No suspension design or human-use approval is included.'),
 ('Keep operations separate','Keep L clear for response. The yard is 12 m above PV2 on the map. Mission Control is 14 m to its right. Neither distance is a safety standard. Establish separate controlled entries, extraction, vehicle transport and pedestrian routes before connecting to a road. The stationary apron stays inside the habitat area. No travel under a rig or through crew areas is assumed.'),
 ('Hold points','Verify soil bearing, drainage, dust containment, noise, sightlines, facility conflicts and accessible rescue. The narrowest outer margin is 11.23 m at L. Verify routes before fixing the plan. No approved route or driving authorization exists.')])
a.done(False)
# A separate ground operations building. All wall lines and openings are space planning references.
a=Map(12,4,3)
for b,c in [([0,0,4.9,6],'#ebf4f8'),([4.9,0,3.1,2.65],'#f2ecf7'),([4.9,2.65,3.1,3.35],'#edf6ee')]:
    a.rect(b,'A-BAY',c,c,1)
a.poly([(1.85,0),(0,0),(0,6),(8,6),(8,0),(3.05,0)],'A-SHELL',ink,6)
for lo,hi in [(0,.7),(1.8,3.12),(4.22,6)]:a.poly([(4.9,lo),(4.9,hi)],'A-SHELL',ink,4)
a.poly([(4.9,2.65),(8,2.65)],'A-SHELL',ink,4)
for x in [.5,2.35]:
    a.rect([x,3.14,1.65,.78],'A-BAY',blue,white)
    for i in [0,1]:a.rect([x+.12+i*.76,3.72,.66,.075],'A-BAY',blue,blue)
    a.circle(x+.825,2.61,.29,'A-BAY',blue,1.6,white)
    a.word(x+.825,3.43,'OP 01'if x==.5 else'OP 02',15,ink)
a.rect([1.04,5.72,2.56,.12],'A-BAY',blue,blue)
a.word(2.32,5.53,'SHARED 6-VIEW DISPLAY',15,blue)
a.rect([.24,.25,.74,.84],'A-BAY',blue,white);a.word(.61,.75,'IT',14,blue);a.word(.61,.55,'UPS',14,blue)
a.word(2.45,4.89,'01   OPERATIONS',22,blue)
a.word(2.45,4.62,'4.90 × 6.00 m gross',17,blue,f='m')
a.word(2.45,1.68,'ENTRY AND RELIEF',16,muted)
a.word(2.45,1.41,'CIRCULATION',16,muted)
a.rect([5.2,5.22,2.56,.56],'A-BAY',teal,white)
a.word(6.48,5.51,'SINK   /   COUNTER   /   FRIDGE',14,teal,2.43)
a.word(6.5,4.78,'02   BREAK ROOM',20,teal)
a.word(6.5,4.52,'3.10 × 3.35 m gross',16,teal,f='m')
a.rect([6.43,3.36,.78,.74],'A-BAY',teal,white)
for x in [6.13,7.51]:a.circle(x,3.73,.2,'A-BAY',teal,1,white)
a.rect([7.13,1.67,.56,.72],'A-BAY',muted,white)
a.word(7.41,2.03,'WC',16,ink)
a.rect([5.35,1.94,.88,.48],'A-BAY',muted,white);a.word(5.79,2.18,'BASIN',14,ink)
a.word(6.49,1.15,'03   RESTROOM',20,ink)
a.word(6.49,.89,'3.10 × 2.65 m gross',16,muted,f='m')
a.word(2.45,-.24,'ENTRY  /  STUDY OPENING',15,teal)
a.dim(0,4.9,6,6.48);a.dim(4.9,8,6,6.48);a.dim(0,8,6,6.99)
a.dim(0,6,0,-.69,True);a.dim(0,2.65,8,8.59,True);a.dim(2.65,6,8,8.59,True)
a.dim(1.85,3.05,0,-.69)
a.word(4,7.85,'MC   /   MISSION CONTROL     •     STANDALONE OPTION     •     NO ASSIGNED LOCATION',20,blue,12.2)
a.word(4,-1.46,'OPENINGS ARE STUDY GAPS     /     DOOR SWINGS AND ACCESSIBILITY REVIEW PENDING',17,red,12)
notes([('Two-operator building',([['Zone','Gross m²','Program'],['01   Operations','29.40','Two stations and IT'],['02   Break','10.39','Counter and table'],['03   Restroom','8.22','WC and basin'],['Total before partitions','48.00','Approx. 517 ft²']],[338,143,327],18,49)),
 ('Placement','ADM uses indoor space within the existing center, with existing or shared facilities subject to assignment. At DP-01 and ZC-01, allow a separate 8 × 6 m building on each plot outside the habitat and the combined block D. Show independent services and access. Resolve the actual site with Purdue.'),
 ('Workstations','Use two computers, four desk monitors, two chairs, headsets and one shared display for six views. Keep the cabinet locked and provide protected power and cooling. Check thermal loads, sightlines, speech privacy, glare and shift handoffs.'),
 ('Utility interfaces','Reserve potable water, sanitary drainage, handwashing, power, accessible approach, lighting and ventilation. Keep the break area separate from consoles. Review restroom exhaust, plumbing, privacy, accessible clearances, fixtures and emergency escape with the design team.'),
 ('Data and continuity','Send approved telemetry and video from the local gateway to the ground room. Keep crew displays and alarms available during link loss. Confirm independent voice backup. See MC11–MC25 in Control_equipment.csv. Utilities and room assignments remain unconfirmed. Individual room areas are rounded.')])
a.done(False)
page(13)
y=head(58,1488,'01','Field checks and design decisions',1480)
for num,title,lead,detail in holds:
    tx(59,y,num,19,teal,'m');tx(118,y,title,23,ink,'b')
    tx(1536,y,lead,19,muted,'r','r')
    y=para(118,y-32,detail,1390,19)-28
if y<135:print('check holds',y)
y=head(1595,1488,'02','How to use P02',928)
for title,detail in [('Request a study','Route a preliminary estimate through the Purdue department initiator and facility manager. Campus Administrative Operations coordinates the work. Purdue IV.B.4 requires written consent from the CFO or designee for construction or installation.'),
 ('Compare budgets','Use each option separately. Price reserved areas as study allowances only. List quantities and rates behind each estimate. Add materials, equipment, professional work, other labor and other costs. Deduct only explicitly replaceable paid labor for the student-assisted case. Keep supervision and approvals.'),
 ('Coordinate the builder set','Drawing-register.csv schedules architectural, civil, structural and service plans, sections, elevations, details and specifications. Resolve field conflicts and obtain the responsible professionals’ reviews and applicable signatures, seals and permits. Confirm state and local review paths, including modular classification.'),
 ('Trace design assumptions','Use the primary habitat work plan pp. 2–3, Stage 02 mission study pp. 3–6, Site_scenarios.csv and Boundary_points.csv. All new land reservations are planning assumptions. See References.csv for source locations.')]:
    tx(1595,y,title,22,ink,'b')
    y=para(1595,y-32,detail,925,19)-22
y=head(1595,y-12,'03','Agency references   /   open links',928)
for i,(name,url)in enumerate(sources):
    tx(1595,y,'0'+str(i+1)+'    '+name,19,blue,'b',w=920)
    doc.linkURL(url,(1595,y-6,2515,y+21),relative=0)
    y-=39
if y<135:print('check sources',y)
end();doc.save()

# Package the reviewed sheets and their input schedules together.
bundle=D/'ASTRO-USA_Site_Review.zip'
contents=sorted(p for p in D.iterdir()if p.suffix in ('.csv','.pdf','.json','.dxf'))
with zipfile.ZipFile(bundle,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in contents:z.write(p,p.name)
    z.writestr('SHA256SUMS',''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n'for p in contents))
library=[[str(p),p.stat().st_size]for p in [bundle]+contents if p.suffix!='.json']
Path('website/site-files.js').write_text('const SITE_FILES = '+json.dumps(library,indent=1)+';\n')
