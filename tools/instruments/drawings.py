"""Review drawings I-500 to I-517. Shared sheet style with A-200."""
import csv,sys,json
from pathlib import Path
crew9="--quarters" in sys.argv
D=Path("primary-habitat/controls" if crew9 else "primary-habitat/instruments")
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
stem='ASTRO-USA_Controls' if crew9 else 'ASTRO-USA_Instrumentation'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Quarters and controls   •   09' if crew9 else 'ASTRO-USA   /   Instrument review   •   08')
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
    if crew9 and code.startswith("I-"):j+=5
    if crew9:typ=typ.replace("ZR1 P02","ZR1 P03").replace("FX-01 to FX-03","FX-02 and FX-03")
    c.bookmarkPage(code);c.addOutlineEntry(code+'   '+name,code)
    rect(32,32,W-64,H-64,white,ink)
    for i,l in enumerate(logos):c.drawImage(l,62+i*120,1559,112,116,mask='auto',preserveAspectRatio=True)
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     INSTRUMENTATION',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,('09' if crew9 else '08')+'     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,('P03' if crew9 else 'P01')+'      /      28 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / '+('23' if crew9 else '18'),33,'m',ink,220,'r')
def note(x,y,w,head,body,n='',s=24):
    if crew9:
        body=body.replace('The violet FX positions are unassigned.', 'Green marks paired cabins U-A3, U-A4 and FX-01. Violet marks FX-02 and FX-03.').replace('site +Y for FX-01 and FX-02','site +Y for FX-02')
        body=body.replace('Stage 09 should test network loss and independent local access.', 'OP-605 tests simulated loss. Verify independent local access on hardware.').replace('The existing 12 readings and six tiles are simulations. No live crew monitoring is enabled. Controlled failure exercises, overrides, screen logic and crew actions belong to Stage 09.', 'The console has 12 simulated readings and 15 synthetic previews. The crew can inhibit each preview. OP-603 to OP-605 cover the controls and tests.')
        body=body.replace('Stage 08 replaces MC01','The updated schedule replaces MC01')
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
        self.m.add_text('ASTRO-USA | '+self.code+(' | P03' if crew9 else ' | P01')+' | METRES | STUDY ONLY - NO BUILD OR OCCUPANCY RELEASE',height=16/self.k,
                        dxfattribs={'layer':'REVIEW'}).set_placement(note)
        zoom.extents(self.m)
        assert not self.d.audit().errors
        self.d.saveas(D/(self.code+'.dxf'))
        c.showPage()

# H is the drawing height in this file. Geometry constants stay in model.py.
P=data("website/zucrow-crew.js" if crew9 else "website/zucrow-flex.js")["layout"]
violet='#705592';lav='#eae3f5';teal2='#007360';orange='#af5427'
def sheet(i,head,cat,scale):
    code=f'I-{500+i}';title(i+1,code,head,cat,scale)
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
def textsheet(i,head,cat):title(i+1,'I-'+str(500+i),head,cat)
def caption(x,y,w,t):
    rect(x,y-45,w,45,tint)
    word(x+14,y-30,t,21,'b',ink,w-28)

M=data('website/controls-data.js' if crew9 else 'website/instrument-data.js')
B=M['parts'];tot=M['totals'];T=M['tags']
cash=lambda x:'Open' if x==None else f'\u0024{x:,.2f}'
def caption(x,y,w,t):
    rect(x,y-53,w,53,tint);word(x+15,y-34,t,21,'b',ink,w-30)
def base(a,key=''):
    for p,q in P['lines'][0]:
        x,y=p;u,v=q;a.box(min(x,u)-2,min(y,v)-2,abs(x-u)+4,abs(y-v)+4,'SPINE',line,ice)
    for b in P['bays']:
        x,y=b['mid'];t=b['tag']
        col,fill=(violet,lav)if t.startswith('FX')else(teal,mint)if t.startswith('F-')else(gold,sand)if t[0]=='M'else(blue,tint)
        if crew9 and t in {'U-A3','U-A4','FX-01'}:col,fill='#00665a','#95daca'
        if key=='cam':col,fill=gray,ice
        box(a,b['box'],'BAY',col,fill)
        if key!='cam':
            a.tx(x,y+(.86 if key=='door' else 0),t,16,col,3.99)
            if key=='door':a.tx(x,y-1,'A / B',14,gray,3.90)
    for t,(x,y)in P['goals'][0]:
        a.box(x if x>0 else x-3,y-2,3,4,'EXITS',orange,pink)
        if key!='cam':a.tx(x+math.copysign(1.5,x),y,t,17,red)
    a.circ(0,0,2.15,'SHELL',blue,tint)
    a.box(30.90,-2,5.49,4,'SHELL',blue,tint)
    if key!='cam':a.tx(0,0,'H',17);a.tx(33.645,0,'AL',17)
