"""Render the bookmarked crew cookbook on US Letter."""
from plan import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for k,fn in [('r','inter/Inter_400Regular'),('b','inter/Inter_700Bold'),('m','dm-mono/DMMono_400Regular'),('h','fraunces/Fraunces_700Bold'),('i','fraunces/Fraunces_400Regular_Italic')]:fm.registerFont(TTFont(k,'/usr/share/fonts/truetype/artifacts/'+fn+'.ttf'))
c=Canvas(str(D/'ASTRO-USA_Crew_Cookbook.pdf'),pagesize=(612,792),invariant=1)
c.setTitle('The Habitat Kitchen | ASTRO-USA crew cookbook');c.setAuthor('ASTRO-USA • Purdue SEARCH • Concept menu')
navy='#102F37';paper='#FFFDF5';muted='#485F5F';fog='#E6EDE6';ivory='#F7F0DA';green='#23604C';orange='#A94020';blue='#15516F';rose='#8C3B4A';gold='#F5B54E'
palette=[orange,green,blue,rose]
def box(x,y,w,h,fc):
 c.setFillColor(HexColor(fc));c.rect(x,y,w,h,stroke=0,fill=1)
def line(x,y,u,v,fc=muted,n=.6):
 c.setStrokeColor(HexColor(fc));c.setLineWidth(n);c.line(x,y,u,v)
def text(x,y,t,s=10,f='r',fc=navy,w=526,align='l'):
 t=str(t);s=min(s,s*w/max(fm.stringWidth(t,f,s),1))
 assert s>=7.1 and y>11,(ix,s,t)
 c.setFont(f,s);c.setFillColor(HexColor(fc));(c.drawRightString if align=='r' else c.drawString)(x,y,t)
def wrap(x,y,t,w=526,s=10.8,f='r',fc=navy,gap=15.4):
 last=''
 for q in t.split()+[None]:
    buf=(last+' '+str(q)).strip()
    if not q or fm.stringWidth(buf,f,s)>w:
        text(x,y,last,s,f,fc,w);y-=gap;last=q
    else:last=buf
 return y
def go(n,rect):c.linkRect('',str(n),rect,relative=0,thickness=0)
def page(j,section,title=None,col=green):
 global ix
 ix=j;c.bookmarkPage(str(ix));c.addOutlineEntry(section if not title else title,str(ix))
 box(0,0,612,792,paper)
 if j==1:return
 text(42,753,'ASTRO-USA   /   THE HABITAT KITCHEN',9,'m',muted);text(570,753,section.upper(),9,'m',col,260,'r')
 line(42,740,570,740,col,1.2)
 if title:text(42,695,title,29,'h',navy)
 line(42,44,570,44)
 text(42,24,'PURDUE SEARCH    /    P07   •   GROUND ANALOG TRIALS',8.2,'m',muted)
 text(463,24,'WEEKLY MENU',8.2,'m',green,100,'r');go(5,(390,17,471,40))
 text(570,24,f'{j:02d} / 36',9,'m',muted,65,'r')
def tab(y,ws,lines,h=26,s=10):
 for i,a in enumerate(lines):
    box(42,y-h,sum(ws),h-1,navy if not i else fog if i%2 else paper)
    x=42
    for j,(w,t)in enumerate(zip(ws,a)):
        text(x+8 if not j else x+w-8,y-h*.65,t,s,'b' if not i or not j else 'r',paper if not i else navy,w-14,'l' if not j else 'r');x+=w
    y-=h
 return y
def note(y,t,b,w=525,x=42,sz=10.6):
 text(x,y,t,15.5,'h',green,w)
 return wrap(x,y-20,b,w,sz,'r',navy,sz*1.39)-13
page(1,'The Habitat Kitchen')
box(0,0,612,792,navy);text(43,746,'ASTRO-USA    /    PURDUE SEARCH',11,'m',ivory)
text(569,746,'CREW  06',11,'m',gold,98,'r');line(43,731,569,731,gold)
text(40,643,'The Habitat',72,'h',paper);text(40,571,'Kitchen',78,'h',gold)
text(44,530,'A seven-day cookbook for six people',19,'i',ivory)
# An equal-width annular chart of each crop's share of recipe energy.
kc=nut[0]*grams/100
colors=['#DEA45E','#D47746','#F7DD9D','#87BD94','#FC7355','#CFA578','#FDF9E8']
cx,cy=222,304;theta=90
for j,v in enumerate(kc):
 deg=360*v/kc.sum()
 c.setStrokeColor(HexColor(colors[j]));c.setLineWidth(65);c.arc(cx-137,cy-137,cx+137,cy+137,theta+.6,max(.7,deg-1.2));theta+=deg
