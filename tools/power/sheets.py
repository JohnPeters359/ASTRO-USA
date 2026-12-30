"""Generate the printable electrical review from the same case tables used by the site."""
import csv,json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
D=Path('primary-habitat/power')
def rows(f):return list(csv.reader((D/(f+'.csv')).open(encoding='utf-8-sig')))[1:]
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Power16.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   16   /   Electrical demand and distribution')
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
def num(t):return f'{float(t):,.1f}'
import ezdxf
from ezdxf.enums import TextEntityAlignment as Align
def start(i,title,sub):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,576,'ASTRO-USA    /    PURDUE SEARCH    /    ELECTRICAL SYSTEMS     +     ZR7 P08',10,'m',teal)
    text(760,574,'E–16'+str(i).zfill(2),13,'b',blue,160,'r')
    text(31,536,title,28,'h')
    text(32,512,sub,11,'r',gray)
    rect(32,40,728,.85,line);text(32,21,'STAGE 16   /   29 DEC 2026     •     For engineering review only. No construction, energization, occupancy or flight release.',9,'r',gray)
    text(760,21,f'{i:02}  /  08',10,'m',teal,110,'r')
def spot(x,y,w,label,value,sub):
    rect(x,y,w,82,ice);text(x+12,y+62,label,9.6,'m',teal,w-24)
    text(x+12,y+32,value,23,'h',ink,w-24)
    text(x+12,y+12,sub,9.4,'r',gray,w-24)
def foot(y,body,height=65):
    rect(32,y,728,height,mint)
    assert para(44,y+height-20,702,body,10.5,ink)>y-7,body
def key(r):return r[0]+' / '+('bare' if r[1]=='0'else r[1]+' in')
a=rows('Stage17-18-inputs');t=rows('Load-cases');u=rows('Transition')
def elist(f):return [r for r in rows(f)if r[:2]==['Earth','12']]
start(1,'What must the power system deliver?','Six crew, 16 core bays, three 22-bay farms and the north rover connection. The reference case is Purdue with 12 in over the hub.')
for i,(l,v,s)in enumerate([('FULL SERVICE','358.4 kW','Highest hourly input'),('STRESS TEST','437.9 kW','Weather and coincident loads'),('ISOLATED CORE','35.9 kW','One protected input remains')]):spot(32+i*247,407,234,l,v,s)
table(386,['Site / cap','Full kWh/day','Full kW','Stress kW','Core kW','Core MWh¹','Mixed MWh¹'],[132,104,94,97,85,104,112],[[key(r),*map(num,[r[2],r[3],r[7],r[8]]),*[f'{float(x)/1000:.2f}'for x in r[9:11]]] for r in a],21)
para(32,157,726,'¹ Maximum consecutive 72-hour input energy. Mixed uses six hours of lights-out drying across the whole site followed by 66 hours of core isolation. Both are model demands before battery aging, usable depth, temperature, reserve or recharge constraints.',10.3)
foot(53,'The normal Purdue average is 7,779 kWh per day, including 251 kWh in conversion losses. Keeping the crop lights staggered matters. If every bank runs together under the stress assumptions, the site reaches 664 kW. Rapid whole-habitat warm-up can demand more still. Do not select service capacity from the normal peak alone.',72)
end()
start(2,'How the duty cycle becomes a load','Normal Purdue day with the 12 in cap. The first three terms are the existing farm schedule, already inside the source total.')
farm=rows('Farm-clock')
tab=[]
for k,n in zip('WES',['West','East','South']):
    r=[v for v in farm if v[0]==k]
    tab.append([n,'22',num(sum(float(v[2])for v in r)),num(7.26*24),num(.88*24),num(sum(float(v[5])for v in r)),num(max(float(v[5])for v in r))])
tab+=[['All wings','66','4,597.5','522.7','63.4','5,183.5','227.5']]
table(490,['Farm','Bays','LED kWh','Pumps kWh','Controls kWh','Total kWh','Peak kW'],[118,72,106,114,116,110,92],tab,21)
text(32,357,'Each wing peaks at a different time',15,'h',teal)
for i,(w,col)in enumerate(zip('WES',[blue,teal,gold])):
    rect(490+91*i,358,13,8,col);text(509+91*i,357,{'W':'West','E':'East','S':'South'}[w],10,'b',col)
for k in [0,100,200,250]:
    rect(69,217+k*.45,684,.6,line);text(61,214+k*.45,k,9,'m',gray,31,'r')
