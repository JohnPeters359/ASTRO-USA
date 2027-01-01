"""Produce the static baseline report from the same model that runs in the explorer."""
from pathlib import Path
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D=Path('primary-habitat/capital')
x=json.loads((D/'Capital-cases.json').read_text())
basis=json.loads((D/'Capital-basis.json').read_text())
cases=x['results']
a,b,c=cases
base='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
for k,path in [('r','inter/Inter_400Regular.ttf'),('b','inter/Inter_700Bold.ttf'),('h','space-grotesk/SpaceGrotesk_700Bold.ttf'),('m','dm-mono/DMMono_400Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/artifacts/'+path))
pdf=Canvas(str(D/'ASTRO-USA_Capital24.pdf'),pagesize=(792,612),invariant=1)
pdf.setTitle('ASTRO-USA  /  Earth analog capital estimate  /  Stage 24')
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
    rect(32,574,15,10,gold);txt(55,574,'ASTRO-USA   /   SEARCH     +     ZR7 M23     /     CAPITAL REVIEW',10.3,'m',ink)
    txt(760,574,tag.upper(),10.3,'m',teal,250,True)
    txt(32,532,title,27,'h')
    txt(32,507,sub,11.4,'r',gray)
    rect(32,35,728,.85,rule)
    txt(32,17,'31 DEC 2026    /    CONCEPT ESTIMATE    /    USD',9,'m',gray)
    txt(397,17,'Open the cost model',9.4,'b',teal,190,False,base+'#costs')
    txt(760,17,f'STAGE 24     /     {i:02} OF 06',9,'m',gray,200,True)
def tab(y,headers,rows,widths,h=24,x=32,hi=(),left=(0,),size=10.3):
    assert abs(sum(widths)-728)<.01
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
def dg(row,key):return row['groups'].get(key,{}).get('direct',0)
def label(r):return str(r['depth'])+' in' if r['depth'] else 'No cover'
def row(k,v):return [k]+[v(r) for r in cases]
page(1,'Decision brief','The 12-inch option has the lowest modeled cost','Six crew, 82 rooms and a detached Mission Control building on the proposed Zucrow plot. The site has not been secured.')
rect(32,326,728,157,ink)
types=[('Shell and access',gold,lambda v:sum(dg(v,k)for k in ['Pressure shell','Passages & doors','Foundations & finishes'])),('Power','#62d3bf',lambda v:v['power']),('Cover','#b9a9ee',lambda v:v['works']),('Other direct','#91b7d9',lambda v:v['direct']-v['works']-v['power']-types[0][2](v)),('Risk reserve','#60798f',lambda v:v['reserve'])]
for xx,(name,col,get) in zip([53,215,320,420,570],types):
    rect(xx,454,8,8,col);txt(xx+15,454,name,10,'b',white)
for i,r in enumerate(cases):
    y=419-34*i
    txt(53,y,label(r),11,'b',white);xx=139
    for _,co,get in types:
        w=488*get(r)/max(t['gross'] for t in cases);rect(xx,y-4,w,16,co);xx+=w
    txt(737,y,mm(r['gross']),13,'b',gold if i==1 else white,105,True)
tab(309,['Earth case','Direct cost','Risk reserve','Paid build','With students','Savings'],[[label(r),mm(r['direct']),mm(r['reserve']),mm(r['paid']),mm(r['student']),usd(r['saved'])] for r in cases],[119,120,121,118,133,117],26,hi=[1])
note(32,182,345,'Why storage changes the ranking',f"With 12 inches of cover, the model adds 1,530 panels and cuts total battery capacity from 165.5 to 43.25 MWh. That brings the paid estimate down by {mm(a['paid']-b['paid'])} after risk. Moving to 36 inches then adds {mm(c['paid']-b['paid'])}. The comparison changes both cover and power layout.")
note(412,182,346,'What to price first','Ask fabricators about the 3,106 t pressure shell and the gallery assemblies. Request a long-duration storage price and an independent deck estimate. These can move the budget by millions. No vendor bids, gifts, student hours or site rights are confirmed.')
rect(32,47,728,31,pale)
txt(43,58,'Purpose',10.5,'b',teal)
txt(106,58,'Compare design choices before seeking quotes. This estimate does not authorize funding, construction or occupancy.',10.5,'r',ink,638)
pdf.showPage()
page(2,'12-inch case','Where the construction budget goes','Installed PV, battery and civil packages already include vendor labor. The labor columns show additional paid work only.')
collapse=[
 ('Pressure shell',['Pressure shell']),('Spools, doors, exits and EVA',['Passages & doors']),('Foundations and finishes',['Foundations & finishes']),('Professional services and lifts',['Professional services','Freight & lift']),('Solar, brushes and upper cameras',['Ground solar','Upper solar']),('Battery banks and conversion',['Storage']),('Cover works and first inspection',['Deck & retention','Earthwork','Drainage','Cover monitoring','First inspection']),('Utilities and fire protection',['Utilities & fire']),('Air and temperature',['Air & temperature']),('Farms and water treatment',['Food production','Water & waste']),('Rover, yard and site',['Rover & training','Site & access']),('Controls and ground operations',['Instrumentation','Mission Control']),('Crew fit-out and initial stores',['Crew & research','Startup stores'])]