text(149,309,'3,035',49,'h',paper,145);text(155,282,'KCAL / PERSON',11,'m',gold)
text(415,431,'CROP ENERGY',10,'m',gold)
for j,n in enumerate(['Wheat flour','Soybeans','Potatoes','Turnip greens','Tomatoes','Peanuts','White rice']):
 y=391-34*j;box(416,y,9,9,colors[j]);text(433,y,n,10,'b',ivory,89);text(570,y,f'{100*kc[j]/kc.sum():.1f}%',9,'m',ivory,45,'r')
line(43,93,569,93,gold)
text(43,65,'28 RECIPES    /    7 CROPS    /    ZR7 P07',11,'m',ivory)
text(43,38,'Ground analog edition   •   December 2026   •   Test kitchen draft',10,'r',ivory)
c.showPage()
page(2,'Farm to galley','The weekly pantry')
wrap(42,656,'Pull these amounts for all six people. Each day uses the same seven totals in different dishes. The table assumes edible, released food after milling, shelling and sorting.',s=11.5,gap=16)
tab(596,[145,87,99,101,96],[['Food','Daily g','Week kg','Yield kg¹','Spare kg']]+[[a[0],f'{a[1]:,}',*[f'{n:.3f}'for n in a[2:5]]]for a in stock],28,10.1)
y=wrap(42,351,'¹ Yield is the P07 modeled weekly average. Dry rice is rounded from 1,871.984 to 1,872 g per crew day. The spare column excludes new storage, roasting or handling losses.',s=9.6,fc=muted,gap=13)-20
y=note(y,'Check the pantry before choosing a day','Harvests arrive in lots. Average production does not guarantee a ripe tomato or full rice bin today. Peanuts have only 260 g of weekly margin. Confirm the actual ready-to-eat yield. If a batch fails inspection, switch to a reviewed reserve meal and record the gap.')
y=note(y,'What comes from outside','Each card lists optional imported spices for six. Skip them for a crop-only version. Potable water, approved iodized salt and any prescribed nutrient supplies are separate. No cooking oil, commercial sauces, yeast, eggs, dairy or research cultures are assumed.')
y=note(y,'Equal portions are a planning convention','Divide the finished batch by weight into six portions. For a smaller batch, multiply ingredients and water by servings divided by six. Adjust pan size and check doneness. Cooking time does not scale linearly.')
assert y>43,y
c.showPage()
page(3,'Methods','Before the first shift')
y=wrap(42,654,'The recipe weights refer to dry grain and beans, never their cooked weight. Cook the soybeans once per crew day. Cook rice separately for each meal.',s=11.5,gap=16)-22
for t,b in guides[:5]:y=note(y,t,b,sz=10.45)
y=note(y,'Daily handover','At 05:00 start soaking beans for tomorrow. At 13:00 begin cooking. Chill portions promptly after draining. Label with date, meal, actual cooked grams and allergens. Make the first batch the day before the rotation starts.',sz=10.45)
assert y>43,y;c.showPage()
page(4,'Crew safety','Release food before service')
y=wrap(42,655,caution,s=11.3,f='b',fc=orange,gap=16)-21
for t,b in [
 ('Separate food from research','Use only the cleared food stream from inspection. Keep reclaimed process water, unapproved fungi and research harvests out of the galley. Wash hands with soap and water for 20 seconds. Wash produce under running potable water without soap. Reject green, sprouting or bitter potatoes.'),
 ('Know the allergens','Wheat, soy and peanut are major allergens. Screen everyone before adopting the menu. The labels cover listed ingredients only. Check seasoning labels and prevent cross-contact during processing, storage and service. Omitting a garnish does not make a shared kitchen safe for an allergy.'),
 ('Check the ingredients','Use tested, released peanuts with a validated ready-to-eat process. Never count on warming or grinding raw nuts to make them safe. Keep raw flour away from ready-to-eat food. Cook dough, pancakes and thickened sauces through. Never eat raw or undercooked soybeans.'),
 ('Control temperature',guides[5][1]),
 ('Use the right galley','The trial kitchen needs a scale, two electric cooking zones, oven, thermometer, cold storage, extractor, grinder, lidded pots and nonstick pans. These methods assume local atmospheric pressure and Earth gravity. Lower pressure changes boiling and cooking. No open flames or cooking in an experimental atmosphere.'),
 ('Review the menu with a dietitian','The daily screen gives about 3,035 kcal, 110 g protein and 28.8 mg iron per person. The last value exceeds the project’s flight comparison. Review individual needs, iron, vitamins, minerals, actual processing losses and suitable reserves. These recipes have not been kitchen-tested.')]:y=note(y,t,b,sz=10.25)