for h in range(24):
    y=217;x=73+28.4*h
    for w,col in zip('WES',[blue,teal,gold]):
        raw=next(v for v in farm if v[0]==w and int(v[1])==h);height=float(raw[5])*.45
        rect(x,y,21,height,col);y+=height
    text(x+2,202,f'{h:02}',9,'m',gray)
text(34,338,'kW',9,'m',gray);text(753,182,'LOCAL HOUR   /   FULL SERVICE',9,'m',gray,260,'r')
note(32,154,346,'Preserve the pump allowance','Each bay carries ten 33 W tower pumps and 40 W of controls. Across 66 bays that is 24.42 kW continuously. Lighting follows the assigned start time and photoperiod for each crop. All lamps together would raise the farm to 362.1 kW.')
note(409,154,350,'Measure the difference','The three wing maxima sum to 243.7 kW, above their coincident peak. Meter each wing and inhibit simultaneous lamp restoration. Confirm actual lamp inputs, standby power and pump head before committing to hardware.')
end()
def drawing(num,title):
    global doc,ms
    doc=ezdxf.new('R2010');doc.units=0;ms=doc.modelspace()
    for n,col in [('NORMAL',5),('LEG_A',3),('LEG_B',30),('NOTES',7)]:doc.layers.add(n,color=col)
    dt(32,540,'E-16%02d    ASTRO-USA   /   '%num+title,17,ink)
    dt(32,515,'FUNCTIONAL SINGLE LINE   |   NTS   |   CONCEPT ONLY   |   NO INSTALLATION OR ENERGIZATION',9,red)
def layer(col):return {blue:'NORMAL',teal:'LEG_A',gold:'LEG_B'}.get(col,'NOTES')
def dt(x,y,s,h,col,mid=False):
    label=s.replace('·','/').replace('–','-').replace('₂','2')
    ent=ms.add_text(label,dxfattribs={'height':h*.7,'layer':layer(col)})
    ent.set_placement((x,y),align=Align.CENTER if mid else Align.LEFT)
def ln(x,y,u,v,col=ink,thick=1.5):
    c.setStrokeColor(color(col));c.setLineWidth(thick);c.line(x,y,u,v)
    ms.add_line((x,y),(u,v),dxfattribs={'layer':layer(col),'lineweight':50 if thick>2 else 25})
def node(x,y,w,h,label,cap,col):
    rect(x,y,w,h,ice)
    for a1,a2,b1,b2 in [(x,y,x+w,y),(x,y+h,x+w,y+h),(x,y,x,y+h),(x+w,y,x+w,y+h)]:ln(a1,a2,b1,b2,col,1)
    for s,sz,dy,ft,cl in [(label,11,h*.5+3,'b',col),(cap,9.3,h*.5-11,'r',ink)]:
        size=min(sz,sz*(w-12)/fm.stringWidth(s,ft,sz));assert size>8.1,(s,size)
        c.setFont(ft,size);c.setFillColor(color(cl));c.drawCentredString(x+w/2,y+dy,s);dt(x+w/2,y+dy+3,s,size,cl,True)
def saveplate(n,body):
    dt(32,97,body,9,ink);doc.saveas(D/f'E-16{n:02}.dxf')
start(3,'Normal service and protected supplies','Functional single line. M designates an input meter. Source blocks are planned interfaces. Their capacity and independence remain open.')
drawing(3,'NORMAL AND PROTECTED SUPPLIES')
for i,(prefix,tag,col,sub,cap)in enumerate([('Normal','N',blue,'Utility or generation','97% conversion'),('Protected A','A',teal,'Independent source A','94% conversion'),('Protected B','B',gold,'Independent source B','94% conversion')]):
    y=454-122*i
    node(32,y-22,130,44,prefix,sub,col)
    ln(162,y,185,y,col);node(185,y-22,114,44,'M-'+tag+'  /  isolate','Source protection',col)
    ln(299,y,322,y,col);node(322,y-22,114,44,'Path '+tag,cap,col)
    ln(436,y,463,y,col);ln(463,y-34,463,y+34,col,3)
    second=[('FW · FE · FS','Farm power'),('HW · HE · HS','Wing thermal'),('HC · WT','Core and water'),('MC · YD','Ground and yard')] if not i else [('LS-'+tag,'Core ECLSS'),('TC-'+tag,'Core thermal'),('SAFE-'+tag,'Critical services'),('WF-'+tag,'Wing fans')]
    for j,(part,caption) in enumerate(second):
        x=484+142*(j%2);v=y+ (26 if j<2 else -26)
        if j%2==0:ln(463,v,484,v,col)
        else:
            ln(463,y,617,y,col);ln(617,y,617,v,col);ln(617,v,x,v,col)
        node(x,v-19,125,38,part,caption,col)
    text(32,y-44,['N can be lost in core-only mode.','EA carries the complete core if B fails.','EB carries the complete core if A fails.'][i],10,'b',col)
