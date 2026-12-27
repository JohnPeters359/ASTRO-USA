"""Render the layout sheets and editable model space. Run schedules.py first."""
import sys
sys.dont_write_bytecode=True
from model import *
from schedules import REFS
from model import rect as centered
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
stem='ASTRO-USA_Layout_Review'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Habitat layout comparison   •   05')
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
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     LAYOUT REVIEW',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,'05     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P01      /      27 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / 19',33,'m',ink,220,'r')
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
P=cases()
violet='#705592';lav='#eae3f5';teal2='#007360';orange='#af5427'
def sheet(i,head,cat,scale):
    code=f'A-{200+i}';title(i+1,code,head,cat,scale)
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
def square(a,m,roof=False,sub=False):
    tg=m['tag'];f=tg[0];x,y,w,h=m['box']
    color0,fill={'U':(violet,lav),'M':(gold,sand),'F':(teal,mint),'C':(blue,tint)}[f]
    if sub:color0,fill=line,ice
    box(a,m['box'],'UPPER' if f=='U'else'BAY',color0,fill)
    if sub:return
    vx=m['axis']=='X';u,v=m['mid']
    if roof:
        for k in [-1,0,1]:
            z=k*min(w,h)/3
            if vx:band(a,(x+.16,v+z),(x+w-.16,v+z),'SHELL',color0,1)
            else:band(a,(u+z,y+.16),(u+z,y+h-.16),'SHELL',color0,1)
        a.tx(u,v,'L'+str(m['level']),14,ink)
    else:
        if f=='F':
            for i in [-1,1]:
                off=(3.6576 if abs(min(w,h)-4.70)<.01 else 3.2)/2-.30
                rb=centered(u,v+i*off,6,.6)if vx else centered(u+i*off,v,.6,6)
                box(a,rb,'RACK','#55a18b','#a4d6c6',lw=.6)
        a.tx(u,v,tg,15,ink,min(5.6,w-.28))
        for i,p0 in enumerate(m['doors']):
            port(a,p0,m['axis'])
            dx=(u-p0[0])*.175;dy=(v-p0[1])*.175
            a.tx(p0[0]+dx,p0[1]+dy,'AB'[i],11,orange)
def gallery(a,lines,roof=False,ghost=False):
    for A1,B1 in lines:
        box(a,span(A1,B1,G),'FUTURE'if ghost else 'SPINE',line if ghost else '#b1c5ce',None if ghost else '#e3edf1',[4,5] if ghost else None,1)
    if not ghost and not roof:
        for A1,B1 in lines:band(a,A1,B1,'SERVICE','#568498',1.35,[6,4])
