"""Produce the static baseline report from the same model that runs in the explorer."""
from pathlib import Path
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D=Path('primary-habitat/handover')
from winter import js
import math
g=js('handover-data')
base='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
for k,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/artifacts/'+path))
pdf=Canvas(str(D/'ASTRO-USA_Handover27.pdf'),pagesize=(792,612),invariant=1)
pdf.setTitle('ASTRO-USA  /  Zucrow builder handover  /  Stage 27')
pdf.setAuthor('ASTRO-USA  /  Concept review')
ink='#102e43';teal='#00685e';gray='#40576a';gold='#ffd16a';rule='#dbe4e9';light='#f0f5f8';pale='#e2f3ee';white='#ffffff';brown='#89521d'
def txt(x,y,t,s=11,f='r',co=ink,w=728,right=False,url=None):
    t=str(t)
    s=min(s,s*w/max(.1,pdfmetrics.stringWidth(t,f,s)))
    assert s>=8.45,(t,s)
    pdf.setFont(f,s);pdf.setFillColor(HexColor(co))
    (pdf.drawRightString if right else pdf.drawString)(x,y,t)
    if url:
        width=pdfmetrics.stringWidth(t,f,s)
        xx=x-width if right else x
        pdf.linkURL(url,(xx,y-2,xx+width,y+s),relative=0,thickness=0)
        rect(xx,y-2,width,.47,co)
def rect(x,y,w,h,co):
    pdf.setFillColor(HexColor(co));pdf.rect(x,y,w,h,stroke=0,fill=1)
def para(x,y,w,s,size=11,col=gray,stop=40):
    words=''
    for n in s.split()+[None]:
        add=words+' '+n if words and n else n
        if n and pdfmetrics.stringWidth(add,'r',size)<w:words=add;continue
        assert y>=stop,(s,y)
        txt(x,y,words,size,'r',col,w);y-=size*1.39;words=n
    return y
def page(i,tag,title,sub):
    pdf.bookmarkPage(str(i));pdf.addOutlineEntry(title,str(i))
    rect(32,574,15,10,gold);txt(55,574,'ASTRO-USA   /   SEARCH     +     ZR7 M23     /     ZUCROW HANDOVER',10.3,'m',ink)
    txt(760,574,tag.upper(),10.3,'m',teal,260,True)
    txt(32,532,title,27,'h')
    txt(32,507,sub,11.4,'r',gray)
    rect(32,35,728,.85,rule)
    txt(32,17,'01 JAN 2027    /    COORDINATION ONLY    /    METERS',9,'m',gray)
    txt(397,17,'Open the handover',9.4,'b',teal,190,False,base+'#site/handover')
    txt(760,17,f'STAGE 27     /     {i:02} OF 08',9,'m',gray,200,True)
def tab(y,headers,rows,widths,h=24,x=32,hi=(),left=(0,),size=10.3):
    assert sum(widths)+x<=760.01
    for i,row in enumerate([headers]+rows):
        y-=h;xx=x;sel=i-1 in hi
        rect(x,y,sum(widths),h,ink if i==0 else pale if sel else light if i%2 else white)
        assert len(row)==len(headers)==len(widths)
        for j,(cell,w) in enumerate(zip(row,widths)):
            txt(xx+9 if j in left else xx+w-9,y+(h-size)*.5+1.5,cell,size if i else 9.9,'b' if i==0 or sel else 'r',white if not i else teal if sel else ink,w-18,j not in left)
            xx+=w
    return y
def note(x,y,w,title,content,stop=40):
    txt(x,y,title,13,'h',teal,w)
    return para(x,y-19,w,content,10.6,stop=stop)
def usd(n):return ('−'if n<0 else '')+f'${abs(n):,.0f}'
def mm(n,places=2):return ('−'if n<0 else '')+f'${abs(n)/1e6:.{places}f}M'
def label(r):return str(r['depth'])+' in' if r['depth'] else 'No cover'
def stat(x,y,w,label,amount,sub):
    rect(x,y,w,84,light)
    txt(x+13,y+62,label,10,'m',teal,w-26)
    txt(x+13,y+31,amount,23,'h',ink,w-26)
    txt(x+13,y+12,sub,9.8,'r',gray,w-26)
