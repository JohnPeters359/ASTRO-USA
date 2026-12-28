"""Review drawings M-400 to M-415. Shared sheet style with A-200."""
import csv,sys,json
from pathlib import Path
D=Path("primary-habitat/mockup")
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
stem='ASTRO-USA_Mockup_Review'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Crew fit study   •   07')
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
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     MOCK-UP REVIEW',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,'07     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P01      /      28 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / 16',33,'m',ink,220,'r')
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
P=data("website/zucrow-one.js")["layout"]
violet='#705592';lav='#eae3f5';teal2='#007360';orange='#af5427'
def sheet(i,head,cat,scale):
    code=f'M-{400+i}';title(i+1,code,head,cat,scale)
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

import math
def rows(file):
    with (D/(file+'.csv')).open(encoding='utf-8-sig') as fp:return list(csv.reader(fp))[1:]
def textsheet(i,head,cat):title(i+1,'M-'+str(400+i),head,cat)
def caption(x,y,w,t):
    rect(x,y-45,w,45,tint)
    word(x+14,y-30,t,21,'b',ink,w-28)
def arc(a,x,y,r,start,stop):
    a.poly([(x+r*math.cos(q),y+r*math.sin(q)) for q in (math.radians(start+(stop-start)*i/48) for i in range(49))],'DOOR',orange,dash=(9,6))
textsheet(0,'Single-level habitat and crew fit study','Zucrow  /  ZR1')
pic('ZR1',78,327,1540)
caption(78,327,1540,'ZR1   /   39 primary positions on one deck. The four side landings still need routes to grade.')
panel()
notes([
 ('What to review first','Test whether a replacement rack and a rescue basket can get through both ends. The straight route works for each bare object in line. A side helper needs more room. A full turn needs a separate test.'),
 ('M-401 to M-405   /   Living space','Locate the bays and the four exit approaches. Review the three-berth layout, door sweeps, return area and alignment gauge. Check both ends before adding a module.'),
 ('M-406 to M-409   /   Field transfer','Follow the sliding link to the parked rover, inspect the inert garment and compare the independent crew and rover terrain yards.'),
 ('M-410 to M-415   /   Review record','Compare soil and regolith views. Check the CAD package, calculations, price scope and physical trial log. Numbered sources are linked on the final sheet.'),
 ('Decision for this stage','Proceed to flat, unoccupied layout trials. Keep the shell, moving hardware, entry routes and cover on hold. No personnel, pressure, suspended loads or live vehicle tests are authorized by this package.')])
c.showPage()
a=plate(1,'Zucrow layout and exit approaches','ZR1  /  plan',180,761,855)
a.box(-38.755,-38,90,76,'PAD',gray,white,(8,10))
for p,q in P['lines'][0]:
    x,y=p;u,v=q
    a.box(min(x,u)-2,min(y,v)-2,abs(x-u)+4,abs(y-v)+4,'SPINE',gray,ice)
for p,q in P['lines'][0]:band(a,p,q,'AXIS',gray,1,(7,5))
for b in P['bays']:
    k=b['tag'][0]
    fc,ec={'F':(mint,teal),'M':(sand,gold),'U':(lav,violet),'C':(tint,blue)}[k]
    box(a,b['box'],'BAY',ec,fc)
    label(a,b['box'],b['tag'],17,ec)
    for d in b['doors']:port(a,d,'Y')
a.circ(0,0,2.15,'BAY',blue,tint);a.tx(0,0,'H')
for t,(x,y) in P['goals'][0]:
    a.box(x if x>0 else x-3,y-2,3,4,'EXITS',orange,pink)
    a.tx(x+math.copysign(1.5,x),y,t,16,red)