saveplate(3,'Do not tie the protected buses together. Check each source, isolation, conversion and heat path independently.')
foot(53,'Each outgoing block requires its own protection, disconnect and metering review. The normal and protected paths have no assumed parallel connection. Voltage, topology, transfer, grounding, available fault current, protective ratings and conductor sizes require a site-specific design by the responsible electrical engineer.',72)
end()
start(4,'Independent core power and wing shedding','The two paths are functional duplicates. Interrupting the wing branches must leave gas control and local heat removal available.')
drawing(4,'ESSENTIAL SINGLE LINE')
for i,(tag,col)in enumerate([('A',teal),('B',gold)]):
    x=32+375*i;node(x+23,441,307,40,'E'+tag+'   /   protected supply '+tag,'Source meter M-'+tag+'  ·  independent conversion and isolation',col)
    ln(x+176,441,x+176,419,col);ln(x+8,419,x+176,419,col);ln(x+8,419,x+8,196,col,3)
    for j,(label,sub) in enumerate([('LS-'+tag+'   /   oxygen and CO₂','1 generator, 2 removal units, gas control, protected feed'),('LS-'+tag+'   /   mixing and drying','Core air fan and moisture removal with local sensing'),('TC-'+tag+'   /   thermal control','Heat, cooling, coolant transport and independent rejection'),('SAFE-'+tag+'   /   local support','Alarms, data, voice, lighting, cold storage and waste'),('WF-'+tag+'   /   interruptible','Farm fans only. Isolate without dropping core loads.')]):
        y=393-49*j;ln(x+8,y,x+32,y,col);node(x+32,y-19,319,38,label,sub,col)
    dt(x+14,148,'Core path '+tag+' survives opposite feed loss only if all dependencies remain available.',8,col)
saveplate(4,'Core survival assumes successful isolation. The six-hour wet transition still requires normal wing thermal power.')
note(32,143,346,'Loss of either protected source','The surviving path carries 35.9 kW at its modeled core peak in the Purdue 12 in case. At rated oxygen output it reaches 36.4 kW. Those demands exclude starts and fault response. Confirm each path with the other unavailable.')
note(408,143,350,'Loss of normal service','Treat the first six hours separately. The wing thermal panels still need up to 285.4 kW of input in the wet case. Without an alternate N source the modeled transition cannot be credited. Prove safe shutdown before relying on the core case.')
end()
start(5,'Panel schedule for the Purdue reference','Values at load terminals, before conversion. The last two columns show separate panel maxima in the other modes.')
pan=elist('Panel-schedule');names=['West farm','East farm','South farm','West thermal','East thermal','South thermal','Core services','Water and process','Yard and rover','Mission Control','Essential A','Essential B']
tab=[]
for j,r in enumerate(pan[:12]):
    tab.append([r[3]+'   '+names[j],num(r[4]),r[5],num(r[6]),num(r[7]),num(pan[j+12][4]),num(pan[j+24][4])])
