"""P08 deck / P04 land plan, CAD in metres and three review sheets."""
from fields import D,load,math
import csv,ezdxf
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
def rows(f):return list(csv.reader((D/(f+'.csv')).open(encoding='utf-8-sig')))[1:]
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Site16.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Access and solar fields')
c.setAuthor('ASTRO-USA   /   Purdue SEARCH team review')
def text(x,y,t,s=11,f='r',col=ink,w=728,align='l'):
    t=str(t);s=min(s,s*w/max(.01,fm.stringWidth(t,f,s)))
    assert s>=8.5,(t,s)
    c.setFillColor(color(col));c.setFont(f,s)
    {'l':c.drawString,'r':c.drawRightString}[align](x,y,t)
def para(x,y,w,t,s=10.7,col=gray):
    k=''
    for a in t.split()+[None]:
        nxt=k+' '+a if k and a else a
        if a and fm.stringWidth(nxt,'r',s)<=w:k=nxt;continue
        text(x,y,k,s,'r',col,w);y-=s*1.37;k=a
    return y
def rect(x,y,w,h,fill):
    c.setFillColor(color(fill));c.rect(x,y,w,h,stroke=0,fill=1)
def table(y,heads,widths,rr,h=23,x=32):
    assert sum(widths)<=728
    for i,row in enumerate([heads]+rr):
        rect(x,y-h,sum(widths),h,ink if not i else ice if i%2 else '#fafcfd')
        a=x
        for j,(t,w)in enumerate(zip(row,widths)):
            text(a+w-7 if j else a+7,y-h*.66,t,10.3 if i else 9.4,('m'if i else 'b')if j else 'b',white if not i else teal if not j else ink,w-14,'r' if j else 'l')
            a+=w
        y-=h
    return y
def note(x,y,w,title,body):
    text(x,y,title,15,'h',teal,w)
    return para(x,y-19,w,body)
def end():c.showPage()
R=load('radial12');S=load('solar16');U=load('site12');A=load('air14')['stacks']
crest=load('cover13')[0];v=S['summary']['12']
p=next(b for b in R['bays'] if b['tag']=='PW-01')
doc=ezdxf.new('R2010');doc.units=ezdxf.units.M
m=doc.modelspace()
for layer,num in [('DECK',4),('LINK',8),('LANDING',3),('GRADE',34),('CREST',30),('FUTURE-NO-PV',6),('PV1',5),('PV2',151),('LOT',7),('SPACE',8),('NOTES',7),('ROUTE-A',5),('ROUTE-B',2),('RISER',1)]:
    doc.layers.add(layer,color=num)
