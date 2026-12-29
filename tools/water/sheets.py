"""ZR7 P07 plates. ARCH D titles from F-800. Coordinates in metres."""
import csv,sys,json
from pathlib import Path
D=Path('primary-habitat/water')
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
from radial import load,bays,tunnels,exits,sites,sections,math
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
logos=[ImageReader(Image.open('website/'+n+'.webp').convert('RGBA')) for n in ('astro-usa','search')]
W,H=2592,1728
ink='#142f49';teal='#006b62';blue='#225788';gold='#95631d';red='#a33e2e';gray='#48627a'
line='#b2c8d5';ice='#eff5f8';mint='#d4ede5';sand='#fbefcc';tint='#dcebf6';pink='#fbe7df';white='#ffffff'
stem='ASTRO-USA_ZR7'
c=Canvas(str(D/(stem+'.pdf')),pagesize=(W,H),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow habitat and water services   /   12')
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
    word(321,1646,'ASTRO-USA     /     PURDUE SEARCH     /     ZUCROW HABITAT     /     WATER SERVICES',21,'m',teal)
    word(318,1573,name,54,'h',ink,1640)
    word(2515,1646,'12'+'     /     '+typ.upper(),20,'m',gray,512,'r')
    word(2515,1584,code,51,'h',blue,540,'r')
    path([(32,1533),(2560,1533)],ink);path([(32,164),(2560,164)],ink)
    word(75,108,'PRELIMINARY    /    FOR TEAM REVIEW ONLY',27,'b',red)
    word(75,65,'No fabrication, lifting, flight, pressure or occupancy release.',21,'r',gray)
    word(1075,110,'P07'+'      /      29 DEC 2026      /      ARCH D     36 × 24 IN',21,'m')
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
land=load('site12');water=load('water12');farm=load('farm12');G={g[0]:g for g in farm['groups']}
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
def outline(x,y,w,h,l,co,fill,rot=False,lw=1.6):
    if rot:w,h=h,w
    x-=w/2;y-=h/2
    P.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],l,co,fill,True,weight=lw)
corelist=sorted([b for b in bays if b['z']=='C'],key=lambda b:(-b['mid'][1],b['mid'][0]))
def deck(mode='plan'):
    small=mode=='site';core=mode=='core';pipes=mode=='pipes'
    width=.65 if small else 1.25
    for key,z,x,y,a,L,ps,lh,rh in sections:
        if core and z!='C':continue
        outline(x,y,L,3.8,'SPINE',line,ice,a%180,width)
    for k,(x,y,a)in sites.items():
        if core and k[0]!='C':continue
        outline(x,y,3,4,'EGRESS',teal,'#83c7ac',a%180,width)
    for t in tunnels:
        x,y=t['a'];u,v=t['b'];l=t['length']
        if core and t['z']!='N':
            l=3.5;u=x+math.copysign(l,u-x)if x!=u else x;v=y+math.copysign(l,v-y)if y!=v else y
        outline((x+u)/2,(y+v)/2,l,3.8,'DOOR',red if not pipes else line,pink if not pipes else ice,t['yaw']%180,width)
        if not small and not pipes and (not core or t['z']=='N'):P.tx((x+u)/2+(5.8 if x==u else 0),(y+v)/2,t['tag'],18,red,9)
    outline(0,49.24,10,10,'YARD',gray,ice,False,width)
    outline(0,46.04,3.6,3.8,'PORT',red,pink,True,width)
    outline(0,41.495,4,5.49,'SHELL',red,pink,False,width)
    outline(0,50.55,3.1,4.9,'HOLD',gray,line,False,width)
    P.circ(0,0,2.15,'PROFILE',blue,tint)
    for b in bays:
        z=b['z'];x,y=b['mid'];turn=b['yaw']%180
        if core and z!='C':continue
        name,col,fill=zones[z]
        if b['tag']in ['WT-01','PW-01']:col,fill=teal,mint
        if pipes:col,fill=line,white
        outline(x,y,4.30,8.50,'BAY',col,fill,turn,width)
        if small or pipes:continue
        for u,v in b['doors']:outline(u,v,1.2,.18,'PORT',col,col,turn,1)
        if z=='C' and core:P.tx(x,y,b['tag'],19,ink,3.8)
        elif z!='C':P.tx(x,y,b['tag'][2:],15,ink,3.95)
        else:P.tx(x,y,str(corelist.index(b)+1).zfill(2),16,blue)
    if core:
        for t,(x,y) in exits.items():
            if t[0]=='C':P.tx(x*1.33,y,t,19,teal)
        P.tx(0,0,'HUB',19,blue);P.tx(0,41.495,'AL',20,red)
        for v,lbl in [(50.6,'Rover parking'),(46.1,'Dock sleeve'),(41.6,'Airlock')]:
            P.poly([(2.1,v),(8,v)],'AXIS',gray,weight=1.2);P.tx(14,v,lbl,20,gray)
        for x,y,z in [(-19,2.3,'TN-W'),(19,2.3,'TN-E'),(6,-33,'TN-S')]:P.tx(x,y,z,20,red)
    if mode=='plan':
        for x,y,z in [(-50.5,41,'W'),(50.5,41,'E'),(0,-71,'S')]:P.tx(x,y,zones[z][0].upper()+'  /  22',23,zones[z][1])
        P.tx(0,57.4,'ROVER',23,red);P.tx(0,0,'H',16,blue)