assert y>43,y;c.showPage()
page(5,'Recipe finder','One week in the galley')
text(42,667,'Choose a dish to open its recipe. Use the weekly menu link on each page to come back.',10,'r',muted)
y=638
for j,m in enumerate(meals):
 if j%4==0:y-=7
 col=palette[j%4];box(42,y-5,4,18,col)
 text(56,y,m['code'],9,'m',col,42);text(100,y,m['slot'],9,'b',col,65);text(167,y,m['name'],10,'b',navy,293)
 text(519,y,str(m['mins'])+' min',9,'m',muted,55,'r');text(569,y,str(j+6),9,'m',navy,30,'r');go(j+6,(42,y-6,570,y+14));y-=18.5
text(42,60,'Times include rice where used and assume the soybeans are already cooked.',9.2,'i',muted);c.showPage()
for j,m in enumerate(meals):
 col=palette[j%4];g=m['g'];n=m['n']
 page(j+6,'Day %d   /   %s'%(m['day'],m['slot']),m['name'],col)
 wrap(42,666,m['cue'],526,12,'i',muted,15)
 box(42,595,528,46,col)
 for l,(u,v) in enumerate([('PORTIONS','6'),('ALLOW',str(m['mins'])+' min'),('PER PERSON',f'{n[0]:,.0f} kcal'),('PROTEIN',f'{n[1]:.1f} g'),('FAT',f'{n[2]:.1f} g')]):
    x=55+l*105;text(x,625,u,8.3,'m',paper);text(x,605,v,13,'b',paper,90)
 text(42,562,'For six people',16,'h',col,182);text(254,562,'At the stove',16,'h',col)
 y=532
 for label,w in list(zip(names,g))+[('Rice water',m['riceWater']/6),('Extra water',m['water']/6)]:
    if w<=0:continue
    text(42,y,label,9.7,'r',navy,112);val=w*6;u='mL'if 'water'in label else'g'
    text(225,y,f'{val:,.0f} {u}',9.7,'b',navy,65,'r');line(42,y-7,226,y-7,'#C7D2C8');y-=23
 y-=7
 for label,body in [('OPTIONAL / IMPORTED',m['flavor']),('EQUIPMENT',m['gear']),('ALLERGENS',m['allergens'])]:
    text(42,y,label,8.3,'m',col);y=wrap(42,y-15,body,184,9.8,'b',navy,13)-12
 assert y>141,(j,y)
 y=532
 for h,s in enumerate(m['steps']):
    text(254,y,'0'+str(h+1),9.6,'m',col)
    y=wrap(279,y,s,291,10.6,'r',navy,14.75)-14
 assert y>143,(j,y)
 box(42,58,528,91,fog)
 text(54,132,'PREP CHECK    /    '+m['code'],8.5,'m',col)
 lines=[]
 if g[1]:lines.append(f'Soybeans • Use {g[1]*6} g dry equivalent, or {100*g[1]/102:.1f}% of the drained six-person batch. Reheat to 74 °C throughout.')
 if g[6]:lines.append('Rice • '+('Combine both water amounts for this porridge.' if j==16 else 'Cover and simmer in the listed rice water for 15–18 min until tender. Rest 10 min.')+' Serve fresh.')
 if g[0]:lines.append('Wheat • Keep raw flour separate. Cook all dough and batter through before tasting.')
 if g[5] and len(lines)<3:lines.append('Peanuts • Use only released, ready-to-eat dry-roasted kernels. Check for cross-contact.')
 yy=wrap(54,116,'  '.join(lines[:3]),500,9.45,'r',navy,12.5)
 assert yy>65,(j,yy)
 text(54,67,'See pp. 3–4 for batch preparation, temperature checks and storage.',8.7,'b',col);go(3,(50,61,537,79));c.showPage()
