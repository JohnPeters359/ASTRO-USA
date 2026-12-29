"""F-800 series. Same paper geometry as the I-500 review plates."""
import csv,sys,json
from pathlib import Path
D=Path('primary-habitat/food')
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
stem='ASTRO-USA_Food'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Food and oxygen for six   •   11')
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
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     FOOD AND OXYGEN',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,'11'+'     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P06'+'      /      28 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / '+'10',33,'m',ink,220,'r')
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
        self.m.add_text('ASTRO-USA | '+self.code+' | P06'+' | METRES | STUDY ONLY - NO BUILD OR OCCUPANCY RELEASE',height=16/self.k,
                        dxfattribs={'layer':'REVIEW'}).set_placement(note)
        zoom.extents(self.m)
        assert not self.d.audit().errors
        self.d.saveas(D/(self.code+'.dxf'))
        c.showPage()

def cards(notes,left=82,y=1470,width=1080,space=25,s=23):
    for j,(head,t) in enumerate(notes):
        y=note(left,y,width,head,t,f'{j+1:02d}',s)-space
    assert y+space>171,y
    return y
def source(name):
    with (D/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.reader(f))[1:]
import math
full=data('website/settlement11.js')
budget=data('website/cargo11.js')
outage=data('website/outage11.js')
layout=data('website/food-campus.js')
costs=budget['parts'];t=full['t'];crops=full['rows'];nut=full['nut']
n=lambda v,p=2:f'{v:,.{p}f}'
def heading(x,y,s):word(x,y,s,32,'h',teal,1190)
def columns(L,R,y=1435,s=25):
    cards(L,80,y,1150,36,s)
    cards(R,1320,y,1165,36,s)
def tiles(rows):
    for j,(v,k,d)in enumerate(rows):
        x=78+610*j;rect(x,1235,592,228,mint if j==0 else ice)
        word(x+27,1405,k,22,'b',teal,535);word(x+25,1322,v,57,'h',ink,535);word(x+27,1271,d,21,'r',gray,538)
title(1,'F-800','A year of food for six people','Decision brief   /   ZR6')
tiles([('20,552 kcal','USABLE HARVEST PER DAY','18,210 kcal target  •  12.9% margin'),('15.53 kg','ANNUAL DIETARY CARGO','Salt and fortification for a mixed crew'),('1,077.12 m²','ACTIVE CROP CANOPY','1,360 trays in 65 production bays'),('5.18 MWh','ELECTRICITY PER DAY','Farm only, before cooling and treatment')])
heading(80,1150,'Decision for the team')
heading(1320,1150,'Annual supplies for six crew')
cards([('Grow seven ingredients across 65 bays','The 26-bay core supplies 39% of the target in the smaller trial. Two 20-bay wings allow a full menu with one bay offline. At 80% trial yield and 10% handling loss, the worst single outage leaves 19,950 kcal/day on average.'),
('Provide carbon for the full harvest','At 96% crop return and 90% return of separate solids carbon, the farm needs 0.793 kg/day of added CO₂. With that supply, the historical chamber ratio gives 99.5% of crew oxygen and the crop model covers 100%.'),
('Keep the full backup','Independent air support must carry all six people during crop loss. Store startup and emergency food. Whole-building failures exceed the single-bay allowance. Verify gas rates, peak loads and each crop over complete cycles.'),
('Reformulate the menu','Salt, vitamins and other supplements are planned cargo. The menu exceeds the project iron limit. A flight dietitian must resolve this before the design can support a crew.')],80,1083,1140,31,25)
table(1320,1092,[540,287,357],[['Case','Diet kg/y','CO₂ gap kg/y'],['Same menu shipped','1,835.61','Separate system'],['95% + solids return','15.53','352.81'],['96% + solids return','15.53','289.62'],['99% + solids return','15.53','100.04']],73,24)
cards([('Food and gas have different limits','On-site crops replace 1,820 kg/year of packed dry food. The remaining 15.53 kg/year covers salt and fortification. If the 96% case uses shipped CO₂, these two accounts total 305.14 kg/year before tanks, backup oxygen, seeds, minerals, water and equipment.'),
('The carbon source is still open','Without added CO₂ the 96% case falls to 16,711 kcal/day. At 99% recovery with CO₂ makeup, oxygen coverage falls to 91.9% using the historical ratio. See F-806 and F-808 for assumptions and failure cases.')],1320,657,1168,29,25)
c.showPage()
title(2,'F-801','One floor with two farm wings','General arrangement',200)
a=Plate('F-801',200);a.origin(1195,853)
a.box(-68.755,-38,150,77,'PAD',gray,ice,[8,5])
for cx,code in [(-53.75,'WEST'),(66.25,'EAST')]:
    for j in range(6):a.box(cx-14.75,-31.25+j*12.5-1.9,29.5,3.8,'SPINE',gray,tint)
    for x in [-12.75,12.75]:a.box(cx+x-1.9,-31.25,3.8,62.5,'SPINE',gray,tint)
    for y in [-31.25,-6.25,6.25,31.25]:a.box(cx+(14.75 if cx<0 else -17.75),y-2,3,4,'DOOR',gold,sand)
    a.tx(cx,35.3,code+'   /   20 BAYS',24,blue,29)