def plan(i,key,mode):
    s=P[key];v=s['stats'];upper=mode=='upper';roof=mode=='roof';pilot=key[-1]=='1'
    name=('Linear' if key[0]=='L'else'Radial')+'   /   '+('upper dry level'if upper else 'roof projection' if roof else 'pilot and growth' if pilot else 'wide shell alternative' if key[1]=='W' else 'expanded floor plan')
    a=sheet(i,name,key+'   •   '+('ROOF'if roof else 'LEVEL 02' if upper else 'LEVEL 01'),200)
    panel()
    ctr=s['pad'][0]+45
    a.origin(845-ctr*a.k,858)
    box(a,s['pad'],'PAD',gray,white,[11,6])
    box(a,[s['pad'][0]+3,-32,84,64],'PAD','#bac9d0',None,[4,4],1)
    for x in range(-40,51,10):
        if s['pad'][0]<x<s['pad'][0]+90:
            band(a,(x,-35),(x,35),'AXIS','#edf2f5',.6)
    for y in range(-30,31,10):band(a,(s['pad'][0],y),(s['pad'][0]+90,y),'AXIS','#edf2f5',.6)
    if pilot:
        for p in P[key[:2]+'2']['lines'][0]:
            if p not in s['lines'][0]:gallery(a,[p],ghost=True)
        for b in s['future']:
            box(a,b['box'],'FUTURE',line,ice,[4,4],1.2);label(a,b['box'],b['tag'],13,gray)
    if upper:
        for m in s['bays']:
            if m['level']==1:square(a,m,sub=True)
    gallery(a,s['lines'][int(upper)]+([]if upper else s['hubLinks']),roof)
    if not upper:
        for b in s['racks']:
            if not roof:box(a,b['reach'],'REACH',gold,sand,lw=.8)
            box(a,b['box'],'WALL',teal,teal,lw=1)
        a.circ(0,0,2.15,'SHELL',blue,tint)
        a.tx(0,0,'HUB',14,ink)
        if not roof:
            for sign in [-1,1]:
                port(a,(0,sign*2.15),'Y')
                if key[0]=='R':port(a,(2.15*sign,0),'X')
        box(a,s['lock'],'SHELL',blue,tint);label(a,s['lock'],'AL',15)
        if not roof:
            port(a,(s['lock'][0],0),'X');port(a,(s['apron'][0],0),'X')
        box(a,s['apron'],'YARD',gold,sand,[6,4]);label(a,s['apron'],'ROVER',16,gold)
        for j,e in enumerate(s['exits']):
            box(a,e,'EXITS',red,pink);label(a,e,'X'+str(j+1),16,red)
        for t in s['dual']:
            box(a,t['apron'],'EXITS',orange,sand,[6,3])
            label(a,t['apron'],t['id'],16,orange);band(a,t['outside'],t['door'],'PORT',orange,2.5)
    box(a,s['void']['box'],'FREE',gray,white,[4,4]);label(a,s['void']['box'],'VOID',13,gray)
    for j,b in enumerate(s['stairs']):
        box(a,b,'RISER',violet,lav)
        label(a,b,'S'+str(j+1),16,violet);band(a,*s['landings'][j],'EGRESS',violet,3)
    for m in s['bays']:
        if roof and m['level']==1 and m['tag'][1:]in UPPER:continue
        if roof or m['level']==1+int(upper):square(a,m,roof)
    if not roof and not upper:
        for m in s['bays']:
            if m['level']==2:
                x,y,w,h=m['box'];box(a,[x+.15,y+.15,w-.30,h-.30],'UPPER',violet,None,[4,5],1.3)
    x,y,r,t=s['ext']
    if upper:x,y,r,t=extent([m['box']for m in s['bays']if m['level']==2]+[span(*z,G)for z in s['lines'][1]])
    a.dim(x,r,y,-40)
    a.dim(y,t,x,s['pad'][0]-4,True)
    a.dim(s['pad'][0],s['pad'][0]+90,35,40)
    a.dim(-35,35,s['pad'][0]+90,s['pad'][0]+94,True)
    word(80,1462,'LOCAL +Y UP      /      90 × 70 m PAD      /      3 m INSET TEST      /      ORIGIN AT HUB',19,'m',gray)
    word(80,216,'BROWN TICKS    DOORS       •       X1 / X2    BASE       •       X3 / X4    OPTIONS       •       M    SEPARATE FUNGAL BAY' if not roof else 'L1    SINGLE SHELL       •       L2    DRY UPPER SHELL       •       VIOLET    VERTICAL CORE       •       NO ROOF ACCESS CREDIT',18,'m',gray,1510)
    word(1715,1450,'Drawing assumptions',32,'h')
    vals=[['Measure','This view'],['Shell / pitch',f"{s['d']:.2f} / {s['p']:.2f} m"],['Plan extent',f'{r-x:.2f} × {t-y:.2f} m'],['Level 1 / 2',f"{v['lo']} + {v['hi']} bays"],['Crop / outer row',f"{v['farm']} / {v['farmEnds']} bays"]]
    if upper:vals[4]=['Longest to stair',f"{s['levels'][1]['normal']:.2f} m"]
    if roof:vals[4]=['Shell projection',f"{v['roof']:,.2f} m²"]
    table(1714,1396,[355,449],vals,56,21)
    if roof:
        notes=[('Plan projection only','Each exposed barrel contributes a projected 8.50 m × OD rectangle. Count a stack once. The six upper positions have higher crowns. Links, hub, stairs, rover and airlock are excluded from this subtotal.'),
        ('No roof array assumed','Prioritize ground PV and maintenance from grade. Investigate shadow, cleaning, ice, fall protection, grounding and support reactions before giving any roof area power credit. Keep doors and rescue access free.'),
        ('Keep utility runs accessible','Reserve a removable service zone along the galleries. Protect access to drainage, isolation and replacement components. No chase, walkable roof, rail or load rating is established.'),
        ('Compare the height','The upper barrels reach 10.00 m on the R study. Test clear height for lifting and service above them. Ground-level crown is 4.90 m. See A-209 through A-211.')]
    elif upper:
        notes=[('Separate the loads','Six dry bays align over four C positions and two F positions. A separate support system must carry upper loads past the lower cylinders. Faded rectangles show lower bays. V-B3 remains open for access study.'),
        ('Two stair targets',f"Violet S1 and S2 are independent space reservations. The worst nearest route under a single lost link is {s['levels'][1]['worst']:.2f} m to a stair entry. Vertical travel, accessibility, enclosure and outside discharge remain open."),
        ('Every end opens both ways','A faces the hub side. B faces away. Both opaque end doors lead to galleries and accept future connection studies. No upper door opens to an unprotected drop. Preserve privacy in U-A3 and U-A4.'),
        ('Ground staff stay separate','U-A6 is a crew terminal. Mission Control stays in ADM or in a detached building at the larger sites. V-B3 is a study void with no credited lift or egress capacity.')]
    else:
        notes=[('Both end doors','A faces inward. B faces outward. Both allow two-way movement and a future module interface. The blue dashed line follows the gallery service route. No route depends on another room, the hub, the lock or the rover.'),
          ('Crop and core space',f"Green F bays use two rack banks. Blue C marks the core. Purple dashes show upper positions. Capacity is {v['canopy']:.1f} m² before wall alcoves. V-B3 reserves access space. Orange X3 and X4 are optional."),
          ('Check the footprint',f"Base margin {v['margin']:+.2f} m. With the two optional 3 × 3 m landings it becomes {v['opt']:+.2f} m. Negative values extend beyond the pad. The 3 m inset is a planning test. X1 and X2 need a verified discharge."),
          ('Expansion',('Pale dashed rectangles reserve 20 future crop positions. Keep both doors usable during changes. X3 shifts from F-A7 to F-C1 and X4 from F-B7 to F-D8. See A-213.' if pilot else
          f"The two future positions beyond X3 and X4 would leave {v['extension']:+.2f} m at the closest edge, before new landing or gallery space. Gate each change. See A-213."))]
    col(1715,1055,800,notes,21)
    a.finish((s['pad'][0],-44))