page(34,'Galley operations','Water, time and electricity')
wrap(42,652,'Each estimate covers six people. The rice and extra water columns are separate. The daily total also includes 2.1 L for soaking and 2.8 L for cooking the next batch of beans.',s=11.2,gap=15)
tab(589,[54,86,89,85,109,105],[['Day','Rice L','Extra L','Total L','Power¹ kW','Daily kWh']]+[[v[0],*[f'{q:.2f}'for q in [v[8],v[9],v[11],v[13],v[12]]]]for v in daily],27,10.2)
y=wrap(42,349,'¹ Highest modeled hourly average for cooking. Instantaneous appliance ratings can be higher. Recipe energy values are scheduling allowances until metered. The bean batch adds 2 kWh per day.',s=9.7,fc=muted,gap=13)-23
for t,b in [('Water is a separate supply','These volumes exclude handwashing, produce rinsing, dishwashing, cleaning, drinking and top-ups. Do not subtract the total from drinking stock. Some water is absorbed, some becomes vapor and some must be discarded. Measure each stream before changing the water budget.'),('Plan the shift','Serve breakfast around 07:00, lunch at 12:00, the snack at 16:00 and dinner at 18:00. Start each recipe early enough for the printed time. If a burner is occupied by the beans, prepare the snack in the oven or adjust the time. Keep cooked food under temperature control.'),('When an appliance fails','Switch to a cleared reserve meal if heat, ventilation, potable water or reliable refrigeration is unavailable. Label the affected stock and report the lost cooking and cooling capacity before the next shift.')]:y=note(y,t,b,sz=10.25)
assert y>43,y;c.showPage()
page(35,'Printable log','Galley shift record')
text(42,655,'Date __________________    Day ______    Cook __________________    Checker __________________',10)
text(42,620,'Food release / lot IDs __________________________________________    Crew count __________',10)
text(42,585,'Allergen check ____________________    Fridge °C ________    Potable supply __________________',10)
tab(552,[103,96,113,110,106],[['Ingredient','Issued g','Used g','Held g','Waste g']]+[[s,'','','',''] for s in ['Flour','Dry soybeans','Potatoes','Greens','Tomatoes','Peanuts','Dry rice']],24,9.4)
text(42,337,'Drained beans __________ g      Cooking water __________ L      Galley meter change __________ kWh',9.9)
tab(308,[107,104,100,110,107],[['Recipe ID','Time','Reheat °C','Chilled at','Initials']]+[[s,'','','','']for s in slots],27,9.5)
text(42,146,'Record extra water, unused portions, equipment faults and any departure from the recipe.',10,'b')
for y in (116,91,66):line(42,y,570,y,'#A2B6A7')
c.showPage()
page(36,'Notes and references','How the portions were set')
y=note(652,'The six-person P07 menu','A fixed daily basket links this book to the habitat farm. Calories and macronutrients use the project’s USDA SR ingredient table for unfortified flour, mature soybeans, potatoes, turnip greens, tomatoes, dry-roasted peanuts and milled white rice. Optional flavorings are excluded. Cooking and handling can change the result.')
y=note(y,'Nutrition per person per day',f'Energy {mac[0]:,.0f} kcal   •   Protein {mac[1]:.1f} g   •   Fat {mac[2]:.1f} g   •   Carbohydrate {mac[3]:.1f} g   •   Fiber {mac[4]:.1f} g. See the project nutrition worksheet for unverified nutrients, individual requirements and the iron review.')
text(42,y-9,'Food handling and planning references',16,'h',green)
text(42,y-29,'Select a source to open it. Galley-references.csv includes the full links.',9.6,'r',muted)
for i,(title,n,url) in enumerate(sources):
 yy=y-65-30*i;text(42,yy,f'{i+1:02d}',9,'m',orange);text(66,yy,title,9.6,'b',green,222);text(302,yy,n,9.4,'r',navy,265)
 c.linkURL(url,(42,yy-6,568,yy+12),relative=0,thickness=0);line(42,yy-10,568,yy-10,'#B4C8B9')
assert yy>98,yy
text(42,76,'Project basis    /    Full-crops.csv   •   Harvest-buffer.csv   •   Full-nutrition.csv   •   Galley-hours.csv',9,'m',muted)
c.showPage();c.save()