title(1,'A-901','Three farm wings and a central habitat','General arrangement',300)
P=Plate('A-901',300);P.origin(808,912);deck()
P.dim(-65,65,34.25,61.8);P.dim(-67,54.24,65,72,True);north(145,1328)
heading(1590,1450,'A single deck for six crew')
stat(1590,1368,'Crop bays','3 × 22',teal);stat(2070,1368,'Core rooms','16',blue)
para(1590,1234,902,'Three tunnels take the crew from the central habitat to the farms. The fourth faces the rover course. The main hub opens north and south. Side galleries reach the east and west tunnels.',25)
table(1590,1074,[174,301,197,232],[['Link','Destination','Span, m','Active trays']]+[[t['tag'],zones[t['z']][0],f"{t['length']:.2f}",str(G[t['z']][3])if t['z']in G else 'Airlock']for t in tunnels],61,22)
note(1590,708,910,'How to read the plan','Rooms 01–16 are keyed on A-903. Add F- to each farm label for its full tag on A-904. The four orange spans run between gallery faces or the airlock. Green rectangles mark external landing allowances.')
note(1590,480,910,'Model extents','The 130.00 × 121.24 m assembly includes exit landings and the rover apron. Import ZR7 P07 and the ZC01 P03 site at their original millimetre coordinates. Use the common hub as zero.')
word(1590,235,'A-902  SITE     /     A-903  CORE     /     A-904  FARMS     /     W-905–908  WATER',18,'m',teal,896)
P.finish((-71,-77))
title(2,'A-902','Zucrow plot and rover approach','Site study',1150)
P=Plate('A-902',1150);P.origin(168+91*P.k,224+231*P.k)
P.poly([(x-91,y-231)for x,y in land['trace']],'PROFILE',ink,'#f1f7f1',True)
for k,name,_,_,w,h,area,gap,x,y in land['records']:
    col,fill={'H':(blue,white),'PV1':(blue,tint),'PV2':(blue,ice),'Y':(teal,mint),'RV':(gold,sand),'MC':(red,pink)}.get(k,(gray,line))
    outline(x+w/2,y+h/2,w,h,'PAD',col,fill,False,1.6)
    if k in ['PV1','PV2','Y','RV']:P.tx(x+w/2,y+h/2,k,27,col)
deck('site')
for k,x,y,u,v in [('MC',151,-43,201,-4),('MA',154,-49,213,-64),('L',147,4,159,28),('T',51,-77,45,-105),('N',3,60,43,88),('H',73,18,110,65)]:
    P.poly([(x,y),(u-6,v)],'AXIS',gray,weight=1.5);P.tx(u,v,k,21,ink)
