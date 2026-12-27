"""Render the launch trade sheets and editable model space. Run model.py first."""
import sys
sys.dont_write_bytecode=True
from model import *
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
stem='ASTRO-USA_Launch_Review'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Transport, launch and deployment study   •   04')
c.setAuthor('ASTRO-USA   /   Purdue SEARCH team review')
def word(x,y,t,s=24,f='r',col=ink,maxw=None,align='l',angle=0):
    t=str(t)
    if maxw and fm.stringWidth(t,f,s)>maxw:
        s*=maxw/fm.stringWidth(t,f,s)
    if s<13:raise ValueError((t,s))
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
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     TRANSPORT REVIEW',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,'04     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P01      /      27 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / 06',33,'m',ink,220,'r')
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
        self.d=ezdxf.new('R2013',units=6);self.d.header['$LUNITS']=2;self.d.header['$LUPREC']=4
        self.m=self.d.modelspace();self.k=72/(.0254*scale);self.code=code
        for name,ci in [('PROFILE',5),('PACK',3),('CASE',4),('CLEAR',2),('HOLD',1),('NOTE',7),('DIMS',7),('AXIS',8)]:
            self.d.layers.add(name,color=ci)
        self.origin(70,234)
    def origin(self,x,y):self.x=x;self.y=y
    def xy(self,x,y):return self.x+x*self.k,self.y+y*self.k
    def poly(self,pts,lay='PROFILE',col=blue,fill=None,close=False,dash=None,weight=3):
        path([self.xy(*p)for p in pts],col,weight,fill,dash,close)
        self.m.add_lwpolyline(pts,close=close,dxfattribs={'layer':lay})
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
    def finish(self):
        from ezdxf import zoom
        self.d.layers.add('REVIEW',color=1)
        self.m.add_text('ASTRO-USA | '+self.code+' | P01 | METRES | STUDY ONLY | NO FABRICATION, LIFTING OR FLIGHT RELEASE',height=16/self.k,
                        dxfattribs={'layer':'REVIEW'}).set_placement((0,-3.6))
        zoom.extents(self.m)
        assert not self.d.audit().errors
        self.d.saveas(D/(self.code+'.dxf'))
        c.showPage()
title(1,'T-100','How to move a habitat bay','decision record')
rect(70,1163,2452,325,ice)
word(109,1428,'RECOMMENDATION     /     KEEP TWO SECTIONS IN THE NEXT LAYOUT',21,'m',teal)
word(107,1342,'Keep the 4.30 m shell as the baseline. Test 4.70 m for the full-width deck.',49,'h',ink,2335)
para(110,1273,2315,'Model a 3.20 m clear deck in the smaller cylinder. Retain the wider option until the team measures the floor, liners, racks and service paths. Use separate price requests for local assembly and complete modules. Neither option has a verified flight mass.',27)
word(76,1090,'Transport checks for one rigid reference bay',35,'h')
items=[('4.50 × 8.80 m','PACKED DIAMETER × LENGTH','The adapter study adds 0.40 m below.'),('9.20 m','TOP ABOVE STUDY DATUM','Compare the taper at this height.'),('15.97 t','ISS MASS SENSITIVITY','Destiny mass proxy plus a 10% kit.'),('0.97 t over','15 t LANDING SCENARIO','The heaviest lunar case still falls short.')]
for i,(v,h,n) in enumerate(items):
    x=76+615*i
    word(x,995,v,48,'h',teal if i<3 else red);word(x,944,h,21,'m',ink);word(x,900,n,22,'r',gray,580)