def cover():
    title(1,'A-200','Which layout leaves room to grow?','decision and drawing index')
    rect(72,1220,2442,266,ice)
    word(110,1418,'TEAM DECISION     /     SIX CREW     /     PURDUE ANALOG',22,'m',teal)
    word(108,1343,'Carry the linear layout into CAD. Keep a door at both ends of every bay.',47,'h',ink,2365)
    para(110,1276,2350,'Use the 4.30 m shell as the reference, with 4.70 m available if the room mock-up requires it. The linear arrangement fits two extra landing reservations on the larger pad. The radial arrangement needs more land or a different location for those exits.',24)
    for i,(key,name)in enumerate([('LR2','Linear'),('RR2','Radial')]):
        s=P[key];k=10.15
        x=683+1225*i-(s['pad'][0]+45)*k;y=763
        def paint(b,fill,edge=None):
            l,t,w,h=b;rect(x+k*l,y+k*t,w*k,h*k,fill,edge)
        paint(s['pad'],white,gray)
        for a,b in s['lines'][0]+s['hubLinks']:paint(span(a,b,G),'#dce6ed')
        for m in s['bays']:
            if m['level']==1:paint(m['box'],{'F':mint,'C':tint,'M':sand}[m['tag'][0]],teal if m['tag'][0]=='F' else blue)
            else:
                l,t,w,h=m['box'];paint([l+.3,t+.3,w-.6,h-.6],lav,violet)
        paint(s['apron'],sand,gold);paint(s['lock'],tint,blue)
        for b in s['stairs']:paint(b,lav,violet)
        for b in s['exits']:paint(b,pink,red)
        for t in s['dual']:paint(t['apron'],'#ea9254',red)
        c.setFillColor(color(blue));c.circle(x,y,2.15*k,fill=1,stroke=0)
        v=s['stats'];a=192+1225*i
        word(a,1169,name.upper()+f"     /     {v['width']:.2f} × {v['depth']:.2f} m     /     {v['opt']:+.2f} m WITH X3 + X4",20,'m',blue if not i else red,980)
    word(80,311,'Same 90 × 70 m pad    /    Green = crop    •    Violet = upper or stairs    •    Orange = proposed terminal landings    •    Gold = rover or fungal bay',20,'b',gray,2370)
    for i,(dest,name)in enumerate([('201','Floors  201–206'),('207','Roofs  207–208'),('209','Profiles  209–211'),('212','Doors  212–213'),('214','Wide  214–215'),('216','Basis  216–218')]):
        x=84+i*411;word(x,226,name,23,'b',teal);c.linkRect('','A-'+dest,(x,207,x+370,268),relative=0,thickness=0)
    c.showPage()