for y in [-29.25,-16.75,-4.25,4.25,16.75,29.25]:a.box(-30.9,y-1.9,61.8,3.8,'SPINE',gray,tint)
for x in [-28.9,28.9]:a.box(x-1.9,-29.25,3.8,58.5,'SPINE',gray,tint)
for x in [-11.55,11.55]:a.box(x-1.9,-4.25,3.8,8.5,'SPINE',gray,tint)
for x in [-33.9,30.9]:
    for y in [-16.75,16.75]:a.box(x,y-2,3,4,'DOOR',gold,sand)
a.circ(0,0,2.15,'SHELL',gray,white)
a.box(30.9,-2,5.49,4,'DOOR',gold,sand)
a.box(36.39,-1.5,3.60,3,'SPINE',gray,tint)
a.box(36.39,-5,10,10,'PAD',blue,None)
a.tx(0,35.3,'CORE   /   26 CROP BAYS + 14 SUPPORT BAYS',25,ink,49)
palette=[sand,mint,pink,'#a6dfbf,'[:-1],pink,sand,tint,white,white,ice]
for tag,(x,y)in layout['centers'].items():
    i=layout['program'].get(tag,[9])[0]
    a.box(x-2.15,y-4.25,4.30,8.5,'RACK' if i<9 else 'SERVICE',teal if i<9 else gray,palette[i])
    a.tx(x,y+.87,['WH','SO','PT','TG','TM','PN','RI','S2','S3','SYS'][i],17,ink,3.7)
    a.tx(x,y-1.15,tag[2:] if tag.startswith('F-') else tag,14,gray,3.85)
a.dim(-68.50,81,-33.25,-36)
a.dim(-33.25,33.25,81,84.5,True)
word(90,1448,'GRAIN   WH wheat   •   RI rice       /       OIL & PROTEIN   SO soy   •   PN peanut       /       PRODUCE   PT potato   •   TG turnip greens   •   TM tomato       /       S3 reserve   •   SYS support',24,'b',ink,2380)
word(84,255,'At Zucrow, add 84.755 m east and 204 m north to hub XY. Wings sit outside the original pad. Maintain both end doors and the separate Mission Control building.',22,'b',gray,2400)
word(84,209,'Only 0.25 m nominal clearance at the outside edges of the 150 m study block. Enlarge the site for access, setbacks and protected transfers. Foundations, links and utilities remain open.',22,'r',red,2390)
a.finish((-68,-46))
title(3,'F-802','Grow bay and rack sections','Plan and section',12)
a=Plate('F-802',12);a.origin(1205,902)
# Plan rotated on sheet. Long axis runs left to right.
a.box(-4.25,-2.15,8.5,4.30,'SHELL',blue,ice)
a.box(-4.13,-1.60,8.26,3.2,'BAY',gray,white)
a.box(-4.13,-.80,8.26,1.6,'EGRESS',teal,mint)
for v in [-1,1]:
    a.box(v*4.19-.06,-.6,.12,1.2,'DOOR',gold,sand)
    for i in range(-2,3):
        u=1.18*i
        a.box(u-.58,1.19*v-.39,1.16,.78,'RACK',blue,tint)
        a.box(u-.55,1.19*v-.36,1.1,.72,'WALL',teal,mint)
        a.tx(u,1.19*v,('R' if v>0 else 'L')+str(i+3),23,teal,1)