P.dim(-74,74,59,212,False,0);P.dim(-73,59,-74,-105,True,0);north(953,1280)
heading(1150,1440,'Land allocation')
word(1150,1383,'28.27 acres within the digitized outline    /    114,405 m²',29,'b',blue)
table(1150,1332,[115,405,205,190,204,207],[['ID','Use','Hub ΔX, m','Hub ΔY, m','W × D, m','Area, m²']]+[[k,name,f'{x:g}',f'{y:g}',f'{w:g} × {h:g}',f'{area:,.0f}']for k,name,_,_,w,h,area,gap,x,y in land['records']],54,22)
note(1150,672,1325,'Pad H    /    148 × 132 m','The hub sits at local site (91, 231) m. Table offsets locate each southwest corner relative to the hub. The assembly leaves 9.00 m to each side, 6.00 m south and 4.76 m north within the pad. N connects the north edge to the driving course.')
note(1150,482,1325,'Boundary and access checks','The course moves 9 m west and 29 m north. PV1 moves 8 m south. The tightest gap to the digitized boundary is 4.54 m at RV. Keep the crew yard and Mission Control separate from vehicle activity. Verify the boundary, utilities, grade, drainage, setbacks, turning paths and emergency access before siting.')
word(1150,218,'Local +Y is study north. The outline is an approximation from the project tract drawing.',21,'m',red,1340)
P.finish((-105,-249))
title(3,'A-903','Central rooms and rover transfer','Room plan',200)
P=Plate('A-903',200);P.origin(574,706);deck('core');north(127,1331)
P.dim(-15,15,-29.25,-36);P.dim(-31.25,31.25,-15,-29,True)
P.dim(31.25,38.75,-2,-15,True);P.dim(38.75,44.24,-2,-15,True);P.dim(44.24,54.24,-5,-15,True)
heading(1086,1452,'Core room key    /    deck elevation +1.5308 m')
table(1086,1404,[94,166,460,155,155,193,188],[['No.','Room','Use','X, m','Y, m','Closest, m','Blocked, m']]+
[[f'{i:02}',b['tag'],b['name'],f"{b['mid'][0]:.2f}",f"{b['mid'][1]:.2f}",f"{b['routes']['short']:.2f}",f"{b['routes']['worst']['m']:.2f}"]for i,b in enumerate(corelist,1)],48,22)
note(1086,530,1410,'North arm    /    crew transfer','TN-N leads to the 5.49 m airlock. A 3.60 m sleeve reaches the parked rover on the 10 × 10 m apron. The vehicle stays outside. Verify sleeve travel, seals and suited clearances before use.')
note(1086,352,1410,'Local exit paths','Distances run from a room center to the nearest landing threshold. Blocked values use the worst single route segment loss. Check stairs, smoke separation, discharge space and rescue access in a physical mockup.')
P.finish((-30,-41))
title(4,'A-904','Farm bay assignments and lost production','Crop schedule')
off=source('Bay-outages')
for j,z in enumerate('WES'):
    x=78+j*820
    name,col,fill=zones[z];g=G[z]
    rect(x,1390,795,98,fill)
    word(x+18,1425,name+' farm',33,'h',col)
    word(x+770,1425,f'{g[3]} / {g[2]} trays    ·    {g[4]:.1f} m²',23,'m',col,493,'r')
    bank=[b for b in bays if b['z']==z]
    table(x,1375,[144,290,100,119,142],[['Tag','Ingredient','Tiers','In use','Slots']]+[[b['tag'],b['name'],str(b['tiers']),str(b['n']),str(10*b['tiers'])]for b in bank],35,20)
    rect(x,1375-12*35,795,2,col)
    word(x,525,f"{g[5]:,.0f} kcal/day    •    {g[7]:,.0f} kWh/day",28,'b',col)
    r=water['cases'][4+j]
    word(x,475,'Without this wing',23,'b',ink)
    word(x,427,f"{r['calories']:,.0f} kcal/day    /    {r['oxygenPct']:.1f}% crew oxygen",25,'m',red)