def heads(n,items,y=1463):
    for i,(h,b)in enumerate(items):note(82+int(2440/n)*i,y,int(2440/n)-64,h,b,s=21)
if crew9:
    sys.path.insert(0,'tools/controls')
    import sheets9
    sheets9.intro(globals())
else:
    textsheet(0,'Zucrow instrumentation and flex bays','Stage 08   /   coordination')
    pic('P02',78,334,1540)
    caption(78,334,1540,'ZR1 P02   /   40 long bays, one hub and one airlock. Three violet bands identify the new mission spaces.')
    panel()
    notes([
     ('Review scope','I-501 to I-505 locate the acquisition stations, dual-end interfaces, camera proposals and field links. Use the location register to find individual tags. All positions are planning references and require a mounting survey.'),
     ('Revised assembly','FX-01, FX-02 and FX-03 fill the three open positions. The same 90 × 76 m pad accommodates the revised arrangement. The three bays share the standard shell and are open for dry mission equipment.'),
     ('Budget boundary',f'Of 72 initial lines, 35 have public price references. Their subtotal is {cash(tot["Build"][2])}. Including the limited setup hours gives {cash(tot["student"])} with student setup or {cash(tot["paid"])} paid. See I-514 for exclusions.'),
     ('Before ordering','Review the 37 unpriced initial packages, confirm campus permissions, and resolve power, mounting, metrology, emergency coverage and network capacity. Obtain written acceptance for wet areas and field work. No life safety function relies on the research system.')])
    c.showPage()
a=plate(1,'Habitat instrument stations','ZR1 P02  /  deck',160,819,848)
base(a)
for i,y in enumerate([-29.25,-16.75,-4.25,4.25,16.75,29.25],1):
    a.box(-1.7,y-.83,3.4,1.66,'POWER',teal,white)
    a.tx(0,y,'LG'+str(i),16,teal)
for k,x,y,*_ in M['summary'][:4]:
    a.circ(x,y,1.12,'SERVICE',ink,ink);a.tx(x,y,k,18,white)
a.dim(-30.9,30.9,31.25,34);a.dim(-31.25,31.25,-33.9,-37.8,True)
a.tx(0,-34.5,'+Y UP    /    HUB DATUM (0, 0)    /    DECK +1.5308',19,gray)
notes([
 ('Find a station','Use the bay ID as the tag suffix. AIR-FX-01 is the climate package at FX-01. F marks 26 growing bays, M the fungal bay, C four utility functions and U six crew or work functions. The violet FX positions are unassigned.'),
 ('49 research nodes','42 habitat positions + 6 gallery sectors + 1 detached control room. Each includes an air package, lux sensor, research lighting provision, local acquisition box and allowances for independent alarm coverage and a call point.'),
 ('Six gallery sectors','LG1–LG6 indicate service sectors, numbered from −Y to +Y. The exact header, cable tray and local I/O positions are unresolved. Keep junctions and sliding links clear. The 170 rack kits and six collectors are conditional on Stage 10.'),
 ('Power and routes','Dark markers A–D identify equipment service zones. A service zone shares a coordinate reference with other devices. It does not authorize placing a cabinet in a walkway. The overall reservation including the rover apron is 80.29 × 62.50 m.')])
a.finish((-39,-37))
a=plate(2,'Mission-flex bay and connection points','FX-01 to FX-03  /  plan',21,821,1071)
a.box(-4.25,-2.15,8.5,4.30,'SHELL',blue,tint);a.box(-4.13,-1.60,8.26,3.20,'BAY',ink,white)
a.box(-4.13,-.58,8.26,1.16,'CLEAR',teal,mint)
for j in [-1,1]:
    cut(a,0,1.54*j,5.9,.10,lav,violet,'SERVICE')
    for x in [-1.9,1.9]:
        cut(a,x,1.458*j,.66,.064,sand,orange,'POWER')
        a.tx(x,j*1.16,'Capped',17,orange)
    cut(a,j*4.19,0,.12,1.20,pink,red,'DOOR')
    a.tx(j*3.69,0,'A' if j<0 else 'B',25,red)