cover()
for i,(key,mode) in enumerate([('LR2','ground'),('RR2','ground'),('LR1','ground'),('RR1','ground'),('LR2','upper'),('RR2','upper'),('LR2','roof'),('RR2','roof')],1):plan(i,key,mode)

def elevation(i,key,name):
    s=P[key];v=s['stats'];a=sheet(i,name+'   /   Two exterior elevations','Shell projections   •   '+key,150)
    panel()
    a.origin(856,385)
    for index,base in [(0,0),(1,31)]:
        u=1-index
        band(a,(-38,base),(38,base),'PROFILE',ink,2)
        for lvl in [1,2]:
            z=base+v['frame']+(lvl-1)*v['levelGap']
            done=set()
            for b in sorted(s['bays'],key=lambda b:b['mid'][u]*(-1 if index else 1)):
                if b['level']!=lvl:continue
                xy=b['mid'][index]
                tag=b['tag'];end=b['axis']=='YX'[index]
                if (xy,end)in done:continue
                done.add((xy,end))
                lay='BAY' if lvl==1 else 'UPPER'
                ec,fc={'C':(blue,tint),'F':(teal,mint),'U':(violet,lav),'M':(gold,sand)}[tag[0]]
                if end:
                    a.circ(xy,z,2.15,lay,ec,fc)
                    box(a,[xy-.6,z-1.2192,1.2,2.10],'DOOR',orange,white,lw=2.4)
                    a.tx(xy,z+1.35,tag,12,ec,2.9)
                else:
                    box(a,centered(xy,z,L,4.30),lay,ec,fc)
                    a.tx(xy,z+.8,tag,15,ec)
                    band(a,(xy-L/2,z),(xy+L/2,z),'AXIS',ec,1.2,[8,4])
                band(a,(xy-(1.60 if end else 3.6),z-1.2192),(xy+(1.60 if end else 3.6),z-1.2192),'CLEAR',ec,1.6)
        lo=min(b['box'][index]for b in s['bays']);hi=max(b['box'][index]+b['box'][index+2]for b in s['bays'])
        a.dim(lo,hi,base+.6,base-3)
        a.dim(base,base+10,hi,39.4,True)
        a.dim(base+1.5308,base+6.6308,lo,-37.5,True)
        a.tx(0,base+15.2,('SOUTH   /   Looking along +Y' if not index else 'EAST   /   Looking along −X')+'     •     Projected barrels only',23,ink)
    col(1716,1453,790,[
       ('Read the profile','The nearest barrel at each projected position is visible. Project parallel lines from the lower and upper plans. Hide galleries, lock, hub, cores, landings, roofs over links, infill and all primary supports to inspect the occupied shells.'),
       ('Two doors per cylinder','A and B are opaque end doors with connection allowances on both faces. Amber outlines show the study opening at 1.20 m wide × 2.10 m high. A visible door can lead to a gallery behind the omitted cladding.'),
       ('Local levels','Use local grade 0.00 for comparison. Place the first centre at 2.75 m, with the floor at 1.531 m. The second centre is 7.85 m, with the floor at 6.631 m. The upper crown is at 10.00 m.'),
       ('Access to grade is unresolved','The lower deck sits above grade. Reserve protected landings and a continuous accessible route to safety. Check grades, foundations, snow, drainage, maintenance, responder access and expansion clearance on a survey.'),
       ('Windowless exterior','Provide interior display recesses in a removable liner. Keep services, insulating layers, cabling, anchorage and any flight pressure boundary separate. No shell openings for simulated views.')],23)
    a.finish((-38,-7))
elevation(9,'LR2','Linear')
elevation(10,'RR2','Radial')

