'use strict';
// All values are daily steady-state estimates. No control connections or sensor measurements.
const Settlement11=(()=>{
 const {t,rows,plan}=HARVEST11;
 function run({current=false,rate=80,ret=96,ratio='prior',cost=1,extra=true,fail='',loss=0,solids=true,hold=false}={}){
    const live=current?HARVEST12:null;
    const lost={};
    for(const [k,name,,n] of (live?live.plan:plan)){
      if(fail==='all'||k===fail||(live||CAMPUS11).program[k][2]===fail)lost[name]=(lost[name]||0)+n;
    }
    const share=rows.map(r=>1-(lost[r.name]||0)/r.tray);
    const f=share.map(v=>rate/80*v);
    const sum=k=>rows.reduce((n,r,i)=>n+r[k]*f[i],0);
    const solidC=solids?OUTAGE11.solids:0, solidO=solidC*32/44;
    const supply=t.carbon+solidC, grossC=sum('c');
    function streams(x){
      const uptake=grossC*x;
      const g=rows.map((r,i)=>r.kg*f[i]*x*1000);
      // Only return carbon left after the menu and any additions to the pantry.
      const food=rows.reduce((n,r,i)=>{
        const harvest=g[i]/(6*r.g);
        return n+r.h*(hold?harvest:Math.min(1,harvest));
      },0);
      const back=(uptake-food)*ret/100;
      return {g,uptake,back,need:uptake-back-supply};
    }
    const full=streams(1);
    let limit=1;
    if(!extra&&full.need>1e-10){
      let lo=0,hi=1;
      for(let j=0;j<65;j++){
        const mid=(lo+hi)/2;
        if(streams(mid).need>1e-12)hi=mid;else lo=mid;
      }
      limit=lo;
    }
    const {g,uptake,back,need}=streams(limit);
    const prod=ratio==='crop'?sum('o')*limit:uptake*(ratio==='prior'?FOOD11.prior:1)*32/44;
    const resp=back*32/44*cost,net=prod-resp-solidO-(t.oxygen-4.92)-loss/1000;
    const kcal=sum('kcal')*limit, deficit=Math.max(0,4.92-net);
    const n=rows.reduce((v,r,i)=>v+Math.round(r.tray*share[i]),0);
    const energy=rows.reduce((v,r,i)=>v+r.led*share[i],586.08);
    return {kcal,prod,net,resp,back,uptake,need,limit,g,deficit,solidO,solidC,energy,n,
      excess:Math.max(0,net-4.92),o:Math.max(0,Math.min(1,net/4.92)),
      ok:g.every((v,i)=>v>=6*rows[i].g-.0001),unmet:Math.max(0,full.need),
      trays:rows.map((r,i)=>Math.round(r.tray*share[i]))};
 }
 return {run};
})();
function settlement11(page,u){
 const {duo,panel,link,stats,csv,file,fmt,pct,grid,row,select,range,put,hero}=u;
 const {t,rows,plan,hours}=page==='campus'?HARVEST11:HARVEST12,{nut}=HARVEST11;
 const tab=p=>'#habitat/food/'+p;
 if(page==='cargo')return supplyPanel(u);
 if(page==='harvest'){
   const choices=plan.slice().sort((a,b)=>a[0].localeCompare(b[0])).map(r=>[r[0],r[0]+' · '+r[1]]);
   put(duo('<section id="harvestHead" class="fHero" aria-live="polite"></section>',`<h2>Test the six-person farm</h2>
    ${range('hYield','Yield vs. trial basis (%)',100,80,5)}${range('hReturn','Crop carbon returned (%)',100,96,1)}
    ${select('hQuot','Oxygen estimate',[['prior','Historical chamber ratio'],['crop','Individual crop factors'],['unity','1 mol O₂ per mol CO₂']])}
    ${select('hOx','O₂ per mole of crop CO₂ returned',[[1,'1.00 mol · reference'],[1.1,'1.10 mol · higher demand']])}
    ${select('hFail','Crop production offline',[['','All bays available'],['W','Entire west farm'],['E','Entire east farm'],['S','Entire south farm'],['all','All crops'],...choices])}
    <label><input type="checkbox" id="hSol" checked> Return 90% of separate solids carbon</label>
    <label><input type="checkbox" id="hSupply" checked> Supply the CO₂ shortfall</label>
    <label><input type="checkbox" id="hHold"> Store all surplus food</label>
    <div class="fBtns"><button id="hNorm">Reset</button><button id="hStrict">No added CO₂</button><button id="hLean">99% recovery</button></div>`)
    +panel('Daily harvest for six','<div id="hFood"></div>')
    +panel('Oxygen and carbon dioxide','<div id="hAir"></div>')
    +panel('What a bay failure changes',`<p>The design uses 1,360 of 1,480 tray slots. Each wing grows all seven foods. Losing any one of the 66 bays leaves at least <b>${fmt(HARVEST12.out.worst,0)} kcal/day</b> and all seven daily ingredient quantities on average, provided the CO₂ deficit is filled. Losing an entire wing leaves 13,379 to 14,049 kcal/day. Keep independent stores.</p>
    <p>The smaller 1,218-tray case saves 510 kWh/day but has only 51 kcal/day of margin. Both cases assume 80% of the reference yields, a separate 10% handling loss and established, staggered crops. Harvests arrive in batches. Storage and processing must bridge the intervals between them.</p>
    <div class="subnav">${csv('Bay-outages','66 bay failures')}${csv('Harvest-buffer','Pantry timing')}${csv('Farm-sensitivity','Full comparison')}${link(tab('air'),'26-bay study')}</div>`));
   const update=()=>{
     const v=k=>el('h'+k).value;
     const opts={rate:+v('Yield'),ret:+v('Return'),ratio:v('Quot'),cost:+v('Ox'),fail:v('Fail'),extra:el('hSupply').checked,solids:el('hSol').checked,hold:el('hHold').checked};
     const r=Settlement11.run({...opts,current:true});
     for(const k of ['Yield','Return'])el('h'+k+'Val').value=v(k)+'%';
     const meter=(s,p,l,c)=>`<div class="tGauge"><div><b>${s} · ${pct(p)}</b><span>${l}</span></div><div class="tRail"><i style="width:${Math.max(0,Math.min(1,p)*100)}%;background:${c}"></i></div></div>`;
     const remark=r.limit<.999999?'Carbon limits the harvest. Full output would require another '+fmt(r.unmet,3)+' kg CO₂/day.':r.need>.000001?'This output requires '+fmt(r.need*365,1)+' kg/year of additional CO₂ from a local source or resupply.':'The modeled carbon supply covers this level of production.';
     el('harvestHead').innerHTML=`<div class="fSmall">ZR7  /  SIX CREW   •   DAILY PROJECTION</div><div class="tNum">${fmt(r.kcal,0)} <small>kcal</small></div>
       <h2>${r.ok?'All seven ingredient targets met':'One or more ingredients fall short'}</h2>
       ${meter('Food energy',r.kcal/18210,'18,210 kcal target','#ffd080')}
       ${meter('Crew oxygen',r.o,'4.92 kg target','#77e0c6')}
       ${stats([['CO₂ makeup',fmt(Math.max(0,r.need),3)+' kg/d'],['O₂ backup',fmt(r.deficit,3)+' kg/d'],['Active canopy',fmt(r.n*.792,1)+' m²'],['Farm electricity',fmt(r.energy,0)+' kWh/d']])}
       <p class="fAlert">${remark}</p><p>The proposed menu exceeds the project iron limit. Keep independent air support and a complete food reserve.</p>
       <div class="tLinks">${link(tab('cargo'),'Annual cargo')}${link(tab('campus'),'Farm CAD')}${link(tab('diet'),'Diet review')}</div>`;
     const signed=x=>Math.abs(x)<.0000001?'0.000':(x>0?'+':'−')+fmt(Math.abs(x),3);
     el('hAir').innerHTML=grid(['Stream','O₂ kg/day','CO₂ kg/day'],[
       ['Crew','−4.920','+6.240'],['Crop growth',signed(r.prod),signed(-r.uptake)],
       ['Crop residues and returned surplus',signed(-r.resp),signed(r.back)],['Urine treatment',signed(4.92-t.oxygen),signed(t.carbon-6.24)],
       ['Separate solids',signed(-r.solidO),signed(r.solidC)],
       ['Before outside supply',signed(r.net-4.92),signed(-r.need)]])
       +`<p>${r.excess>0?'Allow for '+fmt(r.excess,3)+' kg/day of excess oxygen.':'The independent system must supply '+fmt(r.deficit,3)+' kg O₂/day under these assumptions.'} Negative balances require makeup. Verify storage and gas purity. The model keeps the crew fed from reserve food during shortages. Surplus crops return to the residue stream unless stored.</p>
       <p>The chamber estimate uses 540 kg O₂ per 739 kg CO₂ from a different crop mix. The crop factors estimate each species separately, using lettuce as a proxy for turnip greens. Neither predicts overnight cabin conditions. Leaks, EVA, fungal respiration and airlock losses are separate.</p>
       <div class="subnav">${csv('Carbon-recovery','Recovery cases')}${csv('Full-gases','Crop-only recovery cases')}</div>`;
     el('hFood').innerHTML=grid(['Ingredient','Trays online','Target kg','Usable kg','Share'],rows.map((x,j)=>[x.name,r.trays[j],fmt(6*x.g/1000,3),fmt(r.g[j]/1000,3),pct(r.g[j]/(6*x.g))]))
       +`<p>These are average ingredient equivalents before meal preparation. The nutrition screen uses planned portions. The 10% handling loss is separate from milling. Storage, seeds, failed lots and maturation time need full-cycle tests.</p><div class="subnav">${csv('Full-lots','1,360 tray lots')}${csv('Full-bays','66 bays')}${csv('Full-crops','Crop calculations')}</div>`;
   };
   el('hStrict').onclick=()=>{el('hSupply').checked=false;update()};
   el('hLean').onclick=()=>{el('hReturn').value=99;update()};
   el('hNorm').onclick=()=>foodPage('harvest');
   for(const n of el('tView').querySelectorAll('input,select'))n.oninput=update;
   update();return;
 }
 if(page==='diet'){
   put(duo(hero('NUTRITION   /   42 COMPARISONS','What the harvest covers',`<p>Seven farm products cover the energy target in the baseline. The reference portions also reach the gross protein, fat and carbohydrate minimums. Verify digestibility and food losses in actual meals.</p>${stats([['Daily design','18,210 kcal'],['Protein',fmt(t.menu[1],1)+' g/person'],['Fat',fmt(t.menu[2],1)+' g/person'],['Fiber',fmt(t.menu[4],1)+' g/person']])}<p class="fAlert">Hold for dietary review. The higher-energy reference has ${fmt(nut[22][4],1)} mg iron against an 8 mg project ceiling. Review manganese and peanut allergy risk as well.</p>`),
    `<h2>Remaining supplies</h2><p>No dependable plant credit for B12 or vitamin D. Choline is below target. Salt and iodine need a qualified supply. Keep water, startup food and independent failure rations.</p><p>These are food-system calculations. Each person needs an individual medical and dietetic review before use.</p>${csv('Full-nutrition','42 nutrient comparisons')}`)
    +panel('Daily ingredients before cooking',grid(['Product','Male g','Female g','Design g/person','Six kg/day'],rows.map((x,i)=>[x.name,fmt(x.g+(i===6?6/3.65:0),1),fmt(x.g-(i===6?691/3.65:0),1),fmt(x.g,1),fmt(6*x.g/1000,3)]))+'<p>Rice changes with energy demand. The design uses 3,035 kcal per seat. Reference energy is 3,041 and 2,344 kcal. A crew of three of each is 16,155 kcal. Six at the higher reference need 18,246 kcal, so retain a rice buffer.</p>')
    +panel('Can a different mix of the same foods meet the iron limit?', '<p>At 3,041 kcal, the lowest possible iron intake with these seven ingredients is 9.20 mg/day when the protein, fat, carbohydrate and fiber minimums apply. That already exceeds the 8 mg screen. This test allows unlimited amounts of each ingredient. Review lower-iron alternatives or processing changes, then size the crop bays again.</p>'+csv('Iron-feasibility','Iron calculation and constraints'))
    +panel('Nutrient screen',`${select('nutCase','Show',[['gap','Shortfalls and iron review'],['all','All 42 rows']])}<div id="nutTable"></div><p>Percentages compare food to intake references. The JSC-67378 flight screen uses an 8 mg ceiling for both sexes. The 18 mg female minimum applies only to the specified menstrual-status exception. The two columns use those two cases. Iodine and chloride have no assigned crop credit. Water in ingredients excludes drinks. Blanks in the source data receive no credit.</p>`));
   function draw(){el('nutTable').innerHTML=grid(['Nutrient','Unit','Male','% ref','Female','% ref','3 + 3 total','3 + 3 ref'],nut.filter((r,j)=>el('nutCase').value==='all'||j===22||r[6]<99.999||r[9]<99.999).map(r=>[r[0],r[1],fmt(r[4],2),fmt(r[6],1),fmt(r[7],2),fmt(r[9],1),fmt(r[10],2),fmt(r[11],2)]))}
   el('nutCase').onchange=draw;draw();return;
 }
 if(page==='resource'){
   const cash=n=>'$'+fmt(n,0);
   put(duo(hero('FARM   /   POWER AND WATER','Full crop load',`<p>Lighting, pumps and control allowance only. The chart shows local hours from midnight to 23:00.</p><svg viewBox="0 0 600 220" role="img" aria-label="Scheduled farm load by hour in kilowatts"><g fill="#d0ebed" font-size="12">${[0,50,100,150,200,250].map(z=>`<text x="0" y="${192-z*.68}">${z}</text><path d="M36 ${188-z*.68}H595" stroke="#476076"/>`).join('')}${hours.map((r,h)=>`<rect fill="#80decb" x="${40+23*h}" y="${188-r[5]*.68}" width="17" height="${r[5]*.68}" rx="2"><title>${h}:00 · ${fmt(r[5],1)} kW</title></rect>`).join('')}${[0,4,8,12,16,20].map(h=>`<text x="${38+h*23}" y="210">${h}:00</text>`).join('')}</g></svg>
    ${stats([['Daily load',fmt(t.energy,0)+' kWh'],['Peak',fmt(t.peak,1)+' kW'],['Condensate',fmt(t.water,0)+' L/day'],['Energy only',cash(t.usd)+'/year']])}`),
    `<h2>What must circulate</h2>${row([['Dry material outside menu',fmt(t.wet,2)+' kg/day'],['Harvest nitrogen',fmt(t.n,1)+' g/day'],['Harvest phosphorus',fmt(t.p,1)+' g/day'],['Harvest potassium',fmt(t.k,1)+' g/day']])}
     <p>Nutrient export in edible material is only part of root demand. Measure losses and recovery, seed retention and water quality. The Indiana electricity comparison uses $0.137/kWh. Add cooling, processing, waste, utilities, batteries and backup loads separately.</p>${csv('Full-power','24-hour loads')} · ${csv('Full-survey','Tray light survey')}`)
    +panel('Partial cost for 660 wall racks',row([['Materials only',cash(HARVEST12.parts[0])],['Student preparation + paid trades',cash(HARVEST12.parts[1])],['All labor paid',cash(HARVEST12.parts[2])]])+'<p>Frame, cuts, pump and lighting estimates. Excludes shells, root beds, utilities, instrumentation, installation beyond the allowance and launch.</p>'+csv('Full-partial-cost','Cost inputs'))
   +panel('What each crop contributes',grid(['Product','Usable kg/d','kcal/d','O₂ kg/d¹','CO₂ kg/d¹','Lights kWh/d','Days'],rows.map(x=>[x.name,fmt(x.kg,3),fmt(x.kcal,0),fmt(x.o,3),fmt(x.c,3),fmt(x.led,1),x.days]))+'<p>¹ Net crop growth before the separate residue and waste oxygen demand. Dwarf rice productivity and turnip leaf yields require full-cycle trials. NASA chamber results were obtained under Earth conditions.</p>'));
   return;
 }
 if(page==='campus'){
   const z=CAMPUS11;
   Object.assign(ASSEMBLY.parts,z.parts);
   ASSEMBLY.scenes.ZR6=z.scene;
   const choices=[['ALL','All three buildings'],['W','West farm · 20 bays'],['Core','Core habitat · 26 farm bays'],['E','East farm · 20 bays'],...plan.map(r=>[r[0],r[0]+' · '+r[1]])];
   put(duo(`<section class="fModel"><div class="fRibbon"><b id="cID"></b><span>ZR6 / P06</span></div><canvas id="cScene" tabindex="0" aria-label="Full food farm CAD. Drag or use the arrow keys to orbit."></canvas><div class="fKeys">${['Left','Right','Up','Down','+','−','Reset'].map((k,i)=>`<button data-move="${i}">${k}</button>`).join('')}</div></section>`,
   `<h2>Farm assembly</h2>${select('cZone','Inspect building or crop bay',choices)}
   <label><input type="checkbox" id="cCut"> Show interiors</label><div id="cInfo"></div><div class="subnav">${download('primary-habitat/materials/ASTRO-USA_ZR7_M23.zip','Current M23 habitat STEP')}${csv('Full-racks','Rack register')}</div>`)
   +panel('Single floor at Zucrow',`<p>Two enclosed 20-bay farms flank the existing 26 crop bays. The core keeps its three crew quarters, food inspection, laboratory, separate culinary mycoponics and ECL-01 backup. The annexes require protected transfers, separately isolated gas and water connections, foundations and exit review. Only about 0.25 m remains at each outer edge of the 150 m study block. Enlarge or reposition the pad before siting the wings.</p>
    ${grid(['Product','Assigned bays','Tiers','Trays used','Area m²','Crop cycle'],rows.map(r=>[r.name,r.bays,r.tiers,r.tray,fmt(r.area,1),r.days+' d']))}
    <p>Green shapes show maximum canopy envelopes, including empty tray positions. F-E14 is reserved for replanting. The other 65 bays cover one isolated bay loss on average. Taller crops have two levels. Only compact greens and short rice use three. No fourth tier or corridor food credit. Confirm dwarf cultivar yield and headroom before committing to hardware.</p>
    <div class="subnav">${csv('ZR6-placements','All placements')}${csv('Full-bays','Crop assignments')}${link('#habitat/assembly','Core study')}</div>`));
   const canvas=el('cScene'),draw=HabitatCAD.renderer();
   let yaw,pitch,zoom,drag,mesh,target,span,frame;
   function paint(){
     cancelAnimationFrame(frame);
     frame=requestAnimationFrame(()=>{
       const w=Math.min(1450,Math.round(canvas.clientWidth*1.35)),h=Math.round(canvas.clientHeight*1.35);
       if(!w||!h)return;
       canvas.width=w;canvas.height=h;
       const pic=draw(mesh,{yaw,pitch,target,scale:Math.min(w/span[0],h/span[1])*zoom},w,h);
       canvas.getContext('2d').putImageData(new ImageData(pic.image,w,h),0,0);
     });
   }
   function change(reset){
     const key=el('cZone').value,one=z.program[key],all=key==='ALL',r=plan.find(t=>t[0]===key);
     if(reset){yaw=one?.81:all?.17:.43;pitch=one?.51:.90;zoom=1;el('cCut').checked=!!one}
     target=one?[...z.centers[key],2.7]:[all?6.25:key==='W'?-53.75:key==='E'?66.25:6,0,2.65];
     span=one?[11.5,10]:all?[170,84]:key==='Core'?[108,92]:[72,78];
     if(!all&&!one)ASSEMBLY.scenes.BUILD11=z.scene.filter(r=>key==='W'?r[2]<-36:key==='E'?r[2]>47:r[2]>=-36&&r[2]<=47);
     mesh=HabitatCAD.geometry(all||one?'ZR6':'BUILD11',{mode:one?'detail':'orbit',focus:one?key:'',cut:el('cCut').checked});
     el('cID').textContent=one?key+' / '+r[1]:choices.find(c=>c[0]===key)[1];
     el('cInfo').innerHTML=one?row([['Rack tiers',r[2]],['Active trays',r[3]],['Growing area',fmt(r[3]*.792,1)+' m²'],['Light period',r[6]+' h'],['Light target',fmt(r[8],0)+' µmol/m²/s']]):row([['Farm bays',all?66:key==='Core'?26:20],['Wall racks',all?660:key==='Core'?260:200],['Tiers per rack','2 or 3'],['Central aisle','1.60 m']]);
     paint();
   }
   el('cZone').onchange=()=>change(true);el('cCut').onchange=()=>change(false);
   const move=(x,y,s=1)=>{yaw+=x;pitch=Math.max(.01,Math.min(1.55,pitch+y));zoom=Math.max(.45,Math.min(5,zoom*s));paint()};
   const step=i=>i===6?change(true):move(...[[-.3,0],[.3,0],[0,.18],[0,-.18],[0,0,1.25],[0,0,.8]][i]);
   for(const b of el('tView').querySelectorAll('[data-move]'))b.onclick=()=>step(+b.dataset.move);
   canvas.onkeydown=e=>{const i=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','Home'].indexOf(e.key);if(i>=0){e.preventDefault();step(i)}};
   canvas.onpointerdown=e=>{drag=e;canvas.setPointerCapture(e.pointerId)};
   canvas.onpointermove=e=>{if(drag){move((e.clientX-drag.clientX)*.008,(e.clientY-drag.clientY)*.006);drag=e}};
   canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=()=>drag=null;
   change(true);const ro=new ResizeObserver(paint);ro.observe(canvas);clean=()=>{ro.disconnect();cancelAnimationFrame(frame)};
 }
}
function supplyPanel(u){
 const {t}=HARVEST11,{range,price,stocks,dry,ship,backup,initial,recycle}=CARGO11;
 const {duo,hero,stats,panel,fmt,pct,grid,select,csv,put,row}=u;
 put(duo(hero('LUNAR SURFACE   /   SIX PEOPLE','Routine dietary cargo',`<div class="tNum">${fmt(range[1],2)} <small>kg/year</small></div><p>Annual salt, vitamin and mineral allowances, choline and premix carrier for three of each reference adult. The full-harvest case assumes all routine calories grow on site. The menu still requires reformulation and review.</p>
  ${stats([['Same menu shipped',fmt(ship,0)+' kg/y'],['Dry food avoided',fmt(dry,0)+' kg/y'],['Diet mass saved',pct(dry/ship)],['Six-person range',fmt(range[0],1)+'–'+fmt(range[2],1)+' kg']])}
  <p class="fAlert">This excludes gas, water, fertilizer, hardware, packaging beyond the mass allowance, and replacement food after a failed crop.</p>`),
  `<h2>Carbon recovery</h2>${select('crRet','Crop residue carbon returned',[[12,'96% · design study'],[0,'95% · more makeup'],[4,'99% · less makeup'],[8,'100% · mathematical limit']])}
   <label><input type="checkbox" id="crSol" checked> Recover 90% of separate solids carbon</label><div id="crCalc" aria-live="polite"></div>`)
   +panel('What still ships',grid(['Allowance','Packed kg/year · 3 + 3'],stocks.map(r=>[r[0],fmt(r[7],r[7]<.001?6:3)]))
    +`<p>Packaging assumes 83% contents by delivered mass. The trace-nutrient amounts are active equivalents, with one pooled carrier allowance. Verify stability, diet assays and actual packages. Shipment masses are engineering estimates and provide no dosing instructions.</p>
    <div class="subnav">${csv('Annual-supplies','Annual breakdown')}${csv('Carbon-recovery','Carbon & oxygen cases')}<a class="textlink" href="#habitat/waste">Storage losses and resource recovery</a></div>`)
   +panel('Landed cost sensitivity',`<div id="crPrice"></div><p>Moon Base Challenge study, section 28. Scenario costs to the lunar surface, with transfer and landing assumptions. These are not contractual freight rates. The last column adds the CO₂ gap as delivered gas without tankage. Local recovery could avoid this mass.</p>${csv('Freight','All freight scenarios')}`)
   +panel('Startup and loss of harvest',`<p>A 120-day startup stock is ${fmt(initial,1)} kg. A separate 30-day reserve is ${fmt(backup,1)} kg. These are packed dry-food equivalents only. A 110-day peanut restart can outlast that reserve. Pre-grow crops, verify consecutive harvests and carry complete contingency food through the longest credible failure and resupply delay.</p>`));
 function change(){
  const i=+el('crRet').value+(el('crSol').checked?2:0),r=recycle[i],k=recycle[i+1];
  el('crCalc').innerHTML=row([['CO₂ gap',fmt(r[7],1)+' kg/y'],['Diet + CO₂',fmt(r[9],1)+' kg/y'],['O₂ · crop factors',fmt(r[4],1)+'%'],['O₂ · chamber ratio',fmt(k[4],1)+'%'],['Backup · chamber ratio',fmt(k[5]*1000,1)+' g O₂/d'],['Carbon equivalent',fmt(k[8],1)+' kg C/y']])+'<p>Both estimates assume the CO₂ gap is filled. Higher recovery saves carbon and consumes oxygen. At 96% with separate solids recovery, the chamber estimate stays above 99% of crew demand for each single-bay outage. Recovery rates need testing.</p>';
  el('crPrice').innerHTML=grid(['Vehicle case','USD/kg low–high','Diet only · base','Diet + gas · base'],price.map(([k,l,b,h])=>[k,fmt(l,0)+'–'+fmt(h,0),'$'+fmt(range[1]*b/1e6,2)+'M','$'+fmt(r[9]*b/1e6,2)+'M']));
 }
 el('crRet').onchange=el('crSol').onchange=change;change();
}