def pts(x,y,w,d):return [(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
def plot(poly,layer,col,fill=None,lw=.6,closed=True,write=True):
    if write:
        if closed:m.add_lwpolyline(poly,close=True,dxfattribs={'layer':layer})
        else:
            for a,b in zip(poly,poly[1:]):m.add_line(a,b,dxfattribs={'layer':layer})
    if col is None:return
    c.setStrokeColor(color(col));c.setLineWidth(lw)
    if fill:c.setFillColor(color(fill))
    r=c.beginPath()
    for i,(x,y)in enumerate(poly):
        (r.moveTo if i==0 else r.lineTo)(X+x*k,Y+y*k)
    if closed:r.close()
    c.drawPath(r,stroke=1,fill=int(bool(fill)))
def circ(x,y,r,layer,fill,stroke=white):
    m.add_circle((x,y),r,dxfattribs={'layer':layer})
    c.setStrokeColor(color(stroke));c.setFillColor(color(fill));c.setLineWidth(.8)
    c.circle(X+x*k,Y+y*k,r*k,fill=1,stroke=1)
def marker(x,y,s,size=1.1):
    m.add_text(s,height=size,dxfattribs={'layer':'NOTES'}).set_placement((x,y))
def start(i,title,sub):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,576,'ASTRO-USA    /    PURDUE SEARCH    /    ZUCROW     +     P08 HABITAT     +     P04 SITE',10,'m',teal)
    text(759,576,'C–16%02d'%i,11,'m',teal,80,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,40,728,1,line)
    text(32,20,'CONCEPT    /    29 DEC 2026     +     Survey, structure, access and electrical release pending',9,'m',gray)
    text(759,20,f'{i}   /   3',9,'m',gray,80,'r')
def scale(x,y,mtr):
    rect(x,y,k*mtr,1,ink)
    for a in (x,x+k*mtr):rect(a,y-2,.9,5,ink)
    text(x+k*mtr+6,y-2,str(mtr)+' m',9,'m')
def key(x,y,fill,t):
    rect(x,y,10,8,fill);text(x+16,y,t,9.5,'b',ink)
start(1,'The mound stays clear','Each ground field has space for 3,120 proposed 440 W modules. Dashes mark space reserved for a later study.')
rect(32,83,331,412,'#f6f8f7')
X,Y,k=132,288,.717
def local(q):return [(x-91,y-231)for x,y in q]
plot(local(U['trace']),'LOT','#79998c','#e8f0e8',1.2)
for n,_,x,y,w,d,*_ in U['records']:
    plot(local(pts(x,y,w,d)),'SPACE',gray,{'Y':'#debb86','RV':'#ebd7ad','MC':gold,'H':white,'PV1':'#e4eff6','PV2':'#e4eff6'}.get(n,line),.6)
    marker(x-90,y-230,n,1.5)
for field,x,y,w,d in S['tables']:plot(local(pts(x,y,w,d)),field,blue,blue,.14)
plot(crest['foot'][0],'GRADE',gold,'#a37747')
plot(crest['rim'][0],'CREST',white,'#c69e69')
for _,x,y,w,d,n in S['areas']:
    c.setDash(3,1.5);plot(pts(x,y,w,d),'FUTURE-NO-PV',white,None,1.05);c.setDash()
    marker(x+2,y+3,'RESERVE',1.2)
for x,y,s in [(77,393,'Rover course'),(83,182,'PV1'),(191,182,'PV2'),(188,301,'Crew yard'),(245,292,'Mission Control'),(40,324,'Hub')]:
    if s.startswith('PV'):rect(x-4,y-4,34,17,white)
    text(x,y,s,10,'b',ink)
plot([(0,0),(-82,44),(-117,44)],'NOTES',ink,None,.8,False,False)
plot([(151,-43),(161,-4),(221,-4)],'NOTES',ink,None,.8,False,False)
text(313,450,'N ↑',13,'b',ink);scale(47,100,100)
text(32,62,'Study north up    /    Hub at local site (91, 231) m',9,'m',gray)
note(387,478,371,'Use PV2 for annual demand','The scheduled six-person Purdue site with 12 in above the hub uses 2,839 MWh per year. PV1 supplies an estimated 1,930 MWh. At least 1,470 more modules at PV2 would close the annual energy gap before storage losses. The plan shows the full second field to improve winter output.')
table(380,['Proposal','Panels','kWp DC','MWh/yr'],[111,74,90,98],[['PV1','3,120','1,372.8','1,930'],['PV2','3,120','1,372.8','1,930'],['Mound','0','0','0'],['Total','6,240','2,745.6','3,860']],20,387)
note(387,253,371,'How the rows fit','Each 134 × 134 m plot has 30 rows, four banks per row and 26 portrait modules per bank. Allow 1.134 × 1.762 m per panel with 20 mm gaps and 2.25 m between banks. Rows face study south at 34° on 4.30 m spacing. The central cross aisle adds 1.50 m after row 15. The minimum nominal plot margin exceeds 3 m.')
note(387,144,371,'Reserve 4,320 m² on the level top','Three 1,440 m² rectangles avoid the central air service strips. They carry no panel count or load. Review settlement, snow, wind, drainage, anchorage, fall protection, fire access and structure before siting equipment here.')
end()
start(2,'Fourteen perimeter landings remain','The two closed pockets were inside the mound. Both cover depths now have one continuous top and no interior cutouts.')
rect(32,109,390,384,'#f6f8f7')
X,Y,k=226,321,2.44
plot(crest['foot'][0],'GRADE','#b89763','#efe4cd',.7,write=False)
plot(crest['rim'][0],'CREST','#c7aa79','#fffaf0',.5,write=False)
for x,y,a,b in R['links']:plot([(x,y),(a,b)],'LINK','#9aaeb9',None,1.8,False)
for b in R['bays']:
    x,y=b['mid'];w,d=(8.5,4.3)if b['yaw']else(4.3,8.5)
    plot(pts(x-w/2,y-d/2,w,d),'DECK',gray,sand if b==p else '#cadce7' if b['z']=='C'else '#a8d2c8',.46)
    marker(x-w/2+.25,y-.25,b['tag'],.62)
for i,t in enumerate(p['routes']['pair']):plot(t['path'],'ROUTE-'+'AB'[i],[blue,red][i],None,2.15,False)
for tag,(x,y)in R['exits'].items():
    circ(x,y,1.55,'LANDING',teal);marker(x+1,y+2,tag,.9)
for tag,x,y,*_ in A:m.add_circle((x,y),.48,dxfattribs={'layer':'RISER'})
for x,y,s in [(69,414,'WEST'),(328,414,'EAST'),(207,144,'SOUTH'),(196,450,'N   /   ROVER')]:text(x,y,s,9.5,'m',gray)
scale(49,128,20)
key(33,84,blue,'A   /   64.5 m');key(143,84,red,'B   /   57.5 m');key(253,84,teal,'Landing')
text(33,61,'PW-01   /   Example of two routes through the core',9,'m',gray)
note(441,477,318,'What changed','P08 replaces C-X2A and C-X2B with closed gallery ends. The two 12 × 4.6 m pockets are absent from the site plan, model and both STEP cover surfaces. The other core landings, C-X5A and C-X5B, open toward the north side gaps. Each farm keeps four perimeter landings.')
table(365,['Longest core path','P07','P08'],[175,70,73],[['Nearest threshold','18.5 m','52.0 m'],['One segment lost','31.0 m','64.5 m']],23,441)
note(441,266,318,'Route check','All 82 room centers have paths via opposite room doors to two separate local thresholds. Each pair uses distinct gallery junctions. PW-01 has the longest remaining path in the blocked-link check. The farm maximum stays at 53 m with a blockage.')
note(441,160,318,'Occupancy review remains open','Paths stop 1.5308 m above grade. Verify stairs or ramps, assistance, fire separation, smoke, travel distance and independent discharge to safety. The rover lock carries no exit credit. These paths do not establish compliance or authorize an occupied test.')
end()
start(3,'December still needs another supply','Purdue full service   /   12 in above the hub   /   Two ground fields   /   No panels or power credit on the mound')
key(33,477,teal,'PV1 and PV2');key(140,477,ink,'Site input');key(247,477,red,'Energy shortfall');text(750,477,'Monthly energy   /   MWh',10,'m',gray,240,'r')
for val in (0,100,200,300,400):
    y=293+val*.38;rect(75,y,678,.6,line);text(65,y-3,str(val),9,'m',gray,40,'r')
for i,t in enumerate([r for r in rows('PV-months')if r[0]=='12']):
    x=82+i*56.2;a,b=float(t[3]),float(t[7]);h=293
    rect(x,h,18,b*.38,teal);rect(x+20,h,18,a*.38,ink)
    if a>b:rect(x,h+b*.38,18,(a-b)*.38,red)
    text(x+9,276,'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[i],10,'b',red if a>b else ink)
note(32,243,345,'December at the site inputs','The two arrays would supply 2,745.6 kWp × 2.27 kWh/kWp/day, or 6,233 kWh/day. The site needs 7,639 kWh/day. The gap is 1,406 kWh/day or 43.6 MWh over the month. Another 1,408 modules at the same yield would close the average December gap. No space is assigned for those modules.')
note(408,243,350,'Separate off-grid estimate','A second estimate allows 520 Wp per daily kWh delivered at outlets. It compares 5,280 kWh/day with 7,387 kWh/day of end use, a gap of 2,107 kWh/day. This check uses the loads before the distribution allowance to avoid counting losses twice. The two gaps are alternatives.')
rect(32,62,728,69,ice)
para(44,113,704,'Sources and limits    /    West Lafayette monthly estimates at 34° from SolarPosition.org. Annual output uses 1,406 kWh/kWp. Rounded monthly rates differ slightly. The Trina Solar NEG9R.28 data sheet supplies a representative 440 W envelope. See Power-sources.csv for links. Check surveyed azimuth, shade, snow, temperature, clipping, storage and coincident hourly demand before sizing a supply. The monthly estimate cannot establish continuous operation.',10)
end()
c.save()
marker(-71,55,'P08   /   CONCEPT   /   METERS   /   +Y STUDY NORTH',2.2)
marker(-67,-224,'P04   /   2 x 3120 MODULES AT 440 W   /   NO CREST PANELS',2.4)
marker(-67,-230,'FUTURE-NO-PV OUTLINES SHOW RESERVED AREA ONLY',2.4)
doc.saveas(D/'C-1601.dxf')