a=sheet(11,'Stacked sections   /   Clear deck and rack limits','R and W   •   transverse cuts',30)
panel();a.origin(808,342)
for x,k in [(-4.15,'LR2'),(4.15,'LW2')]:
    s=P[k];v=s['stats'];d=s['d'];r=d/2;deck=v['deck'];m=v['peak']
    a.tx(x,11.83,s['size']+'   /   '+str(d)+' m shell',25,ink)
    band(a,(x-3,0),(x+3,0),'PROFILE',ink,2.6)
    for sign in [-1,1]:
        u=x+sign*(r+.27)
        box(a,[u-.11,0,.22,d+1.25],'HOLD',gray,ice,[5,4])
    box(a,[x-r-.38,d+.83,d+.76,.3],'HOLD',gray,ice,[5,4])
    for j in [0,1]:
        z=v['frame']+v['levelGap']*j;floor=z-1.2192
        a.circ(x,z,r,'SHELL',blue,tint)
        a.circ(x,z,r-.12,'CLEAR',blue,white)
        box(a,centered(x,z,deck,2.4384),'CLEAR',violet if j else teal,lav if j else mint)
        band(a,(x-deck/2,floor),(x+deck/2,floor),'PROFILE',blue,3)
        if j:
            a.tx(x,z+.52,'DRY LEVEL',20,violet)
            a.dim(x-deck/2,x+deck/2,floor,floor+.56,False,4)
        else:
            for side in [-1,1]:
                for idx in range(3):box(a,centered(x+side*(deck-.6)/2,floor+.37+idx*.74,.60,.64),'RACK',teal,white)
            a.tx(x,z+.41,'AISLE',18,teal)
            a.dim(x-deck/2+.6,x+deck/2-.6,floor,floor+.60,False,4)
        a.dim(floor,floor+2.4384,x+deck/2,x+r+.78,True,4)
    a.dim(0,m,x-r,x-r-.94,True)
    a.dim(x-r,x+r,.6,-.90)
col(1710,1450,800,[
 ('Keep the frame independent','Dashed members reserve an external frame. Determine full loads, connections, bracing and foundations later. Carry each upper barrel past the lower shell. No column or beam size is approved.'),
 ('Check all four corners','The centred 8 ft rectangle just clears a uniform 120 mm shell allowance. Corner surplus is only 18.4 mm on R and 32.1 mm on W. Replace this assumption with measured build-ups, tolerances and deflections before accepting either.'),
 ('Two layers or one','Stack six dry bays and reserve 0.80 m between barrels. On the expanded R layouts, adding one outer bank on both sides instead would add 2 × (8.50 + 2.40) m. Linear depth becomes 74.70 m and radial becomes 91.00 m. Both exceed 70 m in this arrangement.'),
 ('Keep liquid loads below','Tier symbols represent three growing surfaces per side. Verify crop height, PPFD, water containment, access, air mixing and loads at full saturation. Maintain the door approach from both directions.'),
 ('Upper exit check','Provide protected stairs and an accessible strategy with a separate rescue plan. The hub has a secured top and bottom connecting door. Neither serves as a stair or routine exit.')],22)
a.finish((-7,-1.68))

a=sheet(12,'End doors   /   One connection at each end','Typical bay   •   R',27)
panel();a.origin(860,1084)
a.tx(0,3.30,'PLAN     /     8.50 m R cylinder between two galleries',22,ink)
for sign,tag,role in [(-1,'A','INBOARD'),(1,'B','OUTBOARD')]:
    x=sign*5.45
    box(a,centered(x,0,2.40,5.2),'SPINE',blue,ice)
    a.tx(x,2.04,role,18,blue,2.10)
    a.tx(x,-1.93,'GALLERY',16,blue)
    band(a,(sign*6.65,-2.15),(sign*6.65,2.15),'FUTURE',gold,3,[7,5])
    a.tx(x,.92,'DOOR '+tag,18,orange,2.1)
    a.dim(x-1.20,x+1.20,-2.6,-3.18)
box(a,centered(0,0,8.50,4.3),'BAY',blue,tint)
box(a,centered(0,0,7.20,3.2),'CLEAR',blue,white)
for sign in [-1,1]:
    box(a,centered(0,sign*1.30,6,.6),'RACK',teal,mint)
    a.tx(0,sign*1.30,'THREE TIERS    /    6.00 × 0.60',19,teal)
    port(a,(4.25*sign,0),'X')
    band(a,(4.30*sign,0),(6.65*sign,0),'PORT',orange,2.8,[5,4])
    for o in [-1,1]:
        t=sign*5.45+o*.65
        a.poly([(t-o*.24,.18),(t,0),(t-o*.24,-.18)],'PORT',orange,weight=3)
a.tx(0,0,'KEEP BOTH APPROACHES CLEAR',21,blue)
a.dim(-4.25,4.25,2.15,2.61);a.dim(-3.60,3.60,-1.60,-2.70)
a.dim(-1,1,3,3.36,True)
for x,tag in [(-4,'A'),(4,'B')]:
    z=-5.58
    a.circ(x,z,2.15,'SHELL',blue,tint);a.circ(x,z,2.03,'CLEAR',blue,white)
    box(a,[x-.60,z-1.2192,1.2,2.10],'DOOR',orange,sand)
    a.tx(x,z,'END '+tag,18,orange)
    a.dim(x-.6,x+.6,z+.8808,z+1.34)
    a.dim(z-1.2192,z+.8808,x+.60,x+1.24,True)
    band(a,(x-1.60,z-1.2192),(x+1.60,z-1.2192),'PROFILE',blue,2)
