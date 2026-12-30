from plan import *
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
c=Canvas(str(D/'ASTRO-USA_Solar17.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Solar generation and EVA access')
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

from pathlib import Path

L=data('site12');A=data('air14')['stacks'];R=data('radial12');C=data('cover13')[0]
doc=ezdxf.new('R2010');doc.units=ezdxf.units.M;m=doc.modelspace()
for layer,n in [('RIM',3),('TOE',33),('FARM',4),('CORE',5),('ROUTES',8),('LOT',2),('FENCE-PLANNING',8),('SERVICE',1),('NOTES',7),('RAMP',6),('PROFILE',1),('AL',4),('ROVER',2),('PV1',151),('PV2',151),('W',153),('E',153),('IW',153),('IE',153),('S',153)]:
    doc.layers.add(layer,color=n)
def mark(x,y,t,h=1):m.add_text(t,height=h,dxfattribs={'layer':'NOTES'}).set_placement((x,y))
def box2(x,y,w,d):return [(x,y),(x+w,y),(x+w,y+d),(x,y+d)]
def poly(r,stroke=None,fill=None,lw=.7,closed=True):
    path=c.beginPath();path.moveTo(*r[0])
    for a,b in r[1:]:path.lineTo(a,b)
    if closed:path.close()
    c.setLineWidth(lw);c.setStrokeColor(color(stroke or white));c.setFillColor(color(fill or white))
    c.drawPath(path,stroke=bool(stroke),fill=bool(fill))
def ln(a,b,u,v,cl=ink,w=1):poly([(a,b),(u,v)],cl,None,w,False)
def add(r,k,closed=True):m.add_lwpolyline(r,close=closed,dxfattribs={'layer':k})
def start(i,title,sub):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,577,'ASTRO-USA    /    PURDUE SEARCH     +     ZUCROW     /     ZR7 P09   ·   ZC01 P05',10,'m',teal)
    text(760,577,'17   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    30 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
    text(760,23,f'{i}  /  6',9,'m',teal,90,'r')
def pill(x,y,t,v,n,fill=ice,w=174):
    rect(x,y,w,76,fill);text(x+11,y+56,t,9,'m',gray,w-21);text(x+11,y+29,v,19,'h',ink,w-21);text(x+11,y+11,n,9.3,'r',gray,w-21)
def val(n):return f'{float(n):,.2f}'
def sign(n):return f'{float(n):+,.2f}'
def bar(y,label,n,maxv,cl):
    text(32,y+3,label,10.6,'b',ink,168);rect(207,y,465,14,ice);rect(207,y,465*n/maxv,14,cl)
    text(755,y+2,val(n),11,'m',cl,74,'r')
start(1,'December power at Zucrow','Six crew   /   66 growing bays   /   Full service   /   12 inches of soil over the hub   /   744 hours')
for j,(a,b,h)in enumerate([('DEMAND','236.79 MWh','7.64 MWh per day'),('SOLAR AC','259.88 MWh','109.75% of demand'),('AFTER SHIFTING','+5.53 MWh','90% round trip, uncapped'),('STORAGE TEST','12.5 MWh','Full at start, 3.00 at end')]):
    pill(32+j*185,412,a,b,h,mint if j==2 else ice)
text(32,381,'Why add panels to both the ground and the cover?',16,'h')
text(755,382,'AC MWh',10,'m',gray,80,'r')
for j,(t,v,h)in enumerate([('Previous fields',166.63456,gray),('Previous + cover',206.80986,gray),('Larger fields alone',219.70315,blue),('Larger fields + cover',259.87845,teal)]):
    bar(348-29*j,t,v,270,h)
x=207+465*236.794875/270;ln(x,251,x,369,gold,1.6);text(x,236,'236.79 MWh load',9,'b',gold,140,'r')
text(32,213,'How much energy reaches the loads?',15,'h')
y=para(32,190,344,'The fields supply 219.70 MWh and the cover supplies 40.18 MWh. The site uses 84.32 MWh immediately. The remaining 175.56 MWh can deliver at most 158.01 MWh after storage losses. This leaves 5.53 MWh above the 152.48 MWh due in hours with too little sun.')
note(414,213,340,'Why retain backup?','The margin is small. An 80% round trip gives a 12.03 MWh deficit. Even at 90%, a dim month or three snow-covered days can exhaust the example battery. More storage can move earlier energy into December if the bank has sufficient usable charge.')
rect(32,60,728,54,mint);text(44,94,'DESIGN BASIS',9.2,'m',teal)
para(44,76,694,'Use 10,042 proposed 440 W modules. Keep an independent supply until site weather, reserve and recharge trials support a change.',10.3,ink)
end()
start(2,'Two fields and five banks on the mound','Zucrow is the preferred plot we hope to secure and build on. This plan is hypothetical. The site has not been confirmed or secured.')
def view(x,y,k,r,stroke=None,fill=None,lw=.7,closed=True):
    poly([(x+k*u,y+k*v)for u,v in r],stroke,fill,lw,closed)
def site(r,*args):view(101,304,.699,r,*args)
def roof(r,*args):view(550,363,1.88,r,*args)
boundary=[(x-91,y-231)for x,y in L['trace']];add(boundary,'FENCE-PLANNING');site(boundary,teal,'#edf5f2',1.1)
for k,n,x,y,w,d,area,gap,xx,yy in L['records']:
    r=box2(xx,yy,w,d);add(r,'LOT');site(r,gray,{'H':white,'RV':sand,'Y':sand,'MC':teal}.get(k,'#cfdfeb'),.55)
    mark(xx+1,yy+1,k,1.4)
for k,z in [('TOE','foot'),('RIM','rim')]:
    for r in C[z]:
        add(r,k);roof(r,gold,'#d8c299'if k=='TOE'else '#f5e7cb');site(r,gold,'#d8c299' if k=='TOE'else '#f5e7cb',.24)
for k,i,j,x,y,w,d,n,*_ in rows17():
    r=box2(x,y,w,d);add(r,k)
    if k.startswith('PV'):site(r,None,blue)
    else:roof(r,None,blue if k not in ['IE','IW']else teal);site(r,None,ink)
for k,x,y,*_ in A:
    m.add_circle((x,y),.47,dxfattribs={'layer':'SERVICE'})
    c.setFillColor(color(red));c.circle(550+x*1.88,363+y*1.88,3,stroke=0,fill=1)
for b in R['bays']:
    x,y=b['mid'];a,d=(2.15,4.25)if b['yaw']%180==0 else (4.25,2.15)
    add(box2(x-a,y-d,2*a,2*d),'CORE'if b['z']=='C'else 'FARM')
for x,y,u,v in R['links']:add([(x,y),(u,v)],'ROUTES',False)
for label,x,y,w in [('PV1',77,199,46),('PV2',182,201,46),('Rover course',51,408,66),('Yard',162,277,32)]:
    rect(x,y,w,15,white);text(x+4,y+4,label,9,'b',ink,w-8)
text(154,481,'01  /  SITE',10,'m',teal);text(335,481,'02  /  COVER',10,'m',teal)
ln(302,154,302,491,line)
ln(34,119,69,119,ink,1.5);text(34,103,'50 m',9,'m')
text(32,82,'Fence concept follows the plot outline only.',10,'b',ink,258)
text(32,64,'North up   /   Site hub (91, 231) m   /   PV1 gap 4.53 m',9,'r',gray,258)
for x,y,w,txt in [(418,433,69,'West · 378'),(616,433,64,'East · 378'),(519,214,69,'South · 468'),(521,380,60,'2 × 153')]:
    rect(x,y,w,13,white);text(x+3,y+3,txt,9.7,'b',ink,w-6)
text(732,462,'N ↑',12,'b',teal)
ln(331,234,369,234,ink,1.4);text(331,219,'20 m',9,'m')
text(745,216,'Red dots mark air services',9.4,'b',red,141,'r')
note(329,179,204,'Ground fields','Two 142 m squares. Each has 38 rows of four 28-panel tables at 3.615 m pitch. The center aisle gains 1.50 m. Each field totals 1.873 MWp.')
note(553,179,207,'Upper array','108 tables at 3.71 or 4 m pitch. The closest edge is 2.30 m from the rim and 3.13 m from a service axis. Prove safe access and an independent load path.')
mark(-72,-236,'C-1701   ZUCROW   HUB AT (0,0)   NORTH +Y   METERS   STUDY ONLY',2.25)
end()
start(3,'How far does the battery last?','Compare the same 12.5 MWh usable battery starting full on December 1. Each line follows the hourly state of charge.')
q=load('Earth',12)[-744:];p=(ground()+cap())[-744:];snow=p.copy();snow[408:480]=0
for j,(title,a,col)in enumerate([('Typical December',p,teal),('Dim December',.71*p,gold),('Snow on Dec 18–20',snow,red)]):
    rect(75+220*j,477,16,4,col);text(98+220*j,475,title,10.5,'b',col)
for f in [0,5,10,12.5]:
    y=300+12*f;ln(78,y,744,y,line,.8);text(70,y-3,'%g'%f,10,'m',gray,36,'r')
for a,col in [(p,teal),(.71*p,gold),(snow,red)]:
    state=dispatch(q,a,12500,12500)[0]
    poly([(78+666*j/744,300+.012*v)for j,v in enumerate(np.r_[12500.,state])],col,None,1.45,False)
text(32,461,'MWh',9,'m',gray)
for j in range(0,31,5):text(78+666*j/31,280,'Dec '+str(j+1),9,'m',gray)
cases=rows('December');tests=rows('December-dispatch')
tr=[]
for k,t in [('P05','Typical'),('Crest isolated','Fields only'),('Dec 18 to 20 snow','Snow · 72 hours'),('Dim December','Dim month'),('PV1 lost','One field offline')]:
    row=next(r for r in cases if r[:2]==['12',k]);b=next(r for r in tests if r[:4]==['12',k,'12.5','100.0'])
    tr.append([t,val(row[3]),sign(row[8]),val(row[10]),val(row[11]),val(b[5]),b[-1]])
table(255,['Supply case','PV','Net margin','Min. start','Max. draw','Unserved','Short hours'],[156,78,100,91,100,100,103],tr,22)
para(32,99,722,'All energy columns use MWh. Net margin is the shift-adjusted balance before capacity limits. Minimum start and maximum draw describe unconstrained storage. Unserved energy and short hours use the example battery. A full battery spills 16.15 MWh in the typical month and ends with 3.00 MWh. Validate power limits, aging, low temperature, reserve and annual recharge in Stage 18.',10.2)
end()
start(4,'Two doors at the rover port','The north hatch serves the rover. The east EVA door leads outdoors. One outer compartment serves both routes in turn.')
def top(r,layer,fill,stroke=ink,closed=True,lw=.8):
    add(r,layer,closed);view(113,-7,9.04,r,stroke,fill,lw,closed)
top(box2(-5,44.24,10,10),'ROVER',ice,gray)
top(box2(-1.85,48,3.7,5),'ROVER',gray)
top(box2(-1.35,44.24,2.7,3.6),'ROVER','#e0b479')
top(box2(-2,38.75,4,5.49),'AL',sand)
top([(-2,41.495),(2,41.495)],'AL',None,ink,False,1.4)
top(box2(2.2,41.61,2.95,2.63),'RAMP',mint,teal)
top(box2(3.05,44.24,2,9.26),'RAMP',mint,teal)
top([(2.14,42.26),(2.14,43.46)],'AL',None,red,False,3.2)
for tag,a,b,u,v in ramp():
    top(box2(a,51.5,b-a,2),'RAMP',sand if tag[0]=='L'else mint,teal)
    text(113+(a+b)*4.52-6,476,tag,9,'b',teal,15)
top([(0,39.3),(0,42.86),(4.05,42.86),(4.05,52.5),(31.65,52.5)],'ROUTES',None,teal,False,1.3)
text(37,496,'APRON  /  10 × 10 m',9,'m',gray)
text(172,496,'EAST TO GRADE   →',10,'m',teal);text(397,494,'N ↑',11,'b',blue)
for x,y,v,a in [(47,451,'Rover',91),(44,407,'Sleeve',98),(42,379,'Outer',94),(44,355,'Inner',94)]:
    text(x,y,v,9.4,'b',gray);ln(x+34,y+3,a,y+3,gray,.65)
ln(134,381,187,381,red,1);text(191,378,'Separate east EVA hatch',10,'b',red)
ln(159,420,187,420,teal);text(191,416,'Raised path along the apron',10,'b',teal)
text(191,355,'Return through the existing dock opening.',10,'r',gray,244)
note(454,478,300,'Shared outer chamber','A 1.20 × 2.10 m opening is reserved in the east wall. The rover sleeve stays on the north axis. The inner door separates the habitat. Require pressure verification, independent hatch interlocks, dust isolation and loss-of-power recovery. No simultaneous transfer.')
text(32,312,'Ramp elevation',15,'h');text(757,313,'Elevation enlarged   /   Horizontal dimensions in meters',9,'m',gray,392,'r')
def xx(x):return 76+(x-3.05)*22.4
def yy(v):return 209+39*v
ln(35,209,757,209,gray,.8)
ln(xx(3.05),yy(F),xx(5.05),yy(F),teal,3)
for k,a,b,u,v in ramp():
    ln(xx(a),yy(u),xx(b),yy(v),teal if k[0]=='R'else gold,3)
    ln(xx(a),yy(u)-3,xx(a),207,line)
    text((xx(a)+xx(b))/2-10,(yy(u)+yy(v))/2+13,'7.20'if k[0]=='R'else '2.00',10,'m',teal if k[0]=='R'else gold)
    add([(a,78+u),(b,78+v)],'PROFILE',False)
add([(3.05,78+F),(5.05,78+F)],'PROFILE',False)
add([(2,78),(33,78)],'PROFILE',False)
mark(3.05,82,'RAMP PROFILE 1:1   GRADE AT Y=78   X AS PLAN',.7)
mark(5.6,41.5,'EAST EVA DOOR',.55);mark(-10,46,'SLEEVE',.65)
text(32,264,'+1.531',10,'m',gray)
text(33,191,'Deck',10,'m',gray);text(746,191,'Grade',10,'m',gray,80,'r')
note(32,159,342,'Access to the ground','Three 7.2 m sloped runs descend 1.5308 m at 7.09% (1 in 14.11). Gross width is 2 m. Allow 2 m for each level landing. The end landing is shown as a surface marker. Verify rail returns, turn space, ice protection and a stretcher trial.')
note(409,159,345,'Rover movement stays separate','The east ramp clears the toe by 1.40 m. The raised path starts only 0.05 m beyond the nominal 6 m vehicle lane. Check the swept path, barriers, impact loads and parked rover access. Give the ramp no emergency egress credit.')
end()
start(5,'Beyond the Purdue site','The Moon and Mars estimates use separate hypothetical equatorial sites and ground arrays. Each demand trace uses 12 inches of cover.')
tr=[]
for w,d,k,n,kw,j,m2,q,p,s,b,u in rows('Offworld-options'):
    if d!='12':continue
    tr.append([w+' · '+('Fixed'if k[0]=='F'else 'Tracking'),f'{int(n):,}',j,f'{float(kw):,.1f}',f'{float(m2):,.0f}',val(p),val(u)])
table(485,['Array','Panels','Rows','kWp DC','Plot m²','AC MWh','Storage MWh'],[149,84,70,98,93,111,123],tr,26)
para(32,333,728,'Use 104-panel rows. Add the smallest number of rows that balances every one of 12 equal time bins after storage losses. Storage shows the largest draw across the repeating full record. The offworld panel count is a 440 W electrical equivalent. Flight modules and landings need their own design.',10.5)
note(32,259,337,'Moon   /   8,505 hours','The fixed array encounters 354 consecutive zero-output hours with 112.71 MWh of load. A 10° horizon plus heavier dust extends shadow to 393 hours. That case loses 715.21 MWh across the study even before storage limits. Resolve local lighting and independent supply first.')
note(408,259,350,'Mars   /   16,488 hours','The annual total masks a 30-day dust storm. The maximum draw in the impaired fixed case rises from 9.23 to 255.89 MWh despite a positive annual balance. Compare cleaning and alternate sources before allocating the battery. Tracking needs a parked-array contingency.')
rect(32,63,726,72,ice)
text(43,115,'ONE AIRLOCK INVENTORY   /   STAGE 14 GAS BASIS',9.5,'m',teal)
para(43,94,698,'The 20.09 m³ outer chamber loses 1.005 m³ of cabin-equivalent gas per complete exchange at an assumed 95% recovery. Two exchanges in Lunar A would lose about 0.492 kg of oxygen and 0.830 kg of nitrogen before leakage. A connected, equalized rover need not vent a full chamber. Recalculate for measured free volume, suits, pump performance and purges.',10.1,ink)
end()
start(6,'Calculation basis and review limits','Use the report with the hourly files, dimensional schedules and model notes in the review package.')
note(32,476,343,'Solar resource and array losses','West Lafayette monthly DC yields at 34° and 67° set the energy scale. December at 67° uses 2.62 kWh per kWp per day. The reference includes temperature and 8% system loss. A synthetic day shape apportions 67% to beam and 33% to diffuse irradiance. Each hour averages six steps.')
note(32,350,343,'Geometry and electrical model','Project the row shadow and obstructed sky onto the next table. Apply 5% December panel snow loss, 3% extra cover loss, 96% inversion, 1.20 DC/AC clipping and 99% availability. Meter the load at the original source inputs. The roof thermal model and EVA auxiliaries still need updates.')
note(411,476,347,'Pressure boundary at the new door','For the 2.52 m² opening, multiply internal minus external absolute pressure by gross area. Against vacuum, 0.5, 1 and 2 atm inside give 127.67, 255.34 and 510.68 kN outward. At 1 atm outside, 0.5 atm inside reverses the first load. These are load cases only. Keep the lunar set point separate.')
note(411,350,347,'Verification before use','Check seals, frame stresses, pressure cycling and the outer chamber under independent engineering review. Confirm ramp geometry with suits, assisted return and an immobilized rover at ambient pressure. Obtain survey, geotechnical, wind, snow, service, fire, drainage and electrical reviews.')
rect(32,237,728,1,line);text(32,211,'Linked references',15,'h');text(757,212,'Select any title to open its source',10,'r',gray,317,'r')
refs=[
('SolarPosition   /   West Lafayette monthly yields','https://solarposition.org/solar/west-lafayette-us/'),
('SolarPosition   /   Irradiance and losses','https://solarposition.org/methodology/'),
('Trina Solar   /   Vertex S+ module envelope','https://static.trinasolar.com/sites/default/files/Datasheet%20NEG9R.28.pdf'),
('PVWatts V8   /   Inverter reference values','https://developer.nlr.gov/docs/solar/pvwatts/v8/'),
('pvlib   /   Infinite row shading concepts','https://pvlib-python.readthedocs.io/en/stable/_modules/pvlib/bifacial/infinite_sheds.html'),
('NASA   /   Lunar surface power','https://ntrs.nasa.gov/citations/20180004489'),
('NASA   /   Mars solar resource','https://ntrs.nasa.gov/citations/19910057365'),
('NASA   /   InSight dust and power history','https://science.nasa.gov/resource/insights-power-generation-after-landing-and-spring-2022/'),
('NASA   /   Quest airlock compartments','https://www.nasa.gov/international-space-station/quest-airlock/'),
('U.S. Access Board   /   Ramp screening guidance','https://www.access-board.gov/ada/guides/chapter-4-ramps-and-curb-ramps/')]
for j,(t,url)in enumerate(refs):
    x=32+j//5*379;y=182-j%5*25
    text(x,y,'%02d'%(j+1),9.8,'m',teal);text(x+26,y,t+'  ↗',10,'b',blue,315)
    c.linkURL(url,(x,y-3,x+337,y+11),relative=0,thickness=0)
end();c.save()
doc.saveas(D/'C-1701.dxf')
save('References','Basis,URL',refs)
save('EVA-interfaces','Element,Hub X m,Hub Y m,Elevation m,Nominal width m,Function',[
    ['South boundary',0,38.75,F,1.2,'From north tunnel'],['Inner divider',0,41.495,F,1.2,'Isolate outer chamber'],['Rover port',0,44.24,F,1.2,'Telescoping sleeve'],['East EVA port',2.14,42.86,F,1.2,'Separate outer chamber exit'],['Turn to north',4.05,42.86,F,2,'Raised deck'],['Turn to east',4.05,52.50,F,2,'Start landing'],['Grade landing center',31.65,52.5,0,2,'End of exterior path']])
save('EVA-door-loads','Inside atm abs,Outside atm abs,Delta kPa,Area m2,Net force kN positive outward',[[i,o,101.325*(i-o),2.52,101.325*(i-o)*2.52]for o in [0,1]for i in [.5,1,2]])