def done():pdf.showPage()
blue='#336588';red='#b53f27';tan='#e0c08c';sand='#fbf2e0';water='#d8e6ee'
def plot(x,y,k):
    def poly(p,co=ink,fill=None,w=.5,close=True):
        path=pdf.beginPath()
        for i,(u,v)in enumerate(p):
            (path.lineTo if i else path.moveTo)(x+k*u,y+k*v)
        if close:path.close()
        pdf.setLineWidth(w);pdf.setStrokeColor(HexColor(co or white));pdf.setFillColor(HexColor(fill or white))
        pdf.drawPath(path,stroke=bool(co),fill=bool(fill))
    def block(a,b,w,h,color,edge=None):
        poly([(a,b),(a+w,b),(a+w,b+h),(a,b+h)],edge,color)
    def tag(u,v,s,c=ink,sz=9):
        a=x+k*u;b=y+k*v;w=pdfmetrics.stringWidth(s,'b',sz)
        rect(a-w/2-3,b-4,w+6,sz+6,white)
        txt(a-w/2,b,s,sz,'b',c)
    return poly,block,tag
def topmap(bl):
    for a,x,y,w,d,n in g['racks']:bl(x,y,w,d,blue)
def key(x,y,s,c):
    rect(x,y-1,8,8,c);txt(x+14,y,s,9.4,'r',gray)
page(1,'C-2701   /   Site','Zucrow site coordination','This is the preferred plot the team hopes to secure. It is hypothetical, unconfirmed and unsecured.')
rect(32,62,310,425,light)
poly,block,tag=plot(125,255,.785)
poly(g['trace'],teal,pale,1)
for z in g['site']:
    block(z['x'],z['y'],z['width'],z['depth'],{'Y':tan,'RV':sand,'MC':ink,'H':white}.get(z['id'],water),blue)
for r,fill in [(38,tan),(30,sand)]:
    poly([(-29+r*math.cos(t),121+s+r*math.sin(t))for s,a in [(13.5,0),(-13.5,math.pi)]for t in [a+j*math.pi/64 for j in range(65)]],None,fill)
block(*g['track']['approach'],tan)
poly(g['toe'],brown,tan,.38);poly(g['rim'],brown,sand,.38)
topmap(block)
for x,y,t in [(0,-159,'PV1'),(150,-157,'PV2'),(-29,117,'Rover'),(108,-42,'Yard'),(0,-9,'Habitat')]:tag(x,y,t)
poly([(151,-43),(192,-16)],ink,None,.6,False);tag(198,-15,'Control')
txt(224,451,'STUDY NORTH',9,'m',teal)
rect(297,447,1,21,teal);poly([(215,262),(219,271),(223,262)],teal,teal)
rect(230,425,39.25,1.9,ink);txt(276,422,'50 m',9,'m')
txt(358,469,'28.27 acres  /  114,405 m²',21,'h')
para(358,443,400,'The proposed perimeter follows seven image points over about 1,478 m. The boundary, setbacks and road access require a survey. No gates or internal fences are assumed.',10.6)
tab(388,['Area','Plan size, m','Trace gap, m'],[[r['use'],f"{r['width']:g} × {r['depth']:g}",f"{r['gap']:.2f}"]for r in g['site']],[204,98,100],20,358,hi=(2,),size=9.6)
note(358,147,400,'First decision  /  Study permission','Get written permission before site work. Confirm campus use, airport and lab constraints, ground conditions, drainage and services. The schedule and funding model assume no site rights.',76)
txt(358,60,'Z01–Z08     /     Site review worksheet',9.5,'m',teal,url=base+'#site/handover/reviews')
done()
page(2,'A-2702   /   Access','Check the four tunnel connections','The west, east and south wings each have 22 farm bays. The fourth tunnel leads north to the shared transfer lock.')
rect(32,129,417,354,light)
poly,block,tag=plot(240,323,2.53)
block(-74,-73,148,132,white,blue);poly(g['toe'],brown,sand,.6)
for x,y,u,v in g['paths']:poly([(x,y),(u,v)],'#8dabb5',None,2,False)
for k,x,y,w,h,z,*_ in g['bays']:block(x-w/2,y-h/2,w,h,ink if z=='C'else teal)
for p in g['lock'][:1]:poly(p,ink,ink)
for p in g['rover']:poly(p,blue,water)
for p in g['eva']:poly(p,brown,gold)
for k,x,y,a,b,u,v,_ in g['exits']:block(a,b,u-a,v-b,tan,brown)
for j,r in enumerate(g['conflicts']):
    block(r['west'],r['south'],4.4,4.4,red);tag((-38,38)[j],-49,'X'+str(j+1),red)