a.tx(0,-4.81,'MATCHED FACES',20,ink,3.50)
a.tx(0,-5.30,'A AND B',19,orange)
a.tx(0,-5.82,'TWO-WAY TRAVEL',18,ink,3.50)
a.tx(0,-6.31,'BOTH CONNECTABLE',18,ink,3.50)
col(1714,1452,800,[
 ('Make both ends useful','Put a two-way opaque door in each end face. Mark A toward the central circulation route and B toward the perimeter. Apply the same docking allowance to both. For the airlock, A is habitat-side and B is rover-side. Sequence the lock separately.'),
 ('Three connection conditions','Use a protected gallery to enter or leave a room. A matching module can connect across the gallery. At a perimeter location, test a protected route through the exterior wall to a landing. A join cannot also count as an outdoor exit.'),
 ('Leave the threshold clear','The 1.20 × 2.10 m opening is an assumed clear rectangle. Neither the blank band nor the 0.60 m rack setback proves space for the frame, hardware, approach, leaf sweep, litter, assisted turn, seal or door controls. Shorten racks if necessary and recalculate canopy.'),
 ('Carry across the interface','Use separate accessible service isolation on each side. Keep the walking surface free of cables, hoses and pipes. Preserve alarms, independent release and protected routes during changes. Verify operation under power loss with campus reviewers.'),
 ('Keep the boundary intact','Show inward and outward travel, without prescribing a double-swing leaf. Evaluate smoke separation, fire rating, latching and safe release for the Purdue analog. Pressure-rated docking and atmosphere isolation need a separate flight design.')],21)
a.finish((-7,-8.30))

a=sheet(13,'Alternate routes   /   What changes when a link closes?','Linear   •   LR2',150)
panel();a.origin(858,837);s=P['LR2']
gallery(a,s['lines'][0])
for b in s['bays']:
    if b['level']!=1:continue
    if b['tag']=='F-C1':origin=b
    square(a,b)
for i,b in enumerate(s['exits']):box(a,b,'EXITS',red,pink);label(a,b,'X'+str(i+1),17,red)
for t in s['dual']:
    box(a,t['apron'],'EXITS',orange,sand,[5,4]);label(a,t['apron'],t['id'],17,orange)
a.circ(0,0,2.15,'SHELL',blue,tint);a.tx(0,0,'HUB',14)
for b in s['stairs']:box(a,b,'RISER',violet,lav)
r=origin['routes'];worst=r['worst']
for route,lay,co,w,dash in [(r['via'][0],'EGRESS',teal,7,None),(worst,'HOLD',red,5,[10,4]),(origin['four'],'PORT',gold,6,[5,3])]:
    a.poly(route['path'],lay,co,dash=dash,weight=w)
x,y=mid([*worst['cut'][0],worst['cut'][1][0]-worst['cut'][0][0],0])
for sign in [-1,1]:band(a,(x-.70,y-.70*sign),(x+.70,y+.70*sign),'HOLD',red,5)
a.dim(-22.60,22.60,25.25,28.2)
a.dim(-14.35,14.35,22.60,27,True)
word(88,1462,'F-C1     /     GREEN   NORMAL       •       RED   X1 LINK CLOSED       •       OCHRE   OPTIONAL X3',20,'m',ink)
word(85,214,'Paths can be followed in either direction. Distances stop at exterior faces. Hub, airlock and rover excluded. See A-201 for overall limits.',19,'r',gray,1510)
table(1710,1470,[330,225,245],[['Lower level','X1 + X2','With X3 + X4'],['Longest nearest','43.00 m','39.65 m'],['Single link lost','77.20 m','48.50 m'],['Pad edge','8.55 m','5.55 m']],58,22)
col(1710,1174,805,[
 ('Crew and assisted return','From F-C1 take A to X1 in 10.00 m. If its final link closes, the nearest remaining route via A to X2 is 77.20 m. Reverse the drawn line to study responder access. An independent pair without shared gallery nodes measures 10.00 and 88.10 m.'),
 ('Transfer an exit during growth','Across the gallery from F-A7-B, the pilot X3 landing conflicts with F-C1-A. Move the terminal to the new outer gallery at F-C1-B. X4 similarly moves from F-B7-B to F-D8-B. Protect access during work. Accept a replacement before retiring any credited route.'),
 ('Check carts and rescue','Walk a meals cart from F-B4 to the lower stair approach. Provide a verified transfer method before moving supplies to U-B4. Pass a litter from C-A5 to a landing. Test turns, doors and two-person assistance with full-size mock-ups. V-B3 has no credited lift.'),
 ('Limits of the test','No smoke prediction, occupancy classification, time limit, door force, vertical travel, hazardous-room route, accessible exterior path or code compliance is established. Evaluate each during the life-safety review.')],20)
