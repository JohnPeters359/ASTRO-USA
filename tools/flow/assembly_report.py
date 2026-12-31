from publish import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Assembly20.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Assembly FEA and airflow')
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
    text(760,23,f'{i}  /  4',9,'m',teal,90,'r')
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
def get(n):return rows('Assembly-'+n)
fe={r['Key']:r for r in get('FEA')};cf={r['Key']:r for r in get('CFD')}
colors=['#204a79','#1f74a5','#0b99a3','#58bda8','#d7d976','#f2ab50','#e06941','#be3941']
def plot(x,y,w,mode,key,field,lo,hi,title,unit):
    vals={r['Tag']:float(r[field])for r in get('zone-'+mode) if r['Key']==key}
    text(x,y+w*.9+12,title,13,'b',ink,w)
    rect(x,y,w,w*.9,ink)
    c.saveState();c.translate(x+w*.5,y+w*.515);c.scale(w/146,w/146)
    for r in get('tags'):
        k=r['Tag'];sx,sy,d,l,t=[float(r[q])for q in ['X m','Y m','Axis deg','Length m','Radius m']]
        c.saveState();c.translate(sx,sy);c.rotate(d)
        c.setFillColor(color(colors[int(np.clip((vals[k]-lo)/(hi-lo)*8,0,7))]))
        c.setLineWidth(.24);c.setStrokeColor(color(ink));c.rect(-l/2,-t,l,2*t,fill=1,stroke=1);c.restoreState()
    c.restoreState()
    for j,col in enumerate(colors):rect(x+w*j/8,y-14,w/8+.1,8,col)
    for j,label in enumerate([str(lo),unit,str(hi)]):text(x+(.0,.408,1)[j]*w,y-27,label,9,'m',gray,w*.4,'r'if j==2 else 'l')
def row(label,k):
    a=fe[k]
    return [label,f(a['Difference kPa'],2),f(a['Total down MN']),f(a['Peak displacement mm']),a['Movement tag'],f(a['Equivalent stress MPa']),f(a['Max reaction kN'],0)]