a.tx(0,.12,'CONTINUOUS AISLE    /    1.60 m',34,teal,5.75)
a.tx(0,-.19,'Both end doors retained     •     verify clear openings, transfer and circulation',23,ink,6.25)
a.dim(-4.25,4.25,2.15,2.38)
a.dim(-4.13,-2.94,-1.58,-1.95)
a.dim(-.58,.58,-1.58,-1.95)
a.dim(-2.15,2.15,4.25,4.56,True)
a.dim(-.8,.8,-4.13,-4.52,True)
word(95,320,'Plan rotated for clarity. All crop modules are 8.50 × Ø4.30 m. Ten removable frames sit on the 3.20 m deck. Tower centers are 1.19 m either side of the axis.',23,'b',ink,2380)
word(95,267,'The 1.16 × 0.78 m footprint fits a 1.10 × 0.72 m bed. An assembled tower cannot clear a 2.10 m portal vertically. Bring subframes through separately and demonstrate the turn.',23,'r',gray,2380)
word(95,215,'Dimensions reference planning envelopes. Verify tank access, wet loads, drainage, grab rails, end swings and accessibility in a full-size mock-up.',23,'r',red,2380)
a.finish((-4.5,-3.35))
title(4,'F-803','Only compact crops use three tiers','Transverse section',11)
a=Plate('F-803',11);a.origin(704,520)
a.circ(0,1.2192,2.15,'SHELL',blue,tint);a.circ(0,1.2192,2.03,'SHELL',blue,white)
a.box(-1.55,-.10,3.10,.10,'BAY',blue,tint)
for sign in (-1,1):
    x=1.19*sign;count=2 if sign==-1 else 3;pitch=1.15 if count==2 else .766
    a.box(x-.39,0,.78,pitch*count,'RACK',blue,ice)
    for j in range(count):
        z=pitch*j
        r=.19 if count==2 else .12
        base=z+(.16 if count==2 else .085)
        a.box(x-.36,base,.72,r,'TRAY' if False else 'PACK',blue,tint)
        a.box(x-.35,base+r,.70,.66 if count==2 else .43,'WALL',teal,mint)
        a.box(x-.36,z+(1.06 if count==2 else .693),.72,.05 if count==2 else .036,'POWER',gold,sand)
    a.tx(x,2.50,'2 TIERS' if count==2 else '3 TIERS',23,teal,.84)
    a.box(.55*sign-.18,2.475,.36,.18,'POWER',gray,ice)
