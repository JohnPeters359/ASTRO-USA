'use strict';
// O25 uses C24's published direct costs, never the visitor's separate capital scenario.
const OperatingModel=(()=>{
 const fields={
  operator:['Control operator · $/h',55,1,500],relief:['Relief · % of watch',20,0,100],trade:['Technician · $/h',85,1,500],pro:['Professional · $/h',145,1,800],
  field:['Field hours per crewed day',8,0,80],stipend:['Stipend · $/crew-day',0,0,2000],prep:['Preparation · $/h',35,0,300],share:['Eligible hours donated · %',100,0,100],mentor:['Supervision · h per 100 h',10,0,100],
  space:['Space and admin · $/yr',60000,0,2e6],standby:['Service · $/month',2500,0,1e5],electric:['Electricity · $/kWh',.137,0,5],water:['Water · $/m³',4,0,500],sewer:['Liquid waste · $/m³',10,0,2000],
  battery:['Storage service · %/yr',4,0,20],life:['Battery life · years',15,1,30,1],renew:['Renewal prices · %',100,0,400],seeds:['Crop inputs · $/tray cycle',4,0,200],pantry:['Pantry · $/crew-day',6,0,500],study:['Studies per mission',2,0,40,1],experiment:['Supplies · $/study',5000,0,1e6]
 };
 const defaults={days:90,runs:1,always:0,dim:0,grid:0,...Object.fromEntries(Object.entries(fields).map(([k,v])=>[k,v[1]]))};
 const names={Q49:'Staff and coverage',Q50:'Space, IT and administration',Q51:'Maintenance and inspections',Q52:'Replacement provision',Q53:'Base utilities and waste',Q54:'Additional mission utilities',Q55:'Crew and farm supplies',Q56:'Research supplies',Q57:'Training and drills'};
 const sources=[
 ['Storage service and life','https://docs.nlr.gov/docs/fy25osti/93281.pdf#page=18','NREL 2025 update, PDF pp. 18–19. A four-hour battery operating about daily is the reference for 4% annual service including augmentation, 15 years and 85% round-trip efficiency. The much longer working banks here need project-specific quotes.'],
 ['Electricity','https://www.eia.gov/electricity/annual/table.php?t=epa_02_10.html','EIA Electric Power Annual 2025, table 2.10. Indiana commercial average of 13.70 cents per kWh. The campus tariff, demand fees and permission to import remain open.'],
 ['PV service horizon','https://www.energy.gov/cmei/femp/solar-photovoltaic-hardening-resilience-winter-weather','DOE describes 25–30 years as a typical PV system life. This estimate uses 25 years for module work. Replacement shares and inverter life are assumptions.'],
 ['Labor context','https://www.bls.gov/regions/midwest/news-release/2025/occupationalemploymentandwages_lafayette_20250512.htm','BLS Lafayette area occupational wages, May 2024. The model uses assumed fully loaded rates, including the C24 preparation, trade and professional rates.'],
 ['Water context','https://www.in.gov/iurc/files/2025-Water-Billing-Final.pdf#page=3','Indiana residential billing comparison. Water, waste handling and standby charges here are placeholders pending facilities review.']
 ];
 const sum=(rows,key)=>rows.reduce((n,r)=>n+r[key],0);
 const maxRuns=d=>Math.floor(365/(d+2));
 function validate(a){
  if(![14,30,90].includes(a.days)||!Number.isInteger(a.runs)||a.runs<0||a.runs>maxRuns(a.days))throw RangeError('schedule');
  for(const k of ['always','dim','grid'])if(![0,1].includes(a[k]))throw RangeError(k);
  for(const [k,[,v,min,max,step]] of Object.entries(fields))if(!Number.isFinite(a[k])||a[k]<min||a[k]>max||step===1&&!Number.isInteger(a[k]))throw RangeError(k);
 }
 function run(D,cap,X={}){
  const a={...defaults,...X};validate(a);
  const d=cap.depth,n=a.runs,days=a.days*n,idle=365-days,crew=6*days,watch=a.always?365:days;
  const bank=D.banks[d],input=D.resources[d+'/'+a.days],off=D.resources[d+'/90'];
  const power=m=>Object.fromEntries(D.columns.map((key,i)=>[key,D.power[[d,a.days,m,a.always,a.dim].join('/')][i]]));
  const grid=p=>a.grid?p.load:p.imported;
  const base=power(0),energy=power(n),lines=[],assets=[];
  const find=rx=>cap.lines.filter(x=>rx.test(x.id));
  const amount=rx=>sum(find(rx),'n');
  const storage=/^B\d+-(W|A|B|N|PC|AUX)$/;
  if(amount(/^I-CAM/) !== bank.cams+1||amount(/^B\d+-(W|A|B|N)$/)!==cap.energy)throw Error('C24/O25 mismatch');
  const services=sum(find(storage),'direct');
  const line=(q,name,qty,unit,price,note,role='')=>{
   const labor=role!=='',eligible=role==='prep',donated=eligible?qty*a.share/100:0;
   const paid=qty*price,oversight=donated*a.mentor/100,student=paid-donated*price+oversight*a.trade;
   lines.push({q:'Q'+q,name,qty,unit,price,paid,student,note,role,paidHours:labor?qty:0,donated,oversight});
  };
  const work=(q,name,h,role,note)=>line(q,name,h,'h',a[role],note,role);
  const seatH=watch*D.hours,overlap=watch*D.overlap,relief=(seatH+overlap)*a.relief/100;
  work(49,'Farm operations',365*12,'trade','12 staff-hours daily across 66 bays. Verify workload in a full crop cycle.');
  work(49,'Facility operations',365*6,'trade','Six daily hours for routine rounds, waste, equipment and records.');
  work(49,'Operations lead',52*16,'pro','16 hours per week for program coordination and review.');
  line(49,'On-call service',365,'day',150,'Response retainer. Confirm call-out terms and response times.');
  work(49,'Control seats',seatH,'operator','MC23 and Stage 22. Two seats, three eight-hour shifts per staffed day.');
  work(49,'Shift overlap',overlap,'operator','Six seat handovers per staffed day at 15 minutes each.');
  work(49,'Watch relief',relief,'operator','Coverage allowance on both regular and handover hours.');
  work(49,'Additional field response',days*a.field,'trade','Dedicated field support during crew occupancy. Emergency plan remains open.');
  work(49,'Mission turnover',32*n,'trade','Two staff for two eight-hour days per run.');
  work(49,'Inventory and records',52*12+48*n,'prep','12 hours weekly plus 48 hours per run. Only supervised preparation may be donated.');
  line(49,'Crew participation',crew,'crew-day',a.stipend,'Six participants. No research stipend assumed until terms are agreed.');
  line(50,'Space and administration',1,'year',a.space,'Occupancy and administration for the plot and detached Mission Control. Land purchase excluded.');
  line(50,'Software and managed data',12,'month',1200,'MC20, MC24. Viewer support, link, license and data allowance once for both buildings.');
  line(50,'Insurance and compliance',1,'year',40000,'Program allowance. Obtain campus coverage and risk review.');
  work(51,'Shell, deck and drainage review',cap.annualH,'pro','C24 depth-specific allowance. No second charge for the thermal cost comparison.');
  line(51,'Battery and converter service',services,'USD basis',a.battery/100,'All C24 banks and conversion. Includes interim augmentation. Excludes retirement.');
  line(51,'PV field service',cap.panels*.44,'kW DC',14,'Array and electrical checks, excluding brush service and asset renewals.');
  line(51,'Brush drive service',amount(/^(PV1|PV2|UP)-B$/),'carriage',120,'P11 motor, track and brush wear supplies.');
  line(51,'Air and thermal service',12,'month',3200,'Filter, dryer, gas train, cooling and heat rejection service kits.');
  line(51,'Water service',12,'month',1800,'Replacement media, seals, sanitation and test supplies.');
  line(51,'Safety and specialist testing',4,'quarter',6000,'Fire, sensor calibration, interlocks and specialist testing. Verify contracts.');
  line(51,'Video and network support',bank.cams,'view',65,'MC21 lens care, leads and network hardware service. One spare held off line.');
  for(const [sku,tag] of [['PHREF','PH'],['ECREF','EC'],['DOREF','DO'],['STORE','PH']])
   line(51,'Probe supplies · '+sku,amount(new RegExp('^I-'+tag+'$')),'set',D.refs[sku],'One annual budget set per M23 position at instrumentation reference price. Confirm usage.');
  line(51,'Rig service and recertification',1,'year',35000,'F21 specialist service and inspection. Rescue exercises under Q57.');
  line(51,'Rover service and recovery',1,'year',8000,'F14 tires, inspection and recovery. Charging is in P16.');
  line(51,'Doors, suits and sleeves',1,'year',12000,'F22 service and inspection.');
  line(51,'Grounds and enclosure upkeep',12,'month',1800,'Fence, track, drainage cleaning, winter access and exterior upkeep.');
  function asset(name,rx,fraction,life,unit='direct'){
    const subset=find(rx),basis=sum(subset,unit),cost=basis*fraction*a.renew/100;
    if(!subset.length||!(fraction>0&&fraction<=1))throw Error(name);
    assets.push({name,ids:subset.map(x=>x.id).join(' '),unit,basis,fraction,life,cost,annual:cost/life});
  }
  asset('Battery banks',/^B\d+-(W|A|B|N)$/,1,a.life);
  asset('Storage converters',/^B\d+-(PC|AUX)$/,1,15);
  asset('PV module work',/^(PV1|PV2|UP)-M$/,.55,25);
  asset('PV inverter work',/^(PV1|PV2|UP)-M$/,.12,12);
  asset('Brush assemblies',/^(PV1|PV2|UP)-B$/,.65,8);
  asset('Guide rails',/^(PV1|PV2|UP)-R$/,.5,15);
  asset('Grow lights',/^LT-[WES]$/,.9,7);
  asset('Crop trays',/^TR-[WES]$/,1,8);
  asset('Installed pumps',/^FP-3$/,660/693,5);
  asset('Air equipment',/^AIR-/, .65,12);
  asset('Drying and cooling',/^(DR-[WES]|AX-3)$/,.6,15);
  asset('Water equipment',/^W-X$/,.6,10);
  asset('Fixed cameras',/^I-CAM/,bank.cams/(bank.cams+1),6,'purchases');
  asset('Wet chemistry probes',/^I-(PH|DO|EC|ORP)$/,.75,3,'purchases');
  asset('Other instruments and I/O',/^I-(?!(CAM|PH$|DO$|EC$|ORP$))/,.55,8);
  asset('Computers, screens and video IT',/^MC(06|07|08|14|15|16|18)$/,.95,5);
  asset('Cabling and indicators',/^MC(04|05|11)/,.75,12);
  asset('Control room UPS',/^MC13$/,.6,5);
  asset('Rover drive and pack',/^F11$/,.55,7);
  asset('Rover cabin and voice',/^F1[23]$/,.6,10);
  asset('Yard motion and protection',/^F1[678]$/,.45,12);
  asset('Suit interfaces',/^F19$/,.8,4);
  const annual=sum(assets,'annual');
  line(52,'Selected asset renewals',1,'year',annual,'Sum of replacement costs divided by individual service lives. Keep separate from recurring expenses.');
  const bought=grid(energy),baseBought=grid(base);
  const farm=(k)=>off[k]*365/90,extra=(k)=>input[k]*n-off[k]*days/90;
  line(53,'Connection and standby',12,'month',a.standby,'Standby and demand placeholder. Actual billing terms unknown.');
  line(53,'Uncrewed power imports',baseBought,'kWh',a.electric,'Same weather, storage policy and watch choice with zero missions. No export credit.');
  line(53,'Farm make-up',farm('farm_L')/1000,'m³',a.water,'90-day Earth crop rate over a full year. Recirculated water excluded.');
  line(53,'Farm reject',farm('reject_L')/1000,'m³',a.sewer,'Handling allowance. Actual disposal route requires approval.');
  line(53,'Crop residue collection',farm('residue_kg'),'kg',1.5,'Separate allowance for crop residues. No value assigned to harvested food.');
  line(54,'Additional electricity',bought-baseBought,'kWh',a.electric,'Occupied schedule minus the no-crew dispatch.');
  line(54,'Additional water',(n*input.water_L-days*off.farm_L/90)/1000,'m³',a.water,'Integrated fresh demand less displaced uncrewed farm use.');
  line(54,'Additional liquid waste',(n*(input.urine_L+input.hygiene_L)+extra('reject_L'))/1000,'m³',a.sewer,'Includes the crop reject adjustment during occupancy.');
  line(54,'Additional residue',extra('residue_kg'),'kg',1.5,'Mission crop schedule minus the displaced 90-day daily baseline.');
  line(54,'Crew solids',n*input.solids_kg,'kg',6,'Collection allowance. Verify waste classification and price.');
  line(54,'Nitrogen replacement',n*input.N2_need_kg,'kg',4,'90-N2_need_kg or shorter run from Stage 21. Verify delivery costs.');
  line(54,'Carbon dioxide replacement',n*input.CO2_feed_kg,'kg',3,'Stage 21 crop gas make-up during crew occupancy. Oxygen generation in energy.');
  line(55,'Seed, nutrients and media',D.turns,'tray turn',a.seeds,'1,360 active trays. Sum of trays × 365 / crop interval, no fertilizer recovery credit.');
  line(55,'Supplements and pantry',crew,'crew-day',a.pantry,'Replenishment only. C24 purchases opening stock.');
  line(55,'Hygiene and cleaning',crew,'crew-day',12,'Cleaning, personal supplies, PPE and packaging.');
  line(55,'Contingency stock rotation',crew,'crew-day',4,'Expiry and contingency stock replacement allowance.');
  line(55,'Personal interfaces',n*6,'crew-run',150,'F10 liners, glove and suit hygiene allowance.');
  line(56,'Research materials',n*a.study,'study',a.experiment,'Planned tests per run. Separate from fixed installations.');
  work(56,'Research preparation',n*a.study*16,'prep','Dry setup and documentation only.');
  work(57,'Annual qualification',12*24,'operator','Twelve training places at 24 hours. Confirm actual roster.');
  work(57,'Instructors and rescue review',4*16,'pro','Quarterly drills, communication loss, field and rescue review.');
  line(57,'Drill supplies',4,'event',1500,'MC25, F14 and F21. Annual training and rescue exercise supplies.');
  work(57,'Mission briefing',n*12*4,'operator','Four hours each for 12 support personnel per run.');
  work(57,'Briefing materials',n*12,'prep','Supervised document preparation.');
  const groups=Object.entries(names).map(([q,name])=>{const m=lines.filter(x=>x.q===q);return {q,name,paid:sum(m,'paid'),student:sum(m,'student')}});
  const years=Array.from({length:30},(_,i)=>{const due=assets.filter(x=>(i+1)%x.life===0);return {year:i+1,cost:sum(due,'cost'),items:due.map(x=>x.name).join(' / ')}});
  const peak=years.reduce((x,y)=>y.cost>x.cost?y:x);
  const paid=sum(lines,'paid'),student=sum(lines,'student');
  const paidHours=sum(lines,'paidHours'),donated=sum(lines,'donated'),oversight=sum(lines,'oversight');
  return {depth:d,capital:cap.paid,days,idle,crew,watch,seatH,overlap,relief,control:seatH+overlap+relief,paidHours,donated,oversight,studentHours:paidHours-donated+oversight,bank,services,energy,bought,lines,assets,groups,years,peak,annual,paid,student,cashPaid:paid-annual,cashStudent:student-annual};
 }
 function compare(D,caps,X={}){
  const a={...defaults,...X};
  return caps.map(c=>{
    const r=run(D,c,a),b=a.runs?run(D,c,{...a,runs:0}):r;
    const per=z=>a.runs?z/a.runs:null;
    return {...r,idlePaid:b.cashPaid,idleStudent:b.cashStudent,added:per(r.cashPaid-b.cashPaid),addedStudent:per(r.cashStudent-b.cashStudent),allocated:per(r.paid),allocatedStudent:per(r.student)};
  });
 }
 return {run,compare,defaults,fields,maxRuns,names,sources};
})();
