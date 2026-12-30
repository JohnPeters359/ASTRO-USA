"""Generate the printable thermal review from the same case tables used by the site."""
import csv,json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
D=Path('primary-habitat/thermal')
def rows(f):return list(csv.reader((D/(f+'.csv')).open(encoding='utf-8-sig')))[1:]
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Thermal15.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   15   /   Habitat heating and cooling')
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
def start(i,label,title,desc):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,575,'ASTRO-USA     /     PURDUE SEARCH     /     15     +     THERMAL SYSTEMS',10,'m',teal)
    text(760,575,label.upper(),10,'m',gray,240,'r')
    text(31,536,title,29,'h')
    text(32,512,desc,11,'r',gray)
    rect(32,39,728,.9,line)
    text(32,21,'ZR7 P07   /   29 DEC 2026     •     Concept study only. Requires engineering review before sizing or operation.',9,'r',gray)
    text(760,21,f'T–15    /    {i:02} of 06',10,'m',teal,130,'r')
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
def num(t):return f'{float(t):,.1f}'
data=json.loads(Path('website/thermal15.js').read_text().split('=',1)[1].strip().rstrip(';'))
runs=data['runs'];p=[r for r in runs if r['id']=='ZR7'];old=[r for r in runs if r['id']=='ZR1']
def tag(r):return r['w']+'  /  '+r['level'].lower()
start(1,'01   /   Decision sheet','How much heat must the habitat move?','Peak thermal loads and conditioning electricity for the six-person, three-wing farm at a constant 22 °C.')
table(490,['Hub cover','Heat kW','Cool kW','Trim kW','HVAC kW','Sink kW','HVAC MWh','ZR1 MWh'],[150,76,78,78,84,78,95,89],[[tag(r),*[num(r['m'][k])for k in ['heat','cool','trim','electric','sink','annual']],num(o['m']['annual'])]for r,o in zip(p,old)],24)
note(32,223,345,'Purdue winter','At Zucrow the 12 in cap cuts peak gross heating from 120 to 27 kW in the normal year. The same cover limits passive losses from the farm. Annual conditioning electricity rises by about 50 MWh despite the smaller winter peak.')
note(404,223,356,'Moon and Mars','Most of the modeled benefit occurs with the first 12 in above the hub. The covered cases are cooling dominated. Compare soil properties, openings, radiation protection and structural capacity before choosing a depth.')
rect(32,54,728,72,mint)
para(44,106,699,'Read across one row. Heat and cool are gross demands. Trim is the heat still needed after simultaneous recovery. The sink rejects the unused cooling load and compressor work. Each peak occurs independently. Both MWh columns use 8,760 hours. HVAC electricity includes electric trim and cooling. Fans are counted separately in the total bus.',10.6,ink)
end()
start(2,'02   /   Model inputs','Level cover and the occupied envelope','One hub elevation sets the entire cap. The uncovered case leaves all outer surfaces exposed.')
table(490,['Component','Crown m','12 in depth m','3 ft depth m','Boundary treatment'],[160,89,113,108,258],[
['Central hub','6.090','0.305','0.914','Sets the cap elevation'],['82 barrels','4.900','1.495','2.104','16 central, 22 per wing'],['Passages','4.755','1.640','2.250','1,031.75 m combined length'],['Airlock','4.750','1.645','2.254','Keep exterior approach clear'],['Exits + sleeve','—','0','0','Exposed interface allowance']],22)
note(32,332,345,'Geometry and access','The 23,544 m² proxy uses cylindrical barrels, galleries, hub, lock and opening allowances. Keep 16 escape cuts, the rover sleeve and five terrestrial mast corridors clear. No new hardware has been placed. The 11,031 m² ZR1 control has 14 core and 26 farm barrels. It uses the same meal schedule for comparison and cannot supply this full menu.')
note(407,332,350,'Wall and cover','The 1D wall uses a 28 kJ/m²·K liner, 0.12 m²·K/W inside film, R 3.1 panels, R 0.72 at interfaces and R 0.12 at soil contact, all in SI units. Ten cells store heat in the cover. A deep boundary represents 20% of buried area. A 0.025 W/m²·K bridge applies throughout. Edge losses need a 3D check.')
table(194,['Soil model','k  W/m·K','MJ/m³·K','Solar fraction absorbed','Deep reference K'],[153,107,95,201,172],[['Earth','1.300','2.00','0.75 × 0.78','284.15'],['Moon','0.019','1.03','0.87 × 0.78','250'],['Mars','0.039','1.10','0.78 × 0.78','211']],21)
para(32,86,724,'The first factor is absorptance and the second represents projected area. Exposed panels use 0.32 × 0.32. The solver balances conduction, convection, absorbed sunlight and infrared exchange with sky and ground every hour. No sunlight enters the rooms.',10.4)
end()
start(3,'03   /   Hourly loads','Winter heat and summer rejection','Monthly means for ZR7 at Purdue. The lines share a scale and show gross heating, cooling and electrical conditioning power.')
for i,(title,col)in enumerate([('Heating',red),('Cooling',blue),('Electric',teal)]):
    rect(469+i*102,483,16,3,col);text(491+i*102,481,title,10,'b',col)