assert sorted(q for n,zz in collapse for q in zz)==sorted(b['groups'])
lines=[]
for title,keys in collapse+[('Total',list(b['groups']))]:
    def amt(*args):return sum(b['groups'][g][k] for g in keys for k in args)
    lines.append([title]+[(mm(v,3) if v>=100000 else usd(v)) for v in [amt('purchases'),amt('tradeCost','proCost'),amt('prepCost'),amt('direct'),amt('reserve'),amt('gross')]])
tab(483,['Work package','Purchases','Retained labor','Preparation','Direct','Reserve','Paid cash'],lines,[195,87,103,90,84,82,87],22,hi=[len(lines)-1],size=9.9)
note(32,128,347,'Coverage','The estimate includes 66 farm bays, 660 racks, 1,480 tray positions, the rover port and EVA ramp, two outdoor training areas, the solar cleaning system and Mission Control. All totals use unrounded values.')
note(410,128,350,'Items held outside capital','Land, major off-site upgrades, remediation, financing, separate tax adjustments, launch, operating staff and replacement cycles are excluded. The reserve covers uncertainty within the priced scope.')
pdf.showPage()
page(3,'Workforce','What donated preparation changes','The student case assumes every eligible hour is donated at the same productivity as paid preparation.')
tab(482,['12-inch cover','Hours or basis','Paid build','With students'],[
 ['Stock and vendor packages','Including vendor labor',usd(b['purchases']),usd(b['purchases'])],
 ['Trade and shop work',f"{b['tradeH']:,.1f} h × $85",usd(b['tradeCost']),usd(b['tradeCost'])],
 ['Professional work',f"{b['proH']:,.0f} h × $145",usd(b['proCost']),usd(b['proCost'])],
 ['Preparation','6,458.5 h × $35',usd(b['prepCost']),'$0'],
 ['Additional student supervision','645.85 h × $85','$0',usd(b['mentor'])],
 ['Risk and price uplift','Full reserve, 0% uplift',usd(b['reserve']),usd(b['reserve'])],
 ['Equipment credit','None confirmed','$0','$0'],
 ['Estimated cash needed','Unrounded calculation',usd(b['paid']),usd(b['student'])]],[226,200,151,151],24,hi=[7],left=(0,1))
rect(32,207,728,42,pale)
txt(44,223,'Net savings',12,'b',teal)
txt(144,223,f"$226,047.50 in donated work less $54,897.25 supervision = $171,150.25, or {100*b['saved']/b['paid']:.3f}% of paid cost.",11,'b',ink,596)
note(32,183,348,'Eligible tasks','Rack preparation and inventory account for 5,280 hours. Tray labels add 370 hours. Other work includes documentation, receiving equipment and handling loose furniture. With half the eligible hours donated, net savings fall to $85,575.')
note(412,183,347,'Retained work and gifts','Trade work, engineering, lifting, utility connections, inspection and acceptance stay paid. A hypothetical $250,000 equipment gift cuts both cash totals by the same amount. Credit only documented usable items within the eligible purchase ceiling.')
txt(32,60,'Labor basis',10,'b',teal)
para(115,60,645,'Loaded rates are judgment calls above the local BLS wage benchmarks. The model adds ten hours of paid supervision for every 100 donated hours. Reprice supervision and student availability before scheduling.',10.1)
pdf.showPage()
page(4,'Construction options','Cover, solar and storage move together','Direct costs below exclude the risk reserve. Each column uses one complete Earth configuration from the Stage 18 schedules.')
tab(481,['Configuration or direct cost','No cover','12 inches','36 inches'],[
 row('Flat prism / with edge allowance, m³',lambda r:f"{r['prism']:,.0f}  /  {r['soil']:,.0f}"),
 row('Wet top load, MN',lambda r:f"{r['wet']/1000:.1f}" if r['wet'] else 'No deck'),
 *[row(n,lambda r:usd(dg(r,k)))for k,n in [('Earthwork','Placed soil'),('Drainage','Drainage and waterproofing'),('Deck & retention','Supports, independent deck and retention'),('Cover monitoring','Cover monitoring')]],
 row('Direct cover works',lambda r:usd(r['works'])),row('First survey and inspection',lambda r:usd(dg(r,'First inspection'))),
 row('440 W panels / MW DC',lambda r:f"{r['panels']:,}  /  {r['panels']*.00044:.3f}"),
 row('Total storage, MWh / conversion, kW',lambda r:f"{r['energy']/1000:,.2f}  /  {r['pcsKW']:,.0f}"),
 row('Ground PV and cleaning',lambda r:usd(dg(r,'Ground solar'))),row('Upper PV, cleaning and monitoring',lambda r:usd(dg(r,'Upper solar'))),
 row('Storage and site extras',lambda r:usd(dg(r,'Storage'))),
 row('Direct power packages',lambda r:usd(r['power']))],[308,140,140,140],21,hi=[6,13])