path([(75,852),(2517,852)],line)
table(75,790,[350,175,205,805],[['Site option','Pilot','Expanded','What counts'],['Bay cylinders','17','37','4 core + 6 upper + 1 fungal + 6 or 26 plant'],['Hub + airlock','2','2','Independent geometry and handling checks'],['Total positions','19','39','One alternative at a time. No flight counts.']],68)
para(76,466,1470,'Transport-register.csv maps each occupied A-101 position to an individual packaging check. The B3 access void, connectors, support structures, utilities and offload equipment require separate accounting. Detached ground facilities stay on Earth.',24)
word(76,288,'Decision needed from the layout team',28,'b')
para(76,237,1515,'Select a deck and pitch only after routing a second exit, allowing wall farms and checking the hub bypass.',22)
word(1672,792,'Sheet guide',31,'h')
for i,(code,n) in enumerate([('T-101','Rocket profiles and adapter limits'),('T-102','Clear width and site assembly'),('T-103','Packing alternatives and handover'),('T-104','Calculation appendix'),('T-105','Sources and limits')]):
    y=719-i*108;word(1672,y,code,23,'m',teal);word(1815,y,n,25,'b')
    path([(1672,y-35),(2517,y-35)],line,1)
    c.linkRect('',code,(1672,y-32,2517,y+36),relative=0,thickness=0)
c.showPage()

title(2,'T-101','Check the profile at the top of the package','axial section',50)
a=Plate('T-101',50);a.origin(121,347)
for name,x,pro,toplabel in [('STARSHIP    /    2020',6.2,SS,'R at 9.20 m = 3.816 m'),('NEW GLENN    /    HC',19,NG,'Minimum R = 3.114 m')]:
    z=pro[-1][0];r=pro[0][1]
    a.tx(x,19.32,name,24,ink)
    a.tx(x,18.52,toplabel,20,gray,f='m')
    a.poly([(x-q,h) for h,q in pro]+[(x+q,h)for h,q in reversed(pro)],'PROFILE',blue,tint,True)
    a.box(x-2.25,.40,4.50,8.80)
    a.box(x-2.15,.55,4.30,8.50,'CASE',teal,white)
    a.box(x-2.25,0,4.5,.40,'CLEAR',gold,sand)
    a.poly([(x,-.25),(x,z+.3)],'AXIS',line,dash=[9,8],weight=1.5)
    a.dim(x-r,x+r,0,-.86,False,2 if pro==SS else 4)
    a.dim(.4,9.2,x-2.25,x-2.75,True)
    a.dim(x-2.25,x+2.25,9.2,10.17)
    a.dim(0,z,x+r,x+r+.97,True)
    a.tx(x,5.35,'R   /   BAY',21,teal)
    a.tx(x,4.43,'4.30 × 8.50',17,ink)
    a.tx(x,-1.62,'STUDY DATUM   /   0.00',16,gray)
    a.tx(x,-2.35,'Radial gap   +'+('1.566' if pro==SS else '0.864')+' m',20,teal)
    if pro==NG:
        a.tx(x,14.5,'Ogive excluded',22,gray)
        a.tx(x,13.6,'11.43 m straight section',18,gray)
        a.tx(x,12.7,'High-capacity datum only',17,gray)
    else:
        a.tx(x,13.15,'TAPER',18,blue)
        a.tx(x,12.35,'Fig. 4  [05]',16,blue)
path([(1645,212),(1645,1487)],line)
y=1440
for i,(h,b) in enumerate([
 ('What the profiles show','Blue marks the study boundary. Green adds 100 mm around the barrel and 150 mm at each end. The amber base reserves 400 mm below the package. Neither plot checks the exit path, bending, motion or attachment hardware.'),
 ('Starship  [05]','The March 2020 guide gives a design value above 100 t to low Earth orbit. Use the historical shape only for comparisons. Request the current payload opening, integration route and extraction volume.'),
 ('New Glenn  [06–08]','Use the 37.2 t high-capacity structural interface in the 2018 guide. The 10 t standard interface is too light here. Include a separate separation system. The 45 t orbit class and announced 10 t GS3 lunar injection case have different boundaries.'),
 ('Falcon Heavy  [09–10]','The 5.2 m fairing is an exterior dimension. Obtain the exact static model. The reference mass exceeds 10.885 t and is below 19.05 t for the larger fitting. Neither mass nor 63.8 t to orbit settles the fit or center of gravity.'),
 ('SLS  [11–12]','Block 1 sends over 27 t toward the Moon in its mission configuration. No independent bay allocation is established. GAO reports Block 1B cancellation in May 2026. Exclude its proposed cargo geometry.')]):
    y=note(1695,y,808,h,b,f'{i+1:02}',22)-48