for i,r in enumerate(p[:3]):
    a=46+i*245;text(a,480,r['level'],14,'h')
    for v in [0,100,200,300]:
        yy=337+v*.41;rect(a+20,yy,192,.65,line);text(a+16,yy-3,str(v),8.5,'m',gray,25,'r')
    for j,col in enumerate([red,blue,teal]):
        c.setStrokeColor(color(col));c.setLineWidth(1.95);pt=c.beginPath()
        for k,m in enumerate(r['bins']):
            xx=a+20+192*k/11;yy=337+m[j]*.41
            if j==0:text(xx-2,321,'JFMAMJJASOND'[k],9,'m',gray)
            (pt.lineTo if k else pt.moveTo)(xx,yy)
        c.drawPath(pt)
table(302,['72 h event','Heat kW','Trim kW','Cooling kW','HVAC kW','Reject kW','HVAC kWh'],[178,82,77,96,94,89,112],[[v[2]+'  /  '+['exposed','12 in','3 ft'][i//2],*map(num,v[3:])]for i,v in enumerate([v for v in rows('Purdue-weather') if v[0]=='ZR7'])],20.8)
note(32,133,345,'Boundary conditions','NOAA airport monthly highs and lows drive a synthetic day at 40.4° N. The separate stress year reaches −20 °F and 120 °F for the cold and hot events. Use local design weather and measured soil data for equipment selection.')
note(406,133,350,'Air exchange','Earth has a 60 L/s outside stream with 65% sensible recovery and an extra 60 L/s during one hour daily. Moisture exchange assumes a 50% RH interior. Vacuum and Mars use a lock gas allowance only.')
end()
start(4,'04   /   Off-world cases','A cold surface can still require cooling','Nominal ZR7 peaks, separate weather stresses and indicative one-sided radiator areas. Each area uses hourly net rejection.')
def test(r,case):return next(t for t in r['tests']if t[0]==case)
table(489,['Location','Heat kW','Cool kW','Stress heat','Stress cool','Clean m²','Dust m²'],[149,83,85,107,100,97,107],[[tag(r),*map(num,[r['m']['heat'],r['m']['cool'],*test(r,'Weather')[1:3],*r['rad']])]for r in p[3:]],23)
note(32,300,345,'Lunar night and shadow','The 8,505 h trace spans approximately 12 synodic cycles. An idealized equator sees up to 1,361 W/m². Ground varies from 100 to 390 K. The separate shadow case removes sunlight and sets the deep boundary to 105 K. There is no exterior convection.')
note(406,300,350,'Martian seasons and airborne dust','The 16,488 h trace uses a 24.66 h sol, a 211 K air reference, ±16 K season and ±29 K daily swing. During a separate 30 Earth-day dust event, only 12% of modeled sunlight reaches the site and convection increases by half. Stress columns are whole-period peaks in kW.')
rect(32,61,728,113,ice)
text(44,147,'Keep heat rejection outside the berm',15,'h',teal)
para(44,126,696,'A shaded 315 K panel views 85% sky and 15% ground with 8% residual sunlight. Net flux equals emissivity times the Stefan–Boltzmann difference less absorbed solar flux. The clean pair for emissivity and absorptance is 0.88 and 0.15. Deposited dust changes it to 0.72 and 0.60. Reserve a separate clear field with shading, inspection access and cleaning trials. The areas exclude piping, pumps, downtime and redundancy. Verify heat lift and COP before layout.',10.5)
end()
start(5,'05   /   Uncertainty','Where the design assumptions matter','One change at a time for Purdue under the 12 in cap. Both peak power and energy are shown to distinguish short events.')
tests=[v for v in p[1]['tests'] if v[0] not in ['Weather','Lights out','Standby','Door traffic','Lower gains','High gains']]
table(489,['Case','Heat kW','Cool kW','HVAC kW','Annual MWh','Trim kW','Reject kW'],[153,88,93,94,117,90,93],[[v[0],*map(num,v[1:])]for v in tests],19)
note(32,231,346,'Heat movement','Lower and higher k halve and double soil conductivity. Dry and wet cases also change heat capacity. Tight and poor contacts use 0.01 and 0.65 m²·K/W. A thin flank applies 35% of the local cover depth. The weak panel case reduces wall R to 1.5. Check settlement, drainage, bridges and contact on a representative section.')
note(406,231,350,'Recovery and equipment','Separate sensible and moisture demands allow heating and cooling at the same hour. Recovery is limited to the smaller of gross heat or 75% of cooling. The no-recovery run disables this transfer. Low COP replaces 3 with 2. Control temperatures, freeze protection and actual recovery limits still need equipment data.')
para(32,86,720,'The model includes 260 case rows across both layouts. Repeating the nominal runs with 20 cells and 30 min time steps changes annual electricity by at most 0.29%. This checks solver consistency. Validation requires measured temperatures, vapor and power.',10.4)
end()
start(6,'06   /   Stage 16 inputs','Electricity, outages and cold start','Conditioning demand is already included in the coincident modeled bus. Keep startup and outage cases separate from normal power.')
fault=[v for v in rows('Faults-startup') if v[0]=='ZR7'];bus=[v for v in rows('Stage16-handoff')if v[0]=='ZR7']
table(488,['Location','Bus peak kW','Bus MWh','Trip kWh','Usual kWh','Start kW','Drift K in 1 h'],[144,103,96,86,86,87,126],[[tag(r),*map(num,[b[8],b[9],f[-2],f[-1],f[6]]),f'{float(f[8]):+.2f} to {float(f[9]):+.2f}']for r,b,f in zip(p,bus,fault)],20.7)
note(32,254,349,'Six hours without lights','Trip and usual kWh compare conditioning in the same six hours of largest envelope loss. Vapor stays high for this test. Cold start assumes 90 kJ/m²·K of effective mass, a 5 to 22 °C rise in 12 h and a weather-stressed hold load. Drift divides one hour of net energy by bulk capacity. Local limits may be reached much earlier.')
note(406,254,350,'Power schedule','P07 farm lighting and auxiliaries draw 5,184 kWh per day and peak at 227.5 kW. The menu adds 6.9–8.2 kWh per day. Fans, galley and other equipment are in the bus. Use hourly supply and reconcile all allowances with the electrical inventory. Add missing standby systems, conversion losses, reserves and redundancy.')
rect(32,51,728,82,mint)
text(44,112,'Trace the calculations',13,'h',teal)
para(44,94,699,'Use Stage16-handoff.csv with each hourly ZIP, Faults-startup.csv and the methods in the review package. Thermal-sources.csv links to NOAA USW00014835, EnergyPlus, NASA temperature, surface and dust references, InSight soil data and crop energy balance research. All results are preliminary and do not establish pressure, occupancy, food or flight safety.',10.4,ink)
end();c.save()
