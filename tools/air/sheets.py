"""ZR7 P07 plates. ARCH D titles from F-800. Coordinates in metres."""
import csv,sys,json
from pathlib import Path
D=Path('primary-habitat/air')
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
from systems import *
bays=R["bays"];tunnels=R["tunnels"];exits=R["exits"]
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
logos=[ImageReader(Image.open('website/'+n+'.webp').convert('RGBA')) for n in ('astro-usa','search')]
W,H=2592,1728
ink='#142f49';teal='#006b62';blue='#225788';gold='#95631d';red='#a33e2e';gray='#48627a'
line='#b2c8d5';ice='#eff5f8';mint='#d4ede5';sand='#fbefcc';tint='#dcebf6';pink='#fbe7df';white='#ffffff'
stem='ASTRO-USA_Air14'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Air and ventilation   /   14')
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
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     ZUCROW HABITAT     /     ENGINEERING REVIEW',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646 ,'14'+'     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P07'+'      /      29 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / '+'07',33,'m',ink,220,'r')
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
        self.m.add_text('ASTRO-USA | '+self.code+' | P07'+' | METRES | STUDY ONLY - NO BUILD OR OCCUPANCY RELEASE',height=16/self.k,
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
cover=load("cover13")[1]
colors={'C':('Core',blue,tint),'W':('West',teal,mint),'E':('East','#16609a','#c6e4fd'),'S':('South',gold,sand),'N':('Rover',red,pink)}
def heading(x,y,s):word(x,y,s,34,'h',teal)
def north(x,y):
    path([(x,y),(x,y+76)],ink,3)
    path([(x-12,y+38),(x,y+82),(x+12,y+38),(x,y+46)],ink,2,ink,close=True)
    word(x,y+95,'N',23,'b',ink,None,'c')
def stat(x,y,key,value,k=ink,w=430):
    word(x,y,key.upper(),20,'m',gray,w)
    word(x,y-65,value,53,'h',k,w)
def arrow(pts,col=teal,size=14,width=4):
    path(pts,col,width)
    x,y=pts[-1];u,v=pts[-2];dx=x-u;dy=y-v;d=math.hypot(dx,dy)
    dx*=size/d;dy*=size/d
    path([(x,y),(x-dx+dy*.48,y-dy-dx*.48),(x-dx-dy*.48,y-dy+dx*.48)],col,1,col,close=True)
def num(x,n=3):return f'{x:,.{n}f}'.replace('-','−')
# M-1401. Use the same time series as the model, including negative production.
title(1,'M-1401','How much crew oxygen can the farm supply?','Air balance')
for j,(k,v,col) in enumerate([('Plant share • 90 days','99.55%',teal),('Same 15 minutes','78.91%',blue),('Additional oxygen','2.01 kg',red),('Additional carbon dioxide','71.51 kg',gold),('Peak oxygen shortfall','0.322 kg/h',ink)]):
    stat(80+j*490,1465,k,v,col,457)
heading(80,1310,'Daily oxygen coverage   /   1,360 active trays')
r=interactive[1];q=r['daily']
rect(80,873,1390,390,ice)
X=lambda i:200+(i-1)*1220/89
Y=lambda v:922+266*(v-98.9)/1.7
for i in [99,99.25,99.5,99.75,100,100.25,100.5]:
    y=Y(i);path([(200,y),(1420,y)],gold if i==99 else line,2,dash=[8,5] if i==99 else None)
    word(178,y-7,num(i,2)+'%',20,'m',gold if i==99 else gray,98,'r')
for i in [1,15,30,45,60,75,90]:
    word(X(i),901,str(i),20,'m',gray,None,'c')
path([(X(i+1),Y(a))for i,a in enumerate(q)],teal,4)
word(200,1220,'MISSION DAY    /    STAGGERED HARVEST AND EXERCISE',19,'m',gray)
word(1420,1220,'99% GOAL   – – –',18,'m',gold,340,'r')
heading(80,806,'What changes the result?')
rows=[['90-day estimate','Mean O₂','Worst day','O₂ swing, kg','CO₂ swing, kg','O₂ gap, kg']]
for j in [0,1,2,3,4,5,6,9,11]:
    l=interactive[j];v=l['rows'][2]
    rows.append([l['name'],num(v['O2pct'],2)+'%',num(v['minDayPct'],2)+'%',*[num(v[k],2)for k in ('O2swing','CO2swing','O2add')]])
table(80,770,[352,170,185,230,235,218],rows,54,21)
cards([
 ('The goal depends on gas recovery','Six people consume 4.920 kg O₂/day. Crops provide a modeled 17.554 kg/day before a 12.657 kg/day process debit. Net production covers 99.55% only with ideal delivery. A 1% loss on gross supply cuts coverage to 95.98%.'),
 ('Harvest and lighting assumptions','The P07 calendar sets age, harvest phase, lit hours and bay count. A trial age curve and 10% respiration allowance vary the Stage 13 uniform crop estimate. These are sensitivity tests. Validate uptake and release across each crop cycle. [04, 05]'),
 ('Storage shifts supply in time','The base case requires 1.77 kg O₂ and 2.36 kg CO₂ of working swing with constant average makeup. Starting contents are 0.62 and 1.53 kg respectively. Keep additional usable emergency stock separate. Leakage is excluded here.'),
 ('CO₂ still needs a source','The model offsets all exhaled CO₂ by mass yet needs an additional 0.795 kg/day for the crops. Only 83.57% of the crew load overlaps directly. Gas quality, return efficiency and separation capacity remain open.'),
 ('One six-hour lighting loss','An outage on day one from noon to 18:00 with processing unchanged makes the farm and process combination a net oxygen sink that day. The 90-day O₂ swing rises to 6.35 kg. Recovery after prolonged crop damage is outside this run.'),
 ('Limits on the comparison','Wing isolation holds the associated processing estimate constant. This needs stored feed. Independent air assumes both plants and waste oxidation are isolated. Current results cannot establish autonomous or occupied operation.')
],1530,1310,968,31,22)
c.showPage()
# M-1402
title(2,'M-1402','Structural envelope and breathing atmospheres','Pressure and gas')
heading(80,1452,'Inventory at uniform pressure   /   13,398 m³ estimated free volume')
rows=[['Case','Total kPa abs','Dry O₂','Cabin O₂ kPa','N₂ kPa','Inspired O₂ mmHg','O₂ kg','N₂ kg','Use']]
for v in atm:
    rows.append([v['name'],num(v['P'],3),num(100*v['f'],2)+'%',num(v['ppO2'],3),num(v['ppN2'],3),num(v['inspired'],1),num(v['O2'],1),num(v['N2'],1),v['basis']])
table(80,1407,[272,260,200,262,215,340,242,257,385],rows,62,23)
para(82,921,2420,'At 22 °C and 50% RH the example contains 1.321 kPa of water vapor and 0.267 kPa of CO₂. The remaining dry gas is modeled as oxygen and nitrogen. Inspired O₂ uses the dry fraction times total pressure in mmHg less 47 mmHg. [01, 09]',23)
heading(80,790,'Leakage and airlock losses   /   lunar A')
rows=[['Volume lost/day','Recovery','Cycles/day','O₂ kg/day','N₂ kg/day']]
for pct,rc,e in [(.01,95,1),(.1,95,0),(.1,0,1),(.1,95,1),(.1,99,2),(.5,95,1)]:
    a=pick('Lunar A',pct,rc,e)
    rows.append([num(pct,2)+'%',str(rc)+'%',e,num(a[10]),num(a[11])])
table(80,749,[245,185,195,202,205],rows,53,21)
para(82,339,1040,'Lost volume equals the leak fraction times free volume plus 20.09 m³ per outer lock cycle times the unrecovered fraction. The 0.10% and 95% single-cycle case loses 317.32 kg O₂ and 535.31 kg N₂ in 90 days. Add purges, sampling and residuals separately.',22)
cards([
 ('The 0.5–2.0 atm range belongs to the shell','At zero outside pressure, 0.5, 1 and 2 atm inside impose +50.66, +101.33 and +202.65 kPa. At standard Earth pressure the lower case acts inward at −50.66 kPa. The analog remains at local ambient pressure. See Stage 13 for hatch and shell loads.'),
 ('Two lunar candidates remain open','At 8.2 psia with 34% O₂ and 10.2 psia with 26.5% O₂, inspired values are below the 145–155 mmHg normoxia target and near the monitored 127 mmHg mild hypoxia limit. Require medical review, mitigation, exposure limits, monitoring and suit transition analysis. [01, 02]'),
 ('Ignition and pressure boundaries','Review flammability in each actual mixture at pressure, oxygen compatibility, clean service, detection, smoke isolation and rescue. Qualify shell and partition loads, pressure relief and external collapse independently. NASA’s indefinite exposure pressure comparator excludes 2 atm. [01, 03]')
],1190,790,1300,29,22)
c.showPage()
# M-1403
title(3,'M-1403','Two air paths for each bay and the hub','Mechanical plan',325)
P=Plate('M-1403',325);P.origin(792,911)
for name,j in [('AIR-A',5),('AIR-B',1),('ROOT-A',5),('ROOT-B',1),('ACCESS',3),('STACKS',6),('CREST',30)]:P.d.layers.add(name,color=j)
P.box(-74,-73,148,132,'PAD',gray,ice)
for j,ring in enumerate(cover['rim']):P.poly(ring,'CREST','#b48656',ice if j else '#fff7e8',True,weight=1.7)
for x,y,X,Y in R['links']:P.poly([(x,y),(X,Y)],'SPINE','#91a3b1',weight=1.6)
for t0 in tunnels:P.poly([t0['a'],t0['b']],'AXIS',gold,weight=7)
for b in bays:
    x,y=b['mid'];z=b['z'];w,d=(8.5,4.3)if z in 'WE' else (4.3,8.5)
    P.box(x-w/2,y-d/2,w,d,'BAY',gray,colors[z][2])
    if z!='C':P.tx(x,y,b['tag'][2:],13,ink,3.9)
    else:
        P.m.add_text(b['tag'],height=.94,dxfattribs={'layer':'NOTE','rotation':90}).set_placement((x,y),align=Align.MIDDLE_CENTER)
        word(*P.xy(x+.45,y),b['tag'],12,'b',ink,6.9*P.k,'c',90)
P.box(-2.15,-2.15,4.3,4.3,'BAY',ink,white);P.tx(0,0,'H',15)
P.box(-2,38.75,4,5.49,'BAY',gray,sand);P.tx(0,41.5,'AL',14)
P.box(-1.35,44.24,2.7,3.6,'PORT',gold,sand);P.box(-1.55,48,3.1,5,'BAY',gray,tint)
for a,b in walks:P.poly([a,b],'ACCESS','#8b907b',dash=[4,4],weight=2)
for k,a,b,x,y,*_ in edges:
    i=k[-1];col=blue if i=='A'else red
    P.poly([(a,b),(x,y)],'AIR-'+i,col,dash=None if i=='A'else [9,4],weight=3.6)
for k,(x,y)in roots.items():
    i=k[-1];col=blue if i=='A'else red
    P.circ(x,y,.91,'ROOT-'+i,col,col)
    dx=-2.65 if x<0 else 2.65
    if k[0]=='C':P.tx(x-2.4,y+1.65,k,12,col)
    elif k[0]=='S':P.tx(x+dx,y,k,15,col)
    else:P.tx(x,y+(2.5 if y>0 else -2.5),k,15,col)
for k,x,y,h,*_ in stacks:
    P.box(x-.68,y-.68,1.36,1.36,'STACKS',ink,gold if k[0]=='S'else white)
    if k=='SG':
        P.tx(x,y-2.35,k,10,ink)
    else:P.tx(x+(2.4 if x>=0 else -2.4),y+(1.8 if y>0 else -1.8),k,13,ink)
for k,(x,y,*_)in exits.items():P.circ(x,y,.65,'EXITS',teal,mint)
P.tx(-50,44,'W   /   22',23,teal);P.tx(50,44,'E   /   22',23,blue);P.tx(0,-69.6,'S   /   22',22,gold)
P.tx(0,56.5,'ROVER',18,gray)
P.dim(-74,74,59,65,False,0);P.dim(-73,59,-74,-79,True,0)
north(1406,1285)
heading(1520,1458,'P07 gallery reservations')
for i,(col,label)in enumerate([(blue,'A   /   solid supply and return pair'),(red,'B   /   dashed alternate pair'),(gold,'Transfer tunnel with isolated local air')]):
    yy=1395-52*i;path([(1525,yy),(1625,yy)],col,5,dash=[10,5]if i==1 else None);word(1650,yy-8,label,24,'b',col)
table(1520,1225,[213,190,195,180,226],[['Area','Loop A','Loop B','m³/h¹','Pair ID²']]+[[n,z+'A',z+'B',served[z+'A'],'2 × 450 mm']for n,z in [('Core','C'),('West','W'),('East','E'),('South','S')]],58,21)
para(1522,891,976,'¹ Each full-capacity loop.   ² Largest header allowance. Dots indicate origins. Hollow squares mark intake or discharge risers. SG is the soil vent. The tan line is the deep cover crest boundary.',21)
cards([
 ('Paths and boundaries','Each route uses an opposite end of the room. The two trees share no modeled gallery nodes. Core A begins beside ECL-01 and B beside C-A6. Farms have local air trains. Reserve isolated packages at both ends of each tunnel, lock volume and sleeve.'),
 ('Prevent cross-contamination','Keep raw returns inside each service zone. Labs, hygiene, waste and food handling need local barriers and source capture. Allow only verified clean gas exchange through isolated transfer equipment.'),
 ('Limits of the plan','Lines reserve service corridors. Penetrations need separate design. Confirm headroom, insulated dimensions, isolation dampers, fire and smoke barriers, structure, maintenance reach and independent power. See Paths.csv for all 166 runs.')
],1520,722,987,33,22)
P.finish((-73,-78))
# M-1404, local service cuts, not a terrain cross-section.
title(4,'M-1404','Earth risers and gallery clearances','Local sections',30)
P=Plate('M-1404',30);P.origin(183,327)
for k,n in [('INTAKE',5),('EXHAUST',1),('SOILGAS',30),('DEPTH-12',2),('DEPTH-36',3)]:P.d.layers.add(k,color=n)
P.poly([(-.7,0),(12.8,0)],'AXIS',ink)
P.poly([(-.7,-.16),(12.75,-.16)],'SOILGAS',gold,weight=5)
P.poly([(-.5,-.43),(11.45,-.43),(11.45,0)],'SOILGAS',gold,weight=3,dash=[9,4])
P.tx(4.6,-.84,'SEALED BARRIER  /  SUBGRADE COLLECTION',19,gold)
for x,k,col,height,t0 in [(1.75,'INTAKE',blue,9.0,'AIR IN'),(7.6,'EXHAUST',red,10.5,'AIR OUT'),(11.45,'SOILGAS',gold,10.5,'SOIL GAS')]:
    z0=4.5 if k!='SOILGAS'else 0
    if z0:
        P.circ(x,2.75,2.04,'SHELL',gray,ice)
        P.circ(x,2.75,1.78,'FREE',gray,white)
        P.poly([(x-1.29,1.5308),(x+1.29,1.5308)],'WALL',ink)
        P.box(x-.60,1.5308,1.2,2.1,'CLEAR',teal,mint,[6,4])
        P.tx(x,2.63,'CLEAR',18,teal,1.0)
        for d in [-.39,.39]:P.circ(x+d,4.02,.225,'SERVICE',col,tint if col==blue else pink)
        P.tx(x,.28,'GALLERY',19,gray)
    P.box(x-.275,z0,.55,height-z0,k,col,ice)
    P.box(x-.47,height+.07,.94,.18,k,col,col)
    P.tx(x,height+.68,t0,22,col)
    P.tx(x+.98,height-.28,'+'+num(height,2),19,col)
    if k=='INTAKE':arrow([P.xy(x-.88,height),P.xy(x,height),P.xy(x,height-.87)],col,11,3)
    else:arrow([P.xy(x,height-.87),P.xy(x,height),P.xy(x-.88,height)],col,11,3)
for h,lay,fc,label in [(6.09,'PROFILE',gray,'+6.090   HUB ROOF DATUM'),(6.3948,'DEPTH-12',gold,'+6.395   12 IN'),(7.0044,'DEPTH-36',teal,'+7.004   3 FT')]:
    P.poly([(-.65,h),(12.7,h)],lay,fc,dash=[9,5] if h!=7.0044 else None,weight=2.5)
    P.tx(4.66,h+.14,label,17,fc,3.8)
P.dim(0,9.0,1.475,-.88,True);P.dim(7.0044,10.50,11.72,13.06,True,3)
P.dim(1.15,2.35,1.5308,.96)
P.tx(5.1,11.83,'INDEPENDENT LOCAL CUTS    /    HORIZONTAL SPACING SCHEMATIC',21,gray,9.2)
heading(1515,1450,'Cowl positions   /   hub datum')
table(1515,1405,[134,186,195,219,245],[['Tag','X, m','Y, m','Open Z, m','Above 3 ft, m']]+[[a,num(x,2),num(y,2),num(z,2),num(h,3)]for a,x,y,z,_,_,h,_ in stacks],54,21)
cards([
 ('Access under either mound','Reserve 1.20 m strips at X = −9.45, +9.45 and +1.20 m. Both edges and centerline lie on both modeled crests at 0.1 m sample spacing. Engineer protected access to the crest, platforms, anchorage, drainage and service removal space.'),
 ('Separate intakes from releases','The nearest modeled intake to discharge or soil vent is 37.34 m away in plan. This distance alone cannot rule out re-entry. Check wind, discharge momentum, process sources, the rover, rain, snow, dust, neighboring operations and emergency smoke. [11, 12]'),
 ('Earth soil gas','Keep the subgrade collection path independent of cabin ducts. Review a sealed barrier and penetrations, vent fan access, backflow and radon monitoring before and after cover placement. Close exterior air interfaces for off-world studies. [10]'),
 ('Duct coordination remains open','One ceiling pair is shown with 450 mm inside diameters and a 1.20 × 2.10 m clear route. Coordinate outer insulation, old service trays, lights, hatch travel, supports, dampers and all pressure seals. Risers show reserved space only.')
],1515,1014,996,33,21)
P.finish((0,-1.32))
# M-1405
title(5,'M-1405','Room ventilation and farm humidity','Equipment loads')
heading(80,1460,'Maximum one-hour CO₂   /   mmHg')
rows=[['Room','m³/h','One path','Pair peak','Half flow','No flow¹']]
for i in (0,4,8,12,16):rows.append([mix[i][0],mix[i][3],*[num(r[6],2)for r in mix[i:i+4]]])
table(80,1415,[218,155,197,205,180,186],rows,58,21)
para(80,1020,1130,'¹ One day with no flow starting at 2 mmHg. Other cases have a fixed 2 mmHg inlet and periodic daily use. Every no-flow case exceeds the NASA 3 mmHg one-hour comparison. Verify local air velocity, breathing pockets and filter bypass independently. [01, 04]',22)
heading(80,812,'Zucrow outdoor air   /   420 ppm inlet')
table(80,765,[255,225,202,222,237],[['L/s per person','Total m³/h','Core ACH','Max h ppm','Max h mmHg']]+[[a[1],a[2],num(a[4]),num(a[8],0),num(a[7])]for a in air[::2]],58,21)
para(80,488,1135,'Outdoor air serves the modeled mixed core with six people on staggered shifts. Review wet services, battery rooms, occupancy, local source capture and applicable ventilation requirements. The estimates omit short circuits and contaminated air re-entry. [11, 12]',22)
note(80,327,1138,'Trace cleanup','At 100 m³/h in a cabin with 50% removal, the clean flow equivalent is 50 m³/h and decay half-time is 62.3 min. A 1 mg/h source tends to 0.020 mg/m³. Test actual compounds, aerosols, filter life and exposure duration. [08]',s=21)
heading(1295,1460,'Local drying   /   duty load')
table(1295,1415,[166,230,204,207,217,200],[['Zone','kg/day','Peak kg/h','Peak kW','Flow m³/h','Rise min²']]+[[r['zone'],num(r['kgDay'],1),num(r['peakKgH'],2),num(r['maxLatentKW'],2),num(r['effectiveM3H'],0),num(r['minutesTo60'],1)]for r in wet],58,21)
para(1297,1080,1199,'² Time to rise from 50 to 60% RH in air alone at 22 °C with no removal. Latent duty uses 2,450 kJ/kg. Airflow assumes extraction of 4 g/m³. These are sensitivity inputs. Local condensation, surfaces and plant feedback are omitted. [07, 09]',22)
heading(1295,893,'Coincident latent load   /   kW')
rect(1295,553,1213,294,ice)
X=lambda i:1390+i*11
Y=lambda v:609+v*1.72
for v in [0,30,60,90,120]:
    path([(1390,Y(v)),(2446,Y(v))],line,1)
    word(1377,Y(v)-6,str(v),18,'m',gray,75,'r')
for i in range(0,97,16):word(X(i),570,str(i//4)+' h',18,'m',gray,76,'c')
for k,col in [(0,teal),(1,blue),(2,gold),(3,ink)]:
    v=sum(wetprofiles[:k+1])*2450/3600
    pts=[(X(i+j),Y(a))for i,a in enumerate(v)for j in [0,1]]
    if k!=2:path(pts,col,3.8 if k==3 else 2.8)
for x,v,col in [(1295,'West',teal),(1515,'West + east',blue),(1855,'All farms + crew',ink)]:
    path([(x,510),(x+50,510)],col,4);word(x+65,502,v,20,'b',col)
note(1295,427,1197,'Carry 110.7 kW peak latent load into Stage 15','Separate local drying loops handle the vapor. At 98% capture, rolling six-hour totals are 349.55, 374.38 and 346.99 L for west, east and south. Retain Stage 12’s larger design basis and 550 L working receivers. Check actual headspace and failed drains. Add washing, outside air, other processes and sensible loads separately.',s=22)
c.showPage()
# M-1406
title(6,'M-1406','Independent air supply after a failure','Resilience')
heading(80,1455,'One protected power feed must carry six crew')
rows=[['Function','Per feed','One feed left','Crew +15%','Difference¹'],
 ['CO₂ removal','2 × 3.7','7.400 kg/d','7.176 kg/d','+0.224 kg/d'],['O₂ maximum','1 × 9.2','9.200 kg/d','5.658 kg/d','+3.542 kg/d'],['O₂ nominal','1 × 5.4','5.400 kg/d','5.658 kg/d','−0.258 kg/d'],['Old CO₂ split','1 surviving','3.700 kg/d','7.176 kg/d','−3.476 kg/d']]
table(80,1410,[306,207,226,214,220],rows,63,21)
para(82,1050,1150,'¹ Crew-only daily margin before leakage or cycling. Four scrubber units in two pairs replace the three-unit allowance. O₂ generation and CO₂ removal are benchmark capacities. Verify water supply, inlet concentration, bed cycling, disposal and sustained output. [04, 06]',22)
heading(80,848,'Three-day reserve   /   no plant credit')
rows=[['Case','Volume','O₂ kg','N₂ kg','CO₂ kg²','Feed L³']]
for r in reserves:
    if r[1]==.1 and r[0]in ('Standard air','Lunar A','Lunar B'):rows.append([r[0],r[2],*[num(n,2)for n in r[8:12]]])
table(80,802,[245,174,179,177,190,208],rows,56,22)
para(82,363,1164,'At 0.1% leakage per day, the whole volume includes one lock cycle per day at 95% recovery. The protected core assumes no cycles. ² Capacity in kg of CO₂ removed. ³ Alternative electrolysis water at 90% utilization. Protect 60.03 L for drinking and hygiene separately.',22)
cards([
 ('Separate two complete trains','Place core A and B in different service areas. Separate fans, gas sources, power, controls, detectors, sample pumps, disposal and heat rejection. Isolate the process return and crops together on loss of biological support. Confirm emergency access with a compartment blocked.'),
 ('The full volume consumes the generator margin','Lunar A at 0.1% leakage and one cycle requires 9.184 kg/day with the crew margin. Only 0.016 kg/day remains at the single-generator maximum. At 0.5% leakage the same configuration requires 22.30 kg/day. Verify usable independent reserves and a protected core.'),
 ('Check peaks as well as daily rates',f'With paired exercise at +15%, the largest transient excess over steady rated capacity is {co2pk:.3f} kg CO₂ and {o2pk:.3f} kg O₂ during the 72-hour study before losses. These are drawdown comparisons. Resolve the actual local concentrations and the response during switching.'),
 ('Pressure loss and fire','Do not count leaking wings as available refuge. Check inaccessible shutoffs, common penetrations and a lost egress direction. Prove independent ventilation for any trapped crew. Verify smoke and fire isolation without forcing a contaminated return through the other loop.'),
 ('Humidity, power and sensors','A standby dryer must have a separate drain, power and heat sink. Validate individual gas sensors against a separate local reference. The backup cannot receive a 72-hour rating from inventory alone. Stages 15 and 16 must resolve thermal loads and essential power.'),
 ('Single failures are still open','Failure-review.csv lists fourteen challenges. Equipment.csv contains 173 schedule rows. Ratings, usable storage, independent supply and exhaust, fault containment, medical suitability and qualification all require evidence.')
],1330,1450,1168,45,23)
c.showPage()
# M-1407
title(7,'M-1407','Basis, limitations and evidence requests','Verification')
heading(80,1455,'Reproduce the estimate')
cards([
 ('Daily and 15-minute mass balances','Each tray uses a normalized age a at mid-day. The assumed multiplier is 1 − 0.60 cos(πa). Spread 110% of net uptake over lit hours and release 10% in darkness. Convert net crop CO₂ with 540/739 by mass. Subtract the Stage 13 oxygen debit. Preserve the underlying process assumptions. [04, 05]'),
 ('Working inventory','Integrate each residual rate after subtracting its mean. The range of cumulative residual mass is the ideal usable swing. Size starting contents from the largest drawdown with the specified start phase. Rate capability, storage losses, residuals and independent emergency stock are additional requirements.'),
 ('Gases and occupied zones','Use pV = nRT at 295.15 K with estimated displaced volume. Sum each species over core, wings, tunnels and lock group. For an occupied well-mixed room, V dC/dt = G + Q(Cin − C). Integrate exactly at each fixed rate and average four successive quarter hours. Measure actual free volumes and local pockets.'),
 ('Fan estimates','Use the peak downstream sum, 5 m/s trial speed and the next 25 mm inside diameter. Straight friction uses f = 0.025 and density 1.19 kg/m³. Total allowances are 600 Pa for circulation and 450 Pa for drying at 60% efficiency. Recalculate by atmosphere and include actual fittings and dirty filters.'),
 ('Evidence before use','Record the crew and crop schedule, flow calibration, temperatures, vapor, trace species and all reservoir changes on a common clock. Validate gas separation and measured carbon return. Obtain independent medical, pressure vessel and fire reviews. Conduct unoccupied verification before any occupancy decision.')
],80,1372,1070,35,22)
heading(1220,1455,'Reference register   /   select a title to open')
for i,(ref,name,usage,url)in enumerate(sources):
    y=1406-i*94
    rect(1220,y-81,1290,92,ice if i%2==0 else white)
    word(1240,y-20,ref,20,'m',teal)
    word(1300,y-20,name,23,'b',blue,1152)
    c.linkURL(url,(1296,y-25,2498,y+4),relative=0,thickness=0)
    word(1300,y-56,usage,20,'r',gray,1183)
para(1220,244,1280,'Internal inputs    /    P07 geometry, Full-lots.csv, farm schedule and water estimates, Stage 13 carbon returns and Stage 10 backup allocations. See the package for sources and an empty evidence log.',19)
c.showPage();c.save()
