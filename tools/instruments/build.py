"""Stage 08. A physical instance is one tag. Spare parts and unopened supplies have no live tags."""
import math,csv,json,sys
from pathlib import Path
from collections import Counter,defaultdict
from decimal import Decimal
food='--food' in sys.argv
farm=food or '--farm' in sys.argv
pair=farm or '--quarters' in sys.argv
D=Path('primary-habitat/food' if food else 'primary-habitat/farm' if farm else 'primary-habitat/controls' if pair else 'primary-habitat/instruments')
issue='ZR1-P05-' if food else 'ZR1-P04-' if farm else 'ZR1-P03-' if pair else 'ZR1-P02-'
cfg=json.loads(Path('website/zucrow-food.js' if food else 'website/zucrow-farm.js' if farm else 'website/zucrow-crew.js' if pair else 'website/zucrow-flex.js').read_text().split('=',1)[1].strip().rstrip(';'))
S=cfg['layout']
refs=json.loads(Path('tools/instruments/sources.json').read_text())
def data(p):
    with Path(p).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def write(name,head,rows):
    with (D/(name+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f);w.writerow(head.split('|'));w.writerows(rows)
def val(x):return round(x,4)
def nearest(x):return math.ceil(x*100-.000001)/100
units={b['tag']:[*b['mid'],1.5308,b['use']]for b in S['bays']}
units.update(HUB=[0,0,1.5308,'Central hub'],AL=[33.645,0,1.5308,'Airlock'])
primary=list(units)
farms=[t for t in primary if t.startswith('F-')]
assert len(primary)==42 and len(farms)==26 and cfg['info']['farm']==(35 if farm else 170)
for t,(x,y) in S['goals'][0]:units[t]=[x,y,1.5308,'Side landing']
zones=data('primary-habitat/mockup/ZC01-P02-use.csv')
for key,x,y,w,h,_,_ in zones:
    if key in ('MC','Y','RV','PV1','PV2'):
        units[key]=[val(float(x)+float(w)/2-84.755),val(float(y)+float(h)/2-204),0,dict(MC='Mission Control',Y='Crew terrain yard',RV='Rover terrain yard',PV1='West array',PV2='East array')[key]]
# One fixed header per gallery service sector. An allocation, not a hydraulic design.
for n,y in enumerate([-29.25,-16.75,-4.25,4.25,16.75,29.25],1):
    units['LG'+str(n)]=[0,y,1.5308,'Gallery header '+str(n)]
headers=['LG'+str(i)for i in range(1,7)]
crop=farms+headers
stations=primary+headers+['MC']
parts={}; tags=[];links=[]; camera=[];routes=[];channel=[];maint=[];job=[];archive={}
def group(name,q,ic,check):
    global section,quote,interface,action
    section,quote,interface,action=name,q,ic,check
def item(code,title,spec,src='',spare=None,u='ea',annual=False,chk='',delivery=''):
    assert code not in parts
    rid,model,price,url=refs.get(src,['','Request quote',None,''])
    parts[code]=dict(id=code,group=section,name=title,unit=u,period='Annual' if annual else 'Build',
      model=model,rate=price,source=rid,quote=quote,flow=interface,how=spec,check=chk or action,alloc=0,reserve=spare,basis=delivery)
def put(code,t,loc,path='',dx=0,dy=0,h=None,xyz=None,label=''):
    x,y,z,_=units[t]
    if xyz is not None:x,y,z=xyz
    else:x,y,z=x+dx,y+dy,(z+h if h!=None else None)
    parts[code]['alloc']+=1
    key=label or code+'-'+t
    tags.append([key,code,t,*[val(i)if i!=None else ''for i in [x,y,z]],loc,path])
    return key
def lot(code,count,place):
    assert not parts[code]['alloc'] and count>0
    parts[code]['alloc']=count;parts[code]['basis']=place
nodes={}
def access(t,code):
    return 'EDGE-'+t+' / '+code
group('Air and light','Q15 / Q33','I060 / I073 / I080','Compare against a traceable reference before commissioning and between campaigns. Flag drift and stale values.')
item('AIR','Air quality node','SCD41. CO₂ 400–5,000 ppm, ±(40 ppm + 5% reading) under stated conditions. T and RH are secondary channels. I²C. Check enclosure bias and the ambient baseline assumption.','co')
item('BAR','Absolute pressure','BMP390 I²C. Compare against a barometer over the occupied Earth range. No use for depressurization control.','bp')
item('OXY','Oxygen trend','Gas phase, 0–42% volume. I²C. Verify humidity basis before comparison to the dry demo value. Independent safety monitors below.','gas',2)
item('PM','Particulate trend','Optical I²C. Record PM1, PM2.5 and PM10 estimates. Check aerosol and humidity bias. No certification for regolith.','dust',2)
item('LUX','Visible light','VEML7700 I²C. Compare lux at the task plane against a reference meter. Keep separate from PAR and emergency lighting.','light')
item('DP','Differential pressure','Isolated transmitter with both sample ports. Select span after zoning and filter head loss review.',spare=1,chk='Zero, span, tubing identity and blocked-line fault at turnover.')
item('FAN','Supply or return airflow','Duct flow and proof package with isolated readback. Require measured duct section and commissioned range.',spare=1)
item('DIM','Research light control','One isolated local dimming group with status feedback and a local selector. Price driver matching and interface per zone. Excludes luminaires.',spare=3,chk='Verify readback, loss of data, local control and separation from emergency circuits.')
item('TV','Recessed view assembly','Trim, retained screen, cabling, ventilation and manual blanking for a 1.50 × 0.85 m display envelope. No life safety role.',spare=0,chk='Check heat, scene scale, blanking and access with the view powered off.')
item('PLAY','Three-output display player' if pair else 'Paired display player',('Three independent locally blankable outputs and offline scene cache. Verify distribution, reach, isolation and cable paths.' if pair else 'Synchronized local dual output, opt-in and offline scene cache. Verify link length and software.'),spare=0)
for t in stations:
    put('AIR',t,'Representative return, outside lamp or door plume',access(t,'I²C'),h=1.5)
    put('LUX',t,'Work-plane reference, away from screen',access(t,'I²C'),h=.85)
    put('DIM',t,'Local light controller','Isolated lighting I/O → EDGE-'+t)
for t in ['HUB','AL','C-A6','MC']:put('BAR',t,'Air reference',access(t,'I²C'),h=1.5)
for t in ['HUB','AL','C-A4','C-A6','U-B4','M-B8','F-A1','U-A5']:
    put('OXY',t,'Representative room air',access(t,'I²C'),h=1.5)
for t in ['AL','HUB','M-B8','U-A5','U-B4','C-A6']:
    put('PM',t,'Return sampling head',access(t,'I²C'),h=1.5)
for t in ['C-A4','C-A6','AL','M-B8','U-A5','U-B4','F-A1']+headers:
    put('DP',t,'At room boundary or filter bank','Local isolated I/O → EDGE-'+t)
    put('FAN',t,'Supply branch','Local isolated I/O → EDGE-'+t)
for t in (('U-A3','U-A4','CQ-03' if farm else 'FX-01') if pair else ('U-A3','U-A4')):put('TV',t,'Linen wall, separate from the end doors','PLAY-U-A6 / dedicated video',-1.42,1.47,1.485)
put('PLAY','U-A6','Crew console service shelf','Wired LAN')
group('Farms and fluids','Q16–17 / Q34–35','I058–063 / I134 / I136','Verify on a reference before use and after service. Log condition, lot, as-found and as-left readings. Follow the approved instrument interval.')
item('PH','pH kit','EZO Complete USB with probe. One kit per segregated return. Verify compensation and liquid compatibility.','humi',chk='Check pH standards spanning use. Record slope, temperature and storage condition.')
item('EC','Conductivity kit','Conductivity in µS/cm. USB. Verify K1.0 probe, cell constant and standards against measuring range before order. EC does not identify N, P or K.','lvl')
item('WT','Liquid temperature','Sealed DS18B20, 1-Wire. Confirm thermowell and wetted suitability. Reference against a traceable thermometer.','temp')
item('DO','Dissolved oxygen','USB kit, mg/L. Dedicated probes. Verify temperature and pressure compensation.','atlas',2)
item('ORP','Oxidation potential','USB kit, mV. Research measurement, dedicated probe and cable.','orp',1)
item('QF','Research flow','Pulse meter, nominal 1–30 L/min proxy. Re-select for actual head, fluid and turndown. Require isolated pulse input.','flow',chk='Compare against collected volume and elapsed time at several rates. Check stopped indication.')
item('LT','Liquid level','SEN0311 UART 3–450 cm distance. Establish a separate tank curve and blind zone. No safety shutoff.','level')
item('WET','Tray leak point','Optical switch at tray low point, digital input. Verify optical response and contact materials.','leak')
item('PAR','Canopy light','SQ-520 USB, 400–700 nm. Reference point per dedicated bay and gallery sector. Survey tiers separately.','ppfd',2,chk='Clean optics, verify plane, rotate against reference, retain calibration certificate.')
item('LED','Grow-light group','Isolated command and measured state per bay or gallery group. Quote drivers, distribution and local service inhibit.',spare=2)
item('CHEM','Nutrient verification','One off-line lab sampling and ion-analysis provision for separate N, P and K results. No automated nutrient inference from EC.',spare=0)
item('POT','Potable quality panel','Independent inlet and outlet sampling, flow, pressure, turbidity, conductivity, temperature, residual if applicable and laboratory release. Select approved wetted materials.',spare=0,chk='Owner-approved water program. Hold potable release until independent results are accepted.')
item('RACK','Rack branch watch','One removable leak and flow indication kit per proposed passage cassette. Include local fail indication and a detachable harness. Quantity revisited in Stage 10.',spare=9)
item('BUS','Rack collector','Isolated local concentrator with two inputs per allocated cassette plus 25% spare channels. Include the bus, power and connectors.',spare=1)
item('BIO','Process instrument boundary','Separate vendor package per process for pressure, temperature, level, air and flow readback, containment and local alarms. No direct process commands.',spare=0)
for t in crop+['C-A4','U-A5']:
    for c,p in [('PH','USB 1'),('EC','USB 2'),('WT','1-Wire'),('QF','Pulse'),('LT','UART')]:
        put(c,t,'Contained nonpotable service return',access(t,p))
for t in ['F-A1','F-B1','F-C1','F-D1','C-A4','U-A5']:put('DO',t,'Separate research sample point',access(t,'USB 4'))
for t in ['C-A4','U-A5']:put('ORP',t,'Dedicated research sample point',access(t,'USB 3'))
for t in crop+['C-A4','C-A3','U-A5','M-B8','U-B4','C-A6','AL','MC']:
    put('WET',t,'Contained tray or drip pan',access(t,'Digital'))
for t in crop:
    put('PAR',t,'Reference at representative canopy',access(t,'USB 3'))
    put('LED',t,'Local growth-light zone','Isolated group → EDGE-'+t)
put('CHEM','U-A5','Off-line service bench','Verified result → lab record')
put('POT','C-A4','Isolated potable service boundary','Independent water QA / read-only status')
for i,k in enumerate(['MABR','APMBR','SAMBR','FMBR','RO']):
    put('BIO','C-A4' if i!=3 else 'U-A5',k+' package boundary','Vendor panel → isolated gateway',label='BIO-'+k)
if farm:
    parts['RACK'].update(reserve=13,how='One isolated watch kit per dedicated tower. Tracks leak, low level, high return, feed flow and local fault. Conditional gallery kits are outside this schedule.')
    parts['BUS'].update(reserve=2,how='One isolated field collector per ten-tower bay. Reserve 8 points per tower and 25 percent expansion. No dependence on ground.')
    for row in data(D/'Tower-locations.csv'):
        if row[2]!='Bay':continue
        k,t=row[:2]
        put('RACK',t,k+' / independent local interlocks','BUS-'+t,xyz=tuple(map(float,row[3:6])),label='RACK-'+k)
    for t in farms:put('BUS',t,'10 towers, 100 local points reserved',access(t,'Isolated fieldbus'))
    item('ECL','Independent backup service','Dedicated power, controls, local indication and segregated connections. A package reservation only. Reconcile with Stage 23.',spare=0)
    for i,title in enumerate(['CO2 removal','Oxygen and gas reserve','Air circulation and contaminants','Potable reserve and treatment','Waste isolation and temporary storage','Independent power and control'],1):
        put('ECL','ECL-01',title,'Independent controller. Status only.',xyz=(24.75+(-1 if i<=3 else 1)*1.27,23+((i-1)%3-1)*1.80,1.5308),label='ECL-01-R'+str(i))
else:
    for row in data(D/(issue+'Link-furnishings.csv')):
        x,y,z=map(float,row[5:8]);t=min(headers,key=lambda k:abs(units[k][1]-y))
        # Equipment centreline, not probe position. Wall and tier remain in the furnishing schedule.
        put('RACK',t,row[2]+' / wall '+row[9],'BUS-'+t,xyz=(x,y,z),label='RACK-'+row[2])
    for t in headers:
        N=sum(a[1]=='RACK' and a[2]==t for a in tags)
        put('BUS',t,f'{N} cassettes, allow {math.ceil(N*2*1.25)} inputs',access(t,'Isolated fieldbus'))

group('Access and safety','Q13 / Q31','I049–051 / I056–057 / I132–133','Independent system. Responsible authority sets coverage, listed devices and acceptance tests. Witness power and network loss before occupancy.')
item('POS','Door-state contact','Unsupervised reed for a research trend only. Use a conditioned and isolated input. No inference of latch, seal or release.','contact',chk='Exercise each open and closed position. Trace faults locally. Never use the demo bit to permit entry.')
item('REL','Independent release','Mechanical release provision at each horizontal opening, both approaches. Final design by door and fire reviewers.',spare=0,chk='Check both faces, obstructions, swing, force and independent operation with controls unavailable.')
item('CALL','Hardwired call point','Local help point, indication, supervised circuit and staffed receiving location. Include an independent path.',spare=2)
item('ALM','Independent alarm zone','Provisional zone for smoke or heat detection, CO, notification and independent emergency lighting. Actual device count requires stamped coverage.',spare=0)
item('GAS','Fixed gas monitor package','Provisional O₂ and CO₂ zone. Add flammable gas, CO, H₂S or other hazards as determined by review. Price independent controls and backup.',spare=0,chk='Use qualified personnel, in-date standards and manufacturer instructions. Verify each local alarm path.')
item('FIRE','Life safety head end','Fire and gas design, supervised loops, independent supplies, annunciation and acceptance. Include interbuilding indication where required.',spare=0)
item('MOB','Portable multi-gas provision','Hazard-selected portable monitoring including certified dock, accessories and service. Final allocation by safety team.',spare=1)
item('FIELD','Field stop and call station','Independent yard safety and dispatch interface. Excludes motion and lifting hardware.',spare=0)
item('LOCK','Transfer status package','Midpoint stow, two overlap positions, restraint and bridge status. Open-marker midpoint only. No pressure cycle or motion enable.',spare=0)
points=data(D/(issue+'datums.csv'))+[[k,x,y,1.5308,'Side exit']for k,(x,y)in S['goals'][0]]
for i,(id,x,y,z,kind)in enumerate(points):
    t=id.rsplit('-',1)[0] if '-' in id else id
    xyz=tuple(map(float,(x,y,z)))
    put('POS',t,id+' frame datum',f'Isolator → EPIC slot {i//24+1} input {i%24:02}',xyz=xyz,label='POS-'+id)
    if kind!='Secured':put('REL',t,id+' / both faces','Mechanical / no data dependency',xyz=xyz,label='REL-'+id)
for t in stations+['X1','X2','X3','X4']:
    put('CALL',t,'Approach, outside swing','Supervised call circuit')
for t in stations:put('ALM',t,'Provisional coverage area','Independent local system')
for t in ['HUB','AL','M-B8','C-A6','U-A5','C-A4','U-B4','U-A3','U-A4','MC']+headers+(['CQ-03','ECL-01'] if farm else ['FX-01'] if pair else []):
    put('GAS',t,'Location by hazard assessment','Independent local gas system')
for t in ['C-A6','MC']:put('FIRE',t,'Local annunciator and infrastructure','Independent alarm network')
for t in ['AL','MC']:put('MOB',t,'Portable issue dock','Local instrument')
for t in ['Y','RV']:put('FIELD',t,'Yard control point','Independent stop / dispatch')
put('LOCK','AL','Transfer panel','Local equipment / readback only')
group('Power and field','Q15 / Q33','I040–047','Compare with a traceable reference and check loss of link. Verify ranges, electrical isolation and environment with the specialist.')
item('PWR','Branch power metering','Revenue-independent meter with matched transducers and isolated register output. Select voltage, CT ratio and service category in Stage 16.',spare=1)
item('BMS','Battery supervision boundary','Existing BMS protocol, enclosure temperature and independent hazard annunciation. No write path.',spare=0)
item('MET','Weather and array reference','Irradiance, ambient and backsheet temperature, wind and soil or soiling reference. Include shield and time source.',spare=0)
item('EXT','Exterior reference package','Outdoor weather, dust and ambient pressure reference. No terrestrial probe qualified for lunar or Mars operation.',spare=0)
item('FIELDIO','Conditioned field gateway','One local metering or yard gateway with isolated inputs, protocol conversion and watchdog per field zone.',spare=1)
for t,title in [('PV1','Array 1'),('PV2','Array 2'),('MC','Ground operations'),('F-A1','Food pilot'),('C-A6','Main service'),('C-A4','Water and waste'),('M-B8','Fungi'),('U-A5','Research')]:
    put('PWR',t,title+' electrical boundary',('FIELDIO-'+t if t.startswith('PV') else 'EDGE-'+t)+' / isolated meter bus')
for t in ['PV1','PV2']:put('MET',t,'Representative row','FIELDIO-'+t)
for t in ['Y','RV','PV1','PV2']:put('FIELDIO',t,'Conditioned field cabinet','Wired LAN')
for t in ['RV','Y']:put('EXT',t,'Protected weather mast','FIELDIO-'+t)
put('BMS','C-A6','Placeholder for storage interface only','Local BMS → isolated readback')
group('Cameras and crew','Q19 / Q37','MC01–05 / MC08–09 / MC14–18','Test permitted view, mask and local inhibit before every campaign and after service. Verify authentication, status and failure behaviour.')
item('CAM','Visible fixed camera','2K PoE reference, 4 W, horizontal field 102.4°. Require approved masks and disabled microphone. Exclude private sightlines.','cam',2)
item('PRV','Privacy and mount kit','Visible activity lamp, accessible physical inhibit, captive hood or shutter, mounting, retention and strain relief. Fail closed.',spare=2)
item('PC','Operator desktop','Wired micro PC class. Verify dual display output and approved software. One crew console, two operator positions.','PC',1)
item('MON','Desk monitor','24-inch class. Two per ground operator, one local. Verify ports, glare and mounting.','pcm',1)
item('WALL','Ground multiview display','55-inch reference panel. One shared wall display, external video source. Price reference only.','wall',0)
item('WALLIO','Camera relay and decoder','Approved local video broker and display decoder. Verify camera interoperability, status and retention controls. No recording by default.',spare=0)
item('DESK','Operator station furniture','Desk, task chair, power strip, input devices, mounts and adapters. Check MC circulation.',spare=0)
item('VOICE','Primary and backup voice','Approved wired voice endpoint plus independent radio, charger and headset. Include two operator headsets at MC.',spare=0)
item('BASE','Room service allowance','External operations room, bathroom and break-area fit and utility coordination. Exclude building cost from electronics comparison.',spare=0)
views=[
 ('HUB','Hub junction','Toward +Y travel, crop to junction'),('U-B4','Commons','Meal surface only, opt-in'),('U-A5','Lab','Bench equipment only'),('F-A1','Farm','Plant rack face'),('C-A6','Utilities','Equipment aisle, hide displays'),('AL','Entry','Exterior-facing threshold only, no changing view'),
 *[(x,'Exit '+x,'Inward to landing only')for x in ('X1','X2','X3','X4')],
 ('AL','Rover interface','Outside facing sleeve, no inward view'),('Y','Crew field','Work cell boundary only'),('RV','Rover course','Staging strip only'),('PV1','PV 1','Local service point'),('PV2','PV 2','Local service point')]
for i,(t,v,aim)in enumerate(views,1):
    id='CAM-'+str(i).zfill(2)
    exterior=i>6
    pos=units[t]
    xyz=[pos[0],pos[1],pos[2]+2.25]
    if t=='AL':xyz[0]=36.39 if exterior else 35.7
    if t.startswith('X'):xyz[0]+=math.copysign(.8,pos[0])
    if t=='RV':xyz[:2]=[24.5-84.755,323-204]
    put('CAM',t,v,'Wired PoE',xyz=xyz,label=id)
    put('PRV',t,v,'Physical inhibit / '+id,xyz=xyz,label='PRV-'+id[-2:])
    camera.append([id,t,v,'Outside'if exterior else 'Inside',aim,'OFF','OFF','OFF','Check all sightlines with doors open and shut'])
for t,i in [('MC',1),('MC',2),('U-A6',3)]:
    put('PC',t,'Seat '+str(i),'Wired LAN',label='PC-0'+str(i))
    put('DESK',t,'Seat '+str(i),'Local fit',label='DESK-0'+str(i))
    for j in range(1,2+(t=='MC')):put('MON',t,'Desk screen','PC-0'+str(i),label=f'MON-{i}-{j}')
for t in ['MC','AL']:put('VOICE',t,'Station voice','Independent fallback')
put('WALL','MC','Shared six-tile view','WALLIO-MC / video only')
for t in ['MC','C-A6']:put('WALLIO',t,'Decoder'if t=='MC'else 'Local broker','Wired LAN')
put('BASE','MC','Detached building for Zucrow or Discovery. ADM uses internal space.','Utilities by facilities')

group('Networks and I/O','Q15 / Q33','I051–054 / MC06–07 / MC11–13','Review segregation, environmental limits and power. Confirm each port, restore a known-good backup and interrupt the ground link during acceptance.')
item('EDGE','Local research computer','Pi 4, 2 GB. Short local buses, isolated interfaces. Prototype service only.','pi')
item('HAT','PoE+ power module','Pi 4 compatible HAT. Check cooling and power including USB loads.','poe')
item('CARD','Boot and recovery media','16 GB Class 10 for prototype image. Verify capacity, endurance and restore plan.','sd')
item('BOX','Edge integration kit','Conditioned enclosure, brackets, protected supply, powered USB hub, isolation and I²C, 1-Wire, UART and digital adapters. Include local sensor leads.',spare=3)
item('EPIC','Opto 22 processor','GRV-EPIC-PR1. Experimental door-state readback only in this allocation.','op',0)
item('FRAME','Eight-slot rack','CHS8 rack for five input cards and three spare slots.','chassis',0)
item('EPWR','Controller supply','PSAC rack supply. Verify site electrical and grounding design.','ps',1)
item('DI','24-input module','GRV-IDC-24 with conditioned 24 V input. Select isolators for contact ratings.','dio',1)
item('VDC','24 V field supply','60 W class price proxy. Confirm current, derating, barriers and protection.','psu',1)
item('ISO','Contact conditioning','Channel-specific isolated interface, input protection, DIN terminals, pair wiring and probe points. Include all termination labor in specialist quotes.',spare=5)
item('SVR','Local data service','Onsite acquisition, time service, historian, read-only API and isolated display mirror. Validate SIMOC Live adapter, software and storage.',spare=0)
item('SW24','Managed PoE switch','24 ports, 400 W PoE reference. Verify actual allocations and heat.','switch',1)
item('SW8','Field access switch','8 ports, 120 W PoE reference. Conditioned cabinets only.','pro8',1)
item('AGG','Optical aggregation','8 SFP+ sockets. Full on day one. Require expansion or resilience quote.','agg',1)
item('SFP','10G optical endpoint','Multimode endpoint allowance at $20 per end. Confirm vendor pack size and deduct any included mate. OM4 reach reference 400 m.','sfp',2)
item('FIB','Duplex OM4 link','Surveyed interbuilding or indoor route. Include two LC ends, patching, approved conduit, excavation, protection, testing and labeling.',spare=0,u='link')
item('CU','Indoor network cable','Cat6A CMP 305 m box, indoor estimate only. Verify application, bend radius, fire classification and service margin.','cabspec',0,u='box')
item('JACK','Copper termination','12 Cat6A jacks per pack. Two ends per indoor route.','plug',1,u='pack')
item('PATCH','Termination kit','Patch leads, panel capacity, supports, labels, approved cable paths and seal details per indoor run.',spare=3)
item('OUT','Exterior drops','Complete weather-rated approved route with protection and terminations. Re-evaluate media and grounding at building crossings.',spare=0,u='run')
item('CAB','Service cabinet','Secured rack, environmental control, cable management, power and bonding coordination.',spare=0)
item('UPS','Network backup allowance','One 1 kVA / 600 W price marker per cabinet. No runtime or safety credit. Replace after load and battery sizing.','ups',0)
item('PDU','Distribution allowance','Rack power strip proxy for the five indoor racks only. Verify circuit and protections.','pwr',0)
item('IT','Campus integration','Fiber handoff, authentication, isolation, firewall, time and logging service. Verify review and acceptance costs.',spare=0)
for t in stations:
    for k in ['EDGE','HAT','CARD','BOX']:put(k,t,'Service panel, short isolated leads','Wired PoE+' if k=='EDGE' else 'EDGE-'+t)
for c in ['EPIC','FRAME','EPWR','VDC','SVR','AGG']:
    put(c,'C-A6','Rack C / acquisition','Wired LAN' if c in ['EPIC','SVR'] else 'Rack C')
for n in range(1,6):put('DI','C-A6','Slot '+str(n),'EPIC-C-A6',label='DI-0'+str(n))
lot('ISO',len(points),'One conditioned pair per POS tag')
put('IT','MC','Campus handoff','Read-only research export')
# Fixed switch reservations at 4 service intersections. Only short local sensor buses.
sw={'A':[-11.55,16.75],'B':[11.55,4.25],'C':[13.75,-10.5],'D':[-11.55,-16.75],
    **{t:units[t][:2]for t in ['MC','Y','RV','PV1','PV2']if t!='Y'}}
sw['RV'][0]=val(24.5-84.755)
for k,(x,y)in sw.items():
    inner=k in 'ABCD' and len(k)==1
    if inner and k!='C':units['IDF-'+k]=[x,y,1.5308,'Service cabinet '+k]
    t=('C-A6'if k=='C' else 'IDF-'+k)if inner else k
    for c in ['SW24' if inner or k=='MC' else 'SW8','CAB','UPS']+(['PDU'] if inner or k=='MC' else []):
        put(c,t,'Cabinet '+k,'Fiber '+k,xyz=(x,y,units[t][2]),label=c+'-'+k)
    for t1,f in [('C-A6','Core'),(t,'Remote')]:
        put('SFP',t1,f+' / '+k,'FIB-'+k,label='SFP-'+k+'-'+f)
    put('FIB',t,'Route allowance','AGG-C-A6 → '+k,label='FIB-'+k)
    length=math.ceil((abs(x-sw['C'][0])+abs(y-sw['C'][1])+10)*1.15)
    links.append([k,'AGG-C-A6',len(links)+1,x,y,length,'OM4 duplex','Survey and certify'])
def closet(t):
    if t in ['MC','Y']:return 'MC'
    if t in sw:return t
    if t in ['LG6','HUB']:return 'A'
    if t in ['LG5','LG4']:return 'B'
    if t in ['LG3','AL']:return 'C'
    if t in ['LG2','LG1']:return 'D'
    y=units[t][1]
    if t.startswith('X'):return ('A'if units[t][0]<0 else 'B')if y>0 else ('D'if units[t][0]<0 else 'C')
    return {23:'A',10.5:'B',-10.5:'C',-23:'D'}[y]
port=Counter();load=Counter()
for r in tags:
    id,c,t,x,y,z,loc,path=r
    if path not in ('Wired LAN','Wired PoE','Wired PoE+'):continue
    k={'CAM-02':'D','CAM-03':'D','CAM-06':'B','CAM-11':'B'}.get(id,closet(t));port[k]+=1
    watts={'EDGE':30,'CAM':7}.get(c,0)
    load[k]+=watts
    outside=t in ['X1','X2','X3','X4','Y','RV','PV1','PV2']or id=='CAM-11'
    length=math.ceil((abs(x-sw[k][0])+abs(y-sw[k][1])+9)*1.15)
    routes.append([id,k,port[k],length,'Outdoor' if outside else 'Indoor',watts,'Video' if c in ['CAM','WALLIO'] else 'Display' if c in ['PC','PLAY'] else 'Research'])
    r[7]=f'{path} / {k}:{port[k]:02}'
assert max(t[3]for t in routes)<=90 and max(t[5]for t in links)<=400
summary=[]
for k in sw:
    N,W=(24,400) if len(k)==1 or k=='MC' else (8,120)
    assert port[k]<=N and load[k]<=W
    summary.append([k,*sw[k],port[k],N,N-port[k],load[k],W,W-load[k]])
indoor=[r for r in routes if r[4]=='Indoor'];metres=sum(r[3]for r in indoor)
lot('CU',math.ceil(metres/305),str(metres)+' m before box rounding')
lot('JACK',math.ceil(2*len(indoor)/12),'Two terminations per indoor link')
lot('PATCH',len(indoor),'Indoor schedule')
lot('OUT',len(routes)-len(indoor),'Exterior routes priced separately')
group('Service and checks','Q42 / Q51','MC20–25','Verify certificates, batch expiry, labor, manufacturer intervals and stock before each trial. No spending approval.')
for code,title,desc,num,src in [
 ('PHREF','pH standards','ASPHP-3 set, three pouches. One check set per active kit.','PH','pcal'),
 ('ECREF','EC standards','ASEC-K1.0 set. Confirm the cell constant first.','EC','ecal'),
 ('DOREF','DO check set','ASDOP-3, zero check reference. Other checks remain open.','DO','dcal'),
 ('STORE','Probe storage','Storage solution allowance, one bottle per four pH or ORP kits.',None,'pph')]:
    item(code,title,desc,src,0,'set',True)
    lot(code,parts[num]['alloc'] if num else math.ceil((parts['PH']['alloc']+parts['ORP']['alloc'])/4),'One refresh event per year for cost comparison only')
for c,name,spec,n in [
 ('CAL','Calibration service','Reference instruments, traceable standards, optical recalibration, gas service and reference checks. Include dedicated standards for each segregated fluid circuit.',1),
 ('OPS','Shift and support','Two operator desks, roster and relief, software, room cost, data and electricity. Reconcile MC20 through MC25.',1),
 ('TEST','Specialist acceptance','Life safety, portable detectors, certified technicians, cameras, networks, emergency exercises and inspection fees.',1),
 ('REPL','Replacement provision','Probe drift, damaged leads, battery changes, expired supplies and electronics obsolescence. Separate from initial spares.',1)]:
    item(c,name,spec,spare=0,u='lot',annual=True);lot(c,n,'Annual review')

# Crosswalk existing site-independent simulations to hardware, no real reads.
old=data('primary-habitat/mission/Telemetry.csv')
for r,new in zip(old,['BAR-HUB','OXY-HUB','AIR-U-B4','AIR-U-B4','AIR-U-A6','AIR-U-A5','AIR-F-A1','AIR-F-A1','AIR-C-A6','LT-C-A4','PWR-F-A1','AIR-AL']):
    channel.append([r[0],r[1],r[2],r[4],new,('Research tank proxy only' if new=='LT-C-A4'else 'Crew corridor proxy, verify location' if new=='AIR-U-A6'else 'Demo only')])
ids={t[0]for t in tags}
assert len(ids)==len(tags) and all(r[4]in ids for r in channel)
# Capture current locations and the prior asset list without adding both estimates.
prior=['CAM','CAM','PRV','PRV','CU PATCH OUT','SW24','SVR WALLIO','PC MON DESK','TV PLAY','Telemetry map','FIB SFP AGG IT','CAB PDU','UPS','PC','MON','WALL WALLIO','DESK','VOICE','Labor + TEST','OPS','CAL','REPL','OPS','OPS','TEST']
cross=[[r[0],r[1],v,'Replace prior allowance. Count each new SKU once.']for r,v in zip(data('primary-habitat/mission/Control_equipment.csv'),prior)]
bundles=[]
for c,p in parts.items():
    q=p['alloc'];assert q>0
    if p['reserve']==None:p['reserve']=max(1,math.ceil(q*.1))
    if not p['basis']:p['basis']='Count '+str(q)+' tags in the location schedule'
    n=q+p['reserve']
    p['buy']=n
    p['amount']=float(Decimal(str(p['rate']))*n) if p['rate']!=None else None
    if c in ['GAS','FIRE','CALL','ALM','REL','FIELD','LOCK','MOB','POT','BIO','EXT','CAB','BASE','IT','WALLIO','LED','DIM','DP','UPGRADE','BMS','PWR','FAN','UPS','VDC','ISO','RACK','BUS','BOX','PRV','TV','PLAY','EPIC']:
        hold='Engineering and owner review'
    else:hold='Bench qualification and purchasing review'
    maint.append([c,p['group'],p['check'],hold,'Not run','','','','','','',''])
    bundles.append([p[k]for k in ['id','group','name','period','unit','alloc','reserve','buy','rate','amount','source','model','basis','quote','flow','how','check']])
write('Instrumentation-BOM','SKU|Group|Line|Period|Unit|Active or allowance|Initial spares|Buy|Reference unit USD|Reference partial USD|Source|Benchmark|Count basis|Quote IDs|Interface|Scope|Checks',bundles)
write('Device-schedule','Tag|SKU|Station|Hub X m|Hub Y m|Datum Z m|Reference location|Connection',tags)
write('Copper-drops','Tag|Cabinet|Copper port|Route m|Class|PoE budget W|Traffic',routes)
write('Fiber-links','Branch|Core|Core port|End X m|End Y m|Route m|Type|Status',links)
write('Cabinet-budget','Cabinet|X m|Y m|Used ports|Installed ports|Free ports|PoE allocation W|Rated PoE W|Margin W',summary)
write('Camera-privacy','Tag|Station|View|Type|Allowed framing|Audio|Recording|Initial state|Witness test',camera)
write('Demo-map','Demo|Reading|Unit|Original location|Proposed tag|Boundary',channel)
write('Service-log','SKU|Group|Check|Gate|Test status|Serial and location|As found|As left|Reference and expiry|Date|Reviewer|Next due',maint)
write('Mission-crosswalk','Original|Stage 02 item|Stage 08 mapping|Accounting',cross)
write('Evidence','Key|Title|Reference USD|Source URL|Review date',[[*r,'2026-12-28'] for r in refs.values()])
# Explicit labor assumptions for two equivalent scopes. No labor dollars inferred for open vendor lines.
for name,n,h,kind,rate in [
    ('Stage and label network endpoints',len(routes),.5,'Student eligible',31.87 if farm else 31.94),
    ('Bench inventory and channel labels',len(stations),1,'Student eligible',31.87 if farm else 31.94),
    ('Prepare rack tag sheets',parts['RACK']['alloc'],.1,'Student eligible',31.87 if farm else 31.94),
    ('Check port mapping and test records',len(routes),.5,'Retained technical',46.08),
    ('Review rack and uplink budgets',len(sw),2,'Retained technical',46.08),
    ('Review camera framing and inhibit',len(views),.5,'Retained technical',46.08)]:
    hours=round(n*h,2)
    job.append([name,n,h,hours,kind,rate,round(hours*rate,2),0 if kind=='Student eligible'else round(hours*rate,2)])
write('Integration-labor','Work|Count|Hours per unit assumption|Hours|Class|Proxy USD per hour|Paid USD|Donated setup USD',job)
staff=[round(sum(x[i]for x in job),2)for i in [6,7]]
totals={}
for period in ['Build','Annual']:
    items=[p for p in parts.values()if p['period']==period]
    totals[period]=[len(items),sum(t['rate']!=None for t in items),round(sum(t['amount']or 0 for t in items),2)]
totals['paid'],totals['student']=[round(totals['Build'][2]+v,2)for v in staff]
info=dict(parts=parts,tags=tags,units=units,refs=list(refs.values()),summary=summary,links=links,routes=routes,cameras=camera,channel=channel,job=job,totals=totals)
Path('website/food-instruments.js' if food else 'website/farm-instruments.js' if farm else 'website/controls-data.js' if pair else 'website/instrument-data.js').write_text('const INSTRUMENTS='+json.dumps(info,ensure_ascii=False,separators=(',',':'))+';\n')
print(len(tags),'tags,',len(indoor),'indoor links',metres,'m',len(routes),'drops',len(points),'contacts')
print(totals,staff)

if pair:
    # Map the detailed insert into single-owner purchasing groups, without pricing it twice.
    cabin=data(D/'Cabin-components.csv')
    groups=[
        ('Bed base and drawer set',[42,53], [46,47,48,49,57,58,59,60],'Furniture','Include two fronts and two pulls per base.'),
        ('Mattress',[43,54],[],'Furniture','Review fit, cleaning and replacement cover.'),
        ('Pillow',[44,55],[],'Textiles','No loose storage in door arcs.'),
        ('Bedding set',[45,56],[],'Textiles','Folded envelope only. Specify sheets and cleaning stock.'),
        ('Reading rail',[50,61],[],'Lighting','Include service access and mounting.'),
        ('Curtain and track',[51,62],[52,63],'Privacy','Check deployed motion, material and ventilation.'),
        ('Linen case',[64],[65,66],'Furniture','Include sliding fronts.'),
        ('Retained display and trim',[68],[67,69,70,71,72],'TV','In instrumentation BOM. Include support, heat removal and cabling.'),
        ('Shared worktop',[73],[],'Furniture','Resolve support, anchorage and seating.'),
        ('Personal locker',[74,77],[75,76,78,79],'Furniture','Include front and pull.'),
        ('Control panel and rail',[81],[80,82],'DIM','Coordinate with the dimmer and include backing.'),
        ('Task light',[83],[],'Lighting','Coordinate with room lighting and controller.')]
    covered=[]
    scopes=[]
    for name,ids,other,owner,detail in groups:
        covered+=ids+other
        rr=[cabin[n-1]for n in ids]
        assert len({tuple(r[6:9])for r in rr})==1
        scopes.append([name,*rr[0][6:9],len(ids),len(ids)*len(data(D/'Quarters.csv')), ' + '.join(cabin[n-1][0]for n in sorted(ids+other)),owner,'Quote needed',detail])
    assert sorted(covered)==list(range(42,84))
    write('Cabin-fitout','Package|Principal L mm|Principal W mm|Principal H mm|Each room|Three rooms|Detail IDs|Owner or instrument SKU|Price status|Boundary',scopes)
