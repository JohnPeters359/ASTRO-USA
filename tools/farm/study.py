"""P04 planning workbook. Paths from repository root. No device I/O."""
from pathlib import Path
import csv,json,math
D=Path('primary-habitat/farm')
def read(p):return list(csv.reader(open(p,encoding='utf-8-sig')))[1:]
def write(k,header,rows):
    with (D/(k+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header.split(','));w.writerows([[round(v,6)if isinstance(v,float) else v for v in r]for r in rows])
sources=[
('H1','Dalastra et al. • Horticultura Brasileira 2020','Lettuce comparator, 1 L/min per channel. Confirm actual return and slope.','https://doi.org/10.1590/S0102-053620200103'),
('H2','NCRAC • Hydroponic components','1–4% slope comparison only.','https://www.ncrac.org/files/inline-files/hyroponic_components.pdf'),
('H3','Scientific Reports • 2023','200 µmol/m²/s × 16 h lettuce lighting comparator.','https://doi.org/10.1038/s41598-023-36997-2'),
('H4','Kusuma et al. • Horticulture Research 2020','2.5 µmol/J fixture assumption. Delivery 80% is a design assumption.','https://doi.org/10.1038/s41438-020-0283-7'),
('H5','Wheeler et al. • JASHS 1994','About 4 L/m²/d near mature lettuce canopy. Other crops and higher light need measurements.','https://doi.org/10.21273/JASHS.119.3.610'),
('H6','NASA • Plant Water Management','Reduced gravity changes fluid behavior. No flight credit for an open film.','https://science.nasa.gov/biological-physical/investigations/pwm/'),
('H7','Virginia Tech • NFT systems','System component and monitoring context only.','https://ext.vt.edu/content/pubs_ext_vt_edu/en/SPES/spes-467/spes-467.html'),
('A1','NASA • Wheeler, vertical farming','20–25 m²/person at roughly 30–40 mol/m²/d. General O2 planning screen, not crop performance.','https://ntrs.nasa.gov/citations/20205008832'),
('A2','NASA • Biomass Production Chamber','Mixed trials, 540 kg O2 and 739 kg CO2. Historical gas ratio only, not a daily yield.','https://ntrs.nasa.gov/citations/20040089951'),
('A3','NASA • OCHMO-TB-004 Rev D','Thermal amine scrubber at 2 mmHg, 3.7 kg/d. Vacuum regeneration. CO2 limit and mixing context.','https://www.nasa.gov/wp-content/uploads/2023/12/ochmo-tb-004-carbon-dioxide.pdf'),
('A4','NASA • Advancing OGA','2.3 to 9.2 kg O2/d selectable, 5.4 kg/d nominal. Equipment comparison only.','https://ntrs.nasa.gov/citations/20150016494'),
('A5','NASA • Sabatier ceiling','ISS-type oxygen recovery limit near 50%. No recovery credit on a venting TAS.','https://ntrs.nasa.gov/citations/20240002161'),
('A6','NASA • ECLSS','Functions include pressure, trace gas, humidity, ventilation and water.','https://www.nasa.gov/reference/environmental-control-and-life-support-systems-eclss/'),
('A7','Flynn et al. • BLiSS trade study','Primary biological waste and water comparison. No demonstration of crew air closure.','https://ntrs.nasa.gov/citations/20260001693'),
('A8','ASTRO-USA • Mission basis','Six people. Divide row 14 by 14. No leaks, industrial loads or EVA in metabolic rates.','../mission/Crew_totals.csv'),
('A9','NASA • Crew carbon dioxide','3 mmHg one-hour mean limit for the cited flight benchmark. Verify terrestrial criteria independently.','https://www.nasa.gov/ochmo-tb-004-carbon-dioxide-2/'),
('C1','80/20 • 1010 profile','USD 0.45/in and 3.00 per cut, 0.0424 lb/in. Mill stock, fasteners excluded.','https://8020.net/1010.html'),
('C2','CropKing • 3.75 in NFT channel','USD 6.20 per 4 ft reference. 1 m cuts. CAD profile is generic.','https://cropking.com/products/375-nft-growing-channel'),
('C3','CropKing • Channel ends','USD 1.95 each, six of each style. Custom cover excluded.','https://cropking.com/collections/nft-channel-components-1'),
('C4','Hydrobuilder • Active Aqua 550','USD 51.02 comparison. Pump envelope, duty point and safe submergence unconfirmed.','https://hydrobuilder.com/products/active-aqua-submersible-water-pump-550-gph'),
('C5','Hydrofarm • Pump manual p. 2','33 W benchmark only. Verify pump curve against installed head.','https://assets.1000bulbs.com/pdf/hydrofarm-aapw550-instruction_manual.pdf'),
('C6','Hydrobuilder • PFS four-pack','USD 266.67 per four 40 W bars. Price-normalized wattage sensitivity only.','https://hydrobuilder.com/products/growers-choice-pfs-series-led-grow-light-pack-of-4-light-bars'),
('C7','PFS • Dimensional sheet','1199 mm reference exceeds 1016 mm allowance. Do not buy for this frame.','https://www.htgsupply.com/wp-content/uploads/2025/01/PFS-Flyer-Spec-Sheet.pdf'),
('C8','US EIA • Indiana commercial 2025','USD 0.137/kWh reference. Excludes campus tariff and demand charges.','https://www.eia.gov/electricity/annual/secrev-map.php'),
('C9','BLS • Lafayette May 2023','USD 31.87/h and 46.08/h wage proxies. Effort is an assumption. Excludes burdens and approvals.','https://www.bls.gov/oes/2023/may/oes_29200.htm')]
write('Farm-sources','Key,Reference,Use and limits,Link',sources)
positions=read(D/'Tower-locations.csv')
bays=sorted(set(r[1]for r in positions if r[2]=='Bay'))
assert len(bays)==26
banks=[]
for i,k in enumerate(bays):
    air=i<20
    shift=i%4 if air else (i-20)%3
    banks.append([k,'Air trial' if air else 'Food trial',shift+1,shift*(6 if air else 8),18 if air else 16,540 if air else 200,10,9.6,10*(300 if air else 120)])
write('Lighting-banks','Bay,Role,Bank,Start local hour,On hours,PPFD target,Towers,Projected m2,LED capacity W',banks)
schedule=[]
for t in range(24):
    lit,low=[sum(10 for b in banks if b[1]==k and (t-b[3])%24<b[4]) for k in ('Air trial','Food trial')]
    core=260*(33+4)/1000
    schedule.append([t,lit,low,lit*.2592,low*.096,core,lit*.2592+low*.096+core])
write('Daily-loads','Hour,High lit racks,Standard lit racks,High LED kW,Standard LED kW,Pump and controls kW,Total kW',schedule)
crew=read('primary-habitat/mission/Crew_totals.csv')[0]
o,c,d,h=[round(float(v)/int(crew[0]),6) for v in crew[4:8]]
assert (o,c,d,h)==(4.92,6.24,15,2.4)
ratio=540/739*44/32
air=[]
for n in (20,19,18,17,15,10,5,0):
    area=n*9.6*.90
    for pq in [1,ratio,o*44/(32*c)]:
        # 25 m² per crew is the less favorable end of the area screen. No net gas credit for low-light towers.
        cap=area/25*(o/6)
        offer=min(c,cap/(pq*32/44));po=offer*pq*32/44
        air.append([n,area,pq,cap,po,offer,100*po/o,100*offer/c,max(0,o-po),c-offer])
write('Plant-air','High bays,Effective m2,Net mol O2 per mol CO2,Area O2 ceiling proxy kg per d,Crew carbon limited O2 kg per d,CO2 uptake kg per d,O2 percent,CO2 percent,O2 trim kg per d,CO2 trim kg per d',air)
write('Air-reserve','Hours,Nominal oxygen kg,CO2 removed kg,Isolated drinks L,Hygiene L,Electrolysis water kg gross,Design oxygen kg with margin,Design CO2 kg with margin,Design electrolysis water kg,Separate drink and hygiene L with margin',
      [[t,o*t/24,c*t/24,d*t/24,h*t/24,o*t/24*9/8,1.15*o*t/24,1.15*c*t/24,1.15*o*t/24*9/8,1.15*(d+h)*t/24]for t in (8,24,72,168,336)])
write('Backup-allocation','Block,Allowance,Quantity,Test target,Status',[
['R1','CO2 capture and regeneration',3,'3.7 kg/d each at 2 mmHg benchmark. Two surviving units >7.176 kg/d.','Verify vacuum or compressor and disposal path, cycle peaks, humidity and distribution.'],
['R2','Water electrolysis trains',2,'9.2 kg/d each maximum comparator. One surviving unit >5.658 kg/d.','Source tanks, analyzers, H2 handling, cooling and isolated distribution pending.'],
['R2','Stored oxygen bank',1,'72 h design example 16.974 kg usable before residual gas, leaks and EVA.','Separate from generator. Add independent carbon removal and mixing for power loss.'],
['R1','Separate CO2 removal reserve',1,'72 h design removal 21.528 kg CO2. Sorbent mass requires measured capacity.','Specify portable equipment, protected fan power and accessible conditions.'],
['R3','Independent atmosphere paths',2,'Each supports six. Separate detection, circulation, humidity, trace cleanup and cooling.','Airflow, equivalent clean-air delivery and heat rejection open.'],
['R3','Pressure control and buffer gas',1,'Supply measured leak plus unrecovered lock and purge losses.','Need nitrogen, oxygen and inert inventory by environment. No plant N2 credit.'],
['R4','Independent potable supply',1,'72 h six people with 15% margin = 60.03 L. Electrolysis needs separate feed.','Verify storage, purity release, drinking and minimum hygiene.'],
['R5','Waste isolation and hold',1,'Divert off-spec streams for full outage. No return into crew or crop water.','Tankage and temporary collection need a stream balance.'],
['R6','Isolated local controller and essential bus',2,'Each remains available after a single feeder or communications fault.','Test separate rooms, penetrations, common losses, power and heat rejection.']])
# Flight and access geometry screens
doors=sorted(set(tuple(r[:2])for r in read('primary-habitat/mockup/Transit-tests.csv')))
transit=[]
for door,direction in doors:
    for angle in range(91):
        a=math.radians(angle);width=400*math.cos(a)+1160*math.sin(a)
        transit.append([door,direction,angle,width,(1000-width)/2,140,'Fits'if width<=1000 else 'Blocked'])
write('T10-transit','Door,Travel,Yaw deg,Width mm,Spare each side mm,Above mm,Ideal opening only',transit)
write('Gravity','World,g m per s2,Static Pa,Assumed losses Pa,Hydraulic W,Return fall Pa,Unverified',[
    [world,g,1500*g,4000,(1500*g+4000)*.0001,15*g,'Prime, gas separation, wetting, capillary retention, leakage and restart']
    for world,g in [('Earth',9.81),('Moon',1.624),('Mars',3.71)]])
profiles=[('Bench',1,0),('Bay',10,0),('Air bay',10,10),('Low light',260,0),('Plant first',260,200),('With optional',304,200)]
length=4*1900+8*1109.2+8*349.2
scopes=[];parts=[]
for name,n,hi in profiles:
    low=n-hi;peak=hi*300+120*low
    kwh=(259.2*18*hi+96*16*low+37*24*n)/1000
    rows=[]
    def line(item,count,unit='ea',price=None,key='',note=''):
        rows.append([name,item,count,unit,price,'' if price is None else round(count*price,2),key,note])
    line('25.4 square profile',n*length/25.4,'in',.45,'C1','Net cut lengths. Stock waste extra.')
    line('Profile cuts',20*n,'cuts',3,'C1','One cut charge per member.')
    line('Channel blanks',6*n,'4 ft',6.20,'C2')
    line('Channel ends',12*n,'ea',1.95,'C3','Equal closed and outlet counts.')
    spare=math.ceil(n/20)
    line('Pump including spares',n+spare,'ea',51.02,'C4–5','One pump per tower, 5% spare rounded up.')
    line('LED power proxy',math.ceil(peak/160),'160 W equiv.',266.67,'C6–7','Budget proxy only. Listed bars cannot fit.')
    for item,k,desc in [
        ('Mount kit',1,'Frame joints, corrosion barriers, deck restraints and retained drip trays'),
        ('Sloping rails and bearers',12,'6 side rails + 6 cross supports'),('Base shelf',1,'Dry load and spill separation'),
        ('Gutter lid',6,'Five 50 mm seats at 200 mm pitch'),('Plant holders',30,'No seed or media quantity assumed'),
        ('Tank with removable lid',1,'960 × 300 × 170 mm. Verify freeboard, access, displacement and pump submersion'),
        ('Catchment liner',1,'1090 × 338 × 120 mm gross. Provide monitored drain and splash cover'),
        ('Pipework kit',1,'Separate supply, gravity return, filter, sampling port, drain, service disconnects, small fittings'),
        ('Branch balancing and proof',6,'Check each channel independently. One header flowmeter cannot locate a blockage'),
        ('Protected local power',1,'Sealed distribution, electrical protection, stop and local lockout'),
        ('Light carriers',6,'Two per strip. Replace oversized price reference with a qualified compact part'),
        ('Charge',30,'L per complete isolated loop. Media, solution, consumables and cleaning open')]:
        line(item,n*k,'L' if item=='Charge'else 'ea',note=desc)
    line('Compact lights',3*low,'40 W class',note='Replace LED proxy when quoted')
    line('Compact lights',3*hi,'100 W class',note='Replace LED proxy when quoted')
    line('RACK watch kit',n,'sets',key='Instrument BOM',note='One kit per active tower. Do not add twice. Gallery and pilot are additional.')
    line('Technician assembly',n*4,'h',31.87,'C9','Student-eligible. Two 2 h shifts per unit assumed.')
    line('Retained review',n*1.5,'h',46.08,'C9','Independent electrical and fluid checks, assumed hours.')
    parts.extend(rows)
    material=sum(r[5]or 0 for r in rows[:-2])
    scopes.append([name,n,hi,n*.96,n*30,6*n,30*n,n*.96*4,(peak+37*n)/1000,kwh,365*kwh*.137,material,material+rows[-1][5],material+rows[-1][5]+rows[-2][5],n*(30+length/25.4*.0424*.45359237)])
write('Tower-BOM','Scope,Part,Quantity,Unit,Unit USD,Subtotal USD,Ref,Qualification',parts)
write('Scenarios','Scope,Towers,High light,Projected m2,Sites,Flow L per min,Charge L,Mature analog L per day,Connected kW,kWh per d,Indiana USD per yr,Partial materials USD,Donated prep USD,Paid USD,Water plus profile kg',scopes)
Path('website/farm-data.js').write_text('const FARM10='+json.dumps(dict(banks=banks,cost=scopes,crew=[o,c,d,h],ratio=ratio,refs=sources),separators=(',',':'))+';\n')
print(scopes[4],schedule[0],transit[32:34],air[1])

sizes=[]
for need in (40,50,60):
    for use in (.8,.9,1):
        for offline in (0,1,2):
            for link in (0,44):
                target=max(6*need,6*25)
                n=math.ceil((target/use-link*.96)/9.6-1e-9)+offline
                sizes.append([need,use,offline,link,target,((26-offline)*9.6+link*.96)*use,n,n-26,16+n,((n-offline)*9.6+link*.96)*use,'Projected area only. Verify crop output, DLI, O2, service capacity and layout in Stage 21.'])
write('Sizing-screen','Food proxy m2 per person,Usable fraction,Offline bays,Conditional towers,Target m2,Current effective m2,Trial bays,Change,Total primary positions,Trial effective m2,Limits',sizes)