path([(78,389),(2507,389)],line,2)
note(78,338,1120,'Two banks of eleven bays per wing','01–11 face the transfer gallery. Bays 12–22 form the outer bank. Ten racks per bay give 1,480 positions, with 1,360 planted. Every wing grows all seven ingredients.',s=22)
note(1324,338,1165,'One bay versus a whole wing',f"At the design yield, all 66 single losses preserve the ingredient targets. The separate low points are {min(float(a[3]) for a in off):,.0f} kcal/day and {min(float(a[13]) for a in off):.2f}% net oxygen. Keep stored meals and independent air support for a wing outage.",s=22)
c.showPage()
title(5,'W-905','Water separation and release points','Functional diagram')
def node(x,y,w,head,txt,col=teal,fill=mint):
    rect(x,y-60,w,120,fill,col)
    word(x+w*.5,y+8,head,25,'b',col,w-22,'c')
    word(x+w*.5,y-33,txt,20,'r',ink,w-22,'c')
def join(x,y,u,name,co=teal):
    arrow([(x,y),(u,y)],co);word((x+u)/2,y+14,name,19,'m',co,u-x-10,'c')
word(80,1464,'01     /     FARM WATER     •     THREE INDEPENDENT PATHS THROUGH WT-01',24,'m',teal)
for j,z in enumerate('WES'):
    i=water['streams'][j];y=1345-j*167
    node(80,y,391,zones[z][0]+' farm',f'{i[1]:,.1f} L/d vapor potential')
    join(471,y,650,'CD-'+z)
    node(650,y,389,'TK-'+z+'  /  Raw hold',f'{i[2]:,.1f} L/d captured')
    join(1039,y,1217,'Test')
    node(1217,y,426,'Technical release',f'{i[4]:,.1f} L/d held or rejected',gold,sand)
    join(1643,y,1820,'RT-'+z)
    node(1820,y,674,'Return to '+zones[z][0].lower()+' wing only',f'{i[5]:,.1f} L/d accepted   +   {i[7]:,.1f} L/d makeup')
word(80,885,'RJ-T carries held treatment residuals to segregated storage in C-A4. Loss of release authority closes the affected return.',24,'r',gray,2430)
path([(80,838),(2494,838)],line,2)
word(80,775,'02     /     CREW AND OXYGEN     •     INDEPENDENT CLEAN SUPPLY IN PW-01',24,'m',blue)
node(80,661,435,'TK-P  /  Clean service','17.4 L/day minimum',blue,tint)
join(515,661,695,'PW-G',blue);node(695,661,415,'U-B4  /  Galley','15.0 L/day',blue,tint)
node(80,498,435,'TK-U  /  Protected','60.03 L usable for 72 h',blue,tint)
join(515,498,695,'Reserve',blue);node(695,498,415,'Crew access','Independent delivery',blue,tint)
node(80,335,435,'TK-O  /  High purity','Independent feed',blue,tint)
join(515,335,695,'OG-A',blue);node(695,335,415,'ECL-01  /  Oxygen','Up to 7.08 L/day in loss case',blue,tint)
node(1340,661,417,'C-A3  /  Hygiene','2.4 L/day minimum',blue,tint)
arrow([(515,682),(583,682),(583,738),(1548,738),(1548,721)],blue,12,3)
word(1200,709,'PW-H',18,'m',blue)
join(1757,661,1960,'WW-H',red);node(1960,661,534,'C-A4  /  Hygiene collection','No potable credit',red,pink)
word(1340,529,'03     /     LAB AND REJECT HOLD',24,'m',red)
node(1340,407,417,'RW-L  /  Lab supply','U-A5 · dedicated source',gold,sand)
join(1757,407,1960,'RJ-L',red);node(1960,407,534,'C-A4  /  Lab-only hold','Separate from RJ-T and WW-H',red,pink)
para(1340,290,1152,'Research demand is unallocated. Keep independent containment and verify all boundaries. Technical water has no connection to food preparation or drinking supply.',22)
word(80,211,'The 5 L medical event allowance is stored separately in C-A5.',21,'r',gray)
c.showPage()
title(6,'W-906','Water line routes and lengths','Service routing',325)
P=Plate('W-906',325);P.origin(739,911);deck('pipes');north(130,1336)
services={'CD':(teal,3),'RT':('#197cbd',5),'PW':(blue,5),'OG':('#854395',6),'WW':(red,1),'RW':(gold,30),'RJ':(red,1)}
for i,r in enumerate(water['lines']):
    key=r['id'];co,ci=services[key[:2]]
    lay='LINE-'+key;P.d.layers.add(lay,color=ci)
    P.m.add_lwpolyline(r['points'],dxfattribs={'layer':lay})
    P.m.add_polyline3d([(*r['points'][0],2.0308)]+[(*p,.30)for p in r['points']]+[(*r['points'][-1],2.0308)],dxfattribs={'layer':lay})
    shift=[-8,-4,-8,-4,-8,-4,3,9,-12,14,0,5,9][i]
    pts=[(x+shift,y-shift)for x,y in (P.xy(*p)for p in r['points'])]
    arrow(pts,co,9,3)