a.box(30.9,-2,5.49,4,'BAY',blue,tint);a.tx(33.645,0,'AL')
a.box(36.39,-1.51,3.6,3.02,'SPINE',gray,mint)
a.box(39.99,-3,6.4,6,'PAD',blue,ice);a.tx(43.19,0,'RV')
a.dim(-33.9,46.39,31.25,34.6)
a.dim(-31.25,31.25,-33.9,-36.6,True)
a.tx(5,-34.8,'H   /   90 × 76 m pad     •     +Y up     •     +X to rover',20,gray)
notes([
 ('Reuse the existing site plan','The hub is at grid (84.755, 204) m. The revised H pad is inside D and extends 6 m farther toward the rover yard. The 80.29 × 62.50 m reservation leaves 4.855 m on either end and 6.75 m either side.'),
 ('One floor at +1.5308 m','F × 26 hydroponics, M × 1 fungi, C × 4 process and U × 6 utility or crew. Add one hub and one lock. All 37 long bays retain A and B connections. The 130 horizontal links include 40 sliding spans.'),
 ('Exit review','X1 to X4 mark four 3 × 4 m landing concepts. Maximum nearest exit distance from a long bay centre is 34.40 m. Losing one approach or gallery link can raise this to 51.40 m. Distances end at the thresholds. Check smoke separation, ramps, external paths and accessible discharge.'),
 ('Storage decision','Removing the upper deck removes 135 locker positions. The 176 passage cassettes are provisional. Reassign some to storage before using the full 322.68 m² shelf allowance in any food estimate. The 561.60 m² dedicated area remains separate.')])
a.finish((-38,-41))
def deck(a,h,w):
    a.box(-h,-w/2,2*h,w,'SHELL',ink,ice)
    for j in (-1,1):
        x=j*(h-.16)
        for z in (-1,1):cut(a,j*(h-.06),z*(w/2+.6)/2,.12,w/2-.6,tint,blue)
        cut(a,x,.005,.036,1.13,pink,orange,'DOOR',(6,4))
        cut(a,x-j*.585,-.58,1.13,.036,sand,orange,'DOOR')
        for dy in [-.039,.039]:cut(a,x-j*.985,-.58+dy,.18,.042,pink,red,'DOOR')
        arc(a,x,-.58,1.15,90,0 if j<0 else 180)
        a.tx(j*(h+.24),0,'B' if j>0 else 'A',26,orange)
    band(a,(-h+.12,0),(h-.12,0),'AXIS',gray,1,(12,7))
a=plate(2,'Three berths and a recessed view panel','BAY  /  plan',18,847,965)
deck(a,4.25,3.2)
for i,(x,y) in enumerate([(-1.47,-1.155),(1.47,-1.155),(-1.47,1.155)]):
    cut(a,x,y,2.08,.75,mint,teal,'PACK');cut(a,x-.805,y,.37,.595,white,teal,'PACK')
    a.tx(x+.2,y,'BERTH '+str(i+1),19,teal)
cut(a,1.47,1.2,2.08,.66,lav,violet,'PACK')
cut(a,1.47,1.42,1.50,.045,sand,gold,'SERVICE')
a.tx(1.47,1.13,'LINEN  /  TV',19,violet)
a.dim(-4.25,4.25,1.6,2.11);a.dim(-1.6,1.6,4.25,4.9,True);a.dim(-.78,.78,.05,.05,True)
a.dim(-2.51,-.43,-1.53,-1.92);a.dim(-1.53,-.78,-2.51,-2.93,True)
pic('BAY',93,215,481)
note(630,500,967,'Mock-up origin','Use the deck centre at local Z = 0. Rotate the local +X axis 90° toward site +Y. Set U-A3 at (−2.75, 10.50, 1.5308) m. The second three-person study fits the U-A4 slot at X = +2.75 m. These detailed layouts are separate from the simplified campus shells.',s=22)
notes([
 ('Permanent outer skin','The Ø4.30 m cylindrical shell remains windowless. The 1.50 × 0.85 m screen sits behind four trim pieces and above a sliding linen unit. Provide independent lighting and an accessible service route. Test a dark or frozen feed.'),
 ('Berths and reach','Three 2.08 × 0.75 m planning rectangles share a 1.56 m lane. Each includes under-bed storage, a reading rail and a privacy track. Verify usable length, comfort, reach and clearance with the selected hardware.'),
 ('Turning space needs revision','A 1,525 mm circle fits nominally across the aisle. A 20 mm reserve on each side brings the target to 1,565 mm. Recover at least 5 mm, then check the complete turn and all approaches at full scale.'),
 ('Preserve both ends','Allow 1.58 m for front pull approach between a closed leaf and the nearest berth. Keep carts, curtains and removable panels out of that space. Dimensions on M-403 are screening checks only [01–03].')])