assert y>85,y
a.finish()
title(3,'T-102','Clear section and a road transport alternative','cross sections',25)
a=Plate('T-102',25);a.origin(62,256)
for x,d,w,n in [(3.6,4.3,A['width'],'01    FULL WIDTH'),(10.7,4.3,3.2,'02    NARROWER DECK'),(17.8,4.7,A['width'],'03    WIDER SHELL')]:
    y=7.36;t=.12;h=A['height'];diag,inside,gap,pitch=section(d,w,t)
    edge=red if gap<0 else teal
    a.tx(x,10.49,n,24)
    a.circ(x,y,d/2,'CASE',blue,tint);a.circ(x,y,inside/2,'PROFILE',blue,white)
    a.box(x-w/2,y-h/2,w,h,'HOLD' if gap<0 else 'CLEAR',edge,pink if gap<0 else mint)
    a.poly([(x-w/2,y-h/2),(x+w/2,y+h/2)],'AXIS',edge,dash=[7,7],weight=1.7)
    a.tx(x,y+.74,'OD '+f'{d:.2f}'+' m',20,ink)
    a.tx(x,y-.73,'ID '+f'{inside:.2f}'+' m',20,ink)
    a.dim(x-w/2,x+w/2,y-h/2,y-d/2-.48,False,2 if w==3.2 else 4)
    a.dim(y-h/2,y+h/2,x+w/2,x+2.73,True,4)
    a.tx(x,3.72,f'{gap:+.1f} mm at corners'.replace('-','−'),25,edge)
    a.tx(x,3.27,f'Bare gap at pitch   {pitch:.2f} m',19,gray)
path([(72,564),(2520,564)],line)
# Cross-section of one curved transport panel. Depth includes a conceptual backing allowance.
d=4.7;rad=d/2;ch,depth,diag=capsule(d);x=2.7;y=.22
a.box(x-ch/2-.1,y-.1,ch+.2,depth+.2,'PACK',teal,mint)
a.box(x-ch/2,y,ch,depth,'CLEAR',gold,sand)
a.poly([(x+rad*math.sin(math.radians(i)),y+depth-rad*(1-math.cos(math.radians(i))))for i in range(-30,31)],'CASE',ink,weight=4)
a.dim(x-ch/2-.1,x+ch/2+.1,y+depth+.1,1.4)
a.tx(x,2.08,'ONE OF SIX SECTORS',21,ink)
note(645,491,830,'Purdue road option  [16–17]','A 2.35 m chord plus edge protection gives a 2.55 m load. That leaves 41 mm against 8 ft 6 in before trailer hardware. The carrier must verify total dimensions, axle loads, route and permits.',s=23)
note(1585,491,895,'Clearance still needs a mock-up','The 120 mm radial allowance represents every layer in this test. Floor depth, services, tolerances, pressure structure and uneven wall build-up may consume the margin. Recheck a 4.30 m hub across the 4.00 m spine.',s=23)
a.finish()

