'use strict';
// The interactive screen defaults to physical, whole trays. The replant option solves seasonal planted shares.
const FoodLab=(()=>{
 const {crops,bays,assign,prior}=FOOD11;
 const tray=.792;
 function balance({off='',mode='plan',use=90,fungi=0,waste=false,loss=0}={}){
   const left=bays.slice(),planted=crops.map(()=>0);
   for(const [tag,k] of Object.entries(assign)){
     if(tag===off){left[k.i]--;continue}
     planted[k.i]+=k.active;
   }
   const funC=53.5*86400/1e9*fungi, funO=funC*32/44;
   const mineral=waste?65.88*4.57/1000:0,cod=waste?8.52*(4.4-.55)/1000:0;
   const O=4.92+funO+mineral+cod+loss/1000,C=6.24+cod*44/32;
   const avail=left.map(n=>n*20*tray*use/100);
   const sum=(a,k)=>a.reduce((v,m,i)=>v+m*crops[i][k],0);
   const capO=sum(avail,'O'),capC=sum(avail,'C');
   const sc=avail[1]*crops[1].C,bc=capC-sc,s=crops[1].factor;
   const b=bc>0?(capO*44/32-sc*s)/bc:0;
   const solve=(O*44/32-C*b)/(s-b);
   const can=mode==='balance'&&sc>0&&bc>0&&solve>=0&&solve<=sc&&C-solve>=0&&C-solve<=bc;
   let active=avail.map((v,i)=>Math.min(v,planted[i]*tray));
   if(can)active=avail.map((v,i)=>v*(i===1?solve/sc:(C-solve)/bc));
   else if(mode==='balance')active=avail.map(v=>v*Math.min(1,C/(capC||1),O/(capO||1)));
   const pC=sum(active,'C'),pO=mode==='historic'?pC*prior*32/44:mode==='unity'?pC*32/44:sum(active,'O');
   const f=pC?Math.min(1,C/pC):0;
   active=active.map(v=>v*f);
   return {O,C,funC,funO,capO,capC,active,can,produce:pO*f,uptake:pC*f,planC:pC,
     extra:Math.max(0,pO*f-O),trim:Math.max(0,O-pO*f),scrub:Math.max(0,C-pC*f),
     food:sum(active,'K'),water:sum(active,'condensate'),area:active.reduce((a,b)=>a+b,0),
     electricity:sum(active,'led')+9.62*24,off,mode,loss,waste,fungi};
 }
 return {balance};
})();
function foodPage(page){
 const {crops,bays,assign,summary,totals:t,expenses:e,hours}=FOOD11,dir='primary-habitat/food/';
 const fmt=(v,n=2)=>v.toLocaleString('en-US',{maximumFractionDigits:n,minimumFractionDigits:n});
 const cash=v=>'$'+fmt(v,0),pct=n=>fmt(n*100,1)+'%';
 const file=(f,n)=>download((full&&WATER_FILES.some(a=>a[0]==='primary-habitat/water/'+f)?'primary-habitat/water/':dir)+f,n),csv=(n,l)=>file(n+'.csv',l);
 const link=(u,n)=>`<a class="textlink" href="${u}">${n}</a>`;
 const camera=t=>link('#control/views/'+t,'Inside '+t);
 const row=rs=>`<dl class="fRows">${rs.map(([l,r])=>`<div><dt>${l}</dt><dd>${r}</dd></div>`).join('')}</dl>`;
 const stats=rs=>`<dl class="fStats">${rs.map(([l,r])=>`<div><dt>${l}</dt><dd>${r}</dd></div>`).join('')}</dl>`;
 const grid=(h,d)=>`<div class="t11table" tabindex="0"><table><thead><tr>${h.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${d.map(r=>`<tr>${r.map((x,j)=>j?`<td>${x}</td>`:`<th scope="row">${x}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const nav={harvest:'Food & oxygen',diet:'Nutrition',cargo:'Resupply',campus:'Farm CAD',resource:'Loads & costs',research:'Food safety',plan:'Core layout',air:'P05 trial',food:'P05 harvest',power:'P05 costs'};
 const archive=page==='campus'&&location.hash.endsWith('/P06');
 const full=!archive&&['harvest','campus','diet','cargo','resource','research'].includes(page)||!Object.hasOwn(nav,page);
 if(!Object.hasOwn(nav,page))page='harvest';
 const go=p=>'#habitat/food/'+p;
 main.innerHTML=`<div class="sheet f10 t11">${toolbar('Food & crew air','',outside(full?'primary-habitat/solar/ASTRO-USA_Solar17.pdf':dir+'ASTRO-USA_Food.pdf','Review sheets','outline')+'<a class="primary" href="#habitat/food/campus">Farm assembly</a>',archive?'ARCHIVE   /   ZR6 P06':full?'STAGE 19   /   ZUCROW   •   ZR7 P10':'CORE STUDY   /   26 BAYS   •   ZR1 P05')}
 <nav class="fNav">${Object.entries(nav).map(([k,l])=>`<a href="${go(k)}" ${k===page?'aria-current="page"':''}>${l}</a>`).join('')}</nav>
 <div id="tView"></div><section class="paper fPack"><h2>Engineering files</h2><div class="subnav">${archive?file('ASTRO-USA_ZR6_P06.zip','P06 farm STEP'):full?download('primary-habitat/structure/ASTRO-USA_ZR7_P10.zip','Connected habitat STEP'):file('ASTRO-USA_ZR1_P05.zip','P05 habitat STEP')}${full?file('Stage12-Review.zip','P07 reference schedules'):file('Stage11-Review.zip','Stage 11 archive')}${csv(full||archive?'Full-crops':'Output','Crop outputs')}${csv(full?'Farm-sensitivity':archive?'Full-gases':'Air-cases','Gas scenarios')}${csv('Evidence-11','Sources')}</div>
 <p>Preliminary Earth analog. Treat every plant value as a test target. Keep independent six-person air, water and outage supplies. Lunar and Martian liquid handling, loads, atmosphere and power require separate qualification.</p>
 <div class="subnav">${link('#habitat/farm/backup','Full ECLSS reserve')}${link('#habitat/farm','Stage 10 archive')}${link('#control/instruments','Sensor map')}</div></section></div>`;
 const view=el('tView'),put=s=>view.innerHTML=s;
 const panel=(h,s)=>`<section class="paper fBelow"><h2>${h}</h2>${s}</section>`;
 const duo=(h,s)=>`<div class="fPair">${h}<aside class="paper">${s}</aside></div>`;
 const hero=(a,h,s)=>`<section class="fHero"><div class="fSmall">${a}</div><h2>${h}</h2>${s}</section>`;
 const select=(id,l,options)=>`<label>${l}<select id="${id}">${options.map(([k,t])=>`<option value="${k}">${t}</option>`).join('')}</select></label>`;
 const range=(id,l,m,v,s)=>`<label>${l}<output id="${id}Val"></output><input type="range" id="${id}" min="0" max="${m}" step="${s}" value="${v}"></label>`;
 const list=Object.keys(assign).sort();
 if((full||archive) && page!=='research')return settlement11(page,{duo,panel,link,stats,csv,file,fmt,pct,grid,row,select,range,put,hero});
 if(page==='air'){
  put(duo(`<div id="tRead" class="fHero" aria-live="polite"></div>`,`<h2>Test the crop plan</h2>
     ${select('tMode','Operating case',[['plan','312 trays · current crop mix'],['balance','Replant after a full crop cycle'],['historic','Historical chamber ratio'],['unity','1 mol O₂ per mol CO₂']])}
     ${select('tFail','Isolate one bay',[['','All 26 available'],...list.map(k=>[k,k+' · '+crops[assign[k].i].name])])}
     ${range('tAvail','Usable area per crop (%)',100,90,5)}${range('tWet','Isolated fungal load (wet kg)',100,0,5)}
     ${range('tLoss','Additional O₂ loss (g/day)',600,0,10)}
     <label><input type="checkbox" id="tN"> Include waste oxidation</label>
     <div class="fBtns"><button id="tReset">Reset case</button><button id="tDark">Crop outage</button></div>`)
     +panel('Daily balance',`<div id="tMath"></div><div class="subnav">${link(go('plan'),'See the 26 bays')}${link('#habitat/assembly/backup','Inspect ECL-01')}${csv('Allocation-search','153 candidate mixes')}</div>`)
     +panel('How the last 8% changes',`<p>The old chamber total gave 4.56 kg of oxygen per 6.24 kg of CO₂. More illuminated floor space alone could never close that gap at the same ratio. The new test assigns more space to soybeans. NASA’s crop model gives soy a higher oxygen output per mole of carbon fixed. The required weighted ratio is 1.084 mol/mol. Compare the historical and 1-to-1 cases before assigning any safety credit.</p>
     <p>The replant option solves two planting shares across soybean and the other four crops. If that split cannot meet both targets, the model scales all available crops together. A new crop cycle takes weeks to months. Area is limited across each crop, with evenly distributed downtime assumed. The gas balance uses net daily rates. Night demand, cabin concentrations, contaminants, nitrogen and pressure losses need separate tests.</p>`));
  const update=()=>{
    const inp={mode:el('tMode').value,off:el('tFail').value,use:+el('tAvail').value,fungi:+el('tWet').value,loss:+el('tLoss').value,waste:el('tN').checked};
    const r=FoodLab.balance(inp);
    for(const [k,v]of [['Avail',inp.use],['Wet',inp.fungi],['Loss',inp.loss]])el('t'+k+'Val').value=v;
    const bar=(l,u,v,k)=>`<div class="tGauge"><div><b>${l}</b><span>${fmt(u,3)} / ${fmt(v,3)} kg</span></div><div class="tRail"><i style="width:${Math.min(u/v,1)*100}%;background:${k}"></i></div></div>`;
    const pc=Math.min(1,r.produce/r.O),msg=r.trim>.000001?'O₂ makeup required':'Daily O₂ target met in model';
    el('tRead').innerHTML=`<div class="fSmall">06 CREW  /  24 HOURS  •  ${inp.off?inp.off+' OFFLINE':'DESIGN STUDY'}</div><div class="tNum">${pct(pc)}</div><h2>${msg}</h2>
    ${bar('Plant O₂ supply',r.produce,r.O,'#77e0c6')}${bar('Plant CO₂ uptake',r.uptake,r.C,'#ffd080')}
    ${stats([['Makeup O₂',fmt(r.trim*1000,1)+' g'],['CO₂ to remove',fmt(r.scrub*1000,1)+' g'],['Planted area',fmt(r.area,1)+' m²'],['Crop energy',fmt(r.food,0)+' kcal']])}
    <p class="fAlert">${inp.mode==='balance'?(r.can?'Replanting can balance both gas targets in this model.':'That crop split is infeasible. The backup calculation uses proportional planting.'):'The result depends on the selected oxygen yield. Keep backup online until a full-cycle trial confirms it.'}</p>`;
    el('tMath').innerHTML=grid(['Stream','O₂, kg/day','CO₂, kg/day'],[
      ['Crew','−4.920','+6.240'],['Crop exchange','+'+fmt(r.produce,5),'−'+fmt(r.uptake,5)],
      ['Mycoponics · isolated','−'+fmt(r.funO,5),fmt(r.funC,5)+' held apart'],
      ['Waste oxidation',inp.waste?'−0.33387':'Off',inp.waste?'+0.04510':'Off'],
      ['Other O₂ losses','−'+fmt(inp.loss/1000,3),'Excluded'],
      ['Independent trim',r.extra>1e-7?fmt(r.extra,5)+' excess':'+'+fmt(r.trim,5),'−'+fmt(r.scrub,5)]])
      +`<p>${fmt(r.electricity,0)} kWh/day for active lighting and 260 circulation and control loads. ${fmt(r.water,0)} L/day of condensate is a cooling load estimate. Fungal respiration uses a conventional wet-substrate comparison. No fungal CO₂ enters crew air. The waste case assumes verified recovery of organic CO₂. Add leaks and airlock losses separately.</p>`;
  };
  for(const n of view.querySelectorAll('input,select'))n.oninput=update;
  el('tReset').onclick=()=>foodPage('air');
  el('tDark').onclick=()=>{el('tAvail').value=0;update()};update();
 }
 if(page==='plan'){
   const z=ZUCROW_ONE.layout,colors=['#f3cf80','#74dac0','#f4a983','#b8d989','#ec9dbc'];
   const plan=z.bays.map(({tag:k,mid:[x,y],use})=>{
     const a=assign[k],label=a?crops[a.i].name:use;
     return `<button type="button" title="${label}" aria-label="${k} · ${label}" data-bay="${k}" style="grid-column:${Math.round(x/5.5+5.5)};grid-row:${[23,10.5,-10.5,-23].indexOf(y)+1};background:${a?colors[a.i]:'#ccdeed'}">${k}</button>`;
   }).join('');
   put(duo(hero('ZR1 / P05   •   ONE FLOOR','Where the crops fit',`<p>Select a module to see its role. The diagram follows the four rows of cylinders. The hub, airlock and galleries are in the 3D assembly.</p><div class="tPlan">${plan}</div><div class="tKey">${crops.map((c,i)=>`<span><i style="background:${colors[i]}"></i>${c.name} · ${bays[i]}</span>`).join('')}<span><i style="background:#ccdeed"></i>Support</span></div>`),'<div id="tBay"></div>')
    +panel('260 wall racks, two tiers each',`<p>Ten racks per module run down both sidewalls. Each rack offers two 1.10 × 0.72 m beds. The assembly retains a 1.60 m center aisle and a 1.19 m approach at each end before the bulkhead. The full canopy rises from 249.60 to 411.84 m² in the existing footprint. No corridor crop credit.</p>
    ${grid(['Crop','Bays','Trays planted','Active m²','O₂ kg/d','CO₂ kg/d'],summary.map(r=>[r[0],r[1],r[2],fmt(r[3]),fmt(r[6],3),fmt(r[5],3)]))}
    <div class="subnav">${csv('Bay-plan','Light schedule')}${csv('Tower-locations','Rack positions')}${csv('Canopy-survey','Light survey')}</div>`));
   function inspect(k){
     const b=z.bays.find(r=>r.tag===k),a=assign[k],c=a&&crops[a.i];
     for(const n of view.querySelectorAll('[data-bay]'))n.setAttribute('aria-pressed',String(n.dataset.bay===k));
     el('tBay').innerHTML=`<div class="overline">${k}  /  P05</div><h2>${c?c.name:b.use}</h2>
     ${row([['Center X, Y',b.mid.join(', ')+' m'],['Deck elevation','1.5308 m'],...(c?[['Trays',a.active+' of 20'],['Planting area',fmt(a.active*.792)+' m²'],['Lights on',String(a.start).padStart(2,'0')+':00 · '+c.hours+' h'],['Trial cycle',c.cycle+' days']]:[['Open ends','A and B']])])}
     <div class="subnav">${camera(k)}${link('#habitat/assembly/bay/'+k,'3D detail')}${link('#control/instruments/map/'+k,'Sensor tags')}</div>`;
   }
   for(const btn of view.querySelectorAll('[data-bay]'))btn.onclick=()=>inspect(btn.dataset.bay);
   inspect(list.find(k=>assign[k].i===1));
 }
 if(page==='food'){
   put(duo(hero('PLANTS ONLY  /  GROSS FOOD ENERGY','Six-person harvest',`<div class="tNum">${pct(t.kcal/18210)}</div><p>of the 18,210 kcal/day design allowance, assuming all usable crops are eaten.</p>${stats([['Crop calories',fmt(t.kcal,0)+' kcal'],['Food gap',fmt(18210-t.kcal,0)+' kcal'],['Protein',fmt(t.protein,0)+' g'],['Food mass',fmt(t.kg,2)+' kg']])}`),`<h2>Keep a complete menu</h2><p>These are ingredient equivalents. The mix is heavy in soy, tubers and greens. Check tolerability, allergens, preparation losses and nutrient availability. Keep a complete reserve including fats, vitamins and minerals.</p>
   <p>At 300 g/day, released oyster mushrooms could add 99 kcal for six. No routine mushroom, medicine or vitamin credit is included.</p>${link('#habitat/food/research','Check the food boundary')}`)
   +panel('Staggered batches',`<p>The first lots start up to 105 days before crew arrival. Each tier carries a dated batch. Distribute starts across cycles and keep packaged food through harvest failures.</p>
   ${grid(['Crop','Days','Starts / m²','kg/day','kcal/day','Protein g/d','Start m²/week'],summary.map((r,i)=>[r[0],crops[i].cycle,crops[i].density,fmt(r[7],3),fmt(r[8],0),fmt(r[9],1),fmt(r[12],2)]))}
   <p>Wheat counts seeds and assumes 72% milling recovery. Other densities are plants. Test compact varieties in the 0.66 m canopy allowance, including roots, supports, airflow and lamp clearance.</p><div class="subnav">${csv('Rolling-harvest','312 tray lots')}${csv('Trials','Trial inputs')}${csv('Output','Mass and nutrients')}</div>`));
 }
 if(page==='power'){
   const bars=(i,k)=>hours.map((r,h)=>`<rect x="${39+h*23}" y="${226-r[i]*1.7}" width="17" height="${r[i]*1.7}" rx="2" fill="${k}"><title>${h}:00 · ${fmt(r[i],1)} kW</title></rect>`).join('');
   put(duo(hero('SCHEDULED LOAD  /  24 HOURS','Lighting & circulation',`<p>Green shows the selected 312 trays. Blue shows the envelope if all 520 trays follow their schedules.</p>
     <svg viewBox="0 0 600 260" role="img" aria-label="Hourly rack electricity in kilowatts, selected peak 71.77 and all trays 110.49"><g font-size="14" fill="#d1e8ef">${[0,40,80,120].map(v=>`<text x="0" y="${230-v*1.7}">${v}</text><path stroke="#527686" d="M35 ${226-v*1.7}H592"/>`).join('')}${bars(6,'#517b99')}${bars(5,'#75dac2')}${[0,4,8,12,16,20].map(h=>`<text x="${38+h*23}" y="249">${h}:00</text>`).join('')}</g></svg>
     ${stats([['Energy per day',fmt(t.kwh,0)+' kWh'],['Scheduled peak',fmt(t.peak,2)+' kW'],['All-tray peak',fmt(t.fullPeak,2)+' kW'],['Connected limit','217.62 kW']])}`),
     `<h2>Rack cost comparison</h2>${row([['Materials only',cash(e.material)],['Student prep + trades',cash(e.student)],['All labor paid',cash(e.paid)],['Annual electricity',cash(e.annual)]])}
     <p>Partial estimates in USD. Student time is zero cash only for preparation and inventory. The fully unpaid comparison is materials only. Retain qualified trades in the working budget.</p>${csv('Rack-costs','Priced and open items')}`)
     +panel('Power and water handoff',`<p>The selected schedule adds ${fmt(t.kwh-1256.16,1)} kWh/day over Stage 10. Reserve for ${fmt(t.condensate,0)} L/day of crop condensate. Confirm heat rejection, humidity control, barriers and emergency power before resizing solar and batteries. This estimate excludes cooling, treatment, kitchen, ECLSS and occupancy loads.</p>
      ${grid(['Crop','DLI mol/m²/d','PPFD µmol/m²/s','Hours','LED kWh/d','Condensate L/d'],summary.map((r,i)=>[r[0],crops[i].dli,fmt(crops[i].ppfd,0),crops[i].hours,fmt(r[10],1),fmt(r[11],1)]))}
      <div class="subnav">${csv('Hourly-power','Hourly demand')}${csv('Bay-plan','Light groups')}${link('#control/instruments/budget','Instrument costs')}</div>`));
 }
 if(page==='research'){
   put(duo(hero('FOOD RELEASE   /   THREE CONTROLLED SPACES','Keep research separate',`<p>Edible crops move in closed, identified containers to PK-01. Only accepted lots continue to the meal station. Rejected material stays isolated for waste handling.</p><div class="tChain">${[['F • 66','Crop lots'],['PK-01','Inspect & hold'],['U-B4','Crew meals']].map(([k,l])=>`<span>${k}<br><b>${l}</b></span>`).join('')}</div><p>Sealed culinary mushroom lots require a separate acceptance check. No samples, untreated waste or laboratory tools may enter the food stream.</p>`),
   `<h2>PK-01 · Food release</h2><p>This room in the central habitat is dedicated to receiving, clean handling, inspection and held lots. Keep both exits clear. Separate incoming containers from released food, and document source, time and disposition.</p><div class="subnav">${camera('PK-01')}${camera('U-B4')}</div>`)
   +panel('M-B8 · Culinary mycoponics',`<p>Reserve six enclosed cases with separate air and drains. Verify particulate containment and occupied-zone pressures before use. A 20 kg wet-substrate comparison consumes 67 g O₂/day and releases 92 g CO₂/day. Isolate this exhaust. The mass is a sensitivity assumption independent of edible yield.</p><div class="subnav">${camera('M-B8')}${link(go('air'),'Simulate respiration')}</div>`)
   +panel('U-A5 · Research and repair',`<p>Hold instruments, service benches and research specimens here. Require separately reviewed ventilation, backflow protection, segregated waste collection and a controlled transfer log. No shared room return, process water or product path to the kitchen. Test isolation with doors cycling before any occupied study.</p><div class="subnav">${camera('U-A5')}${csv('Boundaries','Room interfaces')}${csv('Validation','Open test log')}</div>`));
 }
}
