"""ZR7 P07 plates. ARCH D titles from F-800. Coordinates in metres."""
import csv,sys,json
from pathlib import Path
D=Path('primary-habitat/waste')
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
from model import load, R, H, t, cases, holds, routes, ledger, math, solid, reject, allwater, fullpeak, liq, ox
from pressure import result, points, atm
bays=R["bays"];tunnels=R["tunnels"];exits=R["exits"]
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
logos=[ImageReader(Image.open('website/'+n+'.webp').convert('RGBA')) for n in ('astro-usa','search')]
W,H=2592,1728
ink='#142f49';teal='#006b62';blue='#225788';gold='#95631d';red='#a33e2e';gray='#48627a'
line='#b2c8d5';ice='#eff5f8';mint='#d4ede5';sand='#fbefcc';tint='#dcebf6';pink='#fbe7df';white='#ffffff'
stem='ASTRO-USA_Review13'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Level cover, pressure loads and resource recovery   /   13')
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
    word(2515,1646,'13'+'     /     '+typ.upper(),20,'m',gray,512,'r')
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
zones={'C':('Core',blue,tint),'W':('West',teal,mint),'E':('East','#16609a','#c6e4fd'),'S':('South',gold,sand),'N':('Rover',red,pink)}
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
def plate(tag,heading_,n,scene):
    global P
    title(n,tag,heading_,'ZR7   /   ZC01',325)
    P=Plate(tag,325);P.origin(818,905)
    for k,cx in [('CROWN',32),('ACCESS',4),('LIMITS',8),('PLANT',3),('HYGIENE',5),('REJECT',1),('FOOD',6)]:P.d.layers.add(k,color=cx)
    P.box(-74,-73,148,132,'LIMITS',gray,ice,[8,5])
    if scene:
        for key,l,col,fc in [('foot','PROFILE','#92613e','#bf8e61'),('rim','CROWN','#956536','#f3d5a2')]:
            for i,pts in enumerate(cover[key]):P.poly(pts,l,col,ice if i else fc,True,weight=1.8)
    for x,y,X,Y in R['links']:
        P.poly([(x,y),(X,Y)],'SPINE','#997e61' if scene else '#859dab',weight=1.7 if scene else 2.8)
    for b in bays:
        x,y=b['mid'];z=b['z']
        w,d=(8.5,4.3)if b['yaw']else(4.3,8.5)
        P.box(x-w/2,y-d/2,w,d,'BAY','#b69972'if scene else zones[z][1],None if scene else zones[z][2])
        if not scene and z!='C':P.tx(x,y,b['tag'][2:],13,ink,3.9 if z=='S'else 6)
    for tt in tunnels:P.poly([tt['a'],tt['b']],'PORT',gold,weight=5)
    for k,(x,y) in exits.items():P.circ(x,y,1.05,'ACCESS',teal,mint)
    P.box(-2,38.75,4,5.49,'DOOR',red,pink)
    P.box(-5,44.24,10,10,'PAD',gray,white);P.poly([(0,44.24),(0,47.84)],'SERVICE',red,weight=4)
    P.tx(0,51,'ROVER',13,ink,8);P.circ(0,0,2.15,'AXIS',ink,white)
    if scene:
        for x,y,n in [(-50,0,'WEST   /   22'),(50,0,'EAST   /   22'),(0,-50,'SOUTH   /   22'),(0,5,'CORE   /   16')]:
            P.box(x-11.25,y-2.35,22.5,4.7,'NOTE',ink,ink);P.tx(x,y,n,17,white,21)
    P.dim(-74,74,59,64);P.dim(-73,59,-74,-80,True)
    north(1520,1368)
def banner(y,left,main,k=teal):
    rect(80,y,2432,87,ice)
    word(103,y+32,left,23,'m',k,485)
    word(616,y+28,main,28,'b',ink,1860)