for u,v,t in [(-51,48,'West'),(51,48,'East'),(0,5,'Core'),(0,-69,'South'),(1,55,'Dock')]:tag(u,v,t)
key(38,109,'Farm bays',teal);key(135,109,'Core',ink);key(212,109,'Ramp studies',tan);key(335,109,'Overlap',red)
txt(468,465,'82 rooms on one level',17,'h')
para(468,442,290,'The room index, A-2301 and C-1701 agree on all 82 room footprints and 363 route segments. Each 21 m side tunnel connects to the core. The south span is 6.75 m and the north span is 7.50 m.',10.4)
note(468,351,292,'North airlock','The rover sleeve faces north. The east door reaches a 2 m wide ramp that drops 1.5308 m in three runs at 7.09%. Both doors use one outer chamber. Keep the vehicle lane and side path separate. The nominal gap is only 0.05 m.',232)
note(468,222,292,'Resolve X1 and X2','W-X1A overlaps S-X1B. E-X1B overlaps S-X1A. Each pair shares 19.36 m² in plan. A straight 24.47 m ramp study exceeds the 12 m and 16 m openings. The folded rectangles reserve space only.',112)
rect(32,49,728,39,sand)
txt(43,65,'All 14 exits still need an accepted route to a safe destination. Neither north port earns independent discharge credit.',10.6,'b',brown,706)
done()
page(3,'C-2703   /   Registration','Match the cover and solar layers','The hub is (0, 0) on the drawings and (91, 231) m on the plot grid. Multiply DXF coordinates by 1,000 for STEP.')
rect(32,197,324,284,light);poly,block,tag=plot(194,352,2.04)
block(-74,-73,148,132,white,blue);poly(g['toe'],brown,tan);poly(g['rim'],brown,sand)
for (key0,x,y,w,d,n),(_,l,s,u,v)in zip(g['racks'],g['sweeps']):
    if not key0.startswith('PV'):
        block(l,s,u-l,v-s,None,brown);block(x,y,w,d,blue)
for _,x,y,*_ in g['risers']:block(x-.7,y-.7,1.4,1.4,red)
for x,y,t in [(-52,37,'378'),(52,37,'378'),(0,-43,'468'),(-22,7,'153'),(22,7,'153')]:tag(x,y,t)
key(37,176,'Upper table',blue);key(146,176,'Sweep travel',brown);key(259,176,'Air point',red)
note(376,462,384,'Three files for the open case','Load ZR7 M23, ZC01 M23 and Ground.step. Keep the native origins. PV1 and PV2 each include 152 tables and 4,256 modules. Mission Control is already in ZC01. Its standalone detail uses a local origin at (+147, −46) m.',360)
note(376,356,384,'Six files for either covered case','Add one P08 skin, one P09 upper panel layer and the matching P11 upper brushes. Select 12in or 3ft for both geometry files and Upper12 or Upper36 for the drives. The separate control model and local brush detail are for comparison only.',247)
note(376,239,384,'Clearance still needs design','The 108 upper tables carry 1,530 panels. Cleaner envelopes stay at least 2.01 m from the rim and ground drives 2.81 m inside the fields. Confirm service paths, anchoring and airflow at all five air points.',159)
tab(150,['Cover','Crest m','PV top m','Brush top m','West / east m','South m','North m'],[[str(r['depth'])+' in',f"{r['topCover']:.4f}",f"{r['topPV']:.4f}",f"{r['topSite']:.4f}",'0.50 / 0.50','0.50','8.90']for r in g['extent'][1:]],[77,93,108,119,138,94,99],21)
para(32,68,724,'Pad margins use the toe of the cover. Bare STEP margins are 9 m west and east, 6 m south and 4.76 m north. The 232-face skins omit backfill, retaining structure and the trial deck. Verify the sections before placing equipment.',10.2)
done()
page(4,'S-27   /   Review','Keep the load paths separate','The provisional deck budget and the direct-cover model use different supports, elevations and loaded areas.')
txt(32,469,'Independent deck   /   10,603.07 m² flat projection',14,'h',teal)
def mn(v):return f'{v/1000:.2f}'
tab(453,['Depth','Case','Soil MN','Panels MN','Deck MN','Weather MN','Total MN','Mean kPa'],[[str(r['depth'])+' in',r['case'],mn(r['soil_kN']),mn(r['pv_dead_kN']),mn(r['deck_kN']),mn(r['wind_down_kN']+r['pond_kN']+r['snow_kN']),mn(r['total_kN']),f"{r['mean_kPa']:.2f}"]for r in g['loads']],[70,93,90,97,85,105,94,94],22,hi=(1,3),left=(0,1))
para(32,325,725,'The Earth screen uses 1,800 or 2,100 kg/m³ soil, 180 kg/m² deck mass, vertical wind, snow and, when wet, ponding. Check 4.22 MN lateral wind separately. Excludes the side slopes and retaining works. The trial deck adds 0.92 m and could raise the 36-inch sweep equipment to 10.34 m. Air openings already reach 10.50 m. Recheck every elevation.',10.4)
note(32,249,344,'Direct cover   /   Stage 20 frame','At 1 atm inside and outside, wet cover gives 386.41 MN total downward force at 12 inches and 473.85 MN at 36 inches. This includes frame gravity and varying fill over the 6,962.64 m² crown projection. Never add these totals to the independent deck.',140)
note(32,130,344,'Pressure boundary','P11 uses 80 mm walls with 40 mm raised rings. Its Earth and site sweeps flag 60 negative reactions. Reconcile the restraint model, joints, buckling, fatigue and load combinations before accepting any pressure.',40)
txt(402,249,'EVA door   /   2.52 m²',13,'h',teal)
tab(232,['In atm','Out atm','Δ kPa','Force kN'],[[r['inside_atm'],r['outside_atm'],f"{r['difference_kPa']:.3f}",f"{r['outward_kN']:.2f}"]for r in g['pairs']],[77,82,94,105],19,402,size=9.9)
para(402,82,358,'Absolute pressures. Positive force acts outward. The vacuum cases are calculations only. The lunar operating pressure remains undecided.',10.1)
done()