a.dim(-.80,.80,0,-.26);a.dim(0,2.30,-1.58,-1.80,True)
a.dim(0,2.298,1.58,1.80,True,3);a.tx(0,1.08,'AISLE',23,teal,1.15)
a.tx(0,.86,'1.60 m',22,ink,1.08)
heading(1370,1440,'One section compares two configurations')
table(1370,1375,[460,325,326],[['Rack envelope','Two tiers','Three tiers'],['Frame height','2.300 m','2.298 m'],['Vertical pitch','1.150 m','0.766 m'],['Root envelope','0.19 m','0.12 m'],['Canopy envelope','0.66 m','0.43 m'],['Area per bay','15.84 m²','23.76 m²'],['Installed bays','49','17']],67,23)
cards([('Keep the taller plants on two tiers','One module uses one rack type on both walls. Roots, foliage and lights are envelopes. The frame is a spatial model. Allow for tubing, trays and removal.'),
('Test the short rice cultivar','The model transfers Ai-Nan-Tsao grain productivity to a short rice cultivar. Validate seed stock, root depth, pollination, maturity and harvest index before relying on the third tray.'),
('Verify light across the usable surface','Measure a nine-point grid on each loaded tray. Compare daily light and temperature against the full crop schedule. No measured light map exists yet.')],1370,840,1100,32,23)
a.finish((-2.30,-1.22))
title(5,'F-804','What to grow and how much to store','Production schedule')
table(80,1478,[357,197,196,180,233,227,258,246,249,280],[['Food product','Bays','Tiers','Trays','Active m²','Days','Usable kg/d','kcal/day','O₂ kg/day','LED kWh/day']]+[
 [r['name'],r['bays'],r['tiers'],r['tray'],n(r['area']),r['days'],n(r['kg'],3),n(r['kcal'],0),n(r['o'],3),n(r['led'],1)] for r in crops]+[['Total','65','2–3','1,360','1,077.12','Varies','12.256','20,552','19.242','4,597.5']],65,23)
columns([('Size the pantry for uneven harvests','Start every lot before crew arrival. Full-lots.csv staggers starts and harvests across each crop cycle. Retain shelf-stable staples between harvests. Reject any credit for failed lots or missing seed stock.'),
 ('Use ingredient equivalents','Per seat per day, plan 80 g flour, 102 g dry soybeans, 510 g potatoes, 283 g raw turnip greens, 150 g tomatoes, 109 g dry-roasted peanuts and 312 g milled rice. Cook and process appropriately. These amounts size production.'),
 ('A higher yield does not settle the diet','Calories, total protein and essential amino acid quantities pass the arithmetic screen. Verify digestibility, safe preparation, potassium, manganese, food allergies and menu acceptance. [2, 7, 8, 17]')],
 [('Recheck the flight constraints','At 3,041 kcal the menu has 28.8 mg iron. Even the lowest mix meeting protein, fat, carbohydrate and fiber floors has 9.20 mg. Review the 8 mg ceiling and its exception [2] before changing the crops.'),
 ('Keep laboratory and food paths separate','Seal and label crop lots. PK-01 inspects them before release to U-B4. Keep U-A5 research materials and M-B8 air, drains and rejected products separate. No mushroom calories, pharmaceuticals or vitamin credit. [15, 20]'),
 ('Recover before expanding production','The crop model gives 19.24 kg O₂/day before waste treatment. The farm needs 24.02 kg CO₂/day. Recycling residue supplies much of that carbon and consumes oxygen. See F-806.')],834,22)
c.showPage()
title(6,'F-805','Routine food cargo falls by 99.2%','Resupply   /   mixed crew')
tiles([('1,835.61 kg','ALL FOOD SHIPPED PER YEAR','Same 18,210 kcal/day and fortification'),('15.53 kg','ROUTINE DIETARY CARGO','Six-person sensitivity 14.85–16.20 kg/y'),('598.38 kg','INITIAL FOOD STOCK','120 days, before separate reserve'),('149.60 kg','EMERGENCY FOOD EXAMPLE','30 days, shorter than crop restart')])
heading(80,1150,'Annual dietary supply for three of each reference adult')
table(80,1099,[490,301,363],[['Item','Packed kg/y','Basis'],['Iodized salt','10.027','3.8 g/person/day'],['Choline compound','1.323','41.1% proxy'],['Calcium compound','1.528','40% proxy'],['D, B12 and trace items','0.009','Active equivalents'],['Premix carrier','2.639','1 g/person/day'],['Total','15.526','83% contents']],68,23)
cards([('Use the same diet on both sides','Dry food = Σ[g/day × (1 − water fraction)] × 6 × 365 ÷ 1,000 ÷ 0.83 = 1,820.08 kg/year. Both cases carry 15.53 kg of dietary supplies. The 99.2% saving applies only to that combined food account.'),
 ('Plan for complete crop loss','A 110-day peanut restart exceeds the example reserve. Before reducing stocks, demonstrate recovery through a failed season and the longest gap between deliveries.')],80,571,1137,24,22)
