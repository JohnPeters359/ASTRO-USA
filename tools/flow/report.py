from publish import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Airflow20.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Stage 20 ventilation and air exchange')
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
def start(i,title,sub):
    c.bookmarkPage(str(i));c.addOutlineEntry(title,str(i))
    text(32,577,'ASTRO-USA    /    PURDUE SEARCH     +     ZUCROW     /     ZR7 P11   ·   ZC01 P05',10,'m',teal)
    text(760,577,'20   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    30 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
    text(760,23,f'{i}  /  7',9,'m',teal,90,'r')
def pill(x,y,t,v,n,fill=ice,w=174):
    rect(x,y,w,76,fill);text(x+11,y+56,t,9,'m',gray,w-21);text(x+11,y+29,v,19,'h',ink,w-21);text(x+11,y+11,n,9.3,'r',gray,w-21)
def call(y,title,message,fill=mint):
    rect(32,y,728,64,fill)
    text(44,y+43,title,12,'b',teal if fill==mint else gold)
    assert para(44,y+26,700,message,10.1,ink)>y-6
def duo(y,title,left,title2,right,cutoff):
    assert min(note(32,y,349,title,left),note(411,y,349,title2,right))>cutoff
def rows(name):return read('flow/'+name)
def f(x,p=2):return format(float(x),f',.{p}f')
def link(x,y,t,url):
    w=fm.stringWidth(t,'b',10.3)
    text(x,y,t,10.3,'b',blue);rect(x,y-2,w,.6,blue)
    c.linkURL(url,(x,y-4,x+w,y+11),relative=0)
site='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
refs=rows('References')
runs={r['Key']:r for r in rows('Cases')+rows('Failure-sensitivity')}
def val(k,n):return float(runs[k][n]or 0)
def v(k,n,d=2):return f(val(k,n),d)
def co(k):return v(k,'Peak cell 1h mmHg')
def tr(k):return v(k,'Tracer left pct',1)+'%'
def rh(k):return 'Saturated' if val(k,'First sat s') else v(k,'Peak RH22 pct',1)+'%'
def speed(k):return v(k,'Mean speed mps',3)
def qr(k):return v(k,'Supply m3h',0)
def rule(x,y,x1,y1,col=line,w=1):
    c.setStrokeColor(color(col));c.setLineWidth(w);c.line(x,y,x1,y1)
def chart(x,y,w,h,keys,low,high,col,labels,title,clip=None):
    text(x,y+h+14,title,12,'b',ink,w)
    xx=lambda t:x+38+(w-48)*t/3600
    yy=lambda u:y+(u-low)/(high-low)*h
    for n in range(5):
        u=low+(high-low)*n/4
        rule(xx(0),yy(u),xx(3600),yy(u))
        text(x+29,yy(u)-3,f(u,0 if u==round(u) else 1),9.1,'m',gray,28,'r')
        text(xx(n*900)-5,y-15,str(15*n),9.3,'m',gray)
    for j,(k,c1) in enumerate(zip(keys,col)):
        data=[(float(a['s']),float(a[labels]))for a in rows('Minute-history') if a['Case']==k]
        for (t,u),(b,g) in zip(data,data[1:]):
            if clip and u>=clip:break
            if clip and g>clip:b=t+(b-t)*(clip-u)/(g-u);g=clip
            rule(xx(t),yy(u),xx(b),yy(g),c1,2.5)
    text(x+10,y-15,'min',9,'m',gray)
def legend(x,y,entries):
    for t,col in entries:
        rule(x,y+3,x+17,y+3,col,3)
        text(x+23,y,t,9.4,'b',col)
        x+=fm.stringWidth(t,'b',9.4)+45
def peakmap(x,y,key,title):
    m=load(key);C=np.load(cache/(key+'-s.npz'))['C'];field=np.zeros(m['mask'].shape)
    field[m['mask']]=C
    ix=np.unravel_index(field.argmax(),field.shape)[0];a=field[ix];step=345/a.shape[0];H=step*a.shape[1]
    text(x,y+H+12,title,12,'b',ink,235)
    text(x+345,y+H+12,'x = '+f(m['xyz'][0][ix])+' m',10,'m',gray,100,'r')
    rect(x-1,y-1,347,H+2,'#0b2030')
    for (i,j),u in np.ndenumerate(a):
        if u:rect(x+i*step,y+j*step,step+.15,step+.15,cmap(u))
    text(x,y-15,'Length 8.14 m    /    Height 3.30 m    /    0.22 m cells',9.1,'m',gray,345)
def cmap(u):
    palette=np.array([[18,62,119],[16,142,164],[97,201,162],[244,216,110],[232,110,49],[159,28,47]])
    t=np.clip((u-2)/1.2*5,0,5)
    return '#%02x%02x%02x'%tuple(int(np.interp(t,np.arange(6),p))for p in palette.T)
start(1,'Where ventilation matters most','Stage 20   /   Airflow, moisture and gas exchange in the P11 layout for six people. Zucrow is a preferred plot that remains unsecured.')
pill(32,407,'EXERCISE  /  DUTY FAN',co('gym-A')+' mmHg','Peak cell, one-hour CO₂',mint)
pill(217,407,'EXERCISE  /  FAN LOSS',co('gym-off')+' mmHg','Room mean is 2.90 mmHg',sand)
pill(402,407,'WHEAT  /  DRYER LOSS','24 min','First saturated cell at 22 °C',sand)
pill(587,407,'OUTER CHAMBER','24.84 m³','Before loose equipment',ice)
text(32,378,'What changes in the six-person mission study',17,'h',ink)
table(364,['Location','Modeled finding','Design follow-up'],[148,272,308],[
['C-A5   Exercise','One-hour local peak exceeds 3 mmHg','Verify backup airflow and exercise interlock'],
['F-W01   Wheat','Main supply alone cannot dry the bay','Budget independent drying and power'],
['U-A3   Sleep','Nearby return leaves 41% original air','Keep supply and return at opposite ends'],
['North airlock','Air crosses the open divider','Test isolation and recovery separately'],
['All volumes','Working estimate rises by 14.9%','Reprice startup gas, leaks and reserves']],24)
duo(194,'Scope of the calculation','The model resolves nine room or door configurations. It includes both exercise and rest, two crop layouts and the separate rover and EVA routes through one shared outer chamber.','What stays fixed','All 465 placements match the baseline. The 624 proposed supply and return planes specify internal air boundaries. This study adds no shell penetrations, support loads or fission power.',108)
text(32,98,'31 operating cases    /    21 numerical comparisons    /    6 extra failure checks',11,'m',teal)
link(32,67,'Explore the 3D slices',site+'#habitat/flow')
link(222,67,'Download all review tables',site+'primary-habitat/flow/Stage20-Review.zip')
link(455,67,'Open the gas budget',site+'#habitat/air/inventory')
link(638,67,'View P11 structure',site+'#habitat/structure')
end()
start(2,'The room average misses the exercise hotspot','C-A5   /   Two occupants each spend half the hour exercising and half recovering. Each source uses the hourly mean load.')
peakmap(33,316,'gym-A','Train A   /   420 m³/h')
peakmap(414,316,'gym-off','All forced flow lost')
for i in range(250):rect(52+i*2.76,270,2.9,10,cmap(2+i*1.2/249))
for i in range(7):text(43+i*115,255,f(2+.2*i,1),9.5,'m',ink)
text(32,231,'First-hour mean CO₂ in mmHg at each cell. Each vertical slice passes through its own maximum. Dark areas exclude solids or exterior.',10,'r',gray)
table(218,['Exercise case','Main m³/h','Room mean','Highest cell','Peak at 60 min','Air left at 60 min'],[158,85,111,112,131,131],[[lab,qr(k),v(k,'Mean 1h mmHg'),co(k),v(k,'Peak end mmHg'),tr(k)] for lab,k in [('Duty train A','gym-A'),('Backup train B','gym-B'),('Half flow','gym-half'),('All fans off','gym-off')]],19)
call(50,'Check for loss of flow at the source','NASA’s one-hour cabin comparison is 3 mmHg [1]. The fan-off simulation averages 2.90 across the room and 3.14 in the highest cell. These are screening outputs. A cell cannot establish personal exposure or crew safety.',sand)
end()
start(3,'The farm needs a separate drying path','F-W01 and F-W05   /   Both bays receive 120 m³/h through the main branch. Only the local recirculation loop removes extra vapor.')
chart(32,313,375,142,['wheat-A','wheat-dryer-off','leaf-dryer-off'],50,100,[teal,red,blue],'Max RH22 pct','Peak vapor relative to saturation at 22 °C  /  %',100)
legend(33,277,[('Wheat, duty',teal),('Wheat, dryer off',red),('Greens, dryer off',blue)])
note(438,468,322,'Why the two curves stop','With the main supply running, the first wheat cell reaches the 22 °C saturation reference at 24 minutes. Turnip greens reach it at 36.5 minutes. Both curves stop at that reference because the equations have no liquid phase.')
note(438,367,322,'What the 24 minutes mean','The six additional runs check selected failures. For wheat the first crossing varies from 23.5 to 26 minutes. A cold surface could collect water earlier. This range cannot set a response deadline.')
table(253,['Bay and flow','Main m³/h','Dryer m³/h','Vapor kg/h','Removed kg¹','Peak at 60 min','First sat.'],[151,84,95,89,100,126,83],
[[lab,qr(k),v(k,'Dryer m3h',0),v(k,'Vapor kgph'),v(k,'Dryer removed kg'),rh(k),f(val(k,'First sat s')/60,1)+' min' if val(k,'First sat s') else '—'] for lab,k in [('Wheat A','wheat-A'),('Wheat, dryer off','wheat-dryer-off'),('Wheat, all off','wheat-off'),('Turnip greens A','leaf-A'),('Greens, dryer off','leaf-dryer-off')]],20)
text(32,115,'¹ Dryer removal in one hour. The remaining vapor leaves through the main return or stays in the room. A dash means no crossing in the hour.',9.8,'r',gray)
call(47,'Carry the dryer load into backup power and water storage','Wheat releases 2.29 kg/h in the lit case. Its local dryer removes 1.76 kg in the first hour. Confirm crop drag, cold surfaces, drain capacity and heat rejection with an instrumented bay before extending these results to the 66 farm bays.')
end()
start(4,'How much air crosses the divider?','North airlock   /   The rover connector and EVA ramp use the same outer gas volume. Both exterior hatches stay shut in the flow runs.')
chart(32,314,360,141,['door-A','door-bridge'],0,40,[teal,red],'Outer pulse in inner pct','Mean outer-air marker in the inner chamber  /  %')
legend(34,276,[('Both loops',teal),('Inner loop only',red)])
note(427,468,332,'Equal pressure on both sides','The marker starts at 100% outside the divider and 0% inside. With two 50 m³/h loops, the mean inner reading peaks at 29.8% after 8 minutes. With only the inner loop, the peak rises to 38.0% after 11 minutes.')
note(427,366,332,'Interpretation','The marker follows the air. It does not measure particles, contamination dose or dust left on suits. Opening the divider mixes the chambers even with both fans running.')
table(252,['Door state','Main m³/h','Speed m/s¹','Mean CO₂','Peak cell CO₂','Original air left'],[183,90,106,101,122,126],
[[lab,qr(k),speed(k),v(k,'Mean 1h mmHg'),co(k),tr(k)]for lab,k in [('Inner only, closed','inner-A'),('Outer only, closed','outer-A'),('Outer, no fans','outer-off'),('Open, both loops','door-A'),('Open, inner only','door-bridge')]],20)
text(32,114,'¹ Mean speed after startup. Both CO₂ columns use first-hour means in mmHg. The last column gives original air remaining at 60 minutes.',9.8,'r',gray)
call(47,'Use the actual chamber volume for gas loss','P11 STEP gas bodies give 24.00 m³ inside and 24.84 m³ outside the divider. The corresponding closed CFD grids represent 23.43 and 24.49 m³. The exchange budget uses the STEP values. Pressure cycling and vacuum discharge require a separate model.',sand)
end()
start(5,'The revised gas budget','The volume change affects the initial fill, leakage, lock exchanges and backup inventory. The two lunar mixtures are design studies.')
pill(32,407,'EARLIER ESTIMATE','13,398 m³','Stage 14 equipment factors')
pill(217,407,'P11 WORKING TOTAL','15,398 m³','269 connected or isolated tags',mint)
pill(402,407,'ISOLATED CORE','3,432 m³','No lock use in reserve case')
pill(587,407,'OUTER CYCLE  /  95%','1.242 m³','Cabin-equivalent gas lost',sand)
text(32,380,'One complete outer exchange at 95% recovery',15,'h',ink)
inv=rows('Inventory')
table(366,['Atmosphere','Pressure kPa','Fill O₂ kg','Fill N₂ kg','O₂ kg / cycle','N₂ kg / cycle'],[150,107,116,119,118,118],[
 [r['Case'],f(atm[r['Case']]['P']),f(next(a['O2 kg'] for a in inv if a['Case']==r['Case']and a['Zone']=='All'),1),f(next(a['N2 kg']for a in inv if a['Case']==r['Case']and a['Zone']=='All'),1),f(r['P11 O2 kg'],3),f(r['P11 N2 kg'],3)] for r in rows('Exchange') if r['Recovery pct']=='95'and r['Events']=='1'and 'load'not in r['Case']],23)
text(32,235,'Daily gas volume lost = leak fraction × 15,398.32 m³ + outer cycles × 24.835 m³ × (1 − recovery fraction).',10.6,'b',teal)
duo(205,'A 90-day Lunar A example','At 0.01% daily leakage and one 95%-recovered cycle per day, oxygen losses total 0.681 kg/day. Add 4.92 kg/day for the crew. Even if all 4.898 kg/day of net biological supply arrives, the remaining need is 63.29 kg O₂ and 103.38 kg N₂ in 90 days.','Separate 72-hour reserve','With zero biological supply, the same loss case and a 15% crew allowance require 19.02 kg usable O₂, 3.45 kg N₂ and 21.53 kg CO₂ removal capacity. Check storage and generator availability in each fault case. Do not add this contingency to routine use.',112)
call(50,'Keep 184 circulation estimates provisional','The estimate combines 82 room volumes and the hub on a 55 mm grid, two lock gas bodies from STEP and 184 inherited passage or connector estimates. Zucrow normally exchanges with ambient air. Loss cases assume a pressure sink and do not describe routine ground use.',sand)
end()
start(6,'How sensitive are the results?','Three cell sizes test whether the principal findings persist. New cells also change the sampled equipment and inlet geometry.')
text(32,467,'Mesh spacing and effective mixing',15,'h',ink)
def grid(label,key,field='Peak cell 1h mmHg',sfx='-A',div=1,n=3):
    keys=[key+'-coarse',key+sfx,key+'-fine',key+'-mix']
    return [label]+[f(val(k,field)/div,n)if k in runs else '—'for k in keys]
table(452,['Measured output in model','280 mm','220 mm','170 mm','220 mm, lower mixing'],[256,97,97,97,181],[
grid('Cabin   /   peak CO₂, mmHg','bunk'),grid('Exercise   /   peak CO₂, mmHg','gym'),grid('Exercise off   /   peak CO₂, mmHg','gym-off',sfx=''),grid('Outer   /   peak CO₂, mmHg','outer'),grid('Divider open   /   peak CO₂, mmHg','door'),grid('Wheat   /   peak RH22, %','wheat','Peak RH22 pct',n=1),grid('Dryer off   /   first saturation, min','wheat-dryer-off','First sat s','',60,1)],20)
text(32,273,'The last column reduces the momentum mixing coefficient from 0.012 to 0.008 m²/s. Dashes indicate an untested combination.',10,'r',gray)
duo(244,'Time and mixing checks','Halving the scalar step to 5 seconds changed first-hour CO₂ by at most 0.00037 mmHg across five checks. Extending startup to 180 seconds changed cabin tracer retention by 0.76 percentage points. Lower mixing raised wheat RH22 by 4.49 points.','Conservation checks','At recorded intervals the maximum cell flow imbalance was under 10⁻⁷ m³/s. Relative scalar residuals were below 10⁻⁶. With forced flow off, the spatial mean agreed with an independent closed-volume CO₂ balance to within 0.000001 mmHg.',135)
call(66,'The simulations represent startup conditions','The largest final 10-second velocity change was 9.3% in relative L2 norm. Some grid changes reverse direction. The fields are transient and do not establish steady flow, grid independence or a measured design margin. Check actual diffuser throw and crop drag [2, 3].',sand)
end()
start(7,'From proposed air paths to a physical test','Use the fields to select measurement locations. Revisit structural loads before changing any pressure opening, restraint or support.')
duo(474,'1    Map the air volume','Recheck P11’s 170 mm end closures, 465 placements and both STEP lock volumes. Represent fixed equipment by boxes and crops by porous cells. Match the 166 main, 132 drying and 14 local supply and return pairs. A and B are alternatives.','2    Estimate the startup flow','Use a staggered finite-volume grid with a pressure projection, prescribed terminal flows, thermal buoyancy and constant mixing. Average seconds 60 to 90. The 22 °C wall condition and crop heat allocation need measurements.',362)
duo(357,'3    Follow gas and moisture','Hold that velocity fixed for one hour. Start at 2 mmHg CO₂ and 50% relative humidity. Track vapor against the 22 °C saturation reference [4]. The dry loop returns CO₂ and tracer and removes up to 4 g of water per m³ of recirculated air.','4    Measure before sizing','Test fan loss and backup transfer in an unoccupied mockup. Use calibrated tracer and humidity measurements at the grilles, both bunks, breathing height, crop canopy and divider. Repeat under different thermal loads and compare with the model.',247)
call(173,'Next review   /   Stage 21','Use the revised startup and makeup inventories for 14, 30 and 90 days. Include local dryer outages, exercise, unavailable backup power and airlock use. Recheck changed layouts in structural analysis before repeating CFD.')
text(32,151,'Sources and data',14,'h',ink)
for i,(x,y,t)in enumerate([(32,127,'[1] NASA OCHMO   /   Cabin CO₂, V2 6004'),(404,127,'[2] NASA Glenn   /   Spatial convergence'),(32,104,'[3] NASA Glenn   /   Iterative convergence'),(404,104,'[4] NIST WebBook   /   Water vapor pressure')]):link(x,y,t,refs[i]['URL'])
link(32,73,'Input hashes and paths',site+'primary-habitat/flow/Inputs.csv')
link(213,73,'Terminal STEP overlay',site+'primary-habitat/flow/P11-Flow-planes.zip')
link(404,73,'Stage 21 handoff',site+'primary-habitat/flow/Stage21-handoff.csv')
link(578,73,'Operating cases and checks',site+'primary-habitat/flow/Cases.csv')
end()
c.save()