note(32,143,347,'Geometry and provisional rates','Use the 10,603 m² plateau with 25% extra soil for edge grading at $45/m³. The trial deck costs $620 or $980/m², with retention at $85 or $145/m² and drainage at $95 or $125/m². The underside stays open. Full direct burial needs another takeoff.')
note(411,143,349,'Remaining engineering','Roof supports must carry the soil and upper equipment separately from the pressure shell. Verify clearance, drainage, groundwater and edges. Site foundations and common drainage stay in every case. P11 wet loads are screening results only.')
pdf.showPage()
page(5,'Sensitivity','What could change the decision','The tests change one input family at a time. Dollar totals include the stated reserve. They do not establish confidence limits.')
s=x['sensitivity']
tab(482,['Paid cash scenario','No cover','12 inches','36 inches'],[[r['name']]+[mm(v['paid']) for v in r['totals']]for r in s if r['name'] not in ('Half of eligible work','Equipment gift of $250,000')],[299,143,143,143],19.3,hi=[0])
txt(32,247,'Storage crossover',11.5,'b',teal)
para(166,247,592,f"The no-cover and 12-inch paid cases tie at about {usd(x['thresholds'][0])}/kWh with other rates fixed. The $241/kWh benchmark comes from shorter-duration projects. A different grid or backup strategy would change this comparison.",10.4)
txt(32,199,'Annual effects outside capital',14,'h')
tab(188,['Earlier thermal model and inspection','No cover','12 inches','36 inches'],[
 row('Heating / cooling duty, MWh thermal',lambda r:f"{r['heat']:,.1f}  /  {r['cool']:,.1f}"),
 row('HVAC electricity, MWh',lambda r:f"{r['hvac']:,.1f}"),
 row('Inspection hours / annual allowance',lambda r:f"{r['annualH']}  /  {usd(r['annualInspection'])}"),
 row('Added annual cost vs. no cover',lambda r:usd(r['annualDelta']))],[299,143,143,143],19,hi=[3])
para(32,76,728,'Cover reduces heating while increasing cooling duty. The change combines HVAC electricity at $0.137/kWh with incremental inspections at $145/h. Campus bills will depend on solar timing and tariffs. T15 predates M23 and does not model the bridge gap.',10.4)
pdf.showPage()
page(6,'Method and sources','Before seeking funding','The 443 M23 rows map to 353 cost extensions across the three alternatives. A single design uses only its applicable lines.')
note(32,464,344,'Scope reconciliation','Use installed quantities plus specified spares once. Count working storage, both protected banks and transition storage. Exclude the optional watch battery, the harvest-loss menu, 98 references and three mission supply flows. Of 31 open scopes, PV inverter work sits inside installed PV. The rest carry explicit allowances.')
note(411,464,349,'Uncertainty and cash','Use a 20% reserve for benchmark lines, 35% for custom work and 50% for open requirements with allowances. Keep full reserve when adjusting labor and gifts. Price uplift defaults to zero. Source dates differ. This model makes no common-year escalation adjustment. All 57 original requests still need supplier evidence.')
txt(32,334,'Quote priorities',14,'h')
tab(322,['Request','Obtain from the supplier or design team'],[
 ['Q25 and Q26','Formed stock, pressure fabrication hours, closures, 975.5 m of spools, delivery and lifting plans.'],
 ['Q24 and Q23','Survey, wet-deck design, edges, drainage, settlement, site access and geotechnical findings.'],
 ['Q32 and Q29','Storage beyond ten hours, controls, all converters, interconnection, backup and PV installation.'],
 ['Q31, Q34 and Q38','Resolve all 14 exit discharges, the shared PW-01 water source, pressure review and validation.']],[141,587],22.5,left=(0,1))
txt(32,185,'Benchmarks and project inputs',14,'h')
for i,(key,name,detail)in enumerate([
 ('AL','USGS · Aluminum, 2026','2025 ingot average of $1.80/lb. Assume delivered plate at $8/kg, 15% extra stock and 60 shop h/t.'),
 ('PV','DOE · PV, 2026 Q1','Table 2 brackets $1.32–$2.10/W. Use $1.70/W for ground and $2.10/W for upper PV.'),
 ('B18','NREL · Storage, 2025','Figure 2 uses $241/kWh and $372/kW. Its 1–10 h fit is extrapolated to 18.7–85.3 h working banks.'),
 ('LAB','BLS · Local wages, 2024','Production $24.72/h, construction $30.32/h and engineering $46.02/h before assumed burdens.'),
 ('KWH','EIA · Annual, 2025','Table 2.10 gives the Indiana commercial electricity proxy. No campus tariff was supplied.'),
 ('M23','ASTRO-USA · M23 bill','Follow the full crosswalk for W12 farm prices, controls, P11 masses, T15 loads and B18 banks.')]):
    url=basis['sources'][key][1]
    txt(32,161-i*20,name,9.7,'b',teal,158,False,url if url.startswith('http') else base+url)
    txt(200,161-i*20,detail,9.9,'r',gray,559)
pdf.showPage()
pdf.save()