start(1,'How the connected habitat carries the cover','Whole assembly   /   P11 pressure vessels, farm wings, core, transfer tunnels, two lock chambers and the rover sleeve.')
plot(32,166,348,'FEA','Wet-36-1','Displacement mm',0,30,'336 baseline bearing points','Movement · mm')
plot(412,166,348,'FEA','Pair-36','Displacement mm',0,30,'Two added midspan supports','Movement · mm')
text(32,115,'North is up. Both maps use 36 inches of wet cover at the hub, a level crest, panel and brush loads, and 1 atm inside and out.',10,'r',gray)
call(47,'Study the foundations before adding piers','Peak movement falls from 29.72 to 21.48 mm and shifts from the west tunnel to the south wing. The highest vertical reaction rises from 2.52 to 3.15 MN. The pressure shells and shared frame need separate local and foundation checks.',sand)
end()
start(2,'Loading the whole assembly','Selected cases from 73 linear static solutions. Pressure difference equals absolute internal pressure minus ambient pressure.')
table(479,['Case   /   cover   /   inside','Δp kPa','Down MN','Max mm','Location','Eq. MPa','Seat kN'],[206,80,89,77,90,84,82],
[row(t,k) for t,k in [('Earth · exposed · 0.5 atm','Earth-0-05'),('Earth · exposed · 2 atm','Earth-0-2'),('Earth · 12 in · 1 atm','Earth-12-1'),('Earth · 36 in · 1 atm','Earth-36-1'),('Wet Earth · 36 in · 1 atm','Wet-36-1'),('Wet · two piers · 36 in','Pair-36'),('Wet · 184 piers · 36 in','Pier-36'),('Moon · 36 in · 0.5 atm','Moon-36-05'),('Moon · 36 in · 1 atm','Moon-36-1'),('Moon · 36 in · 56.54 kPa','Moon-36-A'),('Mars · 36 in · 70.33 kPa','Mars-36-B')]],19)
text(32,234,'Location identifies the largest displacement. Section stress and highest seat reaction may occur elsewhere. All pressures above are absolute except Δp.',9.6,'r',gray)
duo(208,'Vertical load under the wet cover','The 473.85 MN total includes 75.15 MN of modeled weight, 396.30 MN for soil, water and snow, and 2.40 MN from the upper panels, cleaners and vertical wind. Horizontal wind adds 4.22 MN. These are trial loads on projected crowns.','What affects the answer most','Halving the spring stiffness raises movement to 38.23 mm. Reducing effective tunnel stiffness to 25% raises it to 44.76 mm. A finer beam mesh changes the original peak by only 0.003 mm. Bearing and sleeve properties need test data.',113)
call(49,'The 184-pier case is a sensitivity test','One additional spring beneath every gallery segment, spine, tunnel and sleeve reduces peak movement to 10.63 mm. An independently supported deck is a separate option. Never add its full load to the same direct-contact calculation.')
end()
start(3,'Where moisture accumulates after a dryer failure','Full 3D airflow   /   Six occupants, 66 farm bays, 362 open internal interfaces and a closed outer boundary. Airflow through the main branches continues.')
plot(32,166,348,'CFD','Duty','Peak RH22 pct',50,100,'Normal flow and local drying','Vapor · % at 22 °C')
plot(412,166,348,'CFD','West','Peak RH22 pct',50,100,'All 22 west dryers off','Vapor · % at 22 °C')
text(32,115,'Each zone shows its highest cell at 60 minutes. The scale stops at saturation. Values above that reference describe unmet removal demand.',9.9,'r',gray)
call(47,'Verify backup drying first in the rice bays','The 0.50 m model first crosses the saturation reference at six minutes in F-W02, F-W09, F-W16 and F-W17. The model has no condensation sink. Later gallery readings flag a need for testing. They cannot predict liquid water or a safe response window.',sand)
end()
start(4,'What the two models resolve','P11   /   269 tags in both models. The room study and local shell analysis remain available for finer-scale conditions.')
table(482,['Airflow case','Cells','Dried kg','CO₂ mmHg','Vapor %','First sat.','Zones¹'],[203,97,92,101,83,85,67],
[[label,f(a['Cells'],0),f(a['Dried kg'],1),f(a['Peak 1h CO2 mmHg']),('≥100' if a['First saturation min'] else f(a['Peak RH22 pct'],1)),(f(a['First saturation min'],0)+' min' if a['First saturation min'] else '—'),a['Zones crossing saturation']] for k,label in [('Duty','A · 0.50 m'),('Backup','B · 0.50 m'),('Moon','Moon A · 0.50 m'),('West','West dryers off · 0.50 m'),('WestFine','West dryers off · 0.40 m'),('Off','All fans off · 0.50 m'),('Coarse','A · 0.60 m'),('Fine','A · 0.40 m')]for a in [cf[k]]],20)
text(32,285,'¹ Zones crossing the 22 °C reference by one hour. CO₂ is the highest first-hour cell mean. A dash indicates no saturation crossing during the run.',9.6,'r',gray)
duo(258,'Connected airflow','One pressure projection couples the entire voxel grid. The last 15 seconds of a 45-second startup drive one hour of scalar transport. Open doors, coarse grilles and porous crops change mixing. Use the separate room models for closed-door cases.','Connected structure','The 3,187 shear-flexible frame elements include pressure strain, gravity, cover and rack forces. Estimated tube sections represent passages and sleeve joints. This is a load-path calculation. It cannot resolve shell instability, welds or hatch seals.',160)
call(99,'Physical evidence still needed','Measure bearing stiffness and telescoping joint motion. Check shell contact, buckling, local foundations and uneven settlement. Test humidity, temperature and airflow in the galleries and rice bays with backup power unavailable.',sand)
link(32,69,'Interactive assembly',site+'#habitat/whole')
link(183,69,'Room CFD',site+'#habitat/flow')
link(295,69,'Shell FEA',site+'#habitat/structure')
link(392,69,'Tables and methods',site+'primary-habitat/flow/Stage20-Review.zip')
link(562,69,'NASA model credibility guidance','https://standards.nasa.gov/standard/NASA/NASA-STD-7009')
end()
c.save()