title(4,'T-103','Packed, deployed and ready for review','handling comparison',50)
a=Plate('T-103',50);a.origin(133,291)
for i,(key,cap) in enumerate([('R','Rigid bay'),('F','Folding frames'),('E','Expandable'),('S','On-site assembly')]):
    p=BY[key];v=calc(p);x=6.45*i+2.85
    a.tx(x,20.04,key+'   /   '+cap,23)
    a.tx(x,19.05,'AS PACKED',17,gray,f='m')
    w=v['d'];h=v['length'];y=9.35
    a.box(x-w/2,y,w,h,'PACK',teal,mint)
    a.box(x-p['d']/2,y+.15,p['d'],p['l'],'CASE',blue,white)
    a.dim(x-w/2,x+w/2,y,y-.76,False,3 if key=='S' else 2)
    a.dim(y,y+h,x+w/2,x+w/2+.57,True)
    a.tx(x,y+h*.54,'1 of 6' if key=='S' else key,20,teal)
    if key=='F':
        for s in (-1,1):a.box(x+s*1.76-.11,y+.56,.22,h-1.12,'CLEAR',gold,sand)
    a.tx(x,7.31,'DEPLOYED SECTION',17,gray,f='m')
    z=4.0;r=(p['outD'] if key!='F' else 4.3)/2
    a.circ(x,z,r,'CASE',blue,tint)
    if key=='F':
        for xx in (x-r-.35,x+r):a.box(xx,z-.98,.35,1.96,'CLEAR',gold,sand)
    if key=='E':a.circ(x,z,p['d']/2,'PACK',teal,mint)
    if key=='S':
        for j in range(6):
            t=math.pi*j/3
            a.poly([(x,z),(x+r*math.cos(t),z+r*math.sin(t))],'AXIS',gray,weight=1.7)
    a.dim(x-p['outD']/2,x+p['outD']/2,z,1)
    a.tx(x,-.25,'Length 8.50 m',19,gray)
path([(1645,212),(1645,1487)],line)
y=1450
for i,(h,b) in enumerate([
 ('Match the handling option','R keeps the wall rigid. F folds two external frames inside a 4.30 m limit. Leaving those frames fixed increases packed diameter to 5.20 m. Two adjacent unfolded bays would overlap by 200 mm on 4.80 m centers.'),
 ('What still needs proof','E targets 3.20 × 5.60 m stowed. BEAM demonstrated expansion [04] at a different scale. S shows a single packed sector and all six positions at completion. Its seams indicate angles only. Neither has a mass estimate.'),
 ('Purdue  /  delivery and staging','Confirm road and campus access. Reserve support space and the unloading path. Require a qualified handling plan, ground checks, a recovery route and an empty mock-up review before physical work.'),
 ('Moon and Mars  /  transfer','Validate launch, separation and arrival independently. Test the landing and unloading geometry [15]. Check the rotation sweep, soil response, service and alternate exit paths. Mars adds atmospheric entry and descent.'),
 ('Handover  /  all cases','Review alignment, isolation, utilities, local controls and loss of the ground link. Log unoccupied test evidence and obtain independent releases. Use Handover-checks.csv to track each open decision.')]):
    y=note(1695,y,813,h,b,f'{i+1:02}',22)-50
assert y>101,y
a.finish()
title(5,'T-104','Calculation appendix','inputs and worked examples')
w=1165
left=[
 ('Packing one rigid bay','All dimensions are in metres. Set radial protection r = 0.10, end protection e = 0.15 and base reserve b = 0.40. Packed D = 4.30 + 2r = 4.50. Packed L = 8.50 + 2e = 8.80. Top = b + L = 9.20. Mid-height = b + L/2 = 4.80. Determine actual CG separately from Σ(m × z) / Σm.'),
 ('Check the narrowest station  [05–06]','Starship R(9.2) ≈ 3.85 + (9.2 − 9)(3.68 − 3.85)/(10 − 9) = 3.816. Radial gap = 3.816 − 4.50/2 = 1.566. For New Glenn HC use 6.2281/2 − 4.50/2 = 0.86405. Straight height remaining = 11.43 − 9.20 = 2.23. No credit above the straight section.'),
 ('Resolve A-102  [18]','Convert ft × 0.3048. Clear diagonal = √(3.6576² + 2.4384²) = 4.39589. Bare shortfall = 4.39589 − 4.30 = 95.9 mm across. With a 0.12 build-up each side, minimum outside diameter = 4.63589. At 4.70, corner gap = (4.70 − 0.24 − 4.39589)/2 = 32.1 mm.'),
 ('Check the smaller rectangle','For 3.20 × 2.4384, diagonal = 4.02316. Gap = (4.30 − 0.24 − 4.02316)/2 = 18.4 mm. The maximum ideal width is √(4.06² − 2.4384²) = 3.246 m. Bare shell gaps = 4.80 − 4.30 = 0.50 and 4.80 − 4.70 = 0.10. Hub overhang = (4.30 − 4.00)/2 = 0.15 per side.'),
 ('Six 60° panels  [16–17]','Chord = 4.70 sin(30°) = 2.35. Bounding depth = 2.35[1 − cos(30°)] + 0.12 backing = 0.43484. Circular pack = √(2.35² + 0.43484²) + 0.20 = 2.58989. Flat transport width = 2.35 + 0.20 = 2.55. Margin = 8.5 × 0.3048 − 2.55 = 0.0408 m.')]
