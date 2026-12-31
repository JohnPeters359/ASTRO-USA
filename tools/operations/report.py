from register import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Operations22.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Stage 22 crew operations and Mission Control')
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
def table(y,heads,rr,widths,h=23,x=32):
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
def start(i,title,sub):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,577,'ASTRO-USA    /    PURDUE SEARCH     +     ZUCROW     /     ZR7 P11   ·   ZC01 P05',10,'m',teal)
    text(760,577,'22   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    30 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
    text(760,23,f'{i}  /  5',9,'m',teal,90,'r')
def pill(x,y,t,v,n,fill=ice,w=174):
    rect(x,y,w,76,fill);text(x+11,y+56,t,9,'b',gray,w-21);text(x+11,y+29,v,19,'h',ink,w-21);text(x+11,y+11,n,9.3,'r',gray,w-21)
def call(y,title,message,fill=mint):
    rect(32,y,728,64,fill)
    text(44,y+43,title,12,'b',teal if fill==mint else gold)
    assert para(44,y+26,700,message,10.1,ink)>y-6
def duo(y,title,left,title2,right,cutoff):
    assert min(note(32,y,349,title,left),note(411,y,349,title2,right))>cutoff
def fmt(x,d=1):return f"{x:,.{d}f}"
W=data('watch-data');R=data('route-data');A=data('radial12')
url='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
def href(x,y,label,link,width):
    text(x,y,label,10.4,'b',teal,width);c.linkURL(link,(x,y-3,x+width,y+13),relative=0,thickness=0)
start(1,'Mission Control has direct access to 112 views','Stage 22   /   Zucrow concept   ·   Six crew, three farm wings and two staffed ground roles')
for i,(k,v,n)in enumerate([('DESK REGISTER','3,987 tags','122 stations, 12 pinned trends'),('SENSOR POINTS','1,665','Plus 1,210 monitor packages'),('CAMERA VIEWS','112','15 previous and 97 proposed'),('GROUND WATCH','49.5 h / day','Person-hours before relief')]):
    pill(32+184*i,417,k,v,n,mint if i==2 else ice)
duo(387,'What the ground operator sees','Select an operational view at any hour. No crew approval is required. When a feed fails, its picture goes blank. Ground telemetry holds its last sample on loss of the link. Available views return on recovery without replaying commands.','What stays local','The crew still approves changes to cabin lighting. Keep local alarms and manual protection independent. Exclude berths, hygiene, changing, private calls and care spaces from every view. The public simulator uses no audio, footage or live hardware.',275)
table(268,['Coverage','Views','Scope'],[
['Farm wings','66','One per bay across the west, east and south wings'],
['Core and tunnels','14','Ten shared work areas and four connecting tunnels'],
['Perimeter','14','All landing approaches, with no exit credit'],
['Lock and mobility','6','Entry, sleeve, EVA, ramp, rover approach and track'],
['Solar','8','Two pads, transfer corridor and five roof sectors'],
['Yard and ground','4','Yard, response lane, control entrance and apron']],[200,77,451],23)
href(32,79,'Open the camera desk',url+'#control/ground/cameras',181)
href(253,79,'Inspect the sensor register',url+'#control/ground/sensors',193)
href(510,79,'Trace a blocked route',url+'#habitat/operations',187)
end()
start(2,'Run the watch and verify each signal','The 3,987 tags include 571 status entries and 429 equipment records. A tag can contain several values or no measurement.')
duo(477,'Ground building · 20 entries','Select MC to review air, light, oxygen, pressure, particulates, leak status, power, backup, communications and alarms. CAM-105 points at the exterior entrance. CAM-106 covers the apron. Keep displays and personal information out of view.','From a room to the camera desk','Select a station or search for a tag. Check its unit, simulated time and trend. Use the camera link to inspect a corresponding CAD view. Four-view mode follows the selection and lets the operator assign three more channels.',367)
table(354,['Test','What to exercise','Expected desk behavior'],[
 ['Overnight','Advance to 22:00','No camera permission or sleep lockout'],
 ['One camera','Drop CAM-112','One blank channel and a signal alarm'],
 ['One air node','Fail AIR-MC','All three values show missing data'],
 ['Ground link','Drop the data link','Video blanks and readings show age'],
 ['Recovery','Restore link and signal','Fresh values and available views resume'],
 ['Authority','Request a light change','Crew can accept or decline the change']],[145,236,347],24)
duo(162,'Turnover and communications','Change watches at 06, 14 and 22. Allow 15 minutes of overlap per seat. Two people across 24 hours plus overlap total 346.5 hours weekly. Log headcount, deferred tasks, faults, failed paths and independent voice checks.','Physical acceptance still needed','Use an access-controlled relay separate from the public site. Verify camera framing with doors open and closed. Check source time, accuracy, unit, calibration, delay, power backup and a local cross-check for each critical measurement.',48)
end()
start(3,'The longest core detour ends at a threshold','The graph covers 82 starting rooms, 363 segments and 14 perimeter landings. No route has verified discharge to grade.')
def stroke(x,y,u,v,col,w):
    c.setLineWidth(w);c.setStrokeColor(color(col));c.line(x,y,u,v)
def point(x,y,r,col):
    c.setFillColor(color(col));c.circle(x,y,r,fill=1,stroke=0)
cx,cy,sc=211,346,2.42
def xy(x,y):return cx+x*sc,cy+y*sc
rect(32,151,358,344,ink)
for x,y,u,v in A['links']:stroke(*xy(x,y),*xy(u,v),'#668091',1.9)
for k,(x,y,u,v) in R['grade']['foot'].items():rect(*xy(x,y),(u-x)*sc,(v-y)*sc,'#ef8958'if k in ('W-X1A','S-X1B','E-X1B','S-X1A')else '#648397')
for b in A['bays']:
    x,y=b['mid'];w,h=(8.4,4.27) if abs(b['yaw'])==90 else (4.27,8.4)
    rect(*xy(x-w/2,y-h/2),sc*w,sc*h,'#9cb7c3'if b['z']=='C'else '#508893')
for p in A['exits'].values():point(*xy(*p),2.6,white)
r=R['rooms']['PW-01'];h=r['edge'][2]
for a,b in zip(h,h[1:]):stroke(*xy(*a),*xy(*b),'#70ffe1',2.9)
point(*xy(*h[0]),4,'#ffcb52');point(*xy(*h[-1]),4,'#70ffe1')
stroke(*xy(*r['cut'][0]),*xy(*r['cut'][1]),'#ff7144',4)
text(45,476,'PW-01   /   SEGMENT 330 CLOSED',9.6,'m',white,235)
text(334,476,'NORTH',9.6,'m',white,47)
text(45,164,'Orange marks overlapping ramp studies',9.2,'r',white,275)
note(411,470,345,'PW-01 and WT-01','A single blocked segment increases the worst core distance from 52.0 to 64.5 m. The example at left follows PW-01 to C-X5B. Distances start at room centers and exclude furniture and queues.')
note(411,361,345,'Single failures','All 29,766 room and segment combinations retain a local path. The farm maximum rises from 40.5 to 53.0 m. All 296 single local landing closures also retain an alternate.')
note(411,257,345,'Shared hazards','The two core thresholds sit 30 m apart. Losing both leaves all 16 core rooms dependent on another wing, 54.0 to 92.5 m away. Those paths share tunnels and receive no escape credit.')
call(66,'Hold expansion pending discharge review','Confirm door operation under power loss, smoke separation, protected routes, accessible travel, signage, independent lighting, an outdoor assembly location and assisted return. Repeat the test with a primary route obstructed.',sand)
end()
start(4,'Resolve two conflicts before fitting the ramps','The shaded dimensions describe preliminary footprints only. Site rights, final grading and emergency access remain open.')
table(490,['Layout screen','Rise','Required length','Available','Finding'],[
 ['Straight, 1:12','1.531 m','24.47 m','12 or 16 m','Too long at all 14 cuts'],
 ['Folded, 1:13','1.531 m','10.63 m','12 or 16 m','Two overlapping pairs'],
 ['Folded width','—','4.40 m','4.60 m','0.20 m total to spare'],
 ['Existing EVA','1.531 m','3 x 7.2 m','2 m wide','Check 7.09% runs']],[149,87,134,120,238],25)
duo(330,'Southwest and southeast corners','W-X1A intersects S-X1B. E-X1B intersects S-X1A. Each overlap is 19.36 m². Stagger the cuts or move the approaches and repeat the full clearance study. Include rails, drainage, retaining walls, edge protection and service routes.','Rover sleeve and EVA door','Both paths share the outer lock. The EVA approach comes within 0.05 m of the vehicle lane. Review a protected buffer before transfer trials. Check the 1.2 m nominal hatch and ramp turns with inert equipment and an assisted return mock-up.',212)
duo(207,'Windowless crew routines','Rotate the three pairs through work and exercise. Reserve 22 to 06 for sleep. Test matched Moon, Mars and blank periods with a visible simulation label and local blackout. Verify eye-level light and spectrum independently of the dimmer value.','Gravity yard and rescue','Limit the 15 by 10 m test cell to inert loads. Assign separate field supervision, a spotter and qualified rescue personnel. Prove the retrieval plan, alternate communication and medical access before considering any participant trials.',101)
text(32,77,'Review basis',10,'b',gray)
href(130,77,'US Access Board · Ramps', 'https://www.access-board.gov/ada/guides/chapter-4-ramps-and-curb-ramps/',160)
for i,no in enumerate([36,37,38]):href(323+141*i,77,'OSHA 1910.'+str(no),'https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.'+str(no),129)
end()
start(5,'December remains sensitive to cloudy weather','Earth model   /   31 days   ·   12 inches of soil with roof PV   ·   Stage 21 hourly traces with added continuous loads')
for i,(k,v,n)in enumerate([('CAMERA LOAD','1.68 kW','112 units at 15 W each'),('ADDED AT SOURCE','47.96 kWh/day','New cameras and night watch'),('VIDEO TRAFFIC','560 Mbps','4 Mbps each plus 25%'),('CLOUD CASE GAP','56.74 MWh','Includes overnight desks')]):pill(32+184*i,414,k,v,n,sand if i==3 else ice)
q=[r for r in W['power'] if r[0]==12 and r[2]==31 and r[3]not in ['Earlier P11','Cameras']]
table(395,['Weather and load','Need, kWh','PV, kWh','PV / need','Low, kWh','Gap, kWh'],[[('Base'if r[1]=='base'else 'Cloud')+' / '+r[3].replace('Watch plus ','watch + '),fmt(r[6],0),fmt(r[7],0),fmt(r[8],1)+'%',fmt(r[9],0),fmt(r[11],0)]for r in q],[206,111,107,99,107,98],23)
duo(204,'What the increments cover','The 97 added cameras take 36 kWh daily at the source. The two desks, displays and room loads add 1.45 kW overnight for eight hours. Allow 2 or 5 kW more to test uncertain equipment. The critical schedule drops video and ground desks.','Where soil coverage thins','At 36 inches of cover, open projected sky is 0.87% at the hub, 9.38% at F-E12, 48.79% at the EVA door, 59.29% at the dock and 97.05% at the ramp. Survey openings and depth after erosion. These geometry results give no radiation dose.',99)
text(32,72,'A separate 24-hour watch backup would need about 162 kWh AC or 350 kWh nameplate in the planning case. No allocation is confirmed.',10,'r',gray)
end()
c.save()