heading(1320,1150,'Lunar surface freight for the 15.53 kg allowance')
table(1320,1099,[355,449,361],[['Vehicle case','Low–high $/kg','Central $M/y']]+[[k,n(a,0)+'–'+n(b,0),n(v*budget['range'][1]/1e6,3)]for k,a,v,b in budget['price']],72,24)
cards([('Separate carbon from dietary supplies','At 96% crop return plus 90% solids recovery, supply another 289.62 kg CO₂/year. Raising crop return to 99% cuts this to 100.04 kg/year, with a larger oxygen requirement. Verify local sourcing before reducing cargo.'),
 ('Cost boundary','Use section 28 of the team study for the landed price assumptions. Multiply packed mass by the applicable rate. Freight.csv compares each price, startup stock and gas case. No launch commitment, dedicated flight or gas container is included.'),
 ('Check the other supply lines','The estimates omit seeds, maintenance, leakage, water, fertilizer and processing. Meter residue losses and trace-element recovery separately. Confirm premix potency and shelf life before using a packaged mass estimate. [2, 17, 19, 22, 23]')],1320,744,1150,28,22)
c.showPage()
title(7,'F-806','Appendix A   /   Carbon and crew oxygen','Steady daily balance')
table(80,1470,[675,312,288,291,290,289,276],[['Carbon return assumption','CO₂ back kg/d','CO₂ gap kg/d','CO₂ gap kg/y','Net O₂¹ kg/d','Crew O₂¹','Crew O₂²']]+[
 [label,n(t['r']*budget['recycle'][i][0]+(.32347458 if i%4 else 0),3),n(budget['recycle'][i][6],3),n(budget['recycle'][i][7],1),n(budget['recycle'][i][3],3),n(budget['recycle'][i][4],1)+'%',n(budget['recycle'][i+1][4],1)+'%']for label,i in [('95% crop residues',0),('95% + separate solids recovery',2),('96% + separate solids recovery',14),('99% + separate solids recovery',6),('100% + separate solids, limiting case',10)]],68,23)
word(85,1014,'¹ Crop factors [4].   ² Historical O₂/CO₂ ratio [5].   Both assume the CO₂ gap is supplied, subtract oxidation and cap credit at 4.92 kg O₂/day. No safety credit.',22,'b',red,2400)
columns([('Start with the crew','Six × 0.82 = 4.92 kg O₂/day. Six × 1.04 = 6.24 kg CO₂/day. The required quotient is (4.92 / 6.24) × 44/32 = 1.084 mol/mol. The older chamber ratio gives 6.24 × 540/739 = 4.56 kg O₂/day. [1, 5]'),
 ('Estimate net crop exchange','Wheat, soy, potato and tomato use CO₂ from Table 1 divided by 20 m² and operating days, then multiplied by active m² and 0.80. For greens, peanut and rice use dry biomass × carbon fraction × 44/12. O₂ = fixed CO₂ × crop factor × 32/44. The sum is 19.242 kg/day. [3, 4]'),
 ('Avoid double counting carbon','Approximate food carbon using consumed dry mass / total dry mass for each crop. The 24.022 kg/day CO₂ uptake divides into 6.710 in meals and 17.313 outside the menu. After stocking the pantry, return unused harvest once with residues. Check tissue carbon by assay.'),
 ('Close the waste side','At 96%, 17.313 × 0.96 ≈ 16.620 kg CO₂/day. At unit quotient, 16.620 × 32/44 = 12.088 kg O₂/day. Add 65.88 × 4.57 / 1,000 = 0.301 kg O₂ for nitrogen and 8.52 × 3.85 / 1,000 = 0.0328 kg for organic matter. [6, 17]')],
 [('Compare demand with supply','19.242 − 12.088 − 0.334 − 0.235 = 6.585 kg O₂/day after treatment. Control the 1.665 kg surplus. The historical estimate starts at 17.554 and leaves 4.897 kg/day. CO₂ needed = 24.022 − 16.620 − 6.240 − 0.045 − 0.323 ≈ 0.793 kg/day.'),
 ('Test separate solids recovery','For solids return, 0.234 kg dry solids × 0.4189 C × 0.90 × 44/12 = 0.323 kg CO₂/day. Subtract another 0.235 kg O₂/day. This assumes a validated return stream, independent of urine and plant residues. [14]'),
 ('Test the adverse case','At 96% plus solids, use the historical ratio and 1.10 mol O₂ per mole of CO₂ returned from crop residues. The deficit is 1.232 kg O₂/day before leaks, EVA or fungal demand. Lights, harvests and failures vary over time. No daily mean proves safe cabin conditions.'),
 ('Keep both ECLSS functions','With zero biology and 15% margin, support 5.658 kg O₂ and remove 7.176 kg CO₂ per day for the crew. Keep 16.974 kg usable oxygen for 72 hours plus separately verified losses, mixing and contaminant control. [18, 21]')],950,22)