a.finish((-4.8,-2.6))

a=plate(3,'The opening at both ends','A and B  /  local detail',7,470,749)
# X is positive into the bay from end A. Hinge is (0, −0.58) in plan.
a.box(-.16,-.60,.12,1.2,'WALL',gray,ice)
for j in (-1,1):
    cut(a,-.10,.59*j,.12,.02,tint,blue);cut(a,j*.039,.405,.042,.180,sand,gold)
    cut(a,.985,-.58+j*.039,.18,.042,sand,gold)
cut(a,0,.005,.036,1.13,pink,orange,'DOOR')
cut(a,.585,-.58,1.13,.036,pink,orange,'DOOR')
a.circ(0,-.58,.02,'DOOR',red,red)
arc(a,0,-.58,1.15,0,90)
a.box(.09,-.52,.75,1.04,'CLEAR',teal,None,(8,6))
a.tx(.44,.18,'1.040',24,teal);a.tx(.44,.06,'centred',20,teal)
a.dim(-.6,.6,-.16,-.48,True,3)
a.dim(0,1.15,-.60,-.85,False,3)
a.tx(.30,1.48,'A   /   Plan at grip height',25)
a.tx(.30,1.25,'B mirrors this swing',20,gray)
# Second detail uses local horizontal Y and vertical Z.
a.box(1.49,-.94,1.2,2.10,'DOOR',blue,ice)
a.box(1.51,-.94,1.16,2.07,'CLEAR',teal,white)
cut(a,2.095,.095,1.13,2.05,tint,blue,'DOOR',(7,5))
cut(a,2.495,.04,.18,.04,sand,gold)
a.dim(-.94,1.13,2.69,2.84,True,3)
a.dim(1.51,2.67,-.94,-1.14,False,3)
a.tx(2.09,1.48,'End elevation',24)
a.tx(2.09,.5,'2.050 m leaf',22)
a.tx(2.09,-.56,'10 mm undercut',19)
notes([
 ('Door geometry   /   mm','Rough 1200 × 2100. Allow 20 per jamb and 30 above. Leaf 1130 × 2050 × 36 with bottom at 10. Grip at 980 above deck projects 42 from each face. Hinge offset from the end face is 160.'),
 ('Width after opening','At a right angle, the near grip reaches 60 mm from its pivot line. The centred gauge is twice (580 − 60) = 1040 mm. This is conservative for symmetric passage. Check the finished stop, threshold, opening force, closer and latch hardware [02].'),
 ('Both faces must work','Keep controls reachable and releases independent of the network. The exterior push approach lacks a 305 mm latch-side reserve if a closer and latch are both fitted. Confirm swing direction and discharge with the building and fire reviewers [02–03].'),
 ('Spaceflight issue to resolve','NASA V2 8029 calls for direct sight across hatches. A stripe, camera or TV cannot supply that view. Keep the opaque analog for human factors work. Develop a separate compliant hatch visibility solution before a flight design review [01].')])
a.finish((-.7,-1.28))
a=plate(4,'Clean transfer and suit return','LOCK  /  plan',14,850,971)
deck(a,2.745,2.8)
for j in (-1,1):
    cut(a,0,.96*j,.08,.72,sand,gold,'PACK')
    cut(a,1.21*j,-1.25,.86,.3,lav,violet,'PACK')
    cut(a,1.21*j,-1.083,.74,.034,pink,orange,'PACK')
    a.tx(1.21*j,.85,'CLEAN' if j<0 else 'RETURN',20)
    a.tx(1.21*j,-1.25,'BAG',16,violet)
