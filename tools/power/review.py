"""Engineering follow-up register and cold-start checks, using already exported results."""
import csv
from pathlib import Path
D=Path('primary-habitat/power')
def read(path):return list(csv.reader(open(path,encoding='utf-8-sig')))[1:]
def save(k,head,r):
    with (D/(k+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(head.split(','));w.writerows([[round(t,6)if isinstance(t,float)else t for t in row]for row in r])
start=[]
for r in read('primary-habitat/thermal/Faults-startup.csv'):
    if r[0]!='ZR7':continue
    w=r[1];d=round(float(r[2])/.0254)
    for h in (12,24,48):
        loss=float(r[5]);heat=17*float(r[4])/h+loss
        if h==12:assert abs(heat-float(r[6]))<1e-4
        start.append([w,d,h,loss,heat,heat/.97,(float(r[7])if h==12 else heat*h)/.97,'Stage 15 hold sequence'if h==12 else 'Same maximum hold throughout as a sensitivity'])
save('Warm-up','World,Cover in,Ramp h,Hold reference kW,Peak heat kW,Electric input peak at 97 pct kW,Electric heat kWh,Hold assumption',start)
inrush=[]
for k,n in [('One bay',10),('One wing',220),('All wings',660)]:
    for mult in [2,4,6]:
        running=n*.033/.85
        inrush.append([k,n,.85,mult,running,running*mult,(mult-1)*running,'Scenario only. Excludes lamp drivers, VFDs, transformer magnetization and compressor starts.'])
save('Starting-sensitivity','Group,Running pumps,Assumed motor PF,Start to running current ratio,Running kVA,Starting kVA,Increment kVA,Scope',inrush)
rows=[
 ['N','Normal source','N conversion and main isolation','M-N','Normal panels','Grid proposal on Earth. Separate future generation and storage interfaces. No source credit.'],
 ['A','Protected source A','A conversion and independent input isolation','M-A','EA','Independent ride-through A. No normally closed bus tie. Prove black start.'],
 ['B','Protected source B','B conversion and independent input isolation','M-B','EB','Independent ride-through B. Exclude shared transfer logic and common coolant.']]
for w in 'WES':
    rows+= [['F'+w,'N','Wing feeder protection and isolation','M-F'+w,'L P C groups','22 bay sections, LED restart inhibit and wet equipment isolation.'],
            ['H'+w,'N','Wing thermal feeder','M-H'+w,'TH TC TT','Preserve rejection during shutdown. Full wet transition needs an alternate N supply.']]
for k,name,items in [('HC','Core services','01 to 08'),('WT','Water and research','01 to 03 plus W5 W6'),('MC','Detached ground room','01 to 04'),('YD','Yard and charger','01 to 02')]:
    rows.append([k,'N',name+' isolation','M-'+k,items,'Separate service and return paths. Confirm facility interface.'if k=='MC'else 'Shed on core fallback. Prove isolation and controlled restart.'])
for w in 'AB':
    rows.extend([['E'+w,w,'Protected panel and local disconnects','M-E'+w,'ECLSS, local protection, core heat, wing fans','Each protected train must sustain the isolated core after losing the opposite input.'],
      ['LS-'+w,'E'+w,'Core atmosphere group','M-LS'+w,'01 02 03 07 09','One oxygen generator and two independent CO2 devices per leg. Verify rejection and product handling.'],
      ['SAFE-'+w,'E'+w,'Communications, water and waste','M-S'+w,'04 05 06 08 W1 W2 W3 W4','Separate alarms and voice. Independent essential delivery and storage.'],
      ['TC-'+w,'E'+w,'Core thermal group','M-T'+w,'TH TC TT','Independent heat sink, cooling and control. Shared heat recovery disabled for single-feed tests.'],
      ['WF-'+w,'E'+w,'Interruptible fan branch','M-W'+w,'10','Wing fans must be separable without opening core protection. No wing priority over core.']])
save('Feeder-map','ID,From,Function,Meter,Downstream,Action to verify',rows)
save('Evidence','Review,Open issue,Required evidence',[
['Utility','Service capacity at Zucrow unknown','Utility and campus approval, point of connection, available fault current, phase and grounding basis.'],
['Protection','No voltage class or cable schedule released','Responsible electrical engineer to select system voltages, conductor ampacity and routing, physical separation, wet protection, ground fault and arc hazard controls.'],
['Selectivity','Branch names designate load groups','Fault, coordination, interrupting duty, voltage drop, touch safety and protection study for each supply state. Include inverter-limited faults.'],
['Common causes','Two labels do not prove independence','Trace physically independent energy sources, breakers, transfer controls, distribution, sensing, cooling and rejection. Verify fire and flooding separation.'],
['Air','Loss of either bus and delayed response','Demonstrate either train with people excluded, independent gas assessment and logged loss of the other train. Check peak CO2 and byproducts, standby storage and purity.'],
['Isolation','No verified 6 h transition','Show pressure isolation, water shutoff, crop decay response, heating loss, condensation, freeze damage, cleanup and recovery. No crew drill on this basis.'],
['Starts','Hourly power masks peaks','Meter driver inrush, power factor, phase imbalance, harmonics, UPS bypass, motor start and hot restart. Replay a blinded schedule restoration.'],
['Heating','Cold-start screen exceeds operating peak','Determine thermal startup strategy, actual mass, allowed ramp, other simultaneous loads and preconditioning supply before specifying capacity.'],
['Solar and batteries','No solar, utility or stored-energy performance credited','Use Stage 17 irradiance and Stage 18 temperature, usable energy, aging, reserve and recharge data. Include auxiliary and standby draw.'],
['Facilities','48 m² ground control allowance and rover loads provisional','Obtain metered duty and charger, facility HVAC and enclosure information. Maintain access to cutouts, escape lanes and protected equipment.'],
['Test authority','No energized work, occupancy or flight release','Professional review and approval of safety controls, campus procedures, equipment listings, isolation, clearances, transfer tests and emergency response.']])
save('Power-sources','Source,Use,Link',[
['P07 farm and water','66 bay phases, 660 tower positions and daily loads','../water/Full-power.csv'],
['P07 phases','Lighting schedule and power per bay','../water/Full-bays.csv'],
['Stage 10 source C5','33 W pump benchmark in the project register. Installed duty unverified.','../farm/Farm-sources.csv'],
['Stage 13 controls','Metering, capture, collection, reject, analysis and handling','../waste/Utility-budget.csv'],
['Stage 14 equipment','Air trains, core recirculation and engineering comparison rates','../air/Equipment.csv'],
['Stage 14 reserve','Six-person isolation and gas stress allowances','../air/Emergency-reserve.csv'],
['ZR7 P08','Two fewer opening allowances. Convert 5.04 m2 of interfaces to gallery wall in the 27 electrical cases.','P08-exits.csv'],
['Trina Solar NEG9R.28','440 W rating and 1762 x 1134 x 30 mm planning envelope only. No supplier committed.','https://static.trinasolar.com/sites/default/files/Datasheet%20NEG9R.28.pdf'],
['West Lafayette solar position','Unshaded south at 34 deg. Annual 1406 kWh/kWp. December 2.27 kWh/kWp/day. Alternative December 520 Wp per daily socket kWh.','https://solarposition.org/solar/west-lafayette-us/'],
['OSHA 1910.36','Exit discharge requires independent review to accessible open space. No compliance determination.','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.36'],
['Stage 15','Reconciled baselines before new gains and losses','../thermal/Stage16-handoff.csv'],
['Crew cookbook','168-hour appliance and vapor schedule','../galley/Galley-hours.csv'],
['US DOE','PEM system status reference in kWh per kg H2. Local unit demand remains provisional.','https://www.energy.gov/cmei/fuels/technical-targets-proton-exchange-membrane-electrolysis'],
['NASA 20240006776','Maximum OGA comparator only. No flight equipment input ratings assumed.','https://ntrs.nasa.gov/citations/20240006776'],
['NASA 20150016493','CO2 removal heater duty varies with cycle. The assumed electrical loads require measurement.','https://ntrs.nasa.gov/citations/20150016493'],
['OSHA 1910.303','Terrestrial equipment, interrupting duty, identification and workspace review. Confirm campus and local requirements.','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.303'],
['NASA-STD-8719.29','Failure tolerance and common-cause review context. No compliance claim.','https://standards.nasa.gov/sites/default/files/standards/NASA/Baseline/0/NASA-STD-871929-Baseline_3.pdf']])
