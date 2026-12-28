"""F-700 series. Same paper geometry as the I-500 review plates."""
import csv,sys,json
from pathlib import Path
D=Path('primary-habitat/farm')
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
stem='ASTRO-USA_Farm'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Hydroponics and six-person air   •   10')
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
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     FARM AND CREW AIR',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,'10'+'     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P04'+'      /      28 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
    word(1075,65,'1 : '+str(scale)+' at 100%   •   DXF in metres   •   Verify 4 in bar' if scale else 'Reference schedule   /   dimensions in metres unless noted',21,'r',gray)
    for i in range(4):rect(1912+72*i,83,72,16,ink if i%2==0 else white,ink)
    word(2056,114,'4 in',17,'m',gray,150,'c')
    word(2484,80,f'{j:02} / '+'08',33,'m',ink,220,'r')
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
        self.m.add_text('ASTRO-USA | '+self.code+' | P04'+' | METRES | STUDY ONLY - NO BUILD OR OCCUPANCY RELEASE',height=16/self.k,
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
title(1,'F-700','T10   /   Three-tier nutrient film tower','Elevation + plan',5)
a=Plate('F-700',5);a.origin(560,310)
for sign in (-1,1):a.box(sign*.5673-.0127,0,.0254,1.9,'RACK',gray,ice)
for z in [.155,.78,1.31,1.84]:a.box(-.5546,z-.0127,1.1092,.0254,'POWER',gray,ice)
a.box(-.545,0,1.09,.12,'CASE',teal,mint);a.tx(0,.06,'SECONDARY PAN',18,teal)
a.box(-.48,.178,.96,.17,'CASE',blue,tint);a.tx(.13,.26,'30 L LOOP',20,blue)
a.box(-.237,.189,.194,.142,'POWER',ink,ink);a.tx(-.14,.26,'I/O',21,white)
for x,m,col,fill in [(-.532,.024,teal,mint),(.531,.036,gold,sand)]:a.box(x-m/2,.353,m,1.142,'RISER',col,fill)
for i in range(3):
    z=.413+.530*i
    a.poly([(-.5,z-.0225),(.5,z-.0375),(.5,z+.0265),(-.5,z+.0415)],'RACK',teal,mint,True)
    a.tx(0,z,'CHANNEL PAIR   /   0'+str(i+1),16,teal)
    a.box(-.508,z+.384,1.016,.032,'POWER',gold,sand)
    a.tx(0,z+.196,'TIER   '+str(i+1),20,gray)
a.dim(-.58,.58,0,-.11,dec=3);a.dim(0,1.90,-.58,-.736,True,3)
a.dim(.413,.943,.58,.706,True,3);a.dim(.943,1.473,.58,.706,True,3)
a.box(1.09,.15,1.16,.40,'BAY',ink,ice)
for k in (-1,1):
    y=.35+k*.08
    a.box(1.17,y-.048,1,.096,'RACK',teal,mint)
    for i in range(5):a.circ(1.27+i*.2,y,.025,'PORT',teal,white)
a.dim(1.17,2.17,.55,.68,dec=3);a.dim(.15,.55,2.25,2.38,True,3)
a.tx(1.67,.03,'PLAN   /   10 SITES PER TIER',19)
a.tx(1.67,.81,'0.200 PITCH   /   Ø0.050 OPENING',18,teal)
a.tx(1.67,1.99,'T10   /   DESIGN DIMENSIONS',22,teal)
for j,(name,val) in enumerate([('Frame profile','25.4 mm'),('Channel pairs','3 × 2'),('Fall per metre','15 mm'),('Plant holders','30'),('Projected area','0.96 m²'),('Nominal charge','30 L'),('Target flow','6 L/min')]):
    y=1.85-j*.115
    a.box(1.09,y-.053,1.16,.106,'NOTE',line,ice if j%2==0 else white)
    a.tx(1.43,y,name,20,ink,.6)
    a.tx(2.02,y,val,20,teal,.39)
cards([('Choose a tower for the trial','T10 has a 1.160 × 0.400 m base and a 1.900 m frame. Use the standalone STEP for component envelopes. The site assembly uses simpler blocks. Heights reference the bottom of the frame.'),
('Separate the loops','One pump serves six channels. Teal supply enters at the high end and orange return drains to the same tank. A 1.5% fall gives 15 mm over a nominal metre. Determine fitting losses and actual film distribution on a bench.'),
('Check the light and crop fit','Each tier has a 1.016 × 0.130 × 0.032 m lamp allowance. The 0.530 m pitch leaves about 0.34 m from the high edge of each lid to its lamp. Screen short crops only. Adjust the holder count after spacing trials.'),
('Review the joints','The STEP omits fasteners, fine hose joints, cable routing and restraints. Rail dimensions describe envelopes. Design brackets and seals and verify wet loads, access and electrical protection before building.')],1960,1460,534,12,19)
a.finish((-.7,-.20))

def bay(j,code,label,backup=False):
    title(j,code,label,'Deck plan',22)
    a=Plate(code,22);a.origin(488,853)
    a.box(-2.15,-4.25,4.30,8.50,'SHELL',gray,ice)
    a.box(-1.6,-4.13,3.2,8.26,'BAY',blue,white)
    for sign,lab in [(-1,'A'),(1,'B')]:
        a.box(-.5,4.25*sign-.065,1,.13,'DOOR',teal,mint)
        a.tx(0,4.64*sign,'PORT '+lab,21,teal)
        for i in range(3 if backup else 5):
            y=(i-1)*1.8 if backup else (i-2)*1.18
            x=sign*(1.27 if backup else 1.32)
            w,d=(.60,1.50)if backup else(.40,1.16)
            a.box(x-w/2,y-d/2,w,d,'RACK',gold if backup else teal,sand if backup else mint)
            a.tx(x,y,'R'+str(i+(1 if sign<0 else 4)) if backup else ('L'if sign<0 else 'R')+str(i+1),18,ink,w-.04)
    edge=.97 if backup else 1.12
    a.box(-edge,-.78,2*edge,1.56,'FREE',blue,tint,[7,5])
    a.dim(-edge,edge,.05,.28)
    a.tx(0,-.27,'AISLE',22,blue)
    a.dim(-4.25,4.25,2.15,2.72,True);a.dim(-1.6,1.6,-4.13,-4.97)
    if not backup:a.dim(2.94,4.13,-1.6,-1.93,True)
    return a
a=bay(2,'F-701','Farm bay   /   F-A1 and 25 repeats')
table(985,1480,[476,476,566],[['Space','Allocation','Condition'],['Dedicated farm bays','26 × 10 frames','249.60 m² projected'],['Walkway furniture','170 old positions','135 dry, 35 held'],['Fixed link study','44 additional frames','42.24 m² conditional'],['Moving sleeves','64 dry positions','Remove before motion'],['End and side access','1.190 m / 2.240 m','Check occupied clearances']],65,23)
cards([('Use a common datum','X = ±1.320. Y = −2.360, −1.180, 0, 1.180, 2.360 m. Deck Z = 1.5308 m. 20 mm frame gaps leave 80 mm to the nominal deck edge. The frame ends are 1.190 m from the inner deck limit. Keep both doors and their approaches free.'),
('Return storage before adding crops','Place the longest displaced LR2 dry units first. Use removable shelves on sliding links, then the shortest fixed slot that fits. Nine of the remaining 35 slots can take two towers each. Identify temporary dry staging before any retraction. Do not count shared water or electrical connections on moving joints.'),
('Hold gallery construction','Raise a test frame 0.30 m. Its 0.10 m bearing strip at 1.065 m sits inside the 1.13 m deck edge. The frame extends to 1.40 m. The 0.27 m overhang requires an engineered support and spill barrier. Two 1.16 m frames plus 0.02 m gap fit a 2.35 m slot.'),
('Check the replacement path','The ideal 1.00 × 2.04 m openings pass the empty tower at 0° yaw. At 35° spare width is 3.5 mm per side and 36° fails. Use straight approaches and measure a physical turning path. No allowance for hands, carts or suits.')],985,1030,1480,22,23)
rect(985,230,1470,218,mint)
word(1010,389,'Stage 21 candidate   /   Hold the other 16 primary positions',27,'b',teal)
para(1010,339,1410,'A 300 m² food proxy at 90% utilization with one bay offline gives ceiling(300 ÷ 0.90 ÷ 9.6) + 1 = 36 farm bays, or 52 positions total. Counting all 44 conditional gallery towers would lower the estimate to 32 bays. Do not add the oxygen area again. Verify food and gas yield together [A1].',22)
a.finish((-2.1,-5.3))
a=bay(3,'F-702','ECL-01   /   Reserve for independent life support',True)
table(971,1480,[150,487,883],[['Space','Function','Interface or remaining decision'],['R1','CO₂ capture','Three removal units plus a separate emergency sink'],['R2','O₂ supply and stores','Two generators, feedwater, stored oxygen and gas handling'],['R3','Air revitalization','Two air paths, trace contaminants, humidity, pressure and mixing'],['R4','Water','Protected reserve and segregated water treatment'],['R5','Waste','Hold and isolate off-spec flows during a BLiSS outage'],['R6','Power and controls','Separate controllers, alarms, essential feeders and cooling']],63,23)
cards([('Keep independent functions available','Crops supply the first share of air exchange. BLiSS handles biological recovery. Reserve independent physicochemical ECLSS paths for six people when both are unavailable. The drawing groups functions, not fully selected equipment. A single ECL-01 casualty must not defeat all backup paths.'),
('Verify the spatial allowance','Each block represents 0.600 × 1.500 × 2.0384 m at X = ±1.270 m and Y = −1.800, 0 or +1.800 m. Origin at X = 24.75 m, Y = 23 m in ZR1. R1–R6 in the register are space reservations. Verify actual equipment, service access and protected distribution outside the common zone.'),
('Reconcile the revised station list','CQ-03 replaces FX-01 for crew 5 and 6. U-A3 and U-A4 each house two. ECL-01 replaces FX-02. Only FX-03 stays open. Assign a permanent function name to any future required bay. CAD views are virtual. No image capture in sleeping or private areas.'),
('Keep the ground analog independent','Retain the building’s approved ventilation, emergency exits and utility services throughout testing. Qualify pressure, thermal, fire, power, materials and air quality for each destination separately.')],971,980,1500,18,23)
a.finish((-2.1,-5.3))

title(4,'F-703','Local control   /   One isolated water loop','Control review')
# Functional diagram. No operating thresholds or process connections are approved.
xs=[82,580,1078,1576,2074]
for j,(name,detail) in enumerate([('Local tank','30 L charge'),('Pump and filter','P  /  flow sensor Q'),('Six branches','Balance each leg'),('Channel pairs','Three removable tiers'),('Gravity return','High contact HI')]):
    x=xs[j]
    rect(x,1250,412,173,ice if j!=4 else sand,line)
    word(x+206,1351,name,32,'h',ink,365,'c');word(x+206,1293,detail,23,'m',teal,379,'c')
    if j:
        path([(x-86,1338),(x-8,1338)],teal,4)
        path([(x-21,1348),(x-8,1338),(x-21,1328)],teal,4)
path([(2280,1250),(2280,1190),(288,1190),(288,1248)],teal,4)
path([(275,1232),(288,1248),(301,1232)],teal,4)
word(1280,1204,'RETURN TO THIS TANK ONLY     /     APPROVED MAKEUP BY MEASURED BATCH',21,'m',teal,1540,'c')
table(82,1116,[426,592,691,633],[['Test input','Local response to demonstrate','Crew terminal and Mission Control','Physical evidence needed'],
['Low / spill / high return','Isolate pump and lighting. Latch trip.','Keep the alarm visible after signal clears.','Flood, stuck contact and dry-run tests'],
['Flow lost or signal stale','Hold affected unit and block restart.','Identify bay, unit and failed proof.','Measure flow at all six outlets and return.'],
['Network loss','Preserve independent local protection.','Suppress stale commands. Flag last reading.','Open a branch link during a simulated trip.'],
['Signal restored','No automatic restart after a trip.','Inspect locally before resetting.','Witness the reset. Confirm no delayed replay.'],
['Inspection or replacement','Isolate energy, drain and tag the unit.','Record condition, leak test and handback.','Use a qualified service plan. Verify access.']],67,22)
cards([('Isolate each unit','One watch kit per tower. Example F-A1-L1 uses P, LOW, WET, Q, L and HI, with pump proof and local fault for eight points. Ten kits plus 25% headroom require 100 controller points per bay. A central flow reading alone cannot prove individual branches.'),
('Separate telemetry and protection','The bay collector sends read-only status to the crew terminal and ground desk. Local hardwired protection must remain independent of computers. Shared pH, conductivity, temperature and light instruments support the bay review. Sample each isolated tank before adjustment.')],82,640,1100,30,23)
cards([('Keep interfaces separate','Crew water, recovered water pending release and process liquid remain isolated. No direct return from waste, bioreactors or condensation into crop tanks. Reserve an air gap or approved break, a metered batch fill, spill collection and independent sampling.'),
('Plan maintenance before occupancy','Inspect a full-size unit at ADM first. Check access to lamps, power removal, overflow, priming, tray extraction and pump replacement without narrowing both exits. Measure handover effort and record sensor calibration. The web exercise tests logic only.')],1325,640,1130,30,23)
c.showPage()

title(5,'F-704','How much crew air can the plants recycle?','Six people   /   design case')
for i,(label,n,m) in enumerate([('Effective canopy','172.8 m²','20 bays at 90% productive area'),('Crew oxygen supplied','92.7%','4.560 of 4.920 kg/day'),('Crew CO₂ uptake','100%','Up to 6.240 kg/day in this case'),('Oxygen still needed','0.360 kg/day','Before leaks, EVA and other loads')]):
    x=82+i*610;rect(x,1260,590,217,mint if i<3 else sand)
    word(x+25,1425,label,25,'b',ink);word(x+25,1346,n,65,'h',teal if i<3 else gold);word(x+25,1294,m,22,'r',ink,545)
air=source('Plant-air')
table(82,1203,[525,308,287,324,340,558],[['Daily screen','Active area m²','O₂ / CO₂ mol','Plant O₂ kg','CO₂ used kg','Additional O₂ / CO₂ removal kg']]+[
    [name,r[1],f'{float(r[2]):.4f}',f'{float(r[4]):.3f}',f'{float(r[5]):.3f}',f'{float(r[8]):.3f}   /   {float(r[9]):.3f}'] for name,r in [(label,air[k])for label,k in [('20 bays • chamber ratio',1),('19 bays • one lost',4),('15 bays • one bank lost',13),('20 bays • target ratio only',2),('Total crop outage',22)]]],58,23)
cards([('Fit the canopy first','At 30–40 mol/m²/day NASA estimates 20–25 m² of crops per person for O₂ [A1]. Six people imply 120–150 m². Screen 20 × 10 × 0.96 × 0.90 = 172.8 m². The last factor is a planning allowance for empty sites and turnover. No credit for the low-light bays or conditional links.'),
('Limit the calculation by carbon','Divide 68.88 kg O₂ and 87.36 kg CO₂ by 14 days [A8]. With 25 m²/person, area alone suggests 172.8 ÷ 25 × 0.82 = 5.668 kg O₂/day. The A2 chamber mass ratio is 540 ÷ 739. The crew supplies 6.24 × 540 ÷ 739 = 4.560 kg O₂ equivalent. Take the smaller figure.'),
('Test the 99% goal','At fixed CO₂, 0.99 × 4.92 × 44 ÷ (6.24 × 32) = 1.0733 mol O₂ per mol CO₂ required. The chamber proxy gives 1.0047. At that ratio another 0.426 kg CO₂/day would be needed. Include O₂ consumed to produce any recovered CO₂. More shelves alone cannot correct a gas mismatch.')],82,803,1145,18,22)
cards([('Measure a complete crop cycle','Check the integrated daily net exchange including darkness, seedlings, harvest, maintenance and root respiration. Track microbial, fungal and waste gases separately. Verify that the actual cultivars, spectrum, nutrient regime and air delivery reproduce sufficient net exchange.'),
('Check the hourly inventory','In each time interval add measured plant output, subtract all demands and leaked gas, then apply only verified makeup. Mirror this balance for CO₂. Worst cumulative deficit sets buffer duty. A daily balance cannot establish cabin safety. Measure local pockets, humidity, temperature and trace gas control.'),
('Resize in Stage 21','Test fewer and more bays after the menu, atmosphere and thermal studies. The food comparator of about 50 m²/person [A1] gives 300 m² before losses. Even the optional plan gives 291.84 m² projected. Crop-specific nutrition and production will determine actual size. Keep every required service and room.')],1325,803,1144,18,22)
c.showPage()

title(6,'F-705','ECLSS duty with no biological support','Backup   /   design margins')
table(82,1460,[560,410,475,458,440],[['Daily service','Crew baseline','With 15% allowance','Installed rate study','One unit unavailable'],['O₂ supply • kg/day','6 × 0.82 = 4.92','4.92 × 1.15 = 5.658','2 × 9.2 = 18.4','9.2 available'],['CO₂ removal • kg/day','6 × 1.04 = 6.24','6.24 × 1.15 = 7.176','3 × 3.7 = 11.1','7.4 available']],68)
word(82,1193,'Reserve targets with the same 15% allowance',32,'h')
table(82,1150,[334,406,406,446,751],[['Duration','Usable O₂ kg','CO₂ capacity kg','Crew water L','Alternative electrolyzer feed kg before recovery']]+[
 [r[0]+' hours',r[6],r[7],r[9],r[8]]for r in source('Air-reserve')],56)
cards([('Daily rates are only the first test','Use selectable ISS OGA output up to 9.2 kg/day and a thermal amine removal benchmark of 3.7 kg/day at 2 mmHg [A3–4]. The 5.4 kg/day nominal generator setting falls below the design target. Two surviving scrubbers leave only 0.224 kg/day of rated margin. Test actual performance through regeneration.'),
('Keep reserve paths separate','For 72 h multiply the design kg/day by three. Water splits at 36 kg feed per 32 kg O₂. 16.974 × 9 ÷ 8 = 19.096 kg feed with 2.122 kg H₂ by mass. Provide independent safe management of hydrogen. Drinking and hygiene water = (15 + 2.4) × 3 × 1.15 = 60.03 L. Stored O₂ is an alternative to generator output for the outage.'),
('Avoid false recovery credit','Vacuum regeneration releases captured carbon unless it is collected. A separate qualified conversion system would be needed to recover oxygen from it. ISS-type Sabatier recycling has a roughly 50% oxygen recovery ceiling [A5]. Do not add that percentage to the plant fraction.')],82,743,1135,18,21)
cards([('Losses and peaks remain open','The 15% allowance is a team stress case. It does not cover nitrogen, leakage, EVA, industrial respiration, equipment derating or high exercise peaks. Add measured loads. Until quantified, no claim of atmosphere closure or habitable endurance is justified.'),
('Measure before relying on ECLSS','Verify every occupied zone against governing limits. The cited NASA benchmark is a one-hour mean CO₂ partial pressure no higher than 3 mmHg [A9]. Confirm sensor range, calibration, pressure compensation, air mixing and isolation. A backup fan on the same bus cannot survive bus loss.'),
('Destination review','Earth needs independent permitted building ventilation and an engineered regeneration method. The Moon and Mars need qualified gas rejection or capture and independent pressure boundaries. Test loss of primary power, blocked ducts, stale sensors, frozen water, loss of cooling and loss of ECL-01 itself.')],1325,743,1145,18,21)
c.showPage()

title(7,'F-706','Appendix   /   Loads, cost and access','Arithmetic and boundaries')
table(82,1470,[372,258,272,300,357,384,402],[['Scope','High / total','kW rated','kWh/day','Parts USD','Student setup USD','Paid setup USD']]+[[r[0],r[2]+' / '+r[1],r[8],r[9]]+[f'{float(v):,.2f}'for v in r[11:14]]for r in source('Scenarios')],55,22)
cards([('Water and flow   /   T10','6 channels × 1 L/min × 1,440 min = 8,640 L/day circulated [H1]. Each tier projects 1.0 × 0.32 m. Three tiers × 260 × 4 L/m²/day = 998.4 L/day mature lettuce proxy [H5]. No condensate credit. Measure actual transpiration and cooling loads under stronger light.'),
('Tank and pan','30 L charge less 6 L assumed hold-up leaves 24 L in a 0.95 × 0.29 m tank or 87 mm running depth. Clear tank volume = 0.95 × 0.29 × 0.165 × 1,000 = 45.46 L. Pan volume = 1.08 × 0.328 × 0.115 × 1,000 = 40.74 L. Verify displacement, overflow paths, drainage, tilt and splash capture.'),
('Gravity and pumping','Q = 6 ÷ 60,000 = 0.0001 m³/s. Hydraulic W = Q × (1,000 × g × 1.5 + 4,000). Assumed 4 kPa loss. Earth, Moon, Mars give 1.872, 0.644, 0.957 W before losses. For 15 mm fall, 1,000 × g × 0.015 gives 147, 24 and 56 Pa. Hold input at 33 W until curve, wetting, separation and restart tests [C5, H6].'),
('Move and pack','Ideal projected width in mm = 400 cos θ + 1,160 sin θ. Rotation diameter = 1,227 mm. It fits a 1,560 mm clear square in isolation. An intact 2.35 m rack cannot turn there. Stage 04 R package screens Ø4.5 × 8.8 m with restraints for Starship and New Glenn. Empty mass, launch interfaces and surface delivery remain open.'),
('Earth pilot','At ADM, a single 0.4 m wall rack in a nominal 92 in wide container leaves 1.937 m before liners or services. Trial one rack first. Recheck Discovery Park and Zucrow access and utilities. No parcel or installation approval is assumed.')],82,1025,1140,13,21)
cards([('Lighting and load','DLI = PPFD × h × 0.0036. Compare 200 × 16 h (11.52 mol/m²) and 540 × 18 h (34.99). Power = PPFD × 0.96 ÷ (2.5 µmol/J × 0.80 delivered) = 96 or 259.2 W [H3–4]. Allow compact 120 or 300 W sets. Add 33 W pumping and 4 W assumed controls continuously.'),
('Stagger the banks','High light = 150 × 259.2 W. Standard light = 40 × 96 W. Base = 260 × 37 W. Total = 52.34 kW × 24 = 1,256.16 kWh/day. At $0.137/kWh × 365 days = $62,814/year [C8]. Connected = 200 × 337 W + 60 × 157 W = 76.82 kW. Excludes HVAC, ECLSS, drivers beyond fixture rating and starting transients.'),
('Partial pricing   /   one tower','Frame = (4 × 1,900 + 8 × 1,109.2 + 8 × 349.2) ÷ 25.4 in. Multiply by $0.45 and add 20 cuts × $3. Add 6 × $6.20 and 12 × $1.95. Across the order add $51.02 per pump with 5% spares rounded up and $266.67 per 160 W equivalent rounded up [C1–7]. The proxy bars are too long. Obtain compact fixture quotes.'),
('Mass and labor','Profile inches × 0.0424 lb/in × 0.45359237 kg/lb + 30 kg of water = 44.59 kg minimum per tower. Add all remaining hardware and plants. Student setup retains 1.5 h × $46.08/tower. Paid adds 4 h × $31.87/tower [C9]. Hours are assumptions. Exclude burden, permits and overhead.'),
('Open lines','See Tower-BOM.csv for omitted costs. Add instrumentation once. Water hardware, mounting, safety, ECLSS equipment, qualified installation and facility costs require quotes. These estimates cannot serve as a purchase order.')],1325,1025,1140,13,21)
c.showPage()

title(8,'F-707','Appendix   /   Evidence and release checks','References   /   team handoff')
refs=source('Farm-sources')
for j,(code,t,n,url)in enumerate(refs):
    y=1465-j*45
    if j%2==0:rect(82,y-13,2420,45,ice)
    word(95,y,code,20,'m',teal);word(172,y,t,22,'b',blue,660);word(860,y,n,21,'r',ink,1610)
    if url.startswith('http'):c.linkURL(url,(160,y-10,830,y+23),relative=0)
y-=56
note(82,y,1115,'How to trace these figures','Open a blue reference or Farm-sources.csv for source URLs. The project crew case is in primary-habitat/mission. Historical performance bounds the study. No occupied trial or flight hardware has been demonstrated here.',s=21)
note(1325,y,1130,'Release sequence','Pilot one isolated T10 and weigh it. Log light, flow, energy, leakage and harvests. Resolve crop and service loads in Stages 11–20. Resize for six in Stage 21 and retest changes. Review egress in 22 before the website and materials release in 23.',s=21)
c.showPage();c.save()
with zipfile.ZipFile(D/'Stage10-Review.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for f in sorted(D.iterdir()):
        if f.suffix in ['.dxf','.csv','.pdf']:z.write(f,f.name)
files=[[str(p),p.stat().st_size]for p in sorted(D.iterdir())]
Path('website/farm-files.js').write_text('const FARM_FILES='+json.dumps(files,separators=(',',':'))+';\n')
print(len(files),'review files')