a.dim(-2.745,2.745,1.4,1.92,False,3)
a.dim(-1.4,1.4,2.745,3.4,True)
a.dim(-.6,.6,.04,.34,True)
pic('LOCK',94,204,528)
note(681,512,905,'Use the centre as a flow marker','Both doors swing into the bay. Soft returns sit clear of the 1.20 m centre opening. There is no third leaf in the sequence. The visible mock-up cannot isolate dust, provide breathing gas or maintain pressure. Keep the analog at ambient conditions.',s=22)
notes([
 ('East interface','Set the LOCK centre at (+33.645, 0) m. A faces the habitat at +30.90. B meets the sleeve at +36.39. Use the same +1.5308 m deck reference through the parked transfer.'),
 ('Two stations','Locate bag fixtures at X = ±1.21 m along the south edge. Depth is 300 mm plus a 34 mm face. Keep a buddy position, tool storage and removed garments out of the door swings.'),
 ('Rescue path','An open leaf limits a symmetric turning study. The 1.92 m square fails the 2.317 m basket turn check. Try a translated movement with an unoccupied gauge and reserve a bypass. Do not rely on the aligned rover to escape.'),
 ('Analogs [04–06]','Study separate work and transfer functions from Quest, plus UND’s suit and rover interfaces. This layout tests reach, spatial conflicts and the order of movements. Pressure cycling, isolation, redundancy, lockout and emergency release require separate engineering.')])
a.finish((-3.5,-2.07))
a=plate(5,'Portable connector face gauge','RING  /  face',7,856,858)
for r,fc,ec in [(1.35,tint,blue),(1.275,mint,teal),(1.26,tint,teal),(1.25,white,blue)]:a.circ(0,0,r,'PORT',ec,fc)
for i in range(8):
    q=math.pi*(i+.5)/4;x,y=math.cos(q),math.sin(q)
    a.circ(x*1.3,y*1.3,.015,'PORT',orange,white)
    a.tx(x*1.13,y*1.13,str(i+1),19,orange)
for j in (-1,1):
    band(a,(j*1.35,0),(j*.52,0),'AXIS',gray,1,(9,6))
    band(a,(0,j*1.35),(0,j*.50),'AXIS',gray,1,(9,6))
a.tx(0,.23,'Ø2.600 pitch',27)
a.tx(0,.05,'8 × Ø0.030',24,teal)
a.tx(0,-.14,'22.5° start   /   45° pitch',20,gray)
a.dim(-1.35,1.35,0,1.47);a.dim(-1.25,1.25,0,-1.49)
notes([
 ('Match both receiver faces','Centre the independent gauge on the port, 1.05 m above deck. Read station 1 from +Y toward +Z as shown. Match the same coordinate system at both ends. A reversed view reverses numbering.'),
 ('Axial stack   /   mm','Two 65 mm cheeks flank a 15 mm gap. A 6 mm witness annulus on each face leaves 3 mm. These witness pieces only indicate alignment. No seal compression, torque, retention or pressure capacity is assigned.'),
 ('Measure at eight stations','An unloaded Ø20 gauge in a Ø30 bore allows 5 mm radial offset relative to a fixed pin. Compare centred, 3 mm and 6 mm offset cases. The last exceeds the nominal allowance by 1 mm. Record contact and stop at mismatch.'),
 ('Rectangle in bore','The 1.20 × 2.10 m rectangle needs a radius of √(0.60² + 1.05²) = 1.2093 m. The 1.25 m inner radius leaves 40.7 mm at nominal alignment. Verify if adding sill hardware, services, corners or insulation.')])
a.finish((-1.72,-1.59))
a=plate(6,'Three concentric sleeve sections','LINK  /  section',9,267,851)
for i,(ro,ri) in enumerate([(1.51,1.44),(1.42,1.35),(1.33,1.26)]):
    x=1.10*i
    for j in [-1,1]:
        cut(a,x+.70,j*(ro+ri)/2,1.4,ro-ri,[tint,mint,lav][i],[blue,teal,violet][i])
        if i<2:cut(a,x+1.37,j*(ri-.0025),.022,.005,sand,gold)
    a.tx(x+.64,1.02,'STAGE '+str(i+1),23,[blue,teal,violet][i])
