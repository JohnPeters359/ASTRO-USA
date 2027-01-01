from takeoff import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Materials23.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Stage 23 Mission Control and materials')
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
    text(32,577,'ASTRO-USA    /    PURDUE SEARCH     +     ZUCROW     /     ZR7 M23   ·   ZC01 M23',10,'m',teal)
    text(760,577,'23   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    31 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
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
B=data('materials-data')
url='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
def href(x,y,label,link,width):
    text(x,y,label,10.4,'b',teal,width);c.linkURL(link,(x,y-3,x+width,y+13),relative=0,thickness=0)
base=url+'primary-habitat/materials/'
start(1,'Mission Control at Zucrow','The proposal puts two ground operators in a separate 8 × 6 m building east of the crew yard.')
c.drawImage(str(D/'Mission-Control-Cutaway.png'),32,125,width=476,height=366.92)
text(32,105,'M23  /  ROOF OFF     •     SOUTH ENTRY IN FOREGROUND',9.7,'m',gray)
text(526,470,'48 m² gross',24,'h',teal)
y=para(526,445,233,'Two desks face a four-tile video wall. Each operator has two screens, a computer and a radio console. A cabinet and backup power unit sit beside the entrance.')
text(526,336,'Separate amenities',15,'h')
para(526,316,230,'The east partition separates operations from a restroom and break area. Each room opens directly to the operations floor.')
text(526,221,'Explore the model',15,'h')
para(526,200,230,'Choose Walk inside. Move with WASD and drag to look. Select a viewpoint to jump directly to a station.')
href(526,121,'Open the interactive cutaway',url+'#control/building',227)
href(526,100,'Walk from the entrance',url+'#control/building/entry',227)
href(526,79,'Download the standalone STEP',base+'Mission-Control-M23.zip',226)
text(32,66,'This is the preferred hypothetical plot. The team has not secured it.',10.2,'b',gray,466)
end()
start(2,'From the apron to the operator desks','A-2302    /    Local coordinates in meters from the southwest slab corner. North is up.')
def floor(x,y,s):
    rect(x,y,8*s,6*s,'#f0f5f7')
    for n,k,i,j,z,w,d,h in sorted(building['boxes'],key=lambda q:q[4]+q[7]):
        if n in ('Roof','Ceiling light','Slab','West lintel','Lintel','Divider header','Entrance','Privacy leaf','Handle','Floor band','Data strip','Telemetry'):continue
        col=('#244763'if n in ['Sill wall','West pier','West frame','Entry wall','North wall','East wall','Amenity wall','Divider']else '#'+building['colors'][k])
        rect(x+s*i,y+s*j,s*w,s*d,col)
    for i,j,msg in [(.9,1.71,'Operations'),(5.78,1.51,'WC'),(5.62,4.49,'Break')]:text(x+s*i,y+s*j,msg,10,'b',teal)
    text(x,y-20,'South entry    /    1.30 m opening',10,'b',teal)
    text(x+s*8,y-20,'8.00 × 6.00 m',10,'m',gray,120,'r')
floor(32,221,44)
c.drawImage(str(D/'Mission-Control-Interior.png'),407,292,width=353,height=202.24)
text(407,270,'Standing view toward the video wall',12,'b')
para(407,251,350,'Screens show schematic test graphics. Select any of the 20 building tags on the plan to reach its simulated sensor or camera view.',10.6)
duo(172,'Coordinate check','The 13 × 7 m apron reaches the south slab. Add (147, −46) m to the plan origin to align with the hub. The standalone STEP uses millimeters. The site STEP already includes this building.','Access and privacy','The walkthrough opens the two 1.10 m interior doors. CAM-105 faces the apron. There is no building camera inside. Confirm door swings, accessible routes, privacy masks and utilities in the field.',79)
href(32,60,'Building plan DXF',base+'A-2302.dxf',145)
href(196,60,'Component coordinates',base+'Control-building.csv',173)
href(407,60,'Locate the air sensor',url+'#control/building/AIR-MC',163)
href(584,60,'Open the ground desk',url+'#control/ground',164)
end()
start(3,'What the bill includes','ZR7 and ZC01    /    Trace each line to its drawing, quantity basis and source schedule before pricing.')
for i,(k,v,n) in enumerate([('ROOMS','82','16 core and 66 farm rooms'),('RACKS','660','500 two-tier, 160 three-tier'),('PASSAGES','179','975.50 m combined length'),('PRESSURE SHELLS','84','82 rooms, hub and airlock')]):
    pill(32+185*i,409,k,v,n,mint if i==0 else ice)
table(387,['Group','Quantity','Basis'],[
 ['P11 cylindrical structure','751 full rings','80 mm walls, 40 mm bands and two interrupted courses'],
 ['Closures','169 plates','168 ends plus the lock divider at 170 mm'],
 ['Shell subtotal','3,106.4 t','2,298.8 t barrels and rings plus 807.6 t plates'],
 ['Access','164 room hatches','Four lock interfaces and 14 perimeter exits counted separately'],
 ['Farm trays','1,480 positions','1,360 active, 120 idle and 1,077.12 m² of active canopy'],
 ['Pumps','693 units','660 installed plus 33 in stock'],
 ['Air handling','132 farm dryers','Two per bay, separate from crew drying and seven link pairs']
 ],[163,149,416],24)
duo(170,'What counts toward a purchase','Use 97 counted lines and 215 allowances as a starting point. Check the 31 open scopes for omitted costs. Keep 98 references and two options separate. Choose one cover depth.','What still needs engineering','Shell mass excludes fittings, passages, supports and equipment. All 14 perimeter exits need a route to grade. Two pairs of candidate ramp footprints conflict at the south corners.',78)
href(32,60,'Filter all 443 lines',url+'#habitat/materials',172)
href(223,60,'Open the 82-room index',url+'#habitat/materials/rooms',170)
href(411,60,'Download a deck plan',base+'A-2301.dxf',163)
href(599,60,'Get the full bill',base+'Materials.csv',155)
end()
start(4,'Air capacity and a shared water source','The printed figures below are arithmetic checks on the existing Stage 20 cases. M23 changes the equipment layout.')
table(490,['One remaining train','Demand per day','Rated per day','Margin per day'],[
 ['CO₂ removal at crew load','7.176 kg','2 × 3.700 kg','+0.224 kg'],
 ['O₂ with 0.01% daily loss','6.402 kg','9.200 kg','+2.798 kg'],
 ['O₂ with 0.10% daily loss','10.107 kg','9.200 kg','−0.907 kg']
 ],[239,164,160,165],25)
duo(364,'Four capture units and two generators','Train A in ECL-01 and train B in C-A6 each carry two CO₂ units and one oxygen generator. This replaces the early three-unit estimate. The reference assumes one lock cycle per day at 95% recovery.','72-hour independent reserve','At the lower loss rate, the prior model calls for 19.205 kg usable O₂, 7.345 kg usable N₂ and 21.528 kg CO₂ removal capacity. Actual delivery, isolation and storage are unverified.',263)
call(191,'Both proposed generator feeds start in PW-01','OG-B adds 18 m of planned route plus 3.4616 m of risers. With 15% routing allowance, the branch reaches 24.68 m. Separate water, power, cooling, isolation and protection still need design and testing.',sand)
duo(162,'Room fit check','All 592 supply and return faces in the 82 rooms clear the modeled equipment in the plane check. The other 32 faces lie outside these rooms. Duct paths and access remain open.','Limits of the earlier studies','The new fit-out adds about 110.81 m³ of box displacement. Recompute free air volume and loads before relying on earlier results. No new FEA, CFD or pressure qualification is claimed.',80)
href(32,60,'Check terminal planes',base+'Terminal-check.csv',175)
href(223,60,'Review the feed route',base+'Feed-B.csv',170)
href(411,60,'Read the original reserve cases',url+'primary-habitat/flow/Reserve.csv',220)
end()
start(5,'Site equipment and 90-day supplies','Earth reference    /    Keep alternative battery banks and food reserves separate when asking for quotes.')
table(490,['Layout','440 W panels','DC nameplate','Working bank','All banks'],[
 ['Exposed','8,512','3,745.28 kW','128.00 MWh','165.50 MWh'],
 ['12 in cover','10,042','4,418.48 kW','28.00 MWh','43.25 MWh'],
 ['36 in cover','10,042','4,418.48 kW','28.00 MWh','41.50 MWh']
 ],[151,126,146,154,151],24)
duo(366,'Panel cleaning and foundations','PV1 and PV2 each carry 152 tables. The upper layout adds 108. Each table has one driven brush on two rails. Check the 324 upper post locations and independent supports before adding load.','Power remains a planning case','DC nameplate alone cannot establish winter coverage. Check the prior battery study against the larger watch load. A separate 24-hour watch option is 350.184 kWh before room HVAC.',263)
duo(247,'Mission stores at 12 inches','The sealed six-person case uses 16,753 L of makeup water over 90 days, including 14,071 L for crops. The opening food buffer is 139.58 kg. Complete crop loss would require a separate 834.84 kg menu basis before spoilage.','Camera and staffing scope','The 112 simulated views include 75 header brackets, five upper fields and one building entrance view. Carry one spare. Two seats plus handovers take 4,455 person-hours over 90 days, before relief and support staff.',137)
text(32,118,'Before Stage 24',14,'h',teal)
para(32,98,725,'Request scoped quotes for the unresolved work. Compare paid and student labor on the same equipment list. Keep licensed work, crew operations and recurring maintenance separate.',10.3)
href(32,56,'All review files',base+'Stage23-Review.zip',149)
href(220,56,'Mission Control STEP',base+'Mission-Control-M23.zip',174)
href(409,56,'Habitat STEP',base+'ASTRO-USA_ZR7_M23.zip',149)
href(591,56,'Site STEP',base+'ASTRO-USA_ZC01_M23.zip',147)
end()
c.save()