def end():c.showPage()
plate('S-1001','One level mound over the whole habitat',1,True)
heading(1560,1463,'Top elevation and cover depth')
table(1560,1421,[235,225,232,244],[['Option','Top, m','Hub, m','Bay, m'],['Exposed','—','0','0'],['12 inches','6.3948','0.3048','1.4948'],['3 feet','7.0044','0.9144','2.1044']],62,23)
cards([('Use the hub as the high point','The flat top spans all four tunnels, the airlock and the 82 rooms. The 6.09 m hub stands 1.19 m above the 4.90 m bay crowns. Room outlines show what lies below.'),
('Keep openings accessible','Teal marks 16 exit thresholds. The north dock and approach stay clear. Two southern core landings open into wells. Resolve access to grade and retain the edges before any occupancy review.'),
('Check the pad before grading','The 14,013.49 m² footprint leaves 0.50 m on both sides and to the south. The top covers 10,492.67 m². Allow space for drainage, emergency response and service or enlarge the pad.'),
('Overlays only','Place one STEP surface at the hub origin in millimetres. Design supports and intake extensions separately. The exterior skin gives no fill, load or radiation rating.')],1560,1104,935,26,22)
word(175,202,'HUB ORIGIN   /   +Y STUDY NORTH     •     DARKER BROWN = SHOULDER     •     DASHED = PAD LIMIT',18,'m',gray,1220)
P.finish((-73,-80))
plate('R-1002','Collection routes and isolation points',2,False)
def edge(k,col,lay,dash=None):
    v=next(r for r in routes if r['tag']==k)
    P.poly(v['points'],lay,col,dash=dash,weight=4)
    P.circ(*v['points'][0],1.35,lay,col,white)
for z in 'WES':
    v=max((r for r in routes if r['tag'].startswith('F-'+z)),key=lambda r:r['length'])
    edge(v['tag'],teal,'PLANT')
for k,col,lay,sty in [('PK','#865391','FOOD',[7,5]),('WW-H',blue,'HYGIENE',[10,5]),('RJ-T',red,'REJECT',None)]:edge(k,col,lay,sty)
for x,y,n in [(-8.25,-23,'C-A4'),(8.25,10.5,'PK-01'),(-8.25,23,'C-A3'),(-2.75,-23,'WT-01')]:
    a=-23 if x<-5 else 23
    if n=='WT-01':y2=-25.8
    else:y2=y
    P.poly([(x,y),(a,y2)],'NOTE',ink,weight=1.5);P.box(a-4.8,y2-1.65,9.6,3.3,'NOTE',white,white);P.tx(a,y2,n,16,ink,8.8)
heading(1560,1463,'Routes to separate holds in C-A4')
longest=[max((r for r in routes if r['tag'].startswith('F-'+z)),key=lambda r:r['length'])for z in 'WES']
table(1560,1420,[212,425,295],[['ID','Transfer','Plan length']]+[[v['tag'],'Farthest in '+zones[v['tag'][2]][0],num(v['length'],2)+' m']for v in longest]+[[v['tag'],v['name'],num(v['length'],2)+' m']for v in routes[:7]],53,22)
cards([('Segregate at the source','Green shows one example per wing. Sealed crop lots follow the galleries. Purple shows food rejects. Blue follows WW-H. Red shows the dedicated technical reject line. Shared centerlines do not imply shared services.'),
('Maintain collection during isolation','Keep spare collection at C-A3. Hold food at PK-01 and crop lots in their wing when a tunnel closes. Lab, medical and culinary material stay separate.'),
('Before transferring waste','Measure wet mass and cart clearance. Protect crew routes, mealtimes and the clean water supply. The 73 centerlines exclude risers, installed fittings and access around equipment.')],1560,772,942,22,22)
word(175,202,'SELECTED PATHS   /   SEE TRANSFER-ROUTES.CSV FOR EACH BAY     •     HUB RELATIVE METRES',18,'m',gray,1250)
P.finish((-73,-80))
title(3,'S-1003','Pressure across the habitat boundary','Structural design basis')
for x,h,v,col in [(84,'Interior range, absolute','0.5–2.0 atm',blue),(694,'Vacuum outside • 0.5 atm inside','+50.6625 kPa',teal),(1325,'Vacuum outside • 1 atm inside','+101.325 kPa',teal),(1956,'Vacuum outside • 2 atm inside','+202.650 kPa',red)]:stat(x,1469,h,v,col,553)
heading(82,1312,'Signed loading at each interior pressure')
vals=[]
for k,p in points:
    d,_,n,l,f,h=result(p,0)
    vals.append([k,num(p,4),num(p-atm,4),num(p-99.2,4),num(p,4),num(n,2),num(l,2),num(f,2),num(h,2)])