a.dim(0,1.4,1.51,1.73)
a.dim(2.2,2.5,1.42,1.73)
a.dim(-1.51,1.51,0,-.32,True)
a.dim(-1.26,1.26,3.6,3.91,True)
a.dim(0,3.6,-1.51,-1.80)
for j in range(3):a.box(j*1.2,-1.09,1.2,.04,'CLEAR',orange,sand)
a.tx(1.80,-.84,'Three loose bridge gauges   /   remove before motion',22,orange)
band(a,(0,0),(3.6,0),'AXIS',gray,1.5,(12,6))
a.tx(1.80,.56,'Barrel centre   +1.050 m above deck',24,gray)
a.tx(1.80,-.33,'1.40 m nested   /   3.60 m extended',25)
notes([
 ('Station coordinates','Set x = 0 at AL-B. Draw 1.40 m barrels starting at 0, 1.10s and 2.20s, where s ranges from 0 to 1. At full extension the overlap per joint is 1.40 − 1.10 = 0.30 m.'),
 ('Mechanical gap','Outer and inner radii in mm are 1510 / 1440, 1420 / 1350 and 1330 / 1260. Subtract a 5 mm indicator strip from each 20 mm radial gap. The remaining 15 mm requires a guide, alignment and sealing study.'),
 ('Bridge study','The loose gauges are 1200 × 1200 × 40 mm each. At the narrowest bore, 1260 − √(600² + 1090²) leaves 15.77 mm. A 20 mm downward error changes the margin to −1.78 mm. Rework the support and tolerance allowance.'),
 ('No live transfer','Show the floor only when fully extended. Verify guides, retention, stops, locks, restraints, pinch protection and a separately supported bridge. Motion with a person inside is outside the scope of this study.')])
a.finish((-.4,-1.97))

a=plate(7,'Parked rover and independent side exit','CAB  /  plan',11,301,985)
a.box(0,-1.6,4.2,3.2,'BAY',ink,ice)
for x,y,w,h in [(0.06,1.10,.12,1),(.06,-1.1,.12,1),(4.14,0,.12,3.2),(2.10,-1.54,3.96,.12),(.42,1.54,.60,.12),(3.,1.54,2.16,.12)]:cut(a,x,y,w,h,tint,blue)
for j in (-1,1):
    cut(a,2.92,j*.81,.56,.62,lav,violet,'PACK')
    cut(a,2.58,j*.81,.12,.62,lav,violet,'PACK')
    a.tx(2.92,j*.81,'Seat',18,violet)
a.box(.12,-1.2,2.4,2.4,'CLEAR',teal,None,(8,5))
a.tx(1.32,.07,'2.40 m turning study',22,teal)
a.tx(1.32,1.49,'SIDE',19,orange)
band(a,(-.49,0),(.77,0),'DOOR',orange,3,(9,6))
a.tx(-.38,.16,'AFT',18,orange)
a.dim(0,4.2,1.6,1.9);a.dim(-1.6,1.6,4.2,4.69,True);a.dim(.72,1.92,1.6,1.75)
pic('CAB',100,201,462)
note(633,455,951,'Align to the apron','The 4.224 m overall length leaves 2.176 m of a 6.40 m apron. The 3.244 m overall width includes protrusions. Leave room for the side opening and its landing before relying on that exit. Check equipment, wheel paths and rescue reach.',s=21)
notes([
 ('Static envelope only','The platform is 4.20 × 3.20 m. Position the rear face at local X = 39.99 m from the habitat hub at full extension. Match the hatch floor to Z = 1.5308 m. The underside and wheels are packaging references.'),
 ('Transfer check','Leave the 1.20 m aft opening clear. The side opening on +Y is centred at X = 1.32 m from the receiver. A 2.40 m square aft of the seats is a candidate turn space for the bare basket. Include attendants, equipment and the landing when testing.'),
 ('Seated review','Two 560 × 620 mm seat envelopes have centres at (2920, ±810) mm in cabin coordinates. Check knees, reach, garment interference, line of sight, controls and evacuation with inert equipment.'),
 ('Hold before use','No verified suspension, propulsion, brakes, restraint, docking lock, pressure capability or side discharge. Keep a second safe path independent of rover position. Treat the terrain field as a separate design problem.')])
a.finish((-.65,-1.96))
a=plate(8,'Open-face garment and pack envelope','SUIT  /  elevation',5.3,562,307)
# Orthographic bounds of each part. The nearest front face draws last.
items=[r for r in rows('Mockup-components') if r[0].startswith('SUIT')]
assert items
for r in sorted(items,key=lambda t:float(t[4])):
    x,u,y,v,z,h=[float(t)/1000 for t in r[3:9]]
    a.box(y,z,v-y,h-z,'PACK',blue, {'burgundy':pink,'suit':ice,'rim':mint,'frame':tint,'glass':lav}.get(r[2],tint))
