from model import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
for font,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/artifacts/'+path))
ink='#102f46';teal='#006b62';blue='#225788';gold='#955c15';red='#a43c24';gray='#465f73'
line='#cbd9e0';ice='#eef4f7';mint='#d9f0e9';sand='#fbefcc';white='#ffffff'
c=Canvas(str(D/'ASTRO-USA_Mission21.pdf'),pagesize=(792,612),invariant=1)
c.setTitle('ASTRO-USA   /   Zucrow   /   Stage 21 six-person mission study')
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
    text(760,577,'21   /   %02d'%i,11,'m',teal,88,'r')
    text(32,538,title,26,'h');text(32,514,sub,11,'r',gray)
    rect(32,42,728,1,line)
    text(32,23,'CONCEPT REVIEW    /    30 DEC 2026     •     Zucrow unconfirmed   /   No approval for use',9,'m',gray)
    text(760,23,f'{i}  /  7',9,'m',teal,90,'r')
def pill(x,y,t,v,n,fill=ice,w=174):
    rect(x,y,w,76,fill);text(x+11,y+56,t,9,'b',gray,w-21);text(x+11,y+29,v,19,'h',ink,w-21);text(x+11,y+11,n,9.3,'r',gray,w-21)
def call(y,title,message,fill=mint):
    rect(32,y,728,64,fill)
    text(44,y+43,title,12,'b',teal if fill==mint else gold)
    assert para(44,y+26,700,message,10.1,ink)>y-6
def duo(y,title,left,title2,right,cutoff):
    assert min(note(32,y,349,title,left),note(411,y,349,title2,right))>cutoff
def fmt(v,n=1):return f'{float(v):,.{n}f}'
a=load('sim-data');R={tuple(r[:4]):dict(zip(a['keys'],r))for r in a['runs']}
def run(k='base',t=90,w='Earth',d=12):return R[w,d,k,t]
def v0(q,d=1):return fmt(run()[q],d)
def heading(y,t):text(32,y,t,15,'h',teal)
def footer(title,body):call(65,title,body,sand)
start(1,'Six people need three 22-bay farm wings','Decision for the current seven-crop menu  /  14, 30 and 90 Earth days  /  459 modeled cases')
for j,info in enumerate([('CREW MENU','18,210 kcal','Daily food energy for six'),('NET PLANT O₂',v0('O2_net_pct',2)+'%','After process consumption'),('O₂ WITH LEAKS',v0('O2_after_losses_pct',2)+'%','Total demand covered'),('CO₂ FEED',v0('CO2_feed_kg',2)+' kg','Supplied over 90 days')]):
    pill(32+j*184,413,*info,fill=mint if j==1 else sand if j==2 else ice)
heading(381,'Scheduled harvest at Zucrow with 12 inches of cover')
table(364,['Mission','Harvest kcal','Menu kcal','O₂ needed¹','N₂ needed¹','CO₂ feed¹','Water²','Power gap'],[[
    str(t)+' days',*[fmt(r[k],0) for k in ['food_kcal','menu_kcal']],*[fmt(r[k],2) for k in ['O2_need_kg','N2_need_kg','CO2_feed_kg']],fmt(r['water_L'],0)+' L',fmt(r['unserved_kWh'],0)+' kWh']for t in spans for r in [run(t=t)]],[78,107,104,83,83,83,94,96],h=25)