table(82,1273,[344,236,257,252,225,255,247,297,310],[['Case','Inside kPa abs','Δ standard air','Δ Zucrow','Δ vacuum','Hoop kN/m¹','Axial kN/m¹','Full end kN¹','Closed hatch kN¹']]+vals,62,23)
word(84,859,'¹ Loads in the last four columns assume vacuum outside. All pressure differences in kPa. Positive loads act outward. Zucrow uses a 99.2 kPa ambient proxy.',23,'r',gray,2420)
cards([('Vacuum and external pressure','At one atmosphere outside, the low case reverses to 50.6625 kPa inward. Check buckling, imperfections, penetrations, anchors and sleeve locks. At 2 atm inside against 1 atm, the gas load equals 1 atm inside against vacuum.'),
('Lunar candidate conditions','References A and B use 8.2 and 10.2 psia from the NASA surface habitat study [S2–S3]. Crew atmosphere, materials, fire safety, partial pressure, decompression and rescue require separate approval [S4, S6].'),
('Compartment isolation','A 2.0 to 0.5 atm split gives 151.9875 kPa. A depressurized neighbor can raise this to 202.65 kPa. Check either direction at every closed barrier.')],84,776,1150,23,22)
cards([('Equilibrium check [S1, S7, P2]','Use Δp = inside minus outside. For an ideal closed barrel of radius r = 2.03 m, hoop and axial resultants are Δp r and Δp r / 2. End load is Δp πr². Compare the hatch separately at Δp × 1.20 × 2.10 m².'),
('Numerical comparison','Summing projected area over 512 end facets agrees with analytical thrust within 0.003%. This verifies the applied load only. CAD skin depth includes space for other systems. It cannot establish a wall rating.'),
('Stage 20 verification','Add cover and gravity loads, Earth weather, fatigue and connection effects. Require independent pressure-system review, FEA and controlled unoccupied qualification. See Pressure-sources.csv.')],1330,776,1159,23,22)
end()
title(4,'R-1004','Carbon supply and oxygen demand','Six crew   /   daily balance')
banner(1397,'P07   /   DESIGN DECISION','Carry an independent CO₂ allowance. Full recovery alone cannot close this model.')
heading(83,1322,'How the farm receives 24.022 kg CO₂/day')
bar=[(16.620322,teal,'Crop return'),(6.24,blue,'Crew'),(.32347458,gold,'Solids'),(.04510275,gray,'Liquids'),(.79346639,red,'Added')]
x=85
for q,col,label in bar:
    w=q/t['c']*2425;rect(x,1210,w,65,col);x+=w
for i,(q,col,label) in enumerate(bar):
    x=85+i*487;rect(x,1151,24,24,col);word(x+38,1152,label+'  '+num(q),24,'b',ink,431)