a.tx(0,.12,'FX   /   retain both approaches',21,teal)
a.tx(0,-.16,'1.16 m floor stripe',17,teal)
a.dim(-4.25,4.25,2.15,2.68);a.dim(-1.6,1.6,4.25,4.77,True);a.dim(-2.15,2.15,4.25,5.38,True);a.dim(-1.9,1.9,-2.15,-2.55)
pic('flex',102,207,566)
note(730,554,880,'Use changes by mission','The selector in the assembly changes the planning label. Dry storage, crew training, mission science and repair staging all require a separate fit and load check. Cap the side panels until connections are defined. The centre stripe is a graphic guide only.',s=22)
notes([
 ('Orientation','Long axis A to B is site +Y for FX-01 and FX-02 and site −Y for FX-03. The drawing rotates the bay axis onto the page. The deck centre sits 1.5308 m above local grade.'),
 ('Service allowances','Two 5.90 m long side rails and four panel blanks retain a clear centre. No coupling rating, electrical capacity or anchorage is specified. Keep the deck free of permanent mission equipment.'),
 ('What moves','Outside door stations at ±4.25 m feed the same fixed galleries. Six added side ports remove six rack positions and shorten some remaining units. Link shelf area drops by 22.32 m² to 300.36 m². The 135 displaced lockers remain unresolved.'),
 ('Checks','Each flex centre has a nearest exit at 12.40 m. With one gallery or approach segment lost the worst remaining route is 45.90 m. Across all 40 long bays the corresponding maxima are 34.40 m and 51.40 m. Paths end at landing thresholds.')])
a.finish((-5.1,-2.96))
a=plate(3,'Frame contacts and local releases','ZR1 P02  /  access',160,819,849)
base(a,'door')
for key,sku,t,x,y,z,loc,wire in T:
    if sku=='POS':
        if 'TOP' in key or 'LOW'in key:continue
        a.circ(x,y,.34,'DOOR',red,orange)
a.dim(-24.75,24.75,31.25,34.1);a.dim(-27.25,27.25,-26.90,-37.05,True)
a.tx(0,-34.3,'Orange   /   88 horizontal opening datums     •     Hub top and bottom projected at H',19,gray)
notes([
 ('90 contacts','40 long bays × 2 + two hub side doors + two lock ends + four landing doors = 88 horizontal openings. Add two secured hub provisions. MID is a stowed divider marker. Review separately if a moving leaf returns.'),
 ('Local release is independent','Each horizontal opening has a two-face mechanical release allowance. A research contact can report position only. It cannot prove a latch or pressure seal. Do not obstruct free escape. Review the open hatch visibility and rescue issues on M-403 and M-404 [S46].'),
 ('Five installed input cards','For contact i from 0 to 89, slot = 1 + floor(i / 24), input = i modulo 24. Capacity 120, unassigned 30. One additional card remains in stock. Check the 15–30 VDC input requirements and isolation before selection [S27–S28].'),
 ('Crew protection','49 independent alarm zones plus 53 call points including four landings are placeholders. Engage fire, facilities and accessibility reviewers for official counts, coverage, supervision, emergency power, external discharge and testing [S45].')])
a.finish((-39,-37))
a=plate(4,'Visible camera positions and privacy','CAM  /  reference points',160,819,850)
base(a,'cam')
for key,sku,t,x,y,z,loc,wire in T:
    if sku=='CAM' and int(key[-2:])<=11:
        n=int(key[-2:]);a.circ(x,y,1.14,'SERVICE',ink if n<=6 else violet,ink if n<=6 else violet)
        a.tx(x,y,key[-2:],16,white)
        if n in [2,3,4,5]:a.tx(x,y-2.25,t,16,ink)