c.showPage()
title(8,'F-807','Appendix B   /   Sizing and validation','Calculation record')
table(80,1472,[345,281,202,244,233,261,239,299,309],[['Crop','g dry/m²/d¹','HI','Milling','DLI','Light hours','O₂ factor','kg CO₂/d','Cond. L/d']]+[
 [r['name'],n(r['dryRate'],3),n(r['hi'],3),n(r['mill']),n(r['light'],1),r['hours'],n(r['opf']),n(r['c'],3),n(r['water'],0)]for r in crops],50,21)
word(83,1030,'¹ Before handling and the 20% yield discount. HI = dry edible share before milling. DLI = mol/m²/day. References keyed to Evidence-11.csv. All daily outputs are estimates.',21,'r',gray,2410)
columns([('Convert trays to usable food','Dry yield × milling / (1 − water fraction) gives product g/m²/day. Each tray contributes 1.10 × 0.72 = 0.792 m². Divide daily grams for six by (product yield × 0.792 × 0.80 × 0.90) and round up. Add enough trays for the loss of the largest bay of each crop. See F-808.'),
 ('Example for peanuts','350 g/m² ÷ 110 days = 3.182 g/m²/day. Divide by 0.9819 to compare with roasted kernels. 654 ÷ (3.24047 × 0.792 × 0.8 × 0.9) rounds up to 354 trays. Use 19 bays with 374 active trays. Even after losing 20, 354 remain. [7, 9, 10]'),
 ('Carry the uncertain transfers','Assume 60 g fresh turnip greens/m²/day, using lettuce HI, 0.40 carbon fraction and 1.08 O₂ factor. Peanut HI uses soy as an analogue. For short rice, use the grain rate of a different cultivar. The 76-day cycle is a separate input. [3, 8–13]'),
 ('Check power and water','PPFD = DLI × 10⁶ / lit seconds. LED kWh = DLI × area / (3.6 × 2.5 × 0.80). Add 660 × 0.037 × 24 = 586.08 kWh/day. Condensate uses paired chamber totals or 94,700 L / 481 kg dry mass for peanuts and rice. No potable credit. [3, 5, 16, 18]')],
 [('Verify each nutrient','Sum grams × USDA value per 100 g / 100. Vary milled rice by (reference kcal − 3,035) / 3.65 g. Combine methionine with cystine and phenylalanine with tyrosine. Multiply by three of each adult for the mixed crew. Full-nutrition.csv lists all 42 screens. [2, 7, 8]'),
 ('Estimate packed supplies','For each daily mg gap sum three male and three female values, multiply by 365, divide by 10⁶, active fraction and 0.83. Use 10⁹ for µg. Calcium target is the higher of 1,000 mg or phosphorus / 1.5. Check chloride, iodine, iron and interactions separately.'),
 ('Price a partial rack package','Price profile at $0.45/in, cuts at $3 each, pump at $51.02 plus 5% spares, lamps at $266.67 per 160 W equivalent. Per rack, allow 8 h at $31.87 and 4 h trade review at $46.08. Materials $1.269M, student prep $1.390M, paid $1.559M. See cost exclusions. [18]'),
 ('Require measurements','Before reducing cargo, verify each crop for two harvests, log startup, seed retention and culls, reconcile carbon and oxygen together, and test one-bay and whole-farm outages. Keep complete reserve food through the longest credible restart.')],963,21)
