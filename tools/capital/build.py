"""Compile Stage 24 rates and auditable quantities from the public engineering schedules.
Run from repository root with python -B tools/capital/build.py. No network access.
"""
import csv,json,math
from pathlib import Path
from collections import Counter
P=Path('primary-habitat')
OUT=P/'capital'
OUT.mkdir(exist_ok=True)
def rows(name):
    with (P/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
bill={r['Line']:r for r in rows('materials/Materials')}
def qty(id):return float(bill[id]['Total'])
def tot(rs,key):return sum(float(r[key]) for r in rs)
def write(path,obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n')
sources={
 'AL':['USGS · Mineral Commodity Summaries 2026, Aluminum','https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-aluminum.pdf','2025 estimated US ingot spot average $1.80/lb, about $3.97/kg. Assume $8/kg for delivered thick stock, 15% extra input and $1.50/net kg for shop consumables. Forming and joining hours are separate. The ingot price alone cannot buy the shell.'],
 'PV':['DOE · Solar Photovoltaic System Cost Benchmarks, 2026 Q1, table 2','https://www.energy.gov/cmei/systems/solar-photovoltaic-system-cost-benchmarks','PV-only modeled market prices in 2025 dollars. The 200 MW utility system is $1.32/W DC and the 600 kW commercial carport is $2.10/W DC. Assume $1.70/W ground and $2.10/W upper including normal racks, inverters, wiring and installation. Our size, tilt and mounts differ.'],
 'B18':['NREL · Cost Projections for Utility-Scale Battery Storage, 2025 Update, figure 2','https://docs.nlr.gov/docs/fy25osti/93281.pdf#page=13','2024 cost split of $241/kWh and $372/kW, fitted over 1 to 10 hours. Applied to nameplate energy plus all converters. The working bank alone lasts 18.7 to 85.3 hours at nameplate power. This extrapolation needs a vendor study.'],
 'LAB':['BLS · Lafayette–West Lafayette wages, May 2024, table 1','https://www.bls.gov/regions/midwest/news-release/2025/occupationalemploymentandwages_lafayette_20250512.htm','Local mean wages for production, construction and engineering are $24.72, $30.32 and $46.02 per hour. Assumed loaded rates of $35, $85 and $145 include employer costs and, for trades and professionals, contractor overhead and fees. These are planning rates.'],
 'KWH':['EIA · Electric Power Annual, table 2.10','https://www.eia.gov/electricity/annual/table.php?t=epa_02_10.html','Indiana 2025 commercial average of $0.137/kWh is a sensitivity only. Actual campus tariff, self-consumption, curtailment and exports differ.'],
 'W12':['W12 · Full farm build comparison','primary-habitat/water/Full-partial-cost.csv','Reuse profile, cuts, pump, lamp-equivalent pricing and work hours once. See Farm-sources C1, C4 and C6 for comparison products.'],
 'C':['Farm · Price references','primary-habitat/farm/Farm-sources.csv','Product references carried from the farm study. Hardware fit and current delivered cost need confirmation.'],
 'S':['Controls · Instrumentation references','primary-habitat/controls/Evidence.csv','S codes are prior component comparisons from the controls schedule. Allow installation, qualification and calibration separately.'],
 'M23':['M23 · Materials and gaps','primary-habitat/materials/Materials.csv','Use totals including spares once. Schedule references, alternatives and repeated quantities add no independent charge.'],
 'P11':['P11 · Skin and ring mass','primary-habitat/reinforce/P11-masses.csv','Skin and ring mass by part. Add the separate P11 closure schedule once. Openings, fabrication yield and final design can change procurement weight.'],
 'PL':['P11 · Closure mass','primary-habitat/reinforce/P11-closures.csv','Count times mass per closure, including the lock divider.'],
 'T15':['T15 · ZR7 thermal cases','primary-habitat/thermal/Thermal-cases.csv','Earth, 8,760 hourly values per depth. Heating and cooling duties are thermal energy. Annual electric demand uses the annual column. Earlier fit-out and cover geometry apply.'],
 'PWR':['B18 · Bank options','primary-habitat/battery/Bank-options.csv','Choose one Earth depth at a time and retain working, both protected banks and transition storage. Recheck with revised loads.'],
 'PCS':['B18 · Protection and conversion','primary-habitat/battery/Protection.csv','Add two protected converters and one transition converter to the working converter.'],
 'LOAD':['P11 · Independent deck','primary-habitat/reinforce/Top-force.csv','Wet screening load includes the upper equipment. Actual paths, joints, foundations and edges need redesign and engineering.'],
 'A':['C24 · Planning allowance','','Estimated unit prices, hours, supervision, scope and reserves where no quote exists. Local delivery assumed unless specified. Replace with a documented quote before funding.'],
}
# Every priced work row has ONE physical cost owner. References never extend a price.
ledger=[]
depths=(0,12,36)
def put(code,group,q,rate=0,t=0,e=0,p=0,*,n=None,u=None,id=None,title=None,scope=None,note='',src='A',risk=None,knob='',gift=False,bundle=False):
    b=bill.get(code,{})
    if n is None:n=qty(code)
    scope=scope if scope!=None else b.get('Configuration','All')
    if risk==None:risk='Open' if b.get('Basis')=='Open' else 'Custom'
    ledger.append(dict(id=id or code,bom=code,group=group,quote='Q%02d'%q,name=title or b['Item'],scope=str(scope),n=round(n,8),unit=u or b['Unit'],rate=round(rate,8),trade=t,prep=e,pro=p,risk=risk,source=src,knob=knob,gift=gift,bundle=bundle,note=note))
def lump(code,group,q,rate,t=0,**kw):put(code,group,q,rate,t,n=1,u='allowance',**kw)
def keys(pre):return [k for k,b in bill.items() if k.startswith(pre) and b['Basis'] in ('Counted','Allowance')]
def grouped(code,other):links[code]=other
links={}
massRows=rows('reinforce/P11-masses')
closures=rows('reinforce/P11-closures')
mass={}
for r in massRows:
    suffix=r['Part'][:2].upper()
    for prefix,field in [('SH','Skin kg'),('RG','Full rings kg')]:
        mass[prefix+'-'+suffix]=float(r[field])*int(r['Count'])
mass['RG-PC']=sum(float(r['Course kg'])*int(r['Count']) for r in massRows)
for end in ['D','E']:
    mass['PL-'+end]=sum(float(r['P11 kg'])*int(r['Count']) for r in closures if r['Closure'][0].upper()==end)
assert abs(qty('MASS')-sum(mass.values()))<.001
for k,v in mass.items():
    put(k,'Pressure shell',25,10.7,.06,n=v,u='net kg',src='AL',knob='metal',title=bill[k]['Item']+' · '+bill[k]['Location'],note='P11 mass. Stock at 1.15 × rate plus $1.50/net kg. Default 60 shop hours/t for forming, machining, welding and shop checks. No certification assumed.')
length=tot(rows('solar/P09-passages'),'Length m')
put('GAL','Passages & doors',25,9000,38,n=length,u='m',note='179 fixed spools by P09 centerline. Provisional formed sections with floors. Final passage wall, openings and pressure design unresolved.')
for k in keys('SLIDE'):put(k,'Passages & doors',25,95000,240,note='Sliding section only. Exclude duplicate tunnel lengths.')
put('PA','Foundations & finishes',24,5500,24,note='Room saddle and connection. Common substructure below.')
for k,r,h in [('HA',32000,84),('HH',65000,120),('HX',46000,120),('HE',68000,250),('F02',72000,155)]:
    put(k,'Passages & doors',25,r,h,note='Hatch hardware, control and seal or ramp assembly. Adjacent routes to grade are separate.')
put('SH-X1','Passages & doors',25,8500,45,n=qty('GAL'),u='spool',note='Joint, restraint, test and seal allowance per spool. Actual weld and penetration quantities open.')
put('SH-X2','Passages & doors',31,115000,400,n=qty('HX'),u='route',note='Allow one grade route per threshold. Two south conflicts remain. Confirm each accessible discharge and responder route.')
put('SH-X3','Foundations & finishes',24,155,.55,n=qty('LAND-H'),u='m² pad',id='SUB',title='Base foundations and anchors',note='Pad area proxy for substructure under rooms and links. Exclude room saddles, initial site grading and independent cover deck.')
put('SH-X3','Foundations & finishes',27,420,1.8,n=qty('DECK'),u='m²',id='FLR',title='Room floors, linings and finishes',note='Nominal room deck area. Includes service edges, internal partitions, general lighting and acoustic finishes.')
outer=tot([r for r in rows('thermal/Envelope') if r['Design']=='ZR7'],'Total m2')
put('SH-X4','Foundations & finishes',27,125,.64,n=outer,u='m²',note='T15 opaque envelope proxy for insulation, coating and moisture protection on barrels and links. Confirm with P11 surfaces.')
# Farm procurement uses W12 material extensions. No second charge for reference rows.
profile,cuts,pump,lamp,prep,review=rows('water/Full-partial-cost')
frames=sum(qty(k) for k in keys('RK-'))
planes=sum(qty(k) for k in keys('LT-'))
for k in keys('RK-'):
    put(k,'Food production',35,(float(profile['USD'])+float(cuts['USD']))/frames,float(review['Quantity'])/frames,float(prep['Quantity'])/frames,src='W12',gift=True,risk='Market',note='W12 stock and cuts spread over 660 frames. Eight hours of dry preparation and inventory plus four qualified hours per rack. Stock credit excludes cuts.',)
    ledger[-1]['giftRate']=float(profile['USD'])/frames
for k in keys('LT-'):
    put(k,'Food production',35,float(lamp['USD'])/planes,.85,src='W12',gift=True,risk='Market',note='W12 3,300 lamp equivalents spread over 1,480 planes. Capacity pricing proxy. Specify actual fixtures and drivers before ordering.')
for k in keys('TR-'):put(k,'Food production',35,185,.35,.25,gift=True,note='Dry tray labeling and unpacking only for student work.')
put('FP-3','Food production',35,float(pump['USD per unit']),0,src='W12',risk='Market',gift=True,note='Includes 33 stored spares. Install working units with FK-3.')
for i,(rate,h) in enumerate([(285,1.2),(225,1),(520,2.5)],1):put('FK-'+str(i),'Food production',35,rate,h,note='Rack kit with qualified connections. Device packages priced under controls.')
lump('F-X','Startup stores',35,38000,note='First planting and sanitation stocks only. Recurring inputs pass to Stage 25.')
air={'Recirculation train':(32000,96),'CO2 removal':(130000,180),'Oxygen generation':(220000,240),'Outside air':(48000,92),'Trace control and sensing':(16000,44),'Crew drying':(8500,24)}
for k in keys('AIR-'):put(k,'Air & temperature',30,*air[bill[k]['Item']],note='Research equipment in '+bill[k]['Location']+'. Check duty, materials and backup. Train sensors exclude the general watch list.')
for k in keys('DR-'):put(k,'Air & temperature',30,8800,22,note='Paired local drying sets. Heat rejection through AX-3.')
put('SEAL','Air & temperature',30,16500,80)
for k in keys('DUCT-'):put(k,'Air & temperature',30,32+.28*int(k[5:]),.55+int(k[5:])*.002,note='Per routed meter at scheduled diameter. Fittings in AX-1.')
put('VENT','Air & temperature',30,395,3)
put('RIS','Air & temperature',30,18000,75)
for j,r in enumerate([60,40,210],1):put('RS-'+str(j),'Air & temperature',30,r,note='Initial usable reserve or removal media capacity. Storage and handling in AX-2.')
for j,(rate,h) in enumerate([(380000,2100),(135000,520),(1650000,4800),(930000,3100)],1):
    lump('AX-'+str(j),'Air & temperature' if j!=4 else 'Utilities & fire',30 if j!=4 else 31,rate,h,note=['System fittings, filters and isolation.', 'Includes initial charge systems and independent gas delivery hardware.', 'Central cooling, heat exchange, condensate and heat rejection plant held constant for all depths.', 'Habitat fire protection and emergency systems only.'][j-1])
for k in keys('TK-'):put(k,'Water & waste',34,5600,20)
put('MED','Startup stores',28,12)
for k in keys('P-'):
    if k=='P-GB':put(k,'Water & waste',34,4200,32)
    else:put(k,'Water & waste',34,58,1.1,note='M23 routed length includes 15% allowance and risers. No added routing factor.')
lump('P-BX','Water & waste',34,86000,210,note='Provision for a future separate supply. Both current branches still depend on PW-01. No redundancy credit.')
for k in keys('W-'):put(k,'Water & waste',34,9500 if k in ('W-UR','W-HY','W-FS') else 2100,34 if k in ('W-UR','W-HY','W-FS') else 8,note='Collection, fixtures and containment. Treatment hardware is separate.')
lump('W-X','Water & waste',34,950000,3600,note='First treatment skids, barriers, media, sample and diversion equipment. No recurring consumables or performance credit.')
for k in keys('IN-'):
    use=bill[k]['Item']
    case=k.startswith(('IN-WT-','IN-PW-','IN-C-A4'))
    loose=any(x in use.lower() for x in ('study','store','stowage','storage','linen','dry goods','dining','rations','table','stock','supplies','kits'))
    r,t,e=(3200,9,0) if case else (1750,2,3) if loose else (6800,18,0)
    if k in ['IN-LAB','IN-MY','IN-PK']:r,t,e=18000,36,6
    if k=='IN-CQ':r,t,e=4400,11,6
    put(k,'Crew & research',36 if case or k in ['IN-LAB','IN-MY','IN-PK'] else 28,r,t,e,gift=loose,note='Casework and restraints only. Treatment process in W-X.' if case else 'Furnishing at '+bill[k]['Location']+'. Student hours cover unpacking, inventory and loose items only.')
for k,(r,t,e) in {1:(42000,155,0),3:(10500,32,0),4:(9500,48,0),5:(155000,330,0),6:(36500,120,0),7:(2600,4,3),8:(950,2,1),9:(3900,8,2),11:(52000,35,0),12:(38000,220,0),13:(9300,44,0),16:(1850000,4200,0),17:(320000,680,0),18:(265000,520,0),19:(32000,60,20)}.items():
    put('F%02d'%k,'Rover & training',37,r,t,e,note='Specialist equipment and fitting. Student time for inventory only. Field rig design, proof and rescue approvals remain open.')
put('F15','Rover & training',37,62,.12,n=qty('LAND-Y'),u='m²',note='Crew yard surface, terrain and local barriers only.')
put('F20','Rover & training',38,p=2200,note='Field systems engineering and acceptance only.')
put('FENCE','Site & access',23,95,.38,note='One fence around the hypothetical plot. Verify boundary and gate locations.')
put('SITE-1','Site & access',23,48,.1,n=qty('LAND-RV'),u='m²',note='Rover course footprint as a grading, surface and barrier proxy.')
put('SITE-2','Site & access',23,115,.22,n=sum(qty('LAND-'+k) for k in ['L','T','N','MA']),u='m²',note='Response and transfer links, rover link and control apron only.')
lump('SITE-3','Site & access',23,120000,375,note='Access gates and easement coordination. Survey in SP-2. No land purchase or right-of-way acquisition.')
lump('SITE-4','Site & access',23,1200000,4800,note='Common earthwork, service trenches, stormwater and permit allowances. Array installation and cap drainage priced separately.')
# MC03–05 serve installed video only. The spare in I-CAM gets no installation.
for k,(r,h) in {3:(140,1.25),4:(90,.5),5:(180,3)}.items():
    for d,n in [('All',qty('I-CAM')-1),('Covered',qty('I-CAM-UP'))]:
        put('MC%02d'%k,'Mission Control',37,r,h,n=n,scope=d,id='MC%02d'%k+('-UP' if d=='Covered' else ''),note='107 installed base views. Add five upper views only with cover. Excludes one loose spare.')
for j,(r,h,e) in {6:(18500,82,0),7:(9100,38,0),8:(3700,18,1),10:(0,560,170),11:(48000,140,0),12:(2700,11,0),13:(5600,16,0),14:(1295,3,1),15:(149.99,1,1),16:(2399.99,10,0),17:(2100,3,4),18:(19000,60,0),19:(0,240,0)}.items():
    src={14:'S39',15:'S40',16:'S41'}.get(j,'A')
    put('MC%02d'%j,'Mission Control',37,r,h,e,p=160 if j==19 else 0,src=src,risk='Market' if src!='A' else 'Custom',gift=j in [14,15,16,17],note={10:'Student tag inventory and documentation. Staff configure and verify the control register.',16:'Single shared display with four video tiles.',19:'Ground network and workstation checks. Independent access review is SP-7.'}.get(j,'Ground link and console package. Crew screen positions use I-TV.'))
for j,(r,t) in enumerate([(13800,75),(19800,100),(4400,15),(1600,8),(1950,8),(320,2),(1100,8),(850,6),(3200,16),(1350,8),(950,2),(340,1)],1):
    put('MC-B'+str(j),'Mission Control',37,r,t,note='Detached 48 m² building. Utilities and HVAC are additional.')
put('MC-W','Mission Control',37,39000,260)
lump('MC-X','Mission Control',37,66000,340,note='Local connections, fire protection, HVAC and sanitary service for the separate 8 × 6 m facility.')
# PV rates include vendor labor and ordinary rack structure. Brush, independent deck and special services are incremental.
for field in ['PV1','PV2','UP']:
    up=field=='UP'
    group='Upper solar' if up else 'Ground solar'
    k=field+'-M'
    put(k,group,32,2.1 if up else 1.7,n=qty(k)*440,u='W DC',src='PV',knob='upper' if up else 'ground',risk='Market',bundle=True,title=field+' installed array',note='440 W each. Includes ordinary tables, posts, inverters, DC strings and installation. Exclude battery, additional roof structure and cleaning.')
    for part in ['T','P']:grouped(field+'-'+part,k)
    put(field+'-B',group,32,4900,24,note='Drive, brush and controls per table. Guide stock is separate.')
    put(field+'-R',group,32,45,.18,note='Paired rail length already counts both sides.')
grouped('ELEC-1','PV1-M / PV2-M / UP-M')
put('PD','Utilities & fire',29,32000,92)
put('PF','Utilities & fire',29,19000,64)
lump('ELEC-2','Utilities & fire',29,1350000,7800,note='Site and building cables, protection and bonding downstream of vendor packages.')
lump('ELEC-3','Storage',32,380000,1400,note='Extra campus site separation, barriers, alarms and emergency access beyond battery vendor scope. No repeat of standard enclosure services.')
lump('ELEC-4','Utilities & fire',29,1600000,3400,note='Grid service, metering and standby interface with temporary backup allowance. Utility reinforcement, permanent generator sizing and island approval open.')
for f in ['PV1','PV2','UP']:
    put('ELEC-5','Upper solar' if f=='UP' else 'Ground solar',32,2200,n=math.ceil(qty(f+'-B')*.05),u='spare kits',id='SPARE-'+f,scope='Covered' if f=='UP' else 'All',note='Initial drives and heads for 5% of '+f+' tables, rounded up.')
area=float(rows('materials/Cap-volume')[0]['Plateau m2'])
protections={int(r['Cover']):r for r in rows('battery/Protection') if r['World']=='Earth'}
banks={int(r['Cover']):r for r in rows('battery/Bank-options') if r['World']=='Earth'}
thermal={round(float(r['depth'])/.0254):r for r in rows('thermal/Thermal-cases') if r['design']=='ZR7' and r['world']=='Earth'}
force={int(r['Cover in']):float(r['Total down kN']) for r in rows('reinforce/Top-force') if r['World']=='Earth' and r['Case']=='Wet'}
covers=[]
for d in depths:
    b='B'+str(d)+'-'
    pcs=protections[d]
    extra=2*float(pcs['Each protected PCS kW'])+float(pcs['Transition PCS kW'])
    for part in ['W','A','B','N','PC']:
        power=part=='PC'
        put(b+part,'Storage',32,372 if power else 241,knob='pcs' if power else 'cell',src='B18',risk='Market',bundle=True,note='NREL component extrapolation to B18. This bank is one of four. The campus premium is separate.' if not power else 'B18 working converter alone. Protected and transition converters follow separately.')
    put(b+'PC','Storage',32,372,n=extra,u='kW',id=b+'AUX',title='Protected and transition conversion',knob='pcs',src='B18',risk='Market',bundle=True,note='B18 Protection schedule. Two protected converters plus transition unit. Excludes optional watch bank.')
    assert sum(qty(b+k) for k in ['W','A','B','N'])==float(banks[d]['All banks kWh'])
    cap=qty('CAP-'+str(d)) if d else 0
    if d:
        put('CAP-'+str(d),'Earthwork',24,45,bundle=True,knob='soil',note='Placed top prism only. Assume $25/m³ delivered plus $20/m³ placement. Soil source and haul distance open.')
        for name,group,n,u,r,text in [
          ('Backfill at retained edges','Earthwork',.25*cap,'m³',45,'Extra 25% of prism for edge grading only. No infill under the bridge. A direct burial would require a fresh survey and takeoff.'),
          ('Drainage and waterproofing','Drainage',area,'m²',95 if d==12 else 125,'Drainage mat, barrier, outlets and overflow. Common site drains in SITE-4.'),
          ('Dedicated load path','Deck & retention',area,'m²',620 if d==12 else 980,'Independent footings, posts, beams, clearance, riser adjustments and deck for soil and upper field. Does not credit the pressure shell.'),
          ('Retaining edges','Deck & retention',area,'m² plan',85 if d==12 else 145,'Plan-area proxy pending retained edge profile and geotechnical investigation.')]:
            put('CAP-X',group,24,r,n=n,u=u,id='D'+str(d)+'-'+name.split()[0].upper(),title=name,scope=d,bundle=True,note=text,knob='soil' if group=='Earthwork' else 'deck'+str(d) if name.startswith('Dedicated') else '')
    put('SP-1','First inspection',38,p=1,n={0:460,12:860,36:1140}[d],u='h',id='INS-'+str(d),scope=d,title='Exterior and cover acceptance',note='One-time access and envelope survey. Covered cases add drainage, waterproofing, deck, settlement and load checks. Recurring rounds excluded.')
    th=thermal[d]
    covers.append(dict(depth=d,area=area if d else 0,prism=cap,soil=cap*1.25,wet=force.get(d,0),panels=int(banks[d]['Issued modules']),energy=float(banks[d]['All banks kWh']),pcsKW=qty(b+'PC')+extra,heat=float(th['heatMWh']),cool=float(th['coolMWh']),hvac=float(th['annual']),peak=float(th['heat']),annualH={0:120,12:240,36:360}[d]))
# Price only actual devices/allowances, never a second set of state tags.
inst={r['SKU']:r for r in rows('controls/Instrumentation-BOM')}
proxies=dict(BOX=290,BUS=1250,CHEM=12000,DO=425,DP=385,DRAIN=70,EXT=4200,FAN=890,FIB=2800,FIELDIO=3900,GAS=7500,MET=4200,MOB=3600,PLAY=1450,POT=18000,PWR=780,RAD=1250,SVR=7500,TV=1850,WIND=980)
proxies.update({'COVER-CAP':2400,'WATER-FT':1250,'WATER-LD':530,'WATER-LS':315,'WATER-LT':970,'WATER-OK':175,'WATER-QI':2150,'WATER-SP':490,'WATER-XV1':1250,'WATER-XV2':1250})
for k in keys('I-'):
    sku=k[2:].removesuffix('-UP')
    ref=inst.get(sku,{})
    rate=ref.get('Reference unit USD')
    source=ref['Source'] if rate else 'A'
    r=float(rate) if rate else proxies[sku]
    t=0 if sku=='CAM' else 1.5 if r<200 else 3 if r<1000 else 8
    put(k,'Cover monitoring' if sku=='COVER-CAP' else 'Upper solar' if k=='I-CAM-UP' else 'Instrumentation',33,r,t,0 if sku=='CAM' else .25,src=source,risk='Market' if rate else 'Custom',gift=True,
        note='Camera hardware only. Installation under MC03–05.' if sku=='CAM' else 'Bench inventory only for students. Qualified mounting, wiring and check hours are provisional. Confirm sensor grade and tag-to-device mapping.')
for i,r in enumerate([3,5,2.4,9,5,7,3],1):put('FOOD-'+str(i),'Startup stores',28,r,note='Opening pantry buffer only. No simultaneous full-loss menu.')
lump('FOOD-X','Startup stores',28,4500,note='First pantry and supplements provision. Diet review and recurring purchases to follow.')
for i,c in enumerate([17000,22000,32000,38000,26000,13000,12500,8500,58000,34000,7300],1):
    put('KIT-'+str(i),'Startup stores',38,c,e=6,note='Opening service stock only. Student hours for counting and labeling.')
for i,(q,h,detail) in enumerate([
    (38,12000,'P11 pressure boundary design assurance, independent weld review and witnessed tests. Shop work priced separately.'),
    (22,14000,'Geotechnical and utility survey, architectural design, civil, structural and foundation reviews. No land or external utility upgrades.'),
    (38,4600,'Systems balancing, HVAC commissioning and air validation.'),
    (31,2100,'Accessibility, fire and exit analysis. Remedial construction beyond SH-X2 is open.'),
    (38,2400,'Water validation and sanitary checks.'),
    (29,3800,'Protection, islanding, interconnection engineering and validation.'),
    (38,1250,'Independent human factors, privacy and access acceptance.')],1):
    put('SP-'+str(i),'Professional services',q,p=1,n=h,u='h',note=detail)
put('SP-8','Freight & lift',26,38500,170,n=84,u='barrel lots',note='Haul, route coordination and crane time for 84 barrel lots with closure and link allocations. Heavy lifts separate from shop work. Confirm shipping splits and route constraints.')
put('SP-2','Professional services',22,p=1,n=16000,u='h',id='PM',title='Owner coordination and project management',note='Planning allowance of eight 2,000-hour staff years. No overlap with contractor shop supervision.')
for k,v in links.items():
    assert k in bill and all(a in bill for a in v.split(' / '))
ops={k for k in bill if k.startswith("90-") and bill[k]["Basis"]=="Allowance"}
assert len(ops)==3
priced={r['bom'] for r in ledger}
assert not (set(links)&priced)
assert set(bill)==priced|ops|set(links)|{k for k,x in bill.items() if x['Basis'] in ['Option','Reference']},set(bill)-set(links)-priced
assert len(ledger)==len(set(r['id'] for r in ledger))
assert len(bill)==443 and sum(r['Basis']=='Open' for r in bill.values())==31
for r in rows('controls/Evidence'):
    if any(x['source']==r['Key'] for x in ledger):sources[r['Key']]=[r['Title'],r['Source URL'],'Controls study comparison, '+r['Review date']+'. Confirm actual delivered price and compatibility.']
assert {r['source'] for r in ledger}<=set(sources)
audit=[]
for k,r in bill.items():
    uses=[x['id'] for x in ledger if x['bom']==k]
    treatment='Extended' if uses else 'Included in '+links[k] if k in links else 'Alternative excluded' if r['Basis']=='Option' else 'Stage 25 operating supply' if k in ops else 'Reference only'
    audit.append(dict(id=k,item=r['Item'],category=r['Category'],basis=r['Basis'],scope=r['Configuration'],schedule=r['Source'],note=r['Specification'],total=r['Total'],unit=r['Unit'],treatment=treatment,rows=uses))
result=dict(asof='2026-12-31',ledger=ledger,sources=sources,covers=covers,audit=audit,defaults=dict(metal=8,shop=60,cell=241,pcs=372,ground=1.7,upper=2.1,deck12=620,deck36=980,soil=45,prep=35,trade=85,pro=145,share=100,supervise=10,gift=0,escalation=0,risk=100,kwh=.137),reserves=dict(Market=.2,Custom=.35,Open=.5))
write(OUT/'Capital-basis.json',result)
Path('website/capital-data.js').write_text('const CAPITAL24='+ (OUT/'Capital-basis.json').read_text().rstrip()+';\n')
print('Stage 24',len(bill),'mapped,',len(ledger),'extensions.',Counter(r['risk'] for r in ledger))