a.box(-.45,0,.9,1.96,'CLEAR',orange,None,(7,6))
a.dim(-.45,.45,1.96,2.13,False,3);a.dim(0,1.96,-.45,-.67,True,3)
pic('SUIT',920,960,654)
caption(920,960,654,'Static position   /   open face')
pic('SUIT-parts',920,334,654)
caption(920,334,654,'Separated groups   /   reference only')
a.tx(0,-.137,'Projected bounds   /   front',20,gray)
notes([
 ('A dimensional dummy','Use a 575 × 900 × 1960 mm overall clearance box, including the inert rear pack. The drawing shows front projections of individual part bounds. Use STEP for the actual contours. This represents one test size only.'),
 ('Removable pack','Nominal pack is 180 × 445 × 530 mm, centred at (−245, 0, 1250) mm. Allow for the rear tag. Check release without obstructing another person or snagging a control. The dummy has no breathing circuit.'),
 ('Check the yaw angle','Lateral projection at 10° = 900 cos 10° + 575 sin 10° = 986.17 mm. With 20 mm each side reserved, the remaining clearance is only 6.91 mm per side. An arm movement could consume it.'),
 ('Next review [06]','Check shoulder range, glove dexterity, vision, snagging, thermal comfort, quick removal and multiple body sizes under appropriate oversight. This is neither a pressure suit nor protective equipment. Keep testing unoccupied at this stage.')])
a.finish((-.73,-.25))
a=plate(9,'Separate terrain yards at Zucrow','ZC01  /  local grid',950,163,202)
for k,x,y,w,h,area,kind in rows('ZC01-P02-use'):
    x,y,w,h=map(float,(x,y,w,h))
    fc,ec={'PV1':(tint,blue),'PV2':(tint,blue),'H':(mint,teal),'RV':(sand,orange),'Y':(pink,red),'MC':(lav,violet)}.get(k,(ice,gray))
    a.box(x,y,w,h,'PAD',ec,fc)
    if k not in ['D','T','L','MC','RV']:a.tx(x+w/2,y+h/2,k,22,ec)
a.tx(263,188,'MC',18,violet)
a.dim(16,126,383,404);a.dim(263,383,16,1,True)
for r in [30,34,38]:
    pts=[(71+r*math.cos(math.radians(i)),323+d+r*math.sin(math.radians(i))) for d,b in [(13.5,0),(-13.5,180)] for i in range(b,b+181,5)]
    a.poly(pts,'YARD',orange,None,True,(7,5) if r==34 else None)
a.tx(71,323,'RV',20,orange)
pic('terrain',1124,990,507)
caption(1124,990,507,'Rover terrain   /   Mars palette')
pic('moon',1124,451,507)
caption(1124,451,507,'Rover terrain   /   lunar palette')
notes([
 ('Vehicle-only terrain','RV occupies 110 × 120 m (13,200 m²). Model the oval between radii 30 and 38 m. A lap along the centre is 2π × 34 + 2 × 27 = 267.63 m. The staging pad is west. Rims, mounds, rough patches and ripples are illustrative.'),
 ('Crew field and support','Y is the separate 50 × 60 m field above PV2 on this grid. Keep the gravity rig and personnel out of the vehicle loop. MC is a detached 8 × 6 m allowance east of Y. Its room layout and services are unresolved.'),
 ('Solar and access reservation','Both 134 m square PV reservations remain in place. H and PV1 are children of D. Do not count them twice. Check access, drainage, clearances, terrain migration, dust control and local restrictions before selecting a site.'),
 ('Site limits','Use C-108 local coordinates, not surveyed property lines. Check airport and Zucrow operations, utilities, shielding, separation, shutdown authority and emergency access with Purdue. Neither layout nor site use is approved.')])
a.finish((-12,-2))
textsheet(10,'Cover options and exposed entrances','Visual study  /  nine cases')
for i,(key,name) in enumerate([('soil','Purdue   /   12 inches'),('regolith','Moon   /   3 feet'),('mars','Mars   /   3 feet')]):
    x=79+i*818;pic(key,x,891,790);caption(x,891,790,name)