a.finish((-31,-32))
plan(14,'LW2','ground')
plan(15,'RW2','ground')

title(17,'A-216','Room allocations   /   Two ends remain usable','Program and access')
word(85,1448,'01    /    Core room targets',32,'h',teal)
y=table(84,1394,[185,481,281,154,156,177],[
    ['Bay','Activity','Allocation, ft²','ft²','m²','Spare m²']]+
    [[tg,name,usage,str(ft),f'{ft*.09290304:.2f}',f'{16.128-ft*.09290304:.2f}']for tg,(name,usage,ft)in PROGRAM.items()]+
    [['Total','10 core positions','R at 70%','1,680','156.08','5.20']],60,22)
word(86,y-66,'02    /    Trace the original 2,100 ft²',32,'h',teal)
table(84,y-104,[368,790,276],[
    ['Zone','Breakdown in ft²','Net ft²'],['A   Private','6 × 50 cabins + 160 wash and laundry','460'],
    ['B   Shared','240 meals and lounge + 180 health + 120 crew terminal','540'],
    ['C   Research','180 dry lab + 300 in F-B4 and F-B5','480'],
    ['D   Services','200 water and waste + 180 air, power and spares','380'],
    ['E   Logistics','120 in lock + 120 stores and linen','240']],55,21)
col(1605,1453,888,[
 ('This is an area test','The 300 ft² food laboratory is already inside the counted farm area. F-B4 and F-B5 supply 32.26 m² at 70% versus 27.87 m² required. Verify work surfaces and equipment clearances in a physical trial.'),
 ('Minimize wet work overhead','Keep hygiene, waste, systems and treatment on Level 1. Locate the 10 ft² B remainder, 10 ft² C remainder and 30 ft² D remainder in U-A6 for dry support. U-B5 carries 10 ft² of D spares. Preserve access on both sides of sleeping partitions.'),
 ('Airlock and rover','Reserve a 5.49 × 4.00 m lock and separate 10 × 10 m rover apron. A provisional 2.80 × 4.10 m usable rectangle gives 11.48 m² against 11.15 m² for entry. Check partitions, interlocks, accessible recovery, suit handling and emergency bypass in Stage 07.'),
 ('Watch the gallery allowance','Expanded linear R uses 891.84 m² below and 581.76 m² above in plan strips alone. These are additional reservations. The 3,000 ft² original gross allowance cannot represent the new spread of links, full farm and protected access. Reprice space, heating and power.'),
 ('Keep Mission Control separate','Use existing space inside ADM or reserve a detached staffed building elsewhere on the same parcel. Include a bathroom, break room, support, security, utilities and independent access. No operator floor space has been charged to this habitat plan.')],22)
c.showPage()

title(18,'A-217','Calculation appendix   /   From coordinates to a comparison','Units in metres')
table(82,1482,[234,244,260,270,244,260,286,292,346],[['Variant','Envelope','Edge','With X3, X4','Bays + 2','L1 closest¹','L1 loss¹','L2 loss¹','L1 + L2 links²']]+[
    [k,f"{v['width']:.2f} × {v['depth']:.2f}",f"{v['margin']:+.2f}",f"{v['opt']:+.2f}".replace('-','−'),v['lo']+8,
     f"{s['levels'][0]['normal']:.2f}",f"{s['levels'][0]['worst']:.2f}",f"{s['levels'][1]['worst']:.2f}",f"{v['gradeGallery']+v['upperGallery']:.2f} m²"]for k,s in P.items()for v in [s['stats']]],46,21)