a.dim(-30.9,30.9,31.25,34.2);a.dim(-16.75,16.75,-33.9,-37.6,True)
a.tx(0,-34.30,'01–06   /   Internal work areas      •      07–11   /   Exterior approaches',19,gray)
notes([
 ('Six proposed work views','01 hub intersection, 02 meal area, 03 lab bench, 04 crop face, 05 utility equipment and 06 lock threshold. Place visible cameras only after checking sightlines with doors open. Verify the clean threshold never captures dressing.'),
 ('Nine proposed exterior views','07–10 on X1–X4, 11 at the rover interface, 12 at the crew yard, 13 at vehicle staging and 14–15 at PV service points. The final four locations appear on I-505. This is a sampling plan. No complete coverage claim.'),
 ('Privacy and review','Start with audio, live feeds and recording disabled. Provide a local indication, hard inhibit, masks and authorization process. Exclude cabins, changing, clinical and hygiene spaces. Obtain campus review under WL-10 and applicable participant review [S44].'),
 ('Commissioning','Verify privacy on every feed after reset and reconnection. Test false-black and stale states. Estimate 15 × 4 W = 60 W device maximum from S31. Port allocation reserves 7 W each pending switch negotiation checks. Real cameras remain disconnected.')])
a.finish((-39,-37))
a=plate(5,'Outside services and fiber endpoints','ZC01 P02  /  local grid',980,119,254)
for k,x,y,w,h,_,_ in rows('../mockup/ZC01-P02-use'):
    if k in ['D','T','L']:continue
    x,y,w,h=map(float,(x,y,w,h))
    a.box(x,y,w,h,'PAD',blue,tint if k.startswith('PV')else mint if k=='H'else lav if k=='MC'else sand)
    if k!='MC':a.tx(x+w/2,y+h*.77,k,23)
for key,sku,t,x,y,z,loc,wire in T:
    if sku=='CAM'and int(key[-2:])>=12:
        a.circ(x+84.755,y+204,5.9,'SERVICE',violet,violet);a.tx(x+84.755,y+204,key[-2:],17,white)
a.tx(266,188,'MC',19)
a.dim(46,136,242,251);a.dim(263,383,16,4,True)
table(1110,1446,[140,165,186],[['End','Port','m est.']]+[[r[0],r[2],r[5]]for r in M['links']],81,21)
note(1110,620,492,'Endpoint schedule','Lengths include allowances. Keep separate routes for safety services. The survey must check pathway, bend radius, losses, grounding, environmental and crossing requirements.',s=21)
notes([
 ('Grid transformation','Add (84.755, 204.000) m to the hub coordinates in the device schedule to obtain the site grid. H reserves 90 × 76 m. MC is an 8 × 6 m separate building, with a bathroom and break room. Use the room plan on A-103.'),
 ('Crew and rover yards','Use a separate field cabinet at rover staging. Y is a proposed short exterior connection from MC. Validate media, lightning isolation, burial and access. No yard safety stop depends on this data network.'),
 ('Other site choices','ADM uses an internal control room in the adjacent building. Discovery Park, like Zucrow, uses a detached building on the proposed plot. Retain the two desks and local crew terminal. Resurvey all routes, land rights and service costs for each site.'),
 ('Fiber length example','PV2 end (156.245, −119) relative to hub. From C (13.75, −10.5), add 142.495 + 108.5 + 10 = 260.995 m. Multiply by 1.15 and round up to 301 m. Check the full loss budget against the selected OM4 and optics [S35].')])
a.finish((0,-12))

textsheet(6,'Signal paths and cabinet limits','I/O   /   topology')
for i,(t,body)in enumerate([
    ('Local measurement','Short sensor leads terminate at the research box. Convert and isolate signals before they leave the station.'),
    ('Acquisition','The edge node provides measurement, timestamp, unit and quality. Opto 22 contributes the door-state image.'),
    ('Local data service','Keep the record in C-A6. Validate the proposed SIMOC Live adapter and reject stale data. Retain a local crew view.'),
    ('Read-only mirror','Publish approved values to MC. Keep video separate. Loss of the ground link must leave local status visible.')]):
    x=79+i*612;rect(x,1210,586,268,[ice,mint,tint,lav][i])
    word(x+18,1424,'0'+str(i+1)+'    '+t,26,'h',ink,542);para(x+20,1374,548,body,s=21)
table(78,1166,[236,235,253,253,264,281,307,279,316],
      [['Cabinet','Hub X','Hub Y','Ports used','Available¹','Unused','PoE used W','Budget W','Spare W']]+M['summary'],61,22)