for x,y in [(-38,0),(38,0),(0,-40),(-8.25,23),(2.75,10.5),(-8.25,-10.5),(8.25,-10.5),(-8.25,-23),(-2.75,-23),(2.75,-23)]:
    u,v=P.xy(x,y);rect(u-5,v-5,10,10,ink)
for a,b,key in [(-51,40,'W  /  CD-W + RT-W'),(51,40,'E  /  CD-E + RT-E'),(0,-71,'S  /  CD-S + RT-S'),(-25,-25,'WT-01'),(25,-25,'PW-01')]:P.tx(a,b,key,20,teal)
P.dim(-38,38,34.25,58);P.dim(-40,0,-38,-69,True)
heading(1410,1448,'Route register')
word(1410,1399,'Each allowance includes two 1.7308 m risers and 15% extra length.',22,'r',gray,1093)
table(1410,1350,[148,182,170,188,173,218],[['Line','From','To','L/day','XY, m','Allowed, m']]+[[r[0],r[1],r[2],f'{r[4]:,.2f}'if r[4]else 'TBD',f'{r[5]:.2f}',f'{r[7]:.2f}']for r in water['runs']],47,21)
for i,(k,txt) in enumerate([('CD','Condensate'),('RT','Farm return'),('PW','Crew supply'),('OG','Oxygen feed'),('RW','Lab supply'),('RJ','Reject / waste')]):
    x=1410+i%3*365;y=632-i//3*41
    rect(x,y,38,6,services[k][0]);word(x+55,y-6,txt,22,'r')
note(1410,515,1080,'Reference elevations','The horizontal route sits at +0.3000 m above study grade. Terminals sit at +2.0308 m. The DXF contains true plan and 3D centerlines for all 13 services. Turn off the other line layers to inspect one path.',s=22)
note(1410,346,1080,'Coordination still required','Colors are offset on paper to show shared passages. Endpoints mark rooms and farm headers. Pipe sizes, internal branches, supports, seal penetrations, drainage, head loss and congestion remain open.',s=22)
P.finish((-73,-77))
title(7,'W-907','Daily makeup and recovery scenarios','Mass balance')
numbers=water['baseline']
for i,(key,v,co)in enumerate([('Crop vapor',numbers['potential'],blue),('Captured',numbers['collected'],teal),('Farm return',numbers['returned'],teal),('Farm makeup',numbers['farmMakeup'],gold),('Total makeup',numbers['external'],red)]):stat(80+493*i,1453,key+'   /   L per day',f'{v:,.2f}',co)
heading(80,1295,'Where the makeup water goes')
for j,(name,q,col) in enumerate([('Uncaptured vapor',numbers['uncaptured'],blue),('Held or rejected',numbers['rejected'],gold),('Harvested moisture',numbers['foodWater'],teal),('Drinking and hygiene',17.4,blue),('Electrolysis feed',numbers['oxygenFeed'],'#854395')]):
    y=1225-57*j
    word(80,y,name,23,'b',ink,342)
    rect(430,y-2,510,22,ice);rect(430,y-2,max(1,510*q/80),22,col)
    word(1125,y,f'{q:,.2f} L',23,'m',ink,None,'r')