table(488,['Panel and service','Full kW','Hour','At peak¹','kWh/day','Stress kW','Core kW'],[186,89,61,96,97,106,93],tab,22)
para(32,182,720,'¹ Demand at normal site peak hour 5,214. Add this column, then apply the three path efficiencies. The full, stress and core columns report separate maxima. The core schedule assumes path B has failed. The mirrored case assigns the same demand to B.',10.2)
foot(54,'The schedule covers 12 panels and 71 functional groups for each case. Farm-branches.csv resolves the nine farm groups into 198 bay groups. Circuit-schedule.csv provides hourly maxima, coincident demand and daily energy. A group can require several physical circuits. No breaker, voltage, cable or panel rating is assigned.',76)
end()
start(6,'When crop support stops','Each row uses severe boundary conditions. Keep the energy for the transition separate from a fully isolated 72-hour event.')
table(490,['Site / cap','Wet kW¹','Wet N kW','Wet A kW','6 h MWh','66 h MWh','72 h MWh'],[142,98,96,94,98,101,99],[[key(r),*map(num,r[6:9]),*[f'{float(r[i])/1000:.2f}'for i in [4,5,3]]]for r in u],21)
para(32,261,722,'¹ Whole wet peak. N and A peaks are independent. Columns for six and 66 hours are segments of the same highest-energy 72-hour window. The first segment retains vapor and fans with lamps and irrigation off. The second protects only the central habitat.',10.4)
note(32,202,345,'Oxygen is a separate limit','At 0.1% leakage per day, a sealed Zucrow whole-volume case with one lock cycle needs 9.509 kg O₂/day. One generator at 9.2 kg/day is short by 0.309 kg/day. Core isolation with no lock cycle reduces that need to 6.554 kg/day. Protect stored gas even with electrical power.')
note(407,202,350,'Reserve and rejection','Two CO₂ units on one path have 7.40 kg/day comparison capacity against 7.176 kg/day demand. Transients remain open. The core process peak is 5.78 kW electric, with 4.55 kW modeled local heat in the reference case. Verify a separate heat sink on each side.')
para(32,76,720,'The six-hour interval is an engineering test assumption. Wet-wing damage, residual transpiration, isolated temperatures, escape and recovery have not been demonstrated. The reserve must also cover feed water, purification, gas losses and byproduct handling.',10.2,red)
end()
start(7,'Cold start and loss of lamp scheduling','A fast whole-habitat warm-up may set the largest temporary demand. These heating loads exclude all other electricity.')
ramp=rows('Warm-up')
table(488,['Site / cap','Hold kW','12 h kW','24 h kW','48 h kW','12 h MWh','LED fault kW'],[136,88,94,91,94,109,116],[[key(r),num(ramp[i*3][3]),*[num(v[5]) for v in ramp[i*3:i*3+3]],f'{float(ramp[i*3][6])/1000:.2f}',num(r[13])]for i,r in enumerate(a)],21)
note(32,245,345,'5 to 22 °C from cold','Stage 15 assumes a 588.6 kWh/K effective capacity. Add the ramp duty to its hold peak, then divide by 0.97 for an electric heater on N. The 12 h energy integrates the earlier hold profile. Longer ramps reuse the hold peak for comparison. Check weather, mass, preheat zoning and starting conditions.')
note(406,245,352,'All lamps together','Replace the staggered power by the connected lamp load in the stress case. Keep the original moisture trace for a short electrical test. Extra light heat increases cooling but can displace heating in extreme cold. Use this only to check a fault.')
foot(53,'No hourly table resolves inrush. At an illustrative 0.85 motor power factor, 660 pumps at 33 W each total 25.6 kVA running. At four times running current the pump group alone reaches 102.5 kVA. Measure actual starts, driver currents, voltage sag and sequencer behavior before selecting any source or protection.',71)
end()
start(8,'Model boundaries and next decisions','Stage 17 needs time-aligned demand. Stage 18 needs both the protected-core and wet-transition cases at the source inputs.')
for j,(l,b1,l2,b2)in enumerate([
('Full service','Keep the seven-day galley, fans, vapor and staggered P07 lighting. Replace the Stage 15 plug estimate with named loads. Use local heat recovery up to 75% of simultaneous cooling and cooling COP 3. The ground building is Earth only.','Peak stress','Use Stage 15 extreme weather, continuous shadow or a Mars dust event. Combine higher service loads, two full oxygen trains and four CO₂ units, COP 2 and no recovery. This tests electrical demand. Gas delivery to the crew is excluded from that test.'),
('Critical operation','Assume a sealed 22 °C core, one working path, no door cycles, 115% crew demand, no farm support and no kitchen service. The core has its own cooling with COP 2. Mars uses the Lunar A gas assumption only for power comparison.','Accounting','Convert N at 97% and each protected input at 94%. Distribution losses are external to the shell. Screen input kVA at 0.92 power factor. Use the Efficiency table for alternatives. No generation or storage production is credited.'),
('Thermal coupling','Evaporation removes sensible heat and creates moisture removal demand once. Include local heat from crew equipment, fans and ECLSS. Transport draws 2.5% of net rejection plus trim, with 0.12 kW per active zone. Heat rejection hardware remains open.','Oxygen generation','Assume 7.5 kWh per kg O₂, 40% local heat and an external balance for byproducts and losses. A DOE electrolyzer comparison informs this assumption. Actual hardware, gas buffering, disposal paths and thermal performance need measured duty data.'),
('Carry the chronological files','Use the 27 individual ZIPs for 8,760 Earth hours, 8,505 lunar hours or 16,488 Mars hours per run. Hour zero starts each local trace. Compare electricity at a common 8,760 h only after aligning weather, time and power boundaries.','Record the evidence','See Power-sources.csv for the NASA gas references, DOE system efficiency and OSHA 1910.303. Review Evidence.csv with the campus electrical team. Obtain utility, isolation, release and hazard data before equipment selection.')]):
    y=469-j*105;note(32,y,346,l,b1);note(407,y,351,l2,b2)
end();c.save()