page(5,'E-27   /   Energy','December storage and backup','One 90-day mission starts December 1. Annual dispatch includes the operating farm, camera load, night watch and brush cycles.')
w=g['winter'];base12=w[2];dim=w[3]
for i,(a,b,c)in enumerate([('ARRAY WITH COVER','4.418 MWp','10,042 modules at 440 W'),('WORKING BANK','28.00 MWh','16.128 MWh usable at 12 or 36 in'),('DIM DECEMBER','56.73 MWh','12 in case, 200 hours with gaps')]):stat(32+247*i,402,234,a,b,c)
tab(385,['Cover','Sun','Load MWh','PV MWh','PV / load','Low MWh','Gap MWh','Hours short'],[[label(r),r['solar'],mn(r['decLoad']),mn(r['decPV']),f"{r['pct']:.1f}%",mn(r['low']),mn(r['short']),r['shortHours']] for r in w],[83,94,94,96,82,89,91,99],20,hi=(2,3),left=(0,1),size=9.9)
txt(32,224,'Usable charge   /   12 inches of cover',13,'h',teal)
for j in [0,8,16]:
    y=95+j*6.2;rect(63,y,300,.72,rule);txt(55,y-3,str(j),9,'m',gray,22,True)
for r,col in [(dim,brown),(base12,blue)]:
    vals=[r['start']]+[m[3]for m in g['daily']if m[0]==12 and m[1]==r['solar']and m[2]<=31]
    poly,_,_=plot(63,95,1);poly([(300*i/31,x*.0062)for i,x in enumerate(vals)],col,None,1.9,False)