text(32,246,'¹ Running makeup in kg, separate from initial fill and backup.   ² Partial external water, including cooking and electrolysis.',10,'r',gray)
duo(215,'What the farm can cover','The modeled 90-day harvest is 113% of menu energy. Plants take up more carbon dioxide than the crew produces. Without supplemental CO₂ the model falls to 91.75% of food energy and 87.38% of crew oxygen.','What to retain','Keep the 16-room core, four tunnels, separate rover and EVA exits and 66 farm rooms. The smaller mix changes the menu. Retain the pressure geometry while verifying gas transfer, storage and independent backup.',133)
footer('No occupancy or construction approval','Zucrow is a hypothetical preferred plot we would like to secure and build on. It is unconfirmed and unsecured. The model assumes mature crops, power and supplied deficits. No fission or grid capacity is credited.')
end()
start(2,'How much farm area does the menu require?','Canopy and lighting comparison  /  Aggregate yield screen before equipment, preservation and crew trials')
table(487,['Design','Core + farm','Active m²','kcal/day','Protein g/d','Farm kWh/d','Parts USD','With labor'],[[r['design'],f"16 + {r['farm_bays']}",fmt(r['active_m2']),*[fmt(r[k],0)for k in ['kcal_d','protein_g_d','farm_kWh_d','partial_USD','with_labor_USD']]]for r in a['layout']],[91,82,84,84,87,98,97,105],h=25)
para(32,394,727,'Earlier ZR1 serves 39% of target calories. Its crop-only gas estimate excludes the current process costs. Partial rack and lighting estimates omit pressure hardware, controls, installation and utilities. The protein column measures harvest before menu allocation.',10)
heading(346,'A smaller farm changes what the crew eats')
table(329,['Plan','Bays','Lit trays','LED kWh/d','Net O₂','CO₂ feed kg/d','Protein g/d','Choline¹'],[[r['plan'],r['bays'],fmt(r['active'],0),fmt(r['lighting_kWh_d']),fmt(r['net_O2_pct'],2)+'%',fmt(r['feed_kg_d'],3),fmt(r['served_protein_g_d']),fmt(r['choline_mg_person'])]for r in a['plans']],[154,50,76,96,76,101,93,82],h=23)
text(32,219,'¹ mg per person per day. Protein here is served. Gas figures are cycle means before physical losses. Lighting excludes pumps.',10,'r',gray)
para(32,195,727,'The 15,625 mixes vary six portions in 5% steps within ±10%. Rice balances calories. No mix fit 60 bays. At 63 bays, 966 cleared the selected food and 99% gas screens. The lowest lighting result saved 206 kWh/day but called for more carbon feed and less choline. This search did not find a nutritionally complete diet.',10.7)
call(65,'Retain 1,360 planted trays on 660 towers','A single failed bay sets a 65-bay minimum with the current menu. Keeping every crop in all three wings raises it to 66. Removing seven tomato trays saves 29.72 kWh/day but reduces the timing margin. Keep the issued 1,077.12 m² active canopy.')
end()
start(3,'Count ingredients before counting calories','Daily harvests from the 1,360-tray calendar  /  All masses refer to usable ingredients before preparation')
rr=[r for r in a['stocks']if r['days']==90]
table(489,['Crop','Bays','kg/day','Timing kg','14 d loss kg','30 d loss kg','90 d loss kg'],[[r['crop'],crops[j]['bays'],fmt(r['menu_kg_day'],3),fmt(r['all_phase_kg'],2),*[fmt(t*r['menu_kg_day'],2)for t in spans]]for j,r in enumerate(rr)]+[['All ingredients',66,fmt(menu.sum(),3),fmt(opening.sum(),2),*[fmt(t*menu.sum(),2)for t in spans]]],[144,61,88,103,110,110,112],h=21)
duo(274,'One missing ingredient matters','All 66 individual bay removals retain steady menu rates. The timing stock also covers the modeled 14-, 30- and 90-day starts. Rejecting the first seven rice harvest days instead requires an extra 1.87 kg of rice for meals on day 7.','Full food loss','The 90-day food equivalent weighs 834.84 kg before packaging. Allowing 10% losses raises this to 927.60 kg. Timing stocks overlap the menu. Provide an independently qualified emergency supply, including no-cook meals.',181)
heading(167,'Nutrition remains open')
para(32,148,728,'The menu supplies 661.7 g of protein per day for six. Vitamin D, B12, iodine and chloride receive zero crop credit. Sodium and choline fall short. Recheck iron, manganese, processing losses and the phosphorus-to-calcium ratio of 1.89.',10.6)
footer('The seven foods alone do not establish dietary adequacy','Compare the 42 quantities in Nutrient-screen.csv with the separate mixed-crew references. Verify fortification, supplement supply and menu reformulation with a qualified nutrition team before any trial.')
end()
start(4,'The oxygen target depends on carbon supply','90 days  /  Sealed Earth inventory comparison  /  0.01% leakage per day and no outer vacuum exchange')
test=[('Scheduled','base'),('Six hours dark','dark'),('1% delivery loss','delivery'),('More oxidation','process'),('No added carbon','carbon'),('Hold half surplus','hold'),('West offline','west')]
table(489,['Case','Crew O₂','With leaks','Crew CO₂¹','O₂ kg²','Feed kg²','kcal target','Extra food³'],[[name,*[fmt(q[k],2)+'%'for k in ('O2_net_pct','O2_after_losses_pct','CO2_net_pct')],fmt(q['O2_need_kg']),fmt(q['CO2_feed_kg']),fmt(q['kcal_pct'])+'%',fmt(q['extra_kg'])]for name,k in test for q in [run(k)]],[138,83,84,86,75,72,92,98],h=22)
para(32,295,725,'¹ Net removal capacity divided by crew output. Values above 100% depend on another source of carbon.   ² Daily makeup summed in kg.   ³ Extra menu kg beyond opening stock. A short run can favor a wing with older crops.',10.3)
duo(245,'Reconcile the 90-day oxygen budget',f"Gross plant output is {v0('O2_gross_kg')} kg. Process demand consumes {v0('O2_process_kg')} kg. The crew uses 442.8 kg. Physical losses add 37.05 kg. Initial O₂ fill is {v0('O2_opening_kg')} kg, separate from the 39.06 kg makeup.",'CO₂ delivery and storage','Holding half the average surplus reduces oxygen demand by delaying oxidation. It raises carbon feed to 112.14 kg. Without supplemental CO₂ the mean balance supports only 81.18% of reference production.',143)
footer('Check short events separately from the daily average','A six-hour light failure raises the working O₂ swing to 4.72 kg and CO₂ swing to 6.42 kg. Pairing exercise raises peak crew CO₂ from 0.516 to 0.773 kg/h. A room test with fans off reached 3.14 mmHg over an hour.')
end()
start(5,'Track water through the return path','90-day comparison  /  Earth with 12 inches of cover  /  No potable credit from technical returns')
table(489,['Case','Farm L','Crew L','Galley L','O₂ feed L','Total L','Reject L','Dry waste kg'],[[name,*[fmt(q[k],1)for k in ('farm_L','crew_L','galley_L','generator_L','water_L','reject_L','residue_kg')]]for name,key in [('Scheduled','base'),('West dryer failed','dryer'),('Return blocked','drain'),('West offline','west'),('Independent air','off')]for q in [run(key)]],[135,88,74,79,78,85,83,106],h=24)
text(32,327,'Dry waste counts crop residue. Crew waste adds 810 L of urine, 216 L of hygiene return and 105.3 kg of separate wet solids.',10,'r',gray)
duo(297,'Condensate is the largest flow','At 98% capture and 98% technical release, the farm still needs about 156 L/day. The partial total includes 17.4 L/day for drinking and hygiene, plus the galley calendar and 1.25 L/kg of generated oxygen.','Test the return interruption','An eight-hour blockage holds 1,226 L across three 550 L wing tanks in this run. Restoring service requires about 1,202 L of temporary clean makeup or an alternate path. The 550 L clean service tank alone falls short.',203)
heading(187,'Size the collection bins for harvest peaks')
para(32,168,728,'A single wing produces up to 31.58 kg of dry residues over 72 hours. With 15% margin the requirement is 36.32 kg against 37 kg after one bin is lost. This checks mass only. Verify volume, independent pickup, reject handling and storage quality.',10.5)
footer('A west dryer failure is an immediate local concern','The Stage 20 airflow model reached its saturation reference in six minutes. This is not an allowed response time. Continued evaporation adds 319 L of unrecovered water over the six-hour stress interval. Check independent cooling, drains and power.')
end()
start(6,'A surplus over 90 days can hide a power gap','Stage 17 PV and Stage 18 storage  /  Scheduled harvest  /  Energy in MWh at the source boundary')
table(490,['World · cover','Modules','Use','PV','Start','End','Gap','Adverse gap'],[[w+' · '+str(d)+' in',fmt(q['issued_PV'],0),*[fmt(q[k]/1000,2)for k in ('load_kWh','PV_kWh','start_kWh','end_kWh','unserved_kWh')],fmt(run('cloud',90,w,d)['unserved_kWh']/1000,2)]for w,d in itertools.product(worlds,covers)for q in [run('base',90,w,d)]],[131,78,89,87,78,78,80,107],h=20)
para(32,271,727,'Earth starts December 1. Moon starts at the weakest aligned 14-day solar margin and Mars at the weakest 90-day margin within eligible records. Initial usable energy carries over from the preceding hour. Adverse runs keep that same initial inventory.',10.2)
duo(222,'Purdue winter comparison','With 12 inches of cover the working bank has 16.128 MWh accessible. Thirteen brush cycles use 101.22 kWh before losses. The adverse run needs 57.73 MWh of additional supply despite overall surplus.','Lunar night','The covered 12-inch case first runs short in hour 348 and needs 7.03 MWh over this interval. Stored charge ends lower than it starts. Size for the full repeating cycle. Lunar fission remains a separate option with zero assigned power.',132)
footer('Power assumptions set the limits of every food and air result','No grid service is presumed. Cases with deficits show the supply needed to maintain the stated loads. In the common power failure case, only one protected bank supplies the isolated core and gas equipment stops when that bank can no longer carry the load.')
end()
start(7,'What has to work when the farm stops','Isolated Earth core  /  14 days with 12 inches of cover  /  Proposed emergency gas stores included')
table(490,['Failed path','O₂ required kg','O₂ unmet kg','CO₂ unmet kg','Power gap kWh','First gas gap'],[[n,*[fmt(r[k],2)for k in ('O2_need_kg','O2_unmet_kg','CO2_unmet_kg','unserved_kWh')],f"Day {r['first_air_gap_day']}"if r['first_air_gap_day']else 'None in run']for n,key in [('BLiSS only','off'),('BLiSS + one CO₂ unit','bank'),('BLiSS + both air trains','both'),('Common power loss','trip')]for r in [run(key,14)]],[176,112,103,105,120,112],h=22)
para(32,361,728,'A single train is rated in the model at 9.2 kg/day O₂ and 7.4 kg/day CO₂ removal. Core loads include 15% additional respiration. The 72-hour comparison allocates 17.25 kg O₂, 21.53 kg CO₂ removal and 0.91 kg N₂. Replenish nitrogen independently. The gas gap dates cover O₂ and CO₂ only. They give no safe occupancy duration.',10.4)
duo(290,'Preserve the core','Keep three two-person cabins, galley, lounge, hygiene, medical and exercise space, dry stores, research and repair. Schedule U-A6 for quiet use. Keep ECLSS separate. Preserve four tunnels and the shared lock with rover and ramp exits.','Structural review before airflow','The 130 × 121.24 m envelope fits the 148 × 132 m study pad by dimensions. Room, hub and lock shells total 2,299 t before other items. The 73 frame cases and eight assembly flow cases still share 269 zones. P11 geometry is unchanged.',197)
para(32,176,728,'The Stage 20 wet 36-inch case reached 29.72 mm movement at TN-W. Resolve supports, ports, foundation loads and coverage of the gallery. Review the 64.5 m blocked route, discharge to grade, fan loss and west-wing drying in Stage 22. Repeat structural analysis before CFD for any geometry change.',10.3)
rect(32,58,728,63,mint)
text(44,103,'Sources and reproducibility',11.6,'b',teal)
text(44,85,'Project Stages 11–20 and Stage 21 Methods.md  /  NASA OCHMO-TB-004 Rev D, p. 6  /  NASA JSC-67378, pp. 8–9',10,'r',gray)
for x,t,u in [(44,'Explore the 459 cases','https://astro-usa-purdue-search.resilientgull10.chatgpt.site/#habitat/sim'),(290,'NASA crew gas reference','https://www.nasa.gov/wp-content/uploads/2023/12/ochmo-tb-004-carbon-dioxide.pdf'),(530,'NASA nutrition reference','https://ntrs.nasa.gov/citations/20205008306')]:
    text(x,68,t,10,'b',blue);c.linkURL(u,(x,64,x+180,80),relative=0)
end();c.save()

# Verify all glyphs in the rendered report, including chemical subscripts.
import fitz
with fitz.open(D/'ASTRO-USA_Mission21.pdf')as doc:
    assert len(doc)==7
    assert all(not any(q in p.get_text()for q in ('\x00','\ufffd'))for p in doc)
    assert all(t in doc[0].get_text()for t in ('NET PLANT O₂','O₂ WITH LEAKS','CO₂ FEED'))