table(85,1087,[335,210,210,197,218],[['Case','CO₂ added','O₂ trim','Crew O₂','kcal/day']]+[[v['case'],num(v['makeupCO2']),num(v['addO2']),num(v['netPct'],2)+'%',num(v['usableKcal'],0)] for v in [cases[i] for i in [0,1,2,3,6,7,9,10,12,13,14,15]]],57,22)
word(84,282,'Gas flows in kg/day. Oxygen percentages are capped at crew demand.',21,'r',gray,1190)
word(84,242,'See Daily-balances.csv for surplus oxygen and CO₂ removal.',21,'r',gray,1190)
cards([('Separate the carbon paths','Subtract 6.710 kg CO₂ equivalent in the menu from 24.022 kg of uptake. A 96% return on 17.313 kg gives 16.620 kg. Add 6.240 from the crew and 0.045 from separate liquid treatment.'),
('Bound the solids contribution','For six crew, 0.234 kg dry × 0.4189 C × 44/12 × 90% gives 0.3235 kg CO₂/day [R1]. A mass ceiling cannot establish a recovery efficiency. No direct waste gas enters a crew or crop loop.'),
('Account for the remaining gap','At 90% solids recovery, the required crop return would be 100.58%. Even full recovery of both streams leaves 0.065 kg/day. Reconcile food carbon, physiology, unmeasured inventory changes and non-CO₂ export before claiming closure.'),
('Track oxygen cost','The chamber proxy gives 17.554 kg O₂/day gross. Subtract 12.088 for crop oxidation, 0.235 for solids and 0.334 for other treatment. Net 4.897 is 99.53% of 4.920. A 10% rise in crop oxidation demand increases trim to 1.232 kg/day.'),
('Maintain independent backup','At full output with no recovery or treatment, external CO₂ rises to 17.782 kg/day. Curtail the farm or secure separate supply. Crew air remains independent of waste return.')],1330,1057,1160,23,22)
end()
title(5,'R-1005','Food stocks, losses and nutrient exports','Mission inventory')
heading(85,1468,'External carbon dioxide for each mission')
table(85,1428,[435,228,218,222,259,280,336,442],[['Scenario','kg/day','14 d, kg','30 d, kg','90 d, kg','365 d, kg','Food held kg/d','Menu replacement kg/d']]+[[v['case'],*[num(v['makeupCO2']*n)for n in (1,14,30,90,365)],num(v['heldKg']),num(v['replaceKg'])]for v in [cases[j] for j in [0,8,7,9,10,11,12,14]]],55,22)
word(85,890,'Added CO₂ is the mass delivered for the farm. For elemental carbon, multiply by 12/44. Tanks, process losses, startup stocks and reserve margins are additional.',22,'r',gray,2415)
heading(85,809,'Edible export at reference yield')
a=ledger[-1]
table(85,760,[339,204,213,189,196],[['Stream','C, g/d','N, g/d','P, g/d','K, g/d']]+[[k,num(q*12000/44,1),*[num(a[i+j],2)for i in [10,13,16]]]for j,(k,q)in enumerate([('Usable harvest',a[7]+a[8]),('Menu',a[7]),('Surplus',a[8])])]+[['Fertilizer credit','0','0','0','0']],57,23)
note(85,405,1140,'Do not add the menu to harvest','Harvest equals menu plus surplus. Measure roots, salts, effluent, solids, rejects, inventory and actual losses separately. The crew solids proxy contains 19.45 g N/day [R1]. It is downstream of consumption. Atmospheric N₂ is a separate inventory.',s=22)
cards([('Apply storage loss once','P07 already includes handling loss. Quarantine spoiled food before allocating meals. Reserve demand by ingredient, then bank a share of the remaining surplus. Neither quarantine nor new inventory supplies gas that day.'),
('Plan for replacement food','At 10% added loss, 18,497 kcal/day still misses individual menu quantities by 0.097 kg/day. Budget replacement food by ingredient even if gross energy covers the crew.'),
('Check an interruption in CO₂ supply','Without makeup, solve for a common yield scale until uptake equals available return. The estimate falls to 81.31% of the reference harvest. The calculation assumes crew metabolism continues on replacement food. Confirm time delays in trials.')],1330,806,1160,26,23)
end()
title(6,'R-1006','Independent collection during an outage','72-hour capacity study')
banner(1397,'DESIGN CASE   /   72 H','One receiver set can be unavailable if all surviving sets start empty. Wet storage remains open.')
table(85,1333,[210,422,307,253,236,312,335,351],[['ID','Stream','Location','Unit','Mean/day','Sets × usable','72 h + 15%','Free after loss']]+[[k,n,p,u,num(q,2),str(count)+' × '+str(v),num(base*1.15,2),str((count-1)*v)]for k,n,p,u,q,count,v,b,base in holds],59,24)
cards([('Use the staggered calendar','Evaluate all three-day windows, including the end of each crop cycle. Sum the maximum dry residue for each crop within a wing. Add 15%. The 37 kg dry allocation in each surviving set still needs wet volume, liner, access and restraint checks.'),
('Protect independent collection','Separate urine, hygiene and crew solids at C-A3. Keep a spare collection path and inventory at the source during loss of C-A4. Use 1.50 kg per seat-day for the liquid proxy [R2] and a separate 1.17 kg wet solids estimate for six [R1].'),
('Hold all harvested food','An entire harvest under quarantine needs 47.12 kg of space over the three-day peak with margin. A surviving 16 kg food hold falls short by 31.12 kg. Verify overflow capacity before relying on local storage.')],85,741,1155,28,22)
cards([('Verify initial free volume','Three 150 L working receivers offer 300 L with one unavailable. Normal technical reject needs 254.13 L including margin. If 20% is already occupied, available capacity is only 240 L. Measure space before accepting a batch.'),
('Separate the all-reject case','If the full 3,682.97 L/day reaches reject storage, 300 L lasts 1.95 h at the mean rate. Hold unapproved flow at WT-01. Suspend the source or use verified alternate containment. Clean reserves cannot receive reject.'),
('Loss of all biological service','Give no crop oxygen or gas recovery credit. Maintain independent air, stored food, clean water, local collection and alarm power. Account separately for existing biomass, medical loads, lab waste and material already stored.')],1337,741,1155,28,22)
end()
title(7,'R-1007','Measurements required before release','Evidence and handoff')
banner(1397,'EVIDENCE   /   OPEN','All recovery yields, gas flows and storage capacities are estimates. The field logs are blank.',red)
heading(85,1319,'Close each boundary separately')
for x,y,w,note1,note2,col,fc in [(85,1100,504,'Record inputs','Lot • mass • composition',blue,tint),(688,1100,510,'Measure inventory','Start and end • retained gas',teal,mint),(1299,1100,524,'Separate outputs','Gas • water • solids • bypass',gold,sand),(1923,1100,584,'Review disposition','Held • approved • exported',red,pink)]:
    rect(x,y,w,153,fc,col);word(x+24,y+90,note1,31,'h',ink,w-48);word(x+24,y+37,note2,23,'r',gray,w-48)
    if x<1900:arrow([(x+w+8,1175),(x+w+86,1175)],gray)