note(1290,1286,1189,'Two separate losses','A 98% collection fraction and 98% technical release fraction return 96.04% of modeled vapor to the farms. The calculation charges moisture in the harvest once. No crew wastewater is credited as clean water.')
para(1290,1084,1189,'Six crew receive 2.5 L each for hydration and 0.4 L each for minimum hygiene per day. The design uses the estimated oxygen shortfall for generator feed. With all farms off, the model switches to full backup capacity.',23)
heading(80,893,'Mission supply at steady state')
scenario=water['cases']
table(80,850,[411,167,173,232,215,211,216,238,253,304],[['Case','Capture','Release','Return L/d','Makeup L/d','14 days, L','30 days, L','90 days, L','Food kcal/d','Crew oxygen']]+
[[r['case'],f"{100*r['capture']:g}%",f"{100*r['yieldFrac']:g}%",f"{r['returned']:,.1f}",f"{r['external']:,.1f}",*[f"{scenario[j+i]['mission']:,.0f}"for i in (0,8,16)],f"{r['calories']:,.0f}",f"{r['oxygenPct']:.1f}%"]for j,r in enumerate(scenario[:8])],53,22)
para(81,310,2415,'These partial totals exclude startup fill, unallocated cooking, laundry, EVA, cleaning, lab work, leakage and emergency stock. Lower water use after a wing loss reflects reduced food and oxygen output. A complete supply plan must also account for those losses.',25)
c.showPage()
title(8,'W-908','Protected reserves and verification','Review basis')
heading(78,1450,'Working volume and minimum usable inventory')
def tankrow(r):return [r[0],r[1],r[2],f'{r[3]:,.0f}',f'{r[4]:.2f}',f'{r[5]:.2f} h'if r[0] in ('TK-W','TK-E','TK-S')else '—']
table(78,1400,[144,166,429,168,177,168],[['Tank','Room','Dedicated use','Target L','Needed L','Hold']]+[tankrow(r)for r in water['tanks']],56,22)
note(78,885,1224,'Raw capture buffer','Hold six hours of each wing’s captured flow at 1.5 times its daily average. The east receiver sets the largest requirement at 477.81 L. Hold time assumes an empty tank at the start. The 550 L operating targets need volume and support checks.')
note(78,662,1224,'Crew and generator reserves','Three days × 17.4 L/day × 1.15 gives 60.03 L of independent crew water. Protect a separate 5 L for one medical event. Allow 21.24 L of high-purity feed for three days of backup oxygen at 90% utilization. Verify independent power and delivery.')
note(78,421,1224,'Backup atmosphere and food','For a full outage, plan for 16.974 kg of oxygen supply and 21.528 kg of carbon dioxide removal over 72 hours. Test backup capacity without crops. Retain a full stored menu through establishment, failed harvests and recovery.')
heading(1410,1450,'Basis and limits')
note(1410,1361,1073,'Farm and atmosphere','The P06 design assumptions carry forward at 80% of trial yield. At 96% crop carbon return, the model needs about 0.793 kg/day supplemental CO₂. It estimates 20,552 kcal/day and 99.53% of net crew oxygen. Menu screening still flags high iron. Validate diet, crop yields, hourly gas storage and carbon return separately.',s=23)
note(1410,1052,1073,'Acceptance before occupancy','Confirm usable volumes and test high-level isolation, cross-connection protection, rejection handling and delivery during a power loss. Require qualified review of potable quality and emergency access before any occupied trial. No ISS recovery result has been credited as measured facility performance.',s=23)
heading(1410,748,'Sources and project records')
for j,(key,name,app,url)in enumerate(source('Water-references')):
    y=685-j*46
    word(1410, y,key,20,'m',gray)
    word(1476,y,name,22,'b' if j<4 else 'r',blue if j<4 else ink,995)
    if j<4:c.linkURL(url,(1473,y-5,2474,y+25),relative=0)
para(1410,243,1090,'W1–W4 open NASA references. See Water-references.csv for uses and paths. Project records P1–P5 are in the repository.',20)
c.showPage();c.save()
print('Eight ARCH D review sheets and four editable DXFs.')