word(80,578,'¹ Total RJ45 ports on the selected model. The central eight optical sockets are a separate resource and are all occupied.',21,'r',gray)
heads(3,[
 ('PoE constraint','B reserves 12 × 30 W for edge nodes and 4 × 7 W for cameras. That is 388 W of 400 W. Check startup, negotiated classes and thermal derating. Increase capacity if the margin is insufficient.'),
 ('Copper check','76 runs include 63 indoor links totaling 2,011 m. Round each |Δx| + |Δy| + 9 m up after adding 15%. The longest is 67 m. Certify actual routes, patching and the 90 m permanent link limit [S38].'),
 ('Resilience gap','One aggregation switch is a common point of failure. No redundancy or runtime is credited. Stage 09 should test network loss and independent local access. Stage 16 must verify battery and thermal loads.')],500)
c.showPage()
textsheet(7,'Mapping the 12 existing display channels','Interface   /   traceability')
table(79,1482,[233,339,198,530,385,739],[['Demo ID','Measurement','Unit','Original reference','Proposed tag','Mapping limit']]+M['channel'],67,22)
heads(3,[
 ('One device, several outputs','B-C01 and B-R02 share AIR-U-B4. The two crop climate readings share AIR-F-A1. Check temperature bias in the enclosure. Calibrate the CO₂ baseline for the test environment.'),
 ('Keep services separate','Do not transfer a research sensor into a potable system. LT-C-A4 is a research proxy. Verify the tank curve and compare the airlock pressure reading against an independent reference.'),
 ('Keep the displays honest','The existing 12 readings and six tiles are simulations. No live crew monitoring is enabled. Controlled failure exercises, overrides, screen logic and crew actions belong to Stage 09.')],530)
c.showPage()
# 80 lines divided by acquisition package with repeated column keys.
batch=list(B.values())
for j in range(6):
    lo=14*j;part=batch[lo:lo+14]
    textsheet(8+j,'Instrumentation bill of materials','Schedule   /   '+str(j+1)+' of 6')
    matrix=[['SKU','Procurement line','Period','Base','Spare','Buy','Unit','Unit USD','Partial USD','Benchmark or action','Ref.']]
    for p in part:
        matrix.append([p['id'],p['name'],p['period'],p['alloc'],p['reserve'],p['buy'],p['unit'],cash(p['rate']),cash(p['amount']),p['model'],p['source']or '—'])
    table(78,1483,[162,467,157,115,118,104,101,199,216,635,147],matrix,70,21)
    y=1483-len(matrix)*70-59
    word(80,y,'Priced portion of this sheet',25,'h',ink)
    word(517,y,cash(sum(p['amount']or 0 for p in part if p['period']=='Build'))+' initial     /     '+cash(sum(p['amount']or 0 for p in part if p['period']=='Annual'))+' annual',24,'b',teal)
    para(80,y-51,2380,'Base is the installed quantity or service allowance. Buy = base + reserve. Open rows need quotes and contribute no dollars to the displayed subtotal. Use Instrumentation-BOM.csv for interface, scope, count basis and service requirements. Check cited packaging and availability before ordering.',22)
    c.showPage()
textsheet(14,'What is priced and what remains open','Appendix A  /  cost')
table(77,1489,[609,272,361,274,324,280,304],[['Setup task','Count','Assumed h/unit','Hours','Rate USD/h','Paid USD','Students USD']]+[[r[0],*r[1:4],*map(cash,r[5:])]for r in M['job']],70,22)
table(77,943,[673,328,365,1058],[['Scope','Priced lines','Partial amount','Interpretation'],
 ['Equipment and initial spares','35 / 72',cash(tot['Build'][2]),'Sum of priced purchases at public reference rates'],
 ['Equipment + donated setup','Same 35',cash(tot['student']),'Retain 61.5 h of technical review at $46.08 per hour'],
 ['Equipment + paid setup','Same 35',cash(tot['paid']),'Add 104 h of setup at $31.94 per hour'],
 ['Annual reference stock','4 / 8',cash(tot['Annual'][2]),'One illustrative refresh only. No service labor included.']],65,22)