for i,(h,t) in enumerate([
 ('Select a depth','Use the assembly viewer to compare exposed, 12 inches (0.3048 m) and 3 feet (0.9144 m) for each surface. Cover is a simplified mound above the roof and along the sides. The display includes texture and idealized cut faces. Do not estimate fill quantities from the mesh.'),
 ('Keep the exits clear','The central hub access, four side landings, lock and rover link remain exposed. The layer hides during cutaways, internal views and isolated component checks. Future drawings must keep utilities, vents, drainage, rescue paths and inspection access clear to grade.'),
 ('Choose the load path first','Compare a separate, independently supported canopy with direct cover. At thickness t and bulk density ρ, areal mass is ρt kg/m² or 0.1ρt g/cm². Nominal vertical surcharge is ρgt / 1000 kPa. A load on a curved shell depends on contact, arching and support.')]):
    note(79+i*818,758,770,h,t,s=21)
rect(78,215,2430,205,ice)
word(110,362,'What a successful test must show',27,'h',teal)
para(110,314,2350,'Stage 15 compares transient temperature, heating and cooling. Stage 20 checks structure and a separate radiation transport model. Evaluate wet soil, drainage, frost and soil gas on Earth, plus lunar and Martian dust, weathering, impact damage and maintenance. Compare solar particles, galactic cosmic rays and secondary neutrons at the beds and entry paths. Keep all nine rows in Cover-cases.csv open until evidence is available [11–13].',22)
c.showPage()

textsheet(11,'Assembly review and model register','STEP  /  millimetres')
for i,(key,name) in enumerate([('BAY-all','Crew bay   /   shell intact'),('RING','Alignment gauge   /   loose faces'),('LINK-open','Transfer sleeve   /   separated parts')]):
    x=79+i*818;pic(key,x,896,790);caption(x,896,790,name)
table(77,801,[260,468,162,190,190,190],[['ID','AP214 file','Solids','X mm','Y mm','Z mm']]+[[r[0],r[1],r[3],*r[4:7]] for r in rows('Mockup-models')],78,22)
note(1612,760,877,'Load the correct model','Insert ZR1 P01 and ZC01 P02 at the same origin in millimetres. The six detail models have local origins. Substitute a detailed bay for its placeholder before checking clearances. Do not overlay solid copies. The cover is a viewer layer only.',s=22)
note(1612,441,877,'Read the register','Mockup-components.csv lists each part and its axis bounds. Finish names indicate display colours. No material grade or strength is implied. Verify the file hashes in Mockup-models.csv.',s=22)
c.showPage()
textsheet(12,'Calculations and clearance exceptions','Appendix A  /  fit')
trials=rows('Transit-tests')
t=[['Template','Length × width × height  /  mm','Yaw','Projected width','Spare per side','Above','Decision']]
for r in trials:
    if r[0]=='Bay A' and r[1]=='In' and float(r[3]) in (0,10):
        t.append([r[2],' × '.join(r[4:7]),r[3]+'°',r[7],r[8],r[9],r[10]])
assert len(t)==11,len(t)
table(81,1489,[430,545,139,359,355,245,353],t,61,23)
for i,(h,b) in enumerate([
 ('01    Straight projection','A rigid box at yaw θ needs W cos θ + L sin θ. Subtract this from 1040 mm, halve it and reserve 20 mm on each side. Available height = 2070 − H − 30 mm. A negative number triggers revision. Use the 86 × 24 × 8 inch basket dimensions × 25.4 [07].'),
 ('02    Turns and replacement','Bound a stationary full rotation by √((L + 40)² + (W + 40)²). A whole rack requires 2430 mm. Two 1175 mm halves each need about 1292 mm. Check attachments and handling once split. Test a real translated path if the bounding square fails.'),
 ('03    Reproducible records','Four ports × two directions × five objects × four yaw values give 160 cases, with 48 marked for revision. The 62 other geometry checks have 19 exceptions. The records are symmetric by design. They cannot verify an assisted evacuation.')]):
    note(82+i*816,743,766,h,b,s=21)