word(83,1027,'Key     L linear / R radial   •   R 4.30 / W 4.70   •   1 pilot / 2 expanded        ¹ Longest nearest path to wall or stair, with or without one failed link.        ² Gallery union without spurs.',20,'r',gray,2415)
col(82,948,1140,[
 ('Build the envelope','R pitch = 4.30 + 1.20 = 5.50. Row step = 8.50 + 2.40 = 10.90. Linear half-run = 4 × 5.50 + 0.60 = 22.60. LR2 width = 2 × (22.60 + 1.20) + 3 + 5.49 + 10 = 66.09. Depth = 2 × (3.45 + 2 × 10.90 + 1.20) = 52.90. Take the minimum of all four edge gaps.'),
 ('Test the pad','Base LR2 rectangle = 66.09 × 52.90 = 3,496.16 m². RR2 = 84.69 × 69.20 = 5,860.55 m². Saving = 1 − 3,496.16 / 5,860.55 = 40.3%. LR2 edge = (70 − 52.90) / 2 = 8.55. Subtract 3 for landings, or 8.50 for bare future barrels. After adding a new gallery and landing, 0.05 − 2.40 − 3 = −5.35.'),
 ('Separate room area from rack area','Core = 10 × 3.20 × 7.20 × 0.70 = 161.28 m². Need = 1,680 × 0.09290304 = 156.08 m². Farm = 2 × 6 × 0.60 × 3 = 21.60 m² per bay. Multiply by 6 or 26 for 129.60 or 561.60 m². Each wall pocket adds 2 × 0.45 × 3 = 2.70 m², excluding 1.10 m reach depth.')],21)
col(1340,948,1160,[
 ('Count both faces','Pilot = 4 core + 6 dry + 6 farm + 1 fungal + hub + lock = 19. Expanded adds 20 farms. Including the lock, count 2 × (17 + 1) = 36 and 2 × (37 + 1) = 76 horizontal end doors. Add the hub axial pair and its 2 or 4 side portals separately. R crown = 0.60 + 2 × 4.30 + 0.80 = 10.00.'),
 ('Check each path','From centre to gallery centre = 8.50 / 2 + 2.40 / 2 = 5.45. F-C1 to X1 = 5.45 + 3.35 + 1.20 = 10.00. With X1 lost use X2 = 5.45 + 41.85 + 28.70 + 1.20 = 77.20. With X3 available use B = 5.45 + 1.20 = 6.65. Repeat for every bay and take the longest nearest path after each cut.'),
 ('Compute area and check alternatives','Expand each centreline by 1.20 on all sides. Slice at every x edge and multiply each slice width by the merged y lengths. Sum per level. Check both doors separately. For paired paths, cap each gallery node at one traversal and minimize total distance to two different targets. No route relies on the hub.')],21)
c.showPage()
title(19,'A-218','Review gates and sources','Coordination')
col(79,1447,730,[('Before accepting the site','Use the larger 90 × 70 m habitat pad for this study. Rotate it 90° for Discovery and translate for Zucrow. Neither connected layout fits the current ADM reservation. Confirm survey limits, ground access and separation from the yard, parking, PV and rover route.')],21)
col(916,1447,740,[('Before using a door','Document both faces, latches, opening and sweep, illumination, fire protection, power failure, pressure state and assisted transfer. Obtain campus and professional review for the actual use. Do not count an unprotected drop, future connection or rover as a safe exit.')],21)
col(1768,1447,750,[('Before expanding','Review a new path before closing any current one. Sign off on continuity, accessible discharge and alarms. Record changes on the model, door register, route table and drills. Preserve independent routes and service access while work proceeds.')],21)
word(84,1074,'Sources and design authority',34,'h',teal)
word(85,1020,'01–04 link to companion project files in the repository. Select the names for 05–10 to open external references. Original planning choices remain subject to verification.',22,'r',gray,2400)
for i,(n,name,detail,url) in enumerate(REFS):
    y=948-63*i
    if i%2==0:rect(78,y-18,2426,56,ice)
    word(94,y,n,20,'m',teal);word(191,y,name,23,'b',blue,712);word(941,y,detail,22,'r',ink,1550)
    c.linkURL(url if url.startswith('https:')else 'https://github.com/JohnPeters359/ASTRO-USA/blob/main/'+url,(186,y-12,910,y+30),relative=0,thickness=0)
path([(76,334),(2510,334)],line)
para(79,283,2410,'Every dimension beyond the cited reference inputs is a design assumption for comparison. The gallery, clearances, doors, alcoves, support frame, stair blocks, staffing and second exit pair have no assigned performance rating. Verify the controlling codes, occupancy, accessibility and campus criteria with the responsible design team.',22)
c.showPage();c.save()
with zipfile.ZipFile(D/(stem+'.zip'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as out:
    for path0 in sorted(D.iterdir()):
        if path0.suffix in {'.pdf','.dxf','.csv'}:out.write(path0,path0.name)
Path('website/layout-files.js').write_text('const LAYOUT_FILES = '+json.dumps([[p.as_posix(),p.stat().st_size] for p in sorted(D.iterdir())],indent=1)+';\n')