key(65,69,'Reference',blue);key(155,69,'71% sunlight',brown)
txt(364,68,'Dec 31',9,'m',gray,70,True);txt(43,204,'MWh',9,'m',gray)
note(392,224,368,'Read by hour','The reference 12-inch bank opens at 13.56 MWh and closes December at 4.96 MWh. With December PV at 71%, it first misses load in hour 121. Supplemental demand reaches 59.18 MWh over the year. Separate protected banks remain reserved.',125)
para(392,112,368,'A storage-only sensitivity gives a 139.44 MWh working nameplate floor for that dim year at 85% round trip and 57.6% usable. This assumes the same converter and cyclic year. It is not a procurement target. Confirm backup and utility service.',10.2)
done()
page(6,'O-27   /   Operations','What a six-person run still needs','The reference balances assume mature crops and a stocked pantry. The 90-day figures are modeled and require measured confirmation.')
rs=[r for r in g['resources']if r['depth']==12]
tab(476,['Case','Menu energy','O₂ after losses','O₂ need kg','N₂ need kg','Water L'],[['Scheduled harvest'if r['mission']=='base'else 'West farm offline',f"{r['kcal_pct']:.1f}%",f"{r['O2_after_losses_pct']:.1f}%",f"{r['O2_need_kg']:.2f}",f"{r['N2_need_kg']:.2f}",f"{r['water_L']:,.0f}"]for r in rs],[166,120,133,102,104,103],28,hi=(0,))
for i,(title,body)in enumerate([
 ('Food and supplies','The 1,360 active trays produce an estimated 1.85 million kcal against a 1.64 million kcal menu. About 139.6 kg of food is already in stock. Confirm harvest timing, processing losses, reserves, supplements and nutrient adequacy.'),
 ('Oxygen and water','The base estimate reaches 99.55% net oxygen before losses and 91.86% afterward. It still needs about 72 kg of carbon dioxide feed and 16,753 L of makeup water. Record all deliveries, returns, leakage, rejection and inventory changes.'),
 ('Air distribution','In the Stage 20 west drying outage, 29 zones reach saturation, with the first at minute six. The finer case flags 30. Verify drying redundancy, local circulation, alarms and abnormal recovery against the installed equipment.'),
 ('Mission Control','The control room has two staffed seats. Test backup voice and power, timestamps, full watch coverage and handovers. Verify camera sightlines and privacy controls. Obtain the research determination before involving participants.')]):
    x=32+(i%2)*376;y=359-(i//2)*127
    note(x,y,352,title,body,y-108)
rect(32,48,728,74,pale);txt(45,100,'Before making a self-sufficiency claim',13,'h',teal)
para(45,81,695,'Define the mission boundary and success criteria before the trial. Report imported food, supplements, gases, water, energy, labor, parts and treatment supplies with the starting and ending inventories. Track downtime and uncertainty.',10.6)
done()
page(7,'Z01–Z14   /   Before works','Site and design decisions','Open issues for the preferred Zucrow plot. Each row points to a detailed request in Evidence-register.csv.')
first=[
 'Obtain written permission for study access and the proposed use.',
 'Tie the boundary to survey control. Map rights, utilities and setbacks.',
 'Coordinate testing, exclusions, plume, noise, vibration and response.',
 'Check surveyed heights, lifting equipment, glare and filing decisions.',
 'Confirm grades, foundation conditions, settlement and groundwater.',
 'Determine disturbed area, discharge paths and stormwater coverage.',
 'Obtain written power, data, fire, water and discharge capacity.',
 'Verify gate and road ties, apparatus turns, loading and muster space.',
 'Record authorities, classification, code scope and signed releases.',
 'Reconcile cap levels, support loads, earthwork and drainage.',
 'Confirm pressure standards, penetrations and failure reviews.',
 'Resolve X1 and X2 and show each accessible discharge to safety.',
 'Site the battery plant, switchgear, backup and protective systems.',
 'Close 31 material items with coordinated drawings and specifications.']
def grid(y,rows,notes):
    return tab(y,['Ref','Responsible role proposed','Evidence for review'],[[r['id'],r['lead'],s]for r,s in zip(rows,notes,strict=True)],[55,189,484],23,hi=(0,8),left=(0,1,2),size=10.1)
grid(478,g['reviews'][:14],first)
note(32,105,723,'Site coordination to prioritize','The response strip stops 1 m short of the pad, 8 m from the crew yard and 41 m from Mission Control. The transfer strip stops 12 m from PV2. These separations describe planned rectangles. Confirm the actual routes, gates and grades before assigning them to vehicles or emergency use.',40)
done()
page(8,'Z15–Z24   /   Before use','Commissioning and release evidence','The proposed leads below cannot substitute for the actual authority, named reviewer or signed acceptance record.')
grid(480,g['reviews'][14:],[
 'Collect authorized inspection and unoccupied test records.',
 'Witness unpressurized fit, access, interlocks and recovery.',
 'Verify metered demand, low-sun coverage, transfer and restart.',
 'Record air balancing, habitat conditions and water acceptance.',
 'Demonstrate sensor accuracy, alarms, independent links and privacy.',
 'Obtain occupancy decisions and demonstrate assisted evacuation.',
 'Confirm staffing, research review, consent and emergency limits.',
 'Measure complete crop cycles, reserves, intake and supplemental needs.',
 'Close metered gas and water accounts through mission and recovery.',
 'Compare observed performance with declared boundaries and limits.'])
txt(32,204,'Reference links for the review team',13,'h',teal)
for i,(k,name,url)in enumerate(g['refs']):
    txt(32+(i//5)*376,182-(i%5)*17,name,10,'b',teal,354,url=url)
rect(32,48,728,44,light)
para(43,74,700,'Confirm applicability, jurisdiction and current requirements with the reviewers. Maintain private decision records with the assigned person, source revision, acceptance criteria, test results, date and retest status. All 24 items remain open.',10.4)
done()
pdf.save()