rect(80,205,2430,190,ice)
word(106,342,'Motion study   /   zero detected intersections above 0.1 mm³ at the sampled positions',26,'h',teal)
para(106,293,2320,'Two door pairs × 19 angles (0° to 90° every 5°), 11 sleeve positions (10% increments) and one docking alignment give 50 sampled states. The exact solid check covered 975 candidate pairs after bounding-box filtering. This does not test continuous motion, tolerances, deflection or human factors.',22)
c.showPage()
textsheet(13,'First layout trial and cost boundary','Appendix B  /  USD')
table(82,1473,[448,645,216,219,330,562],[
 ['Item','Unit basis','Count','Rate','Amount','Evidence'],
 ['Template blanks','48 × 96 in corrugated','10','$4.37','$43.70','Two packs of five   [08]'],
 ['Floor tape','60 yd roll','3','$7.88','$23.64','Removable marker   [09]'],
 ['Materials only','43.70 + 23.64','—','—','$67.34','Flat templates only'],
 ['Setup time','Team assumption, hours','20','$27.28','$545.60','BLS proxy 47-2031   [10]'],
 ['Technical review','Team assumption, hours','4','$46.08','$184.32','BLS proxy 17-2141   [10]'],
 ['Student setup','Materials + retained review','—','—','$251.66','20 donated setup hours'],
 ['All time paid','Student case + paid setup','—','—','$797.26','Same scope, no overhead']],78,23)
for i,(h,b) in enumerate([
 ('Template allocation','Mark four leaves, a dry rack, a basket, a garment outline and one screen. Keep two blanks for rework. Each 1219.2 × 2438.4 mm sheet accommodates its corresponding 2D projection. Use flat outlines only.'),
 ('Tape check','Three rolls give 3 × 60 × 0.9144 = 164.59 m. The bay, lock, link and cabin rectangles require 23.40 + 16.58 + 9.60 + 14.80 = 64.38 m. About 100.21 m remains for approaches, station marks and setup waste.'),
 ('Estimate boundary','Hours are editable assumptions. Rates are May 2023 local occupational means. Confirm team availability, current quotes, review, tax, shipping, room access and overhead before allocating funds. No site works or fabrication are included.')]):
    note(82+i*816,685,769,h,b,s=21)
rect(82,218,2420,123,sand)
word(113,264,'Only 2 of 50 material lines have reference prices. Keep all other costs open until specified and quoted.',28,'b',gold,2350)
c.showPage()
textsheet(14,'Unoccupied trial sequence','Appendix C  /  record')
table(78,1474,[139,298,323,796,872],[['ID','Topic','Lead','Check','Release condition or hold']]+[row[:5] for row in rows('Trial-log')],81,21)
note(88,337,2380,'No physical trial has been run','Use Trial-log.csv to capture the observer, date, instrument, measured result, elapsed time, revision, evidence and retest. Record every conflict. Keep release authority with the responsible facilities, safety and engineering reviewers.',s=22)
c.showPage()
textsheet(15,'References and evidence','Appendix D  /  sources')
table(80,1478,[121,361,1582,365],[['ID','Publisher / author','Basis used in the review','Source']]+[[r[0],r[1],r[2],'Open reference   ↗'] for r in rows('Mockup-sources')],75,23)
for j,(_,_,_,url) in enumerate(rows('Mockup-sources')):
    y=1478-(j+2)*75;c.linkURL(url,(2144,y,2500,y+75),relative=0,thickness=0)
para(84,289,2400,'The cited standards support preliminary comparisons. Applicability, code compliance, fit, risk and design release require review. Geometry, station coordinates, time allowances, test reserves and proposed materials are team study inputs. Source links are also in Mockup-sources.csv.',22)
c.showPage()
c.save()
with zipfile.ZipFile(D/'Stage07-Review.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(D.iterdir()):
        if p.suffix in ['.dxf','.csv']:z.write(p,p.name)
Path('website/mockup-files.js').write_text('const MOCK_FILES='+json.dumps([[p.as_posix(),p.stat().st_size]for p in sorted(D.iterdir())])+';\n')
print('M-400 through M-415, 9 DXF drawings, ZIP and website index')
