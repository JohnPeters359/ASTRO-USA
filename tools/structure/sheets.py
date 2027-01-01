from common import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Structure19.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Structural analysis and lunar night')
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
    text(32,577,'ASTRO-USA    /    PURDUE SEARCH     +     ZUCROW     /     ZR7 P10   ·   ZC01 P05',10,'m',teal)
    text(760,577,'19   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    30 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
    text(760,23,f'{i}  /  8',9,'m',teal,90,'r')
def pill(x,y,t,v,n,fill=ice,w=174):
    rect(x,y,w,76,fill);text(x+11,y+56,t,9,'m',gray,w-21);text(x+11,y+29,v,19,'h',ink,w-21);text(x+11,y+11,n,9.3,'r',gray,w-21)
def call(y,title,message,fill=mint):
    rect(32,y,728,64,fill)
    text(44,y+43,title,12,'b',teal if fill==mint else gold)
    assert para(44,y+26,700,message,10.1,ink)>y-6
def duo(y,title,left,title2,right,cutoff):
    assert min(note(32,y,349,title,left),note(411,y,349,title2,right))>cutoff
def rows(name):return read('structure/'+name)
def f(x,p=2):return format(float(x),f',.{p}f')
def link(x,y,t,url):
    w=fm.stringWidth(t,'b',10.3)
    text(x,y,t,10.3,'b',blue);rect(x,y-2,w,.6,blue)
    c.linkURL(url,(x,y-4,x+w,y+11),relative=0)
site='https://johnpeters359.github.io/ASTRO-USA/'
refs=rows('References')
def lineplot(pts,col,t=1.7):
    p=c.beginPath();p.moveTo(*pts[0])
    for v in pts[1:]:p.lineTo(*v)
    c.setStrokeColor(color(col));c.setLineWidth(t);c.drawPath(p)
start(1,'Can the habitat hold the pressure range?','The shell needs further structural work. P10 gives the airflow study a closed airlock divider and two separate air volumes.')
for i,(k,v,n,b)in enumerate([('CREW AND CROPS','6 crew','3 wings × 22 farm bays',ice),('OPERATING ENVELOPE','0.5–2 atm','Absolute pressure requested',ice),('INWARD LOAD','50.66 kPa','0.5 atm inside on Earth',sand),('IDEAL RING','18.51 kPa','20 mm aluminum room',sand)]):pill(32+185*i,410,k,v,n,b)
text(32,378,'What changed and what still needs review',17,'h')
table(364,['Review item','Finding','Next decision'],[151,270,307],[
 ['Pressure shell','Inward demand exceeds the ring estimate','Check collapse, supports and imperfections'],
 ['East airlock door','510.68 kN at 2 atm against vacuum','Resolve frame, corners, seals and welds'],
 ['Center divider','Full circular boundary in P10','Give each chamber its own ventilation path'],
 ['Soil cover and solar','Trial deck raises the surface by 0.92 m','Locate posts and verify routes and risers'],
 ['Lunar night','112.71 MWh in the largest reference night','Keep future fission outside the energy model']],25)
duo(185,'Scope of this release','The analysis compares elastic components and idealized stability modes. Keep the Earth analog at ambient pressure. A pressure rating, operation with people and construction all require independent review.','Site status','Zucrow is a hypothetical preferred plot the team hopes to secure and build on. The land, utility connection and construction approvals remain unconfirmed.',88)
link(32,68,'Interactive pressure study',site+'#habitat/structure');link(228,68,'Lunar charge history',site+'#habitat/battery/moon');link(410,68,'Review sequence',site+'#plan/queue')
end()
start(2,'Pressure loads change direction','Positive forces push outward. At Earth ambient pressure the lower operating limit pushes inward. Gas loads exclude cover and gravity.')
pick=[('Vacuum',0),('Vacuum',1),('Vacuum',2),('Vacuum',3),('Vacuum',4),('Standard Earth',0),('Standard Earth',3),('Standard Earth',4)]
t=[]
for ext,j in pick:
    r=[r for r in rows('Pressure') if r['Part']=='Bay' and r['Exterior']==ext][j]
    t.append([['0.5 atm','8.2 psia','10.2 psia','1 atm','2 atm'][j],ext,*[f(r[v]) for v in ['Inside kPa','Delta kPa','End kN','Closed door kN']]])
table(490,['Inside, absolute','Outside','Inside kPa','Difference kPa','Room end kN','Door kN'],[128,127,109,129,120,115],t,22)
duo(263,'Reading the forces','Multiply pressure difference by the projected area. The 2.03 m radius room end spans 12.95 m². The door spans 2.52 m². A depressurized neighbor can reverse the load on a closed divider. Both directions matter.','Lunar operating pressure','8.2 and 10.2 psia are reference cases. The mission has yet to select its cabin pressure and oxygen mixture. Earth, Zucrow, vacuum and two Mars exterior pressures produce 100 comparisons across four shell models.',161)
call(87,'An elastic stress result cannot establish collapse strength','A 20 mm room ring has an ideal mode at 18.51 kPa. The 50.66 kPa inward case exceeds that estimate by a factor of 2.74. A local buckle could develop well before a tensile stress check suggests a problem.',sand)
link(32,59,'NASA atmosphere studies',refs[1]['URL']);link(236,59,'NASA buckling guidance',refs[4]['URL']);link(445,59,'ASME human occupancy standard',refs[2]['URL'])
end()
start(3,'The east opening concentrates stress','Unwrapped airlock barrel at 2 atm inside and vacuum outside. Both maps use the same stress scale. The white cutout is the EVA opening.')
fields=data('shell19')
palette=np.array([[15,47,76],[26,98,126],[19,149,143],[163,199,137],[247,204,92],[223,112,48],[155,42,33]])
def shade(a):
    q=min(5.99999,6*np.sqrt(max(a,0)/400));i=int(q)
    return '#%02x%02x%02x'%tuple((palette[i]+(q-i)*(palette[i+1]-palette[i])).astype(int))
for k,left,title in [('Cut',32,'Plain opening'),('Band',408,'Thicker edge trial')]:
    text(left,483,title,14,'h',teal)
    v=fields[k]['Vacuum2'];x,y=v['x'],v['y'];ny=len(y)-1
    X=lambda a:left+352*(a-x[0])/(x[-1]-x[0])
    Y=lambda b:310+163*(b-y[0])/(y[-1]-y[0])
    for j,z in zip(v['i'],v['grid']):
        a,b=divmod(j,ny);rect(X(x[a]),Y(y[b]),X(x[a+1])-X(x[a])+.16,Y(y[b+1])-Y(y[b])+.16,shade(z/10))
    text(X(-.5),Y(1.365)-3,'EVA',9,'b')
for i in range(160):rect(32+i*2.2,290,2.25,7,shade(400*(i/160)**2))
for i in range(5):text(32+i*88,276,str(i**2*25),9,'m',gray)
text(408,285,'von Mises stress, MPa   /   0.10 m target mesh',10,'m',gray)
t=[]
for r in rows('Mesh'):
    if r['Part']in ['Cut','Band'] and float(r['Target h m'])<=.10:
        t.append(['Opening'if r['Part']=='Cut'else 'Thicker edge',r['Target h m'],f(r['Elements'],0),*[f(r[k]) for k in ('Peak VM MPa','P95 VM MPa','Compared VM MPa','Peak vector mm')]])
table(257,['Model','Mesh m','Elements','Peak MPa','P95 MPa','Away MPa','Motion mm'],[130,78,94,103,101,107,115],t,21)
call(66,'The edge helps, but peak stress still rises as the mesh gets finer','A 200 mm band doubles the assumed 20 mm wall locally. “Away” excludes 350 mm around each sharp corner. Large motion and unresolved peaks require a nonlinear frame and connection model. The CAD collar only reserves space.',sand)
end()
start(4,'Wall thickness alone cannot settle the design','A ring mode tests sensitivity to inward loading. Local openings, seams, imperfect geometry and restraint can change the result.')
table(488,['Ideal room ring','Mass kg/m²','Mode kPa','Half mode kPa','Quarter kPa','Inward / ideal'],[145,111,107,123,118,124],[
 [r['t mm']+' mm aluminum',*[f(r[u]) for u in ('kg per m2','Ideal ring kPa','Half ideal kPa','Quarter ideal kPa','Half atm demand over ideal')]] for r in rows('Stability')if r['Boundary']=='Room or hub'and r['Material']=='Al'],22)
text(32,336,'Half and quarter values show sensitivity only. The final column uses the 50.66 kPa inward load.',10.2,'r',gray)
duo(307,'Material and thermal movement','The trial 20 mm room barrel weighs 5.85 t in aluminum and 17.02 t in steel. Under a uniform 40 K change, free axial growth is 7.82 and 4.08 mm. Complete axial restraint gives an ideal stress magnitude of 63.48 and 96.00 MPa, respectively.','Independent numerical checks','The 128-element ring solution agrees with 3D/R³ within 0.001%. The 32-element pinned beam also agrees with the Euler load within 0.001%. These comparisons test simple modes. They cannot validate the assembled habitat.',195)
duo(179,'Joint and sleeve review','Check both directions at closed hatches, slides, rover sleeves and the central divider. The equal-share table compares seven and eight restraints plus a 50 mm offset. Actual load sharing, bending, stops and leakage remain open.','Repeated loads','Two excursions per day would give 730 cycles in a year. The tables give elastic ranges. A fatigue assessment needs the real duty cycle, weld classification, flaws, temperature gradients and material data.',68)
end()
start(5,'Keep the soil and PV loads off the shell','A separate deck is a candidate for study. The current P08 mound and solar layout remain the visual reference.')
table(490,['Destination','Hub cover','Hub kPa','Bay kPa','ZR7 direct t','ZR7 deck t','Trial crest m'],[123,91,86,91,112,111,114],[
 [r['World'],r['Cover in']+' in',*[f(r[k]) for k in ('Hub fill kPa','Bay fill kPa','Direct crown proxy t','Bridge bay fill t','Trial crest m')]] for r in rows('Layouts')if r['Layout']=='ZR7'and r['Cover in']!='0'],20)
assert para(32,331,726,'The level surface adds 1.19 m over a room crown in the direct case. Totals cover 82 projected bay footprints only. They exclude the hub, tunnels, slopes and openings. ZR1 has 40 bays. The deck carries uniform soil above the bays and raises the surface by 0.92 m.')>269
duo(257,'Earth at 36 inches','With 1 atm on both sides, 37.16 kPa of vertical fill produces 1.66 mm peak movement. Loading just one side gives 3.76 mm. Blocked drainage plus 5 mm settlement gives 6.24 mm and a negative ring reaction. The support model then needs a contact check.','Independent spans','The 5.5 m beam moves 8.67 mm under the nominal 36-inch Earth case. Doubling the span gives 138.78 mm. A light 5.5 m canopy without fill moves 1.24 mm. Each trial uses a 3 m strip. Post locations, bearing and wind resistance remain open.',144)
call(62,'Support review before adding the upper panels','The 108 upper tables carry 1,530 modules. At 35 kg per module including rails, the assumed dead mass is 53.55 t. Check wind reversal, snow, foundations, drainage, access, vent clearance and electrical routes at the revised height.')
end()
start(6,'How much sky is visible through the openings?','Straight paths through a trial overhead layer of silica illustrate the effect of openings. They cannot establish crew dose.')
text(32,479,'Projected sky with no overhead material',15,'h',teal)
text(760,479,'MOON    /    12 IN    /    9,216 RAYS',10,'m',gray,260,'r')
for j,r in enumerate([u for u in rows('Sightlines')if u['World']=='Moon'and u['Cover in']=='12']):
    y=450-22*j;v=float(r['Clear projected sky pct'])
    text(32,y,r['Position'],10.5,'b');rect(155,y-1,527,10,ice);rect(155,y-1,527*v/100,10,teal if v<5 else gold);text(755,y,f(v)+'%',10.5,'m',ink,65,'r')
table(311,['Vertical hub path','Areal mass g/cm²','200 MeV','300 MeV','1 GeV','5 GeV'],[174,144,107,101,101,101],[
 [d+' in',f(next(r['g per cm2']for r in rows('Transport')if r['World']=='Moon'and r['Path']=='Hub'and r['Cover in']==d)),*[f(100*float(r['Primary fraction']),1)+'%' for r in rows('Transport')if r['World']=='Moon'and r['Path']=='Hub'and r['Cover in']==d and r['Incident MeV']in('200','300','1000','5000')]] for d in ['0','12','36']],22)
duo(201,'Primary protons','The table estimates uncollided fractions from ionization range and a fixed interaction length in silica. Solar-event energies and higher-energy galactic protons are individual probes. The equal 1 and 5 GeV fractions reflect the fixed length.','Secondary radiation','Interactions can create secondary neutrons. This model omits their yield, heavy ions, walls, terrain and the incident spectrum. Compare full transport through the entrances and crew zones before evaluating exposure.',84)
link(32,65,'PDG silica properties',refs[7]['URL']);link(225,65,'NASA shielding study',refs[10]['URL']);link(418,65,'Mars secondary neutrons',refs[11]['URL'])
end()
start(7,'Why the battery graph used to read zero','Every cycle reached the working bank’s lower limit. The minimum hid the charge that was available during the rest of each cycle.')
for j,(t,v,n,b)in enumerate([('WORKING BANK','267 MWh','153.792 MWh accessible',ice),('HIGHEST CHARGE','131.09 MWh','2,808 panels × 440 W',mint),('AT LOWER LIMIT','272 hours','Of 8,505 hours modeled',sand),('SUPPLY GAP','28.17 MWh','Before generic backup',sand)]):pill(32+185*j,407,t,v,n,b)
cyc=data('lunar19')['12']['trace']['Base']
X=lambda t:79+t*678/8505;Y=lambda q:267+q*111/153792
rect(79,267,678,111,ice);points=[(X(0),Y(cyc[0][1]))];i=0
for index,(length,initial,peak,count,draw,points0)in enumerate(cyc):
    for j,(t,u,light)in enumerate(points0):
        if light and (not j or not points0[j-1][2]):
            stop=next((a-1 for a,b,l in points0[j+1:]if not l),length)
            rect(X(i+t-1),267,X(i+stop)-X(i+t-1),111,sand)
        points.append((X(i+t),Y(u)))
    text(X(i+length*.5)-4,251,str(index+1),9,'m',gray);i+=length
for z in [0,50,100,150]:
    rect(79,Y(z*1000),678,.45,line);text(70,Y(z*1000)-3,str(z),9,'m',gray,34,'r')
lineplot(points,teal,1.5)
text(32,387,'MWh   /   12-inch lunar reference case',10,'m',gray)
text(757,387,'GOLD   SUNLIGHT     BLUE   DARKNESS',9,'m',gray,290,'r')
text(483,234,'Lunar day and night cycles',9.8,'b',gray,300,'r')
duo(213,'A source that works in darkness','The highest-energy night needs 112.71 MWh over 354 hours. A dedicated surface source would need to deliver 318.4 kW on average plus storage losses to end at the same charge. Reference loads peak at 334.3 kW across nights. Severe demand reaches 381.7 kW.','Why fission merits a separate study','NASA and DOE demonstrated heat-to-electric conversion on the ground in KRUSTY. NASA’s proposed Lunar Reactor-1 targets 20 kW electric. The mean load here is about 16 times that scale. Larger or multiple dedicated sources could share a grid with solar and batteries.',106)
text(32,92,'No NASA power is credited. Evaluate heat rejection, transmission losses, shielding, site separation and outages before relying on a plant.',10.4,'b',teal)
link(32,62,'KRUSTY ground test',refs[12]['URL']);link(223,62,'Lunar Reactor-1 proposal',refs[13]['URL']);link(457,62,'Explore any cycle',site+'#habitat/battery/moon')
end()
start(8,'What Stage 20 can use from P10','The airlock model closes an ideal boundary for airflow comparisons. Seals, terminal openings and actual leakage remain unknown.')
for j,(t,v,n)in enumerate([('ASSEMBLY','465 groups','19,694 solids'),('GEOMETRY CHECK','4,145 pairs','No solid overlaps detected'),('INNER AIR','24.94 m³','Above the finished floor'),('OUTER AIR','25.78 m³','Includes east throat')]):pill(32+185*j,410,t,v,n,mint if j>1 else ice)
table(386,['Item','P10 condition','Before airflow modeling'],[132,282,314],[
 ['Divider','80 mm envelope at Y = 41.495 m','Separate sealed, leaking and open cases'],
 ['Doors','East EVA and north rover share outer lock','Define door states and transfer transients'],
 ['Ventilation','Ducts break at both faces of divider','Set supply, return and leakage on both sides'],
 ['Air volumes','Outer proxy increases by 28.3%','Subtract hardware and recheck lock losses'],
 ['Flow network','166 branch anchors and 269 zone records','Resolve jets, heat loads and wall conditions']],23)
duo(222,'Ramp, farms and supports','An Earth steel beam trial for the final 7.2 m ramp segment gives 42.22 mm motion. A midpoint support reduces the trial to 2.74 mm. Verify the landing and support path. Four equal small footings see 95.93 kPa under one loaded farm bay and 191.87 kPa under two. ZR7 remains one story.','Separate crew yard','A 15 × 10 m test cell fits inside the proposed 50 × 60 m crew yard. The 110 × 120 m rover area stays separate. The overhead beam comparison uses inert masses only. Human suspension needs a specialist design, arrest and rescue provisions, independent review and approval.',100)
text(32,84,'Use the STEP files in millimeters. Keep the air solids separate. Return any changed penetration or load to structural review.',10.7,'b',teal)
link(32,59,'Change register','https://github.com/JohnPeters359/ASTRO-USA/blob/main/Old/primary-habitat/structure/Design-changes.csv');link(203,59,'Input ledger','https://github.com/JohnPeters359/ASTRO-USA/blob/main/Old/primary-habitat/structure/CFD-inputs.csv');link(350,59,'Airlock STEP files','https://github.com/JohnPeters359/ASTRO-USA/blob/main/Old/primary-habitat/structure/Airlock-P10.zip');link(549,59,'All sources','https://github.com/JohnPeters359/ASTRO-USA/blob/main/Old/primary-habitat/structure/References.csv')
end();c.save()
