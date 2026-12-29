"""Stage 13 planning allocations and empty evidence forms."""
from model import *
stream=[
['CR-W/E/S','66 farm bays','Dedicated local holds by wing and lot','Weigh wet and dry material separately. Measure packing density and moisture.','Retain on tunnel isolation. Transfer only sealed lots to the separate C-A4 crop station.'],
['PK','PK-01','Edible rejects and spoiled stocks','Record crop, lot, storage change and reason for rejection.','Hold allergen lots apart. Account once on release, return or disposal.'],
['GL','U-B4','Table scraps and packaging','Separate liquid, food, recyclables and foreign items. No assumed rate.','Hold locally without capacity evidence. Deduct scraps from consumed food before updating crew balances.'],
['UR','C-A3','Liquid excreta','Independent local capture. No common drain or clean feed connection.','Dedicated secondary containment. Track dissolved solids and N separately.'],
['FS','C-A3','Crew solids','Independent local collection including a spare set. Weigh liners separately.','Separate C-A4 receiver. No direct transfer to crops or crew air.'],
['WW-H','C-A3','Hygiene only','Use separate WW-H and local backup. Add laundry and cleaning when measured.','Separate contained hold in C-A4. No potable or irrigation credit.'],
['RJ-T','WT-01','Technical reject','Dedicated C-A4 hold. Check remaining space before accepting more flow.','Hold failed batches at WT-01. Suspend affected supply if storage cannot be assured.'],
['RJ-L','U-A5','Research returns','Keep lab materials isolated. No assumed flow or production credit.','Dedicated locked hold pending classification and authorized removal.'],
['MY','M-B8','Culinary discards','Keep tools, rejects, air and liquids isolated. Capacity TBD.','Separate local hold until the review team accepts a transfer plan.'],
['MD','C-A5','Medical and sharp items','No general waste route. Separate controlled inventory.','Use the approved institutional collection route only.'],
['SP','Service rooms','Spent filters, chemicals, batteries','Segregate by compatibility, container and lot.','Keep separate from food, crew and crop holds. Classify before removal.'],
['EX','C-A4','Outgoing residuals','Weigh, record destination and obtain acceptance by waste class.','Earth requires an approved receiver. Space cases retain material or allocate return cargo. No discharge assumed.'],
['PW','PW-01','Protected clean water','Keep dedicated supplies physically separate.','No shared transfer, drain or recovery credit.'],
['GA','All sources','Headspace, bypass and relief','Inventory all destinations and all gas species. Unknown gases receive no recovery credit.','Isolate returns if unverified. No untreated release to the cabin or greenhouse.']]
write('Segregation','ID,At,Service,Boundary,Disposition',stream)
power=[['Metering and alarms',72,24,1],['Local collection support',90,4,1],['Isolated capture ventilation',180,24,1],['Technical reject transfer',120,3,1],['Analysis and recording',150,24,0],['Stock handling',100,4,0]]
write('Utility-budget','Provisional load,Connected W,Equivalent h per day,Essential,Daily kWh,Essential kWh in 72h',[[k,w,h,e,w*h/1000,3*e*w*h/1000]for k,w,h,e in power])
gates=[
['Atmosphere','14','P07 net O2 4.897 kg/d conditional. Process O2 12.657 kg/d.','Confirm peaks, actual return delay, oxygen cost, room isolation, cover openings, vent and clean intake locations.'],
['Backup','14','All biology off. Crew load 4.92 kg O2 and 6.24 kg CO2/day.','Prove two independent paths and 72 h usable reserves. Add leaks, EVA and residual demand.'],
['Cooling','15','If all allocated electrical energy becomes heat, bound the connected load at 0.712 kW before process heat.','Check heat rejection, storage, off-gas treatment and shell loads for both flat cover elevations.'],
['Power','16-18','Separate critical supply for collection, alarms and containment.','Verify independence and starting loads. Resolve overlap with HVAC, controls, farm and ECLSS allocations.'],
['Occupied space','20-22','Mound shoulders reach within 0.50 m of pad. Two core landing slots are enclosed on plan.','Review support, retention, drainage, gas paths, exit discharge, pad enlargement, service access and thermal effects.'],
['Inventory','21-24','Track tray losses, storage, wet mass, bins, gas, spare kits, containers and support hardware.','Reconcile tank mass, stowed and deployed volumes, maintenance routes and approved receiver capacity before cost release.'],
['Closeout','27-30','No measured data at release.','Archive signed calibration files, timed independent collection runs, raw gas logs, assay results, inventories and acceptance records.']]
write('Review-gates','Topic,Stage,Input,Open evidence',gates)
refs=[
['R1','NASA waste comparison, table 3, p. 7','39 g dry solids per seat-day, 80% water, 41.89% C and 8.31% N on dry basis. No process yield taken.','https://ntrs.nasa.gov/api/citations/20040014970/downloads/20040014970.pdf#page=7'],
['R2','NASA Human Health and Performance, nominal mass breakdown, slide 19','1.50 kg urine per seat-day used as a liquid capacity proxy. Other loads follow the existing project.','https://ntrs.nasa.gov/api/citations/20205006041/downloads/Loyola%20Alumni%20Webinar_final.pdf#page=19'],
['R3','NASA Major Constituent Analyzer, p. 3','Major gases and water vapor. Extra trace channels are project review items.','https://ntrs.nasa.gov/api/citations/20110012827/downloads/20110012827.pdf#page=3'],
['P1','Mission loads','Crew metabolism, six seats and mission lengths. Use the P07 menu.','../mission/Crew_totals.csv'],
['P2','Project air balance','Chamber proxy, nutrition and historic evidence in rows 1, 5, 6, 7 and 14.','../food/Evidence-11.csv'],
['P3','P07 harvest','80% yield case. 10% handling loss already applied. Storage loss is additional.','../water/Full-crops.csv'],
['P4','P07 condensate','Technical release only. No potable credit.','../water/Water-cases.csv'],
['P5','Backup allocation','15% project margin. 72-hour comparison.','../farm/Backup-allocation.csv'],
['P6','P07 calendar','Analyze every three-day window in each crop cycle including wrap.','../water/Full-lots.csv'],
['P7','Stage 13 study assumptions','One kg per liter for urine proxy. Proposed bins, operating hours, loss percentages and 15% collection margin require verification.','Collection.csv'],
['P8','Stage 11 bookkeeping','Carry 0.04510275 kg CO2 and 0.3338736 kg O2 per day for the separate liquid treatment model. No assumed water reuse.','../food/Carbon-recovery.csv']]
write('Sources','ID,Source,Use,Link',refs)
points=[('CR-'+z,'Farm '+z)for z in 'WES']+[('PK','Food stocks'),('GL','Galley'),('UR','Liquid waste'),('FS','Crew solids'),('WW','Hygiene'),('WT','Water treatment'),('RJ','Reject storage'),('LAB','Lab isolation'),('MY','Culinary room'),('HOLD','Waste stores'),('CAB','Crew air'),('ECL','Independent air'),('OG','Oxygen equipment'),('EXT','External supply and exhaust'),('CLEAN','Proposed return boundary')]
channels='O2 CO2 N2 H2 CH4 H2O CO NH3 H2S N2O NO NO2 VOCs and unknown peaks'
write('Gas-points','ID,Boundary,Streams,Screen,Additional records,Status',[[k,n,'Separate inlet, outlet, bypass, purge, leakage, relief and stored gas records where present',channels,'Paired flow, absolute pressure, temperature, humidity, condensate, particulate, calibration, detection limits, time, destination and uncertainty','Unmeasured']for k,n in points])
write('Gas-log','Run,UTC start,UTC end,Boundary,Line,Direction,Species,Dry mol across interval,Dry mole fraction,Species molar mass g per mol,Water kg separate,Pressure kPa absolute,Gas temperature K,Humidity,Condensate kg,Instrument and calibration,Detection limit,Uncertainty kg,Destination,Released kg,Quality review',[])
write('Stock-log','Run,UTC,Lot,Location,Source,Destination,Tare kg,Wet kg,Dry kg,Free L,Water kg,C g,N g,P g,K g,Reject kg,External input kg,Inventory change kg,Disposition,Approval,Uncertainty,Comments',[])
write('Element-balance','Basis,Carbon g,N g,P g,K g,Limit',[
['Edible harvest',sum(ledger[-1][7:9])*12000/44,ledger[-1][10],ledger[-1][13],ledger[-1][16],'Daily dry-element estimates in usable harvest only'],
['Planned menu',ledger[-1][7]*12000/44,ledger[-1][11],ledger[-1][14],ledger[-1][17],'Subset of edible harvest'],
['Edible surplus',ledger[-1][8]*12000/44,ledger[-1][12],ledger[-1][15],ledger[-1][18],'Subtract stock and losses before return'],
['Separate crew solids proxy',dry*418.9,dry*83.1,'','','Post-consumption flow. Do not add to food exports.'],
['Approved return to fertilizer',0,0,0,0,'No cleared product or complete assay'],
['Unmeasured roots, salt inputs, liquid effluent, purge, filters, accumulated stores','','','','','Measure independently. Blank means unknown.']])
payload=dict(cases=cases,holds=holds,fullpeak=fullpeak,allwater=allwater,solid=solid,routes=routes,ledger=ledger[-1],power=power)
Path('website/waste13.js').write_text('const WASTE13='+json.dumps(payload,separators=(',',':'))+';\n')
