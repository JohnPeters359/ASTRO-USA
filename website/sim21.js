'use strict';
const Sim21=(()=>{
 const M=MISSION21,D='primary-habitat/integration/';
 const db=new Map(M.runs.map(a=>[a.slice(0,4).join('-'),Object.fromEntries(M.keys.map((k,i)=>[k,a[i]]))]));
 const get=(w,d,c,t)=>db.get([w,d,c,t].join('-'));
 const trace=r=>M.paths[[r.world,r.cover_in,r.scenario].join('-')+(r.scenario==='carbon'&&r.days!==90?'-'+r.days:'')].slice(0,r.days).map(q=>q.map(y=>y/10));
 const dl=(p,t)=>download(D+p,t);
 const actions=()=>outside(D+'ASTRO-USA_Mission21.pdf','Mission report','outline')+dl('Stage21-Review.zip','Study files');
 const sheet=a=>`<section class="paper zafter"><h2>Stage 21 · Six-person mission</h2><div class="zlinks">${a('#habitat/sim','Open simulator')}${actions()}${dl('Mission-cases.csv','459 cases')}${dl('Mission-traces.zip','Time histories')}</div></section>`;
 const id=k=>document.getElementById('m21'+k);
 const table=(heads,rows)=>`<div class="cftable"><table><thead><tr>${heads.map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const sel=(k,n,list,first)=>`<label>${n}<select id="m21${k}">${list.map(([v,t])=>`<option value="${v}" ${v===first?'selected':''}>${t}</option>`).join('')}</select></label>`;
 const charts={
   store:['Battery','MWh',q=>q[8]/1000,r=>r.start_kWh/1000],
   power:['Backup energy','MWh',q=>q[7]/1000,()=>0],
   air:['O₂ makeup','kg',q=>q[2],()=>0],
   feed:['CO₂ feed','kg',q=>q[3],()=>0],
   gas:['CO₂ removal','kg',q=>q[9],()=>0],
   food:['Extra food','kcal',q=>q[1],()=>0],
   water:['Water','L',q=>q[4],()=>0]
 };
 function pathplot(r,b,k,probe,fmt){
   const [name,unit,select,first]=charts[k],v=[r,b].map(s=>[first(s),...trace(s).map(select)]);
   const max=Math.max(...v.flat(),.01),W=800,h=197,x=j=>80+692*j/r.days,y=n=>h-155*n/max;
   const pt=(j,n)=>x(j).toFixed(2)+','+y(n).toFixed(2);
   const val=n=>fmt(n,max>100?0:max>5?1:2);
   const point=j=>val(v[j][probe])+' '+unit;
   const ticks=[0,Math.round(r.days/4),Math.round(r.days/2),Math.round(3*r.days/4),r.days];
   return `<svg role="img" viewBox="0 0 ${W} 238" aria-label="${name} in ${unit}. Day ${probe} selected ${point(0)}, scheduled ${point(1)}">
     ${[0,.25,.5,.75,1].map(a=>`<path d="M80 ${y(max*a)}H772" stroke="#29485e"/><text x="69" y="${y(max*a)+5}" text-anchor="end">${val(max*a)}</text>`).join('')}
     ${ticks.map(j=>`<text x="${x(j)}" y="223" text-anchor="middle">${j?'D'+j:'Start'}</text>`).join('')}
     <path d="M${x(probe)} 28V197" stroke="#9eb6c8" stroke-dasharray="3 4"/>
     <path d="M80 197 L${v[0].map((n,j)=>pt(j,n)).join(' ')} L772 197Z" fill="#5ed7b9" opacity=".09"/>
     <polyline points="${v[1].map((n,j)=>pt(j,n)).join(' ')}" fill="none" stroke="#edc77d" stroke-width="3" stroke-dasharray="6 5"/>
     <polyline points="${v[0].map((n,j)=>pt(j,n)).join(' ')}" fill="none" stroke="#63e0c1" stroke-width="3"/>
     <circle cx="${x(probe)}" cy="${y(v[0][probe])}" r="5" stroke="#0f2b43" stroke-width="2" fill="#63e0c1"/>
     </svg><div class="mission-value"><strong>Day ${probe} · ${name}</strong><span>Selected &nbsp; ${point(0)}</span><span>Scheduled &nbsp; ${point(1)}</span></div>`;
 }
 function finding(r,fmt){
   const msg=[];
   if(r.first_gap_hour)msg.push(`Backup power first needed in hour ${r.first_gap_hour}. Supply ${fmt(r.unserved_kWh/1000,2)} MWh over ${r.gap_hours} hours to maintain modeled service.`);
   if(r.first_air_gap_day)msg.push(`Air service falls short on day ${r.first_air_gap_day} even after the proposed emergency stocks. Unmet O₂ supply is ${fmt(r.O2_unmet_kg)} kg and unmet CO₂ removal is ${fmt(r.CO2_unmet_kg)} kg.`);
   if(r.first_extra_day)msg.push(`The first ingredient runs short on day ${r.first_extra_day}. Add ${fmt(r.extra_kg,2)} kg beyond the timing stock for this menu.`);
   if(r.scenario==='dryer')msg.push('The earlier west-wing run reached its saturation reference in six minutes. The water estimate assumes the plants keep transpiring.');
   if(r.scenario==='drain')msg.push(`Replace or buffer ${fmt(r.delay_buffer_L,0)} L while the return path is blocked. The clean service tank alone holds 550 L.`);
   if(r.scenario==='pair')msg.push(`Crew CO₂ peaks at ${fmt(r.CO2_peak_crew_kg_h,3)} kg/h. The P11 fan-off exercise model reached 3.14 mmHg locally over one hour.`);
   if(r.scenario==='west')msg.push('The remaining crop ages skew short runs. Compare the 90-day balance before sizing backup.');
   if(r.scenario==='hold')msg.push(`Holding ${fmt(r.held_target_kg)} kg of surplus lowers process demand and raises required CO₂ feed. Verify preservation and storage space.`);
   if(r.scenario==='carbon')msg.push(`The carbon balance supports ${fmt(100*r.yield_scale,1)}% of reference yield. The model requires a reversible gas buffer.`);
   if(r.scenario==='batch')msg.push(`Discarded rice totals ${fmt(r.discarded_kg,2)} kg. Provide an additional ${fmt(r.process_stock_kg,2)} kg if the original recovery schedule must continue.`);
   if(!msg.length)msg.push(`The menu assumes mature crops and a stocked pantry. Supply ${fmt(r.O2_need_kg,1)} kg of O₂ and ${fmt(r.CO2_feed_kg,1)} kg of CO₂ for this run.`);
   if(!r.first_gap_hour&&r.restore_kWh>1)msg.push(`Ending charge is lower. Restoring it takes ${fmt(r.restore_kWh/1000,2)} MWh of AC input.`);
   return msg.join(' ');
 }
 function page({frame,fmt,a},detail){
   const [cw,cd,cc,ct]=(detail||'').split('-'),valid=get(cw,cd,cc,ct),p=valid||get('Earth',12,'base',90);
   frame('Six-person mission simulator','sim',`<section class="paper zafter c20 mission21">
    <div class="cfsel">
      ${sel('World','Location',[['Earth','Earth · Zucrow'],['Moon','Moon'],['Mars','Mars']],p.world)}
      ${sel('Cover','Level cover',[[0,'Exposed'],[12,'12 inches'],[36,'36 inches']],p.cover_in)}
      ${sel('Days','Duration',[14,30,90].map(i=>[i,i+' days']),p.days)}
      ${sel('Case','Operating case',Object.entries(M.cases).map(([v,q])=>[v,q[0]]),p.scenario)}
    </div>
    <div id="m21Summary" aria-live="polite"></div>
    <div class="mission-chart">
     <div class="mission-header"><h2>Mission timeline</h2>${sel('Metric','Measure',Object.entries(charts).map(([k,c])=>[k,c[0]]),'store')}</div>
     <div id="m21Plot"></div>
     <div class="cfslice"><label for="m21Day">Inspect day</label><input type="range" id="m21Day" min="1" max="90" value="90" step="1"></div>
    </div>
    <p class="cfsmall">Battery values show usable charge at day’s end. All other curves are cumulative. The solid line follows your selection. The dashed line shows scheduled operation under the same cover. Matching lines overlap.</p>
    <div class="zlinks"><a id="m21Link" href="#habitat/sim">Link to this case</a><a id="m21CSV" download="Mission-case.csv">Save selected case</a>${dl('Mission-cases.csv','All 459 cases') }${dl('Mission-traces.zip','Time histories')}</div>
    <div id="m21Details"></div>
   </section>`,actions());
   let r,b;
   function draw(){id('Plot').innerHTML=pathplot(r,b,id('Metric').value,+id('Day').value,fmt)}
   function refresh(initial=false){
    const w=id('World').value,d=+id('Cover').value,t=+id('Days').value,c=id('Case').value;
    r=get(w,d,c,t);b=get(w,d,'base',t);
    const f=(q,n=1)=>fmt(r[q],n),num=(q,n=1)=>fmt(q,n),off=r.scope==='Core';
    const hot=r.first_gap_hour||r.first_air_gap_day||r.first_extra_day||r.O2_net_pct<99||['drain','dryer','pair'].includes(c);
    id('Summary').innerHTML=`<p class="mission-intro"><b>${M.cases[c][0]}</b> &nbsp; ${M.cases[c][1]}</p>
    <div class="mission-kpi">${[
     ['Menu energy',f('kcal_pct')+'%','Harvest ÷ 18,210 kcal/day'],
     ['Net crew O₂',f('O2_net_pct',2)+'%',f('O2_after_losses_pct',2)+'% with physical losses'],
     ['Makeup water',f('water_L',0)+' L','Partial budget for six'],
     ['Power shortfall',num(r.unserved_kWh/1000,2)+' MWh',r.first_gap_hour?'First gap in hour '+r.first_gap_hour:'No gap in this interval']
    ].map(([k,v,z])=>`<div><small>${k}</small><b>${v}</b><small>${z}</small></div>`).join('')}</div>
    <p class="mission-flag ${hot?'warn':''}">${finding(r,fmt)}</p>`;
    id('Day').max=t;id('Day').value=t;
    if(initial||c!==id('Case').dataset.last)id('Metric').value=({carbon:'food',batch:'food',west:'food',dark:'air',process:'air',delivery:'air',bank:'gas',both:'air',drain:'water',dryer:'water',hold:'feed',bay:'air',cloud:'power',trip:'store',off:'gas',pair:'air'})[c]||'store';
    id('Case').dataset.last=c;draw();
    id('Link').href='#habitat/sim/'+[w,d,c,t].join('-');
    id('CSV').href='data:text/csv;charset=utf-8,'+encodeURIComponent(M.keys.join(',')+'\r\n'+M.keys.map(k=>r[k]).join(',')+'\r\n');
    const m=M.heat.find(x=>x.world===w&&x.cover_in===d);
    const comp=(rows)=>table(['Mission total or rate','Selected','Scheduled'],rows.map(([label,k,dp=1])=>[label,f(k,dp),fmt(b[k],dp)]));
    const tab=(h,txt,inner,open=false)=>`<details ${open?'open':''}><summary>${h}</summary><p>${txt}</p>${inner}</details>`;
    const reserve=M.menu_kg*t;
    id('Details').innerHTML=`<h2>What six people need</h2>
    <p>Results depend on supplying any shortfalls shown here. No fission, grid or additional array is credited. The calculations cannot establish a safe occupancy period.</p>
    ${tab('Air and backup paths',`${off?'Isolated core with no transfers and 15% higher respiratory demand. ':'Whole P11 with 0.01% leakage per day. '}${w==='Earth'?'Earth uses a sealed inventory comparison. No vacuum exchange is charged.':'Lunar A is the gas proxy for both off-world studies.'} ${!off&&w!=='Earth'?'One shared rover or EVA exchange per day at 95% recovery.':''} Crew coverage subtracts process use. Gas gap dates cover O₂ and CO₂ only. Nitrogen makeup is separate. Uptake above 100% requires another carbon source. Working swings need independent buffers.`,comp([
      ['Gross plant O₂ · kg','O2_gross_kg'],['Process demand · kg O₂','O2_process_kg'],['Net crew O₂ · %','O2_net_pct',2],['Net crew CO₂ removal · %','CO2_net_pct',2],['O₂ makeup · kg','O2_need_kg',2],['N₂ makeup · kg','N2_need_kg',2],['CO₂ feed · kg','CO2_feed_kg',2],['CO₂ removal by equipment · kg required','CO2_remove_kg',2],['Peak crew CO₂ · kg/h','CO2_peak_crew_kg_h',3],['Working O₂ swing · kg','O2_swing_kg',2],['Working CO₂ swing · kg','CO2_swing_kg',2],['Initial O₂ fill · kg','O2_opening_kg',0],['Initial N₂ fill · kg','N2_opening_kg',0],['Proposed 72 h O₂ reserve · kg','O2_72h_kg',2],['Proposed 72 h CO₂ removal · kg','CO2_72h_kg',2]
    ])+`<p>These balances cannot establish local air quality or safe occupancy. A 1% delivery loss alone takes 90-day crew coverage below 96%. ${a('#habitat/whole','Inspect assembly results')} · ${a('#habitat/flow','Room CFD')}</p>`,true)}
    ${tab('Harvest and reserve food',`To replace all harvests, budget ${num(reserve)} kg of menu ingredients for ${t} days, or ${num(reserve/.9)} kg with 10% losses. This is raw menu mass. Packaging, preservation and separate emergency rations need their own review. The 139.58 kg timing stock is uneven across seven ingredients.`,comp([
      ['Harvest · kcal','food_kcal',0],['Planned meals · kcal','menu_kcal',0],['Harvest protein · g total','protein_g',0],['Extra menu stock · kg','extra_kg',2],['Extra menu stock · kcal','extra_kcal',0],['Separate process stock · kg','process_stock_kg',2],['Closing stock · kg','closing_kg',2]
    ])+table(['Ingredient','Daily kg','Timing kg','Full loss kg'],M.stocks.filter(s=>s.days===t).map(s=>[s.crop,num(s.menu_kg_day,3),num(s.all_phase_kg,2),num(s.full_loss_kg,2)]))+`<p>${dl('Pantry.csv','Ingredient balances')} · ${dl('Bay-loss.csv','All single-bay losses')} · ${a('#habitat/cookbook','Crew cookbook')}</p>`)}
    ${tab('Nutrient review','The reference menu delivers 661.7 g protein per day for six. It still needs a nutrition review. Vitamins D and B₁₂, iodine and chloride have zero credit. Choline and sodium fall short. Check iron, manganese, and the phosphorus-to-calcium ratio. The project’s mixed reference assumes three crew members of each sex. It differs from the 18,210 kcal planning menu.',table(['Nutrient · per day','Six servings','Mixed reference','Unit'],M.nutrients.map(q=>[q.nutrient,num(q.six_per_day,2),num(q.mixed_floor,2),q.unit]))+`<p>${dl('Nutrient-screen.csv','Menu comparisons')} · ${a('#habitat/food/diet','Diet study')}</p>`)}
    ${tab('Water and residuals','Farm vapor is collected at 98% and released for technical use at 98% of collection. No potable credit. Galley water is added before washing. Emergency food assumes no cooking. The budget excludes cleaning, medical and research supplies.',comp([
      ['Farm makeup · L','farm_L'],['Drinking and hygiene · L','crew_L'],['Galley · L','galley_L'],['O₂ production · L','generator_L'],['Technical return · L','return_L'],['Uncaptured moisture · L','uncaught_L'],['Technical reject · L','reject_L'],['Delayed service buffer · L','delay_buffer_L'],['Unreleased condensate · L','hold_L'],['Overflow · L','overflow_L'],['Urine · L','urine_L'],['Separate solids · kg wet','solids_kg'],['Crop residues · kg dry','residue_kg'],['Peak wing residues in 72 h · kg','wing_peak72_kg']
    ])+`<p>The independent drinking and hygiene charge is 60.03 L for 72 hours including margin. Keep medical and electrolyzer stores separate. ${a('#habitat/water','Water paths')} · ${a('#habitat/waste','Waste review')}</p>`)}
    ${tab('PV, storage and heat rejection',`${w==='Earth'?'December 1 start. One proposed brush cycle per week, with no assumed gain in solar output.':'Start at weather hour '+r.start_h+'. No off-world brush hardware is credited.'} ${c==='trip'?'Only one protected bank is available.':'Initial usable charge carries over from the preceding simulated hour.'} A battery can finish lower than it starts. Check the full cycle before claiming autonomy.`,comp([
     ['Installed PV modules','issued_PV',0],['Demand · kWh','load_kWh',0],['PV output · kWh','PV_kWh',0],['Brush drives · kWh','motor_kWh',2],['Hourly demand peak · kW','peak_kW'],['Initial usable · kWh','start_kWh'],['Lowest usable · kWh','low_kWh'],['Ending usable · kWh','end_kWh'],['Storage losses · kWh','loss_kWh'],['Curtailed · kWh','spilled_kWh'],['Unserved · kWh','unserved_kWh'],['Largest gap · kW','backup_peak_kW'],['Peak HVAC · kW','HVAC_peak_kW'],['Peak rejection · kW','sink_peak_kW']
    ])+`<p>At this site and cover, the comparable 90-day thermal models average ${num(m.ZR1_mean_HVAC_kW)} kW for ZR1 and ${num(m.ZR7_mean_HVAC_kW)} kW for ZR7. The electrical model adds equipment, distribution and transport. ${a('#habitat/battery','Battery sizing')}</p>`)}
    ${tab('Why keep 22 bays per wing?','The current menu needs at least 65 bays to cover a single lost bay. Putting every crop in each wing brings the minimum to 66. A 63-bay mix saves 206 kWh/day of lighting but needs more CO₂ and supplies less choline. Retain the 16 core rooms and the three 22-bay wings.',table(['Planting plan','Bays','Trays','m²','LED kWh/day','Net O₂ %'],M.plans.map(q=>[q.plan,q.bays,num(q.active,0),num(q.area_m2),num(q.lighting_kWh_d),num(q.net_O2_pct,2)]))+table(['Habitat','Rooms','Food bays','kcal/day','Farm equipment¹','With labor¹'],M.layout.map(x=>[x.design,x.rooms,x.farm_bays,num(x.kcal_d,0),'$'+num(x.partial_USD,0),'$'+num(x.with_labor_USD,0)]))+`<p>¹ Partial rack and lighting estimates. The earlier ZR1 produces 39% of menu calories. P11 room, hub and lock shell estimates total 2,299 tonnes before other hardware. No pressure boundary changed. The U-A6 terminal room is reserved for scheduled quiet use. Review the 64.5 m blocked route, clearances and discharge to grade in Stage 22.</p><div class="zlinks">${dl('Crop-plans.csv','Candidate menus')}${dl('Menu-frontier.csv','15,625 mixes')}${dl('Room-review.csv','Room and route checks')}${a('#habitat/assembly/walk','Walk through P11')}</div>`)}
    <div class="zlinks">${actions()}${a('#plan/queue','Review queue')}</div>`;
   }
   for(const k of ['World','Cover','Days','Case'])id(k).addEventListener('change',()=>refresh());
   id('Metric').addEventListener('change',draw);id('Day').addEventListener('input',draw);refresh(true);
 }
 return {page,get,trace,pathplot,finding,charts,sheet};
})();