heads(3,[
 ('Pricing rule','Compute each line as (base + stock) × unit price. For AIR, 49 stations + 5 stock units at $49.95 cost $2,697.30. Seven 305 m boxes cover the indoor estimate. No salvage credit.'),
 ('Labor boundary','Use May 2023 local mean wages as proxies [S48]. Donated setup removes $3,321.76. All times are scenario inputs. Certified installation, owner review, taxes, freight, benefits and markup remain unpriced.'),
 ('Avoid double counting','Use one estimate per package. Stage 08 replaces MC01 to MC25 allowances where indicated in Mission-crosswalk.csv. Do not add duplicated workstation, cable, camera or display costs in the master estimate.')],548)
c.showPage()
textsheet(15,'Installation decisions and test priorities','Appendix B  /  checks')
checks=[
 ('Site and facilities','Obtain approvals for rooms, trenching and coverage. Survey routes and permanent power.','Record signed layouts and site-specific cable takeoff.'),
 ('Electrical','Verify supplies, grounding, fusing, enclosure ratings, enclosure heat and UPS loading.','Obtain professional review and measured peak loads.'),
 ('Research hardware','Bench check sensor span, isolation, serial mapping, identity, drift and timestamp.','Retain as-found and as-left readings plus traceable references.'),
 ('Liquid instruments','Confirm each wetted material, range and probe standard. Keep samples segregated.','Obtain owner approval for every water boundary.'),
 ('Optical instruments','Check alignment, contamination, spectral response and spatial variation.','Map each tier before treating one light probe as representative.'),
 ('Access','Test local release, door position and obstructions from both sides.','Keep two independent routes clear. Review all additions.'),
 ('Alarms','Require independent supervision and qualified gas testing [S45, S47].','Witness loss of normal power, screen, network and controller.'),
 ('Cameras','Check framing, local hard inhibit, service recovery and permissions.','Require privacy signoff before enabling any feed.'),
 ('Field interfaces','Confirm weather protection, local shutdown and independent voice.','Keep safety equipment separate from telemetry.'),
 ('Handoff','Reconcile each tag with the drawings, spare stock, quote and software channel.','Assign each remaining issue an owner, due date and retest.')]
table(78,1481,[355,1149,918],[['Area','Required review','Evidence before closeout']]+checks,82,21)
heads(3,[
 ('Stock rule','Default initial instruments and node hardware use 10% rounded up. Other items use explicit quantities, including one spare card and two cameras. Confirm lead times and common failure exposure.'),
 ('Timing','The annual stock example does not set a calibration interval. Base intervals on manufacturer instructions, hazard review and drift records. Service-log.csv starts with no completed tests.'),
 ('Earth boundary','Terrestrial equipment is priced for an analog concept. Requalify for radiation, reduced gravity, dust, heat rejection, pressure, launch and repairability before considering a Moon or Mars version.')],493)
c.showPage()
for j in range(2):
    textsheet(16+j,'Equipment sources and engineering references','References   /   '+str(j+1)+' of 2')
    for h in range(2):
        x=80+h*1220
        tt=M['refs'][24*j+12*h:24*j+12*h+12]
        table(x,1474,[115,719,209,141],[['Ref.','Source or model','Rate USD','Link']]+[[n,t,cash(r) if r!=None else '—','Open ↗']for n,t,r,u in tt],81,22)
        for i,(_,_,_,url)in enumerate(tt):
            y=1474-(i+2)*81;c.linkURL(url,(x+1043,y,x+1184,y+81),relative=0,thickness=0)
    para(80,326,2370,'Reference prices reviewed December 28, 2026. A blank rate denotes a specification, policy or wage source. Recheck surcharges, units and pack size. These are comparison prices. Hardware, installation compatibility and purchase terms are unconfirmed. Full links appear in Evidence.csv.',22)
    c.showPage()
c.save()
with zipfile.ZipFile(D/('Stage09-Review.zip' if crew9 else 'Stage08-Review.zip'),'w',zipfile.ZIP_DEFLATED)as z:
    for p in sorted(D.iterdir()):
        if p.suffix in {'.csv','.dxf'}:z.write(p,p.name)
Path('website/controls-files.js' if crew9 else 'website/instrument-files.js').write_text(('const CONTROLS_FILES=' if crew9 else 'const INSTRUMENT_FILES=')+json.dumps([[p.as_posix(),p.stat().st_size]for p in sorted(D.iterdir())])+';\n')
print(('23 sheets, 7 scaled plans' if crew9 else '18 sheets, 5 scaled plans')+', ZIP and file index built')
