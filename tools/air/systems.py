"""Stage 14 equipment comparison, mass transfer sensitivity and evidence schedule."""
from paths import *
def pick(name,pct=.1,recovery=95,events=1):return next(r for r in losses if r[:4]==[name,pct,recovery,events])
r0=interactive[1]['rows'][-1]
# Aggregate O2 and CO2 production before oxidizer debit. Loss is applied on one effective transfer only.
transfer=[]
for frac in (1,.995,.99,.98,.95,.90):
    s=profiles['p07'][0].mean()*24
    gross=s*prior*32/44
    available=gross*frac-baseline['processO2']
    transfer.append([100*frac,gross,available,100*available/4.92,max(0,4.92-available),s-(baseline["cropReturned"]+baseline['solidsCO2']+baseline['liquidCO2']+6.24)*frac])
write('Transfer-loss','Gas delivered pct,Produced O2 kg per day,Delivered after process kg per day,Crew O2 pct,O2 gap kg per day,CO2 feed gap kg per day',transfer)
required=(.99*4.92+baseline['processO2'])/transfer[0][1]*100
demand=1.15*4.92;capture=1.15*6.24
o2pk=excursion(np.tile(po*1.15-9.2/24,3));co2pk=excursion(np.tile(pc*1.15-7.4/24,3))
reserves=[]
for p in atm[:4]:
    for pct in (.01,.1,.5):
        for closed in (False,True):
            # Isolate core, no cycling, or full habitat with one outer cycle at 95% recovery.
            ua=zones['C']/V if closed else 1
            loss=pick(p['name'],pct,95,0 if closed else 1)
            o=loss[10]*ua;n=loss[11]*ua
            need=demand+o
            reserves.append([p['name'],pct,'Core' if closed else 'Whole',int(not closed),o,n,need,9.2-need,need*3,n*3,capture*3,need*3*1.125/.9])
totals=[]
for l in losses[:4*27]:
    for x in [v for v in transfer if v[0] in [100,99,95]]:
        need=4.92+l[10]
        totals.append([*l[:4],x[0],x[2],need,x[2]*100/need,max(0,need-x[2])*90,l[13],(x[5]+l[14])*90])