right=[
 ('Mass analogs  [01–03]','Multiply pounds by 0.45359237 and round to the nearest kg before the kit. Destiny 32,000 → 14,515. Unity 26,225 → 11,895. Quest 21,877 → 9,923. Add a 10% study kit carried to the surface. R = 14,515 × 1.10 = 15,966.5 kg. Replace with measured components by mission leg.'),
 ('Separate the limiting cases  [06, 08–09]','New Glenn HC mass difference = 37,200 − 15,966.5 = +21,233.5 kg. Falcon 2,624 mm fitting = 19,050 − 15,966.5 = +3,083.5 kg. Announced GS3 7×2 injection case = 10,000 − 15,966.5 = −5,966.5 kg even before other transfer hardware. No combined service assumed.'),
 ('Backsolve a lunar mass target  [13]','At 12,000 and 15,000 kg the deficits are 3,966.5 and 966.5 kg. With the same kit fraction, bare limits are 12,000/1.10 = 10,909.1 and 15,000/1.10 = 13,636.4 kg. At 15 t, reduce the 14,515 kg proxy by 878.6 kg or 6.1%. Check every separately shipped item.'),
 ('No verified Mars delivery  [10, 14]','A quoted 16,800 kg Mars trajectory minus the R case leaves 833.5 kg before other mission hardware. Landing more than 20 t is a human-scale research problem. A 20 t payload line would leave 4,033.5 kg by subtraction only. No lander, mass ratio or surface allocation is credited.'),
 ('Count positions once  [18]','Pilot = 4 + 6 + 1 + 6 + 1 hub + 1 airlock = 19. Expanded replaces six plant bays with 26, giving 39. The access void contributes zero. Fixed frames add 2 × 0.35 = 0.70 m to the bay span. Alternative configurations replace a position. Do not sum the alternatives.')]
path([(1293,217),(1293,1482)],line)
for i,column in enumerate((left,right)):
    for j,(head,body) in enumerate(column):
        bottom=note(77+1243*i,1444-j*256,w,head,body,f'{j+1+5*i:02}',22)
        assert bottom>1444-j*256-245,(body,bottom)
c.showPage()
title(6,'T-105','Source register and limits','clickable references')
word(80,1450,'Select a source title to open it. For the project drawing set, use the repository or the Sites tab.',27,'r',gray)
for i,(n,name,detail,url) in enumerate(REFS):
    y=1376-53*i
    if i%2==0:rect(74,y-14,2440,50,ice)
    word(100,y,n,21,'m',teal);word(218,y,name,23,'b',blue,845)
    word(1100,y,detail,23,'r',ink,1380)
    c.linkURL(url,(210,y-8,1066,y+32),relative=0,thickness=0)
path([(72,355),(2520,355)],line)
note(78,296,2410,'Study inputs marked A','The team must replace the assumed restraint, support, mass allowance, liner, panel and expandable targets. These figures are engineering comparisons. No manufacturer has confirmed an ASTRO-USA transport arrangement. Blank mass cells indicate missing evidence.',s=21)
c.showPage();c.save()
with zipfile.ZipFile(D/(stem+'.zip'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as out:
    for path0 in sorted(D.iterdir()):
        if path0.suffix in {'.pdf','.dxf','.csv'}:out.write(path0,path0.name)
Path('website/launch-files.js').write_text('const LAUNCH_FILES = '+json.dumps([[p.as_posix(),p.stat().st_size] for p in sorted(D.iterdir())],indent=1)+';\n')