c.showPage()
title(9,'F-808','One bay offline and the pantry between harvests','Outage and storage checks')
table(80,1470,[352,206,232,250,258,271,286,297,261],[['Ingredient','Cycle d','Menu kg/d','Trays needed','Planted','After loss','Lot kg','Stock¹ kg','Case¹']]+[
 [name,d,n(g,3),a,b,left,n(kg,3),n(stock,3),code] for name,d,g,kg,a,b,left,_,stock,code in outage['timing']],55,22)
word(82,984,'¹ Largest timing deficit in the worst one-bay outage for that ingredient. Each row tests its own outage. Values exclude spoilage, quarantine, processing delays and emergency reserves.',21,'b',gray,2426)
columns([('Distribute extra trays across the farm','If N trays meet an ingredient target and B bays share production, plant N + ceil[N / (B − 1)] trays. Distribute them evenly and remove the busiest bay. All seven crops still meet their average targets. 1,360 of 1,490 slots are planted. F-E14 remains an empty three-tier bay.'),
('Separate daily meals from batch harvest','Average yield over a cycle can hide gaps between lots. For each ingredient, sum daily menu demand less usable harvest over every contiguous interval in a repeating cycle. Hold the largest positive deficit. Count each harvest before service on its scheduled day.'),
('Check the cost of the margin','The minimum 1,218 trays supply 18,261 kcal/day using 4,674 kWh/day. Another 142 trays add 2,291 kcal/day for 510 kWh/day. The protected plan peaks at 225.6 kW. Cooling, treatment and kitchen power remain open.')],
[('Choose a carbon-return case','At 90% solids return, 96% is the highest whole percentage of crop return that keeps the historical oxygen estimate at or above 99% in all 66 single-bay tests. Its lowest result is 99.03%. This narrow margin is a test target. No recovery efficiency is measured.'),
('Bound the carbon supply','If no extra CO₂ is available, reduce crop growth until fixation equals crew CO₂, treatment returns and recycled residues. Replace missing ingredients from stores. The reference case falls to 16,711 kcal/day. Storing all surplus instead of returning it raises the full-output CO₂ gap to 1.682 kg/day.'),
('Test larger losses separately','Removing all west crops leaves 13,481 kcal/day. Losing the east farm leaves 13,908 and losing core crops leaves 13,716. Keep independent food and ECLSS through shared failures. See Bay-outages.csv, Farm-sensitivity.csv and Harvest-buffer.csv.')],908,22)
c.showPage()
title(10,'F-809','Sources and design assumptions','Evidence register')
from reportlab.pdfbase.pdfmetrics import stringWidth
items=source('Evidence-11')
for k,(ident,ref,use,url) in enumerate(items):
    side=k//12
    x=80+1230*side
    y=1446-(k%12)*102
    word(x,y,ident.zfill(2),21,'m',teal)
    word(x+64,y,ref,23,'b',blue,1105)
    if url.startswith('https://'):
        c.linkURL(url,(x+60,y-5,x+1170,y+27),relative=0,thickness=0)
    para(x+64,y-29,1100,use,19,gray,h=23)
word(80,195,'Select a blue reference for its online source. Items 17 and 18 refer to the project files. Full paths and URLs are in Evidence-11.csv.',20,'b',teal,2430)
c.showPage()
c.save()