write('Total-makeup','Case,Leak pct per day,Recovery pct,Cycles per day,Gas delivered pct,Net plant O2 kg per day,O2 needed kg per day,Share of use plus losses pct,90d makeup O2 kg,90d makeup N2 kg,90d makeup CO2 kg',totals)
write('Emergency-reserve','Case,Leak pct per day,Scope,Lock cycles at 95 pct,O2 losses kg per day,N2 losses kg per day,O2 with crew kg per day,One generator margin kg per day,72h O2 usable kg,72h N2 usable kg,72h CO2 capacity kg,72h alternative generator feed L',reserves)
def emergency(name,scope='Whole'):return next(r for r in reserves if r[:3]==[name,.1,scope])
full=emergency('Lunar A');core=emergency('Lunar A','Core')
# Daily loads on each full capacity path with both plants and process initially isolated.
faults=[]
def fault(name,result,why,action):faults.append([name,result,why,action])
fault('Plants offline','Crew only',f'Six people at +15% require {demand:.3f} kg O₂ and {capture:.3f} kg CO₂ removal per day.','Exclude waste oxidation and crops together. Prove both gas barriers and separate safe holding for waste.')
fault('One scrubber lost','Daily margin',f'Three of four allow 11.10 kg/day. Two survivors on a single healthy feed offer only {7.4-capture:.3f} kg/day of margin.','Verify inlet concentration, regeneration, vacuum or compressor, cooling, dust and continuous removal at the bed switch.')
fault('Original 2 + 1 split','Shortfall',f'Loss of the two-unit feed leaves one 3.70 kg/day unit, {capture-3.7:.3f} kg/day short.','Carry two independently supplied pairs. Check separation of controllers, branch isolation and disposal.')
fault('Either revised feed lost','Peak unresolved',f'One pair has 7.40 kg/day. Paired exercise requires {co2pk:.3f} kg transient uptake or equivalent controlled mixing above constant removal.','Test load following and local CO₂ at the breathing zone. A daily rating cannot confirm one-hour exposure.')
fault('One oxygen generator lost','Narrow margin',f'Lunar A, full volume and one lock cycle require {full[6]:.3f} kg/day versus 9.20 maximum. The 5.40 nominal rate is below crew demand alone.','Verify sustained output, available power, water quality, isolated hydrogen disposal and reserve withdrawal. The comparison assumes full output.')
fault('High shell leakage','Shortfall',f'Lunar A at 0.5%/day with one lock cycle needs {next(r[6]for r in reserves if r[:3]==["Lunar A",.5,"Whole"]):.2f} kg O₂/day.','Measure each pressure zone. Qualify protected core isolation and gas supply independently. Do not assume access after a breach.')
fault('Both generation paths unavailable','Reserve only',f'Isolated core, Lunar A, 0.1%/day, no lock cycles. The 72 h demand is {core[8]:.2f} kg usable O₂, {core[9]:.2f} kg N₂ and {core[10]:.3f} kg CO₂ removal.','Dedicated stored gas and removal media require accessible delivery, protected fans, instruments, cooling and independent power.')
fault('Air fan or duct lost','Routing only','Opposite terminals on two separate gallery trees reach all 82 bays plus the hub.','Verify branch isolation, backflow, fan curves and common penetrations. Check occupied pockets, tunnel ends and smoke with a failed fan.')
fault('Drying train lost','Immediate concern',f'At peak the east farm gains ten RH points in about {wet[1]["minutesTo60"]:.1f} min in an air-only balance without removal.','Prove an independently powered spare coil, drain, heat sink and controls. Separate a wet bay from the core. Check localized condensation.')
fault('Trace filter breakthrough','No exposure credit','At 50%% assumed single-pass removal, the cabin half-time is %.1f min. At zero efficiency there is no finite steady state with a source.'%trace[1][4],'Identify materials, people and process emissions. Test breakthrough, aerosols, sample response and duration-specific limits.')
fault('Bad sensor or lost data bus','Common cause open','A single shared sensor, sample pump or signal path can invalidate both loops.','Provide independent local power, dissimilar checks, calibrated references, local alarms and a separate manual indication.')
fault('Contaminated return or smoke','No clean return credit','A common return could carry smoke or biological contaminants across every pressure boundary.','Segregate source capture. Prove two-sided shutoff, detection, fire response, pressure relief and egress with a blocked branch.')
fault('Cover intake blocked','Earth air loss','Each intake has a separate riser. The modeled one-hour CO₂ result assumes the surviving path carries full flow.','Review wind, recirculation, debris, snow, water, service access, intake sensors and radon. No outdoor-air credit for Moon or Mars.')
fault('Loss of shared heat or power','Unresolved','Stored gas cannot provide mixing, remove latent heat or clean trace gases.','Show independent essential loads, duration, ride-through, rejection paths and controls in Stages 15 and 16. Test loss of an entire room.')
savefault=['Challenge','Finding','Calculation or limit','Remaining evidence']
write('Failure-review',savefault,faults)
pairs=[]
for j,d in enumerate(wet):
    z=d['zone'];q=d['peakKgH']
    localSum=sum(max(a)for k,a in moist.items()if k[2]==z) if j<3 else q
    d.update(distributedKgH=localSum,distributedFanKW=localSum/.004/3600*.45/.6)
    if j<3:
        w=np.tile(wetprofiles[j],2)
        hold=np.convolve(w,np.ones(24),'valid')[:96].max()*dt*.98
        pairs.append([z,hold,550-hold,d['kgDay']*1.5*.98/4,localSum,localSum/.004])
save('Humidity',wet)
write('Condensate-check','Wing,Max running 6 h captured L,Margin to empty 550 L,Stage 12 design L,Sum separate bay maxima kg per h,Installed equivalent per bank m3 per h',pairs)
plant=[]
for n,(x,y) in roots.items():
    q=served[n];p=max(r[10] for r in branches if r[1]==n)
    plant.append([n,'Recirculation train',1,x,y,q,'m3/h',diameter(q),p,q*.6/3600/.6,'Per loop at 600 Pa and 60%. Check filter loading, sound, terminals and space.'])
    if n[0]=='C':
        for name,num,cap,u,lim in [('CO2 removal',2,3.7,'kg/d each','Inlet 2 mmHg. Dedicated regeneration and disposal.'),('Oxygen generation',1,9.2,'kg/d max','Separate feed, product quality and H2 handling.'),('Outside air',1,324,'m3/h','Earth upper comparison only. Separate intake and discharge.')]:
            plant.append([n,name,num,x,y,cap,u,'','','',lim])
    plant.append([n,'Trace control and sensing',1,x,y,'TBD','mg/h','','','','Sample upstream and downstream. No common sample or power dependency.'])
for k,v in moist.items():
    for i in 'AB':plant.append([k+i,'Local drying',1,*rooms[k]['mid'],max(v),'kg/h','','',max(v)/.004/3600*.45/.6,'Independent duty and spare. Bay center denotes service area only.'])
for i in 'AB':
    plant.append(['C'+i,'Crew drying',1,*roots['C'+i],wet[3]['peakKgH'],'kg/h','','',wet[3]['fanKW'],'Crew moisture only. Add wet tasks, occupancy and outside air.'])
    for k in ['TN-W','TN-E','TN-S','TN-N','AL-Inner','AL-Outer','DOCK']:
        plant.append([k+i,'Local sealed loop',1,'','',math.ceil(vol[k]*2/10)*10,'m3/h','','','','Opposing end packages. Independent mixing, cleanup and gas monitoring required. Siting open.'])