cards([('Meter every gas stream [R3]','Match dry inlet and outlet totals by interval. Log all purge, bypass, relief, leak, headspace and storage flows. Track O₂, CO₂, N₂, H₂, CH₄, water vapor, CO, NH₃, H₂S, N₂O, NO, NO₂ and volatile species. Identify unknown peaks before credit.'),
('Calculate mass by species','For a dry constituent, multiply total dry moles by its mole fraction and molar mass in g/mol, then divide by 1,000 for kg. Record vapor and condensate separately. Include temperature, absolute pressure, humidity, calibration and uncertainty.'),
('Compare returns with feed carbon','Use credited CO₂ carbon net of imported and bypassed carbon, divided by assayed feed carbon, adjusting for inventory. Test the 96% and 90% assumptions separately over a complete cycle. Reject unsupported credits and unmatched records.'),
('Reconcile elements','For C, N, P, K and water, report inputs minus outputs minus inventory change. Report uncertainty, unknown terms and unapproved material separately. Count transfers inside the boundary once at each end.')],85,1028,1160,26,22)
cards([('Test independent collection','With nonhazardous substitute loads and qualified supervision, demonstrate loss of one receiver, disabled recovery, failed alarms and full holds. Verify segregation, free inventory, safe shutdown and an approved receiver for each class.'),
('Allocate support services','A 712 W connected allowance uses 10.768 kWh/day. Essential loads require 20.304 kWh over 72 hours before losses. These provisional entries exclude conversion, refrigeration, process heat and air treatment. Resolve shared loads in Stage 16.'),
('Keep fallback independent [P5]','Over 72 hours allow 16.974 kg usable oxygen and capacity to remove 21.528 kg CO₂. The separate crew water reserve is 60.03 L. Keep independent oxygen feed and medical water separate. Verify surge, leaks and actual service availability.'),
('Read the evidence registers','Sources.csv lists resource references. Pressure-sources.csv records the engineering sources. See Structural-basis.csv, Review-gates.csv and the mission register for the work remaining before any active test or occupancy decision.')],1337,1028,1160,26,22)
end()
c.save()