for k,name,u,v in [('R-O','Stored oxygen','usable kg',full[8]),('R-N','Inert reserve','usable kg',full[9]),('R-C','Independent removal','kg CO2',capture*3)]:
    plant.append([k,name,1,'','',v,u,'','','','72 h whole Lunar A example only. Independent of working storage. Qualify actual capacity and delivery.'])
write('Equipment','ID,Item,Count,Service X,Service Y,Capacity per item,Unit,Header allowance ID mm,Max straight friction Pa,Fan input kW per item,Basis or gap',plant)
sources=[
 ('01','NASA-STD-3001 Vol 2 Rev F','6.2 and 6.3. Inspired gas, total pressure, one-hour CO2, ventilation and contaminants.','https://www.nasa.gov/wp-content/uploads/2025/05/nasa-std-3001-vol-2.pdf#page=53'),
 ('02','NASA NTRS 20220013669','Lunar pressure and dry oxygen comparisons at 8.2 and 10.2 psia.','https://ntrs.nasa.gov/citations/20220013669'),
 ('03','NASA NTRS 20240015307','Atmosphere-specific material flammability review.','https://ntrs.nasa.gov/citations/20240015307'),
 ('04','NASA OCHMO-TB-004','Crew activity gas exchange rates and 3.7 kg/day scrubbing comparator.','https://www.nasa.gov/wp-content/uploads/2023/12/ochmo-tb-004-carbon-dioxide.pdf#page=6'),
 ('05','NASA NTRS 20040089951','Plant chamber comparison. 540 kg O2 per 739 kg CO2.','https://ntrs.nasa.gov/citations/20040089951'),
 ('06','NASA NTRS 20180006335','Oxygen generation capacity and nominal rate benchmark.','https://ntrs.nasa.gov/citations/20180006335'),
 ('07','NASA NTRS 20210010980','Crew moisture allowance 2.28 kg/person/day.','https://ntrs.nasa.gov/citations/20210010980'),
 ('08','NASA JSC 20584','Duration and species-specific contaminant review.','https://standards.nasa.gov/standard/JSC/JSC-20584-D'),
 ('09','NIST Chemistry WebBook','Water Antoine coefficients, 273 to 303 K.','https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Plot=&Type=ANTOINE'),
 ('10','US EPA radon','Subgrade gas barrier, venting and verification.','https://www.epa.gov/radon/how-address-radon-when-building-new-home'),
 ('11','US EPA indoor air quality','Intake and source separation, inspection and drainage.','https://www.epa.gov/iaq-schools/reference-guide-indoor-air-quality-schools'),
 ('12','ASHRAE 62.1','Determine applicable outdoor ventilation basis by occupancy.','https://www.ashrae.org/Technical-Resources/Bookstore/Standards-62-1-62-2')]
write('Air-sources','Ref,Source,Use,URL',sources)
write('Evidence-log','Review item,Required observations,Owner,Date,Measured value,Instrument ID,Uncertainty,Acceptance basis,Reviewer,Status',
 [[a,b,'','','','','','','','Open'] for a,b in [
 ('Crop day','Tray age and harvest, light, mixed inlet and outlet dry gas mass flow, moisture and storage change'),('Process debit','Time-correlated oxygen and carbon, fraction accepted, byproducts and gas losses'),('Volume and shell','Survey free volume and rated pressure boundaries. Professional leak, relief and hatch review'),('Core and farm','Separate gas quality verification and failed-closed isolation for each route'),('Crew zone','Calibrated local O2, CO2, pressure, velocity, temperature, RH and occupancy proxy. Unoccupied tests first'),('Trace and fire','Species-specific release, media life, flame propagation, smoke and material compatibility'),('Heat and power','Trends during loss of either complete train including drains and heat rejection'),('Soil and discharge','Radon, infiltration, wind, exhaust entrainment and access observations'),('Medical','Atmosphere, exposure duration, transitions, alarms and rescue reviewed by qualified personnel')]])
def rounded(x):
    if isinstance(x,dict):return {k:rounded(v)for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [rounded(v)for v in x]
    return val(x)
model=dict(cases=interactive,atm=atm,V=V,lock=lock,zones=zones,air=air,mix=mix,wet=wet,trace=trace,roots=roots,stacks=stacks,walks=walks,routes=routes,
    required=required,transfer=transfer,reserves=reserves,faults=faults,sources=sources,pairs=pairs,peak=sum(wetprofiles).max()*2450/3600)
Path('website/air14.js').write_text('const AIR14='+json.dumps(rounded(model),ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n')
if __name__=='__main__':
    print('Transfer',required,transfer[2]);print('Reserves',core,full,o2pk,co2pk)
    print('Drying',pairs,model['peak']);print('Friction',max(r[10] for r in branches),len(plant))
