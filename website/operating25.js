'use strict';
const Operating25=(()=>{
 const root='primary-habitat/operating/';
 const link=(path,name)=>`<a href="${path}" class="textlink">${name}</a>`;
 const cover=d=>d?d+' in':'No cover';
 const cash=v=>v==null?'—':money(v);
 const fmt=(v,n=1)=>v.toLocaleString('en-US',{maximumFractionDigits:n});
 const makeTable=(headers,rows,caption)=>`<div class="c24scroll" tabindex="0" role="region" aria-label="${esc(caption)}"><table><thead><tr>${headers.map(s=>`<th scope="col">${s}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map((c,i)=>i?`<td>${c}</td>`:`<th scope="row">${c}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const details=(name,content,id)=>`<details class="c24fold" id="op25-${id}"><summary><b>${name}</b>${ico('ChevronDown',18)}</summary><div>${content}</div></details>`;
 const line=(title,value)=>`<div class="c24line"><span>${title}</span><strong>${value}</strong></div>`;
 const card=(title,text)=>`<section class="c24card"><h2>${title}</h2>${text}</section>`;
 let inputs=null,depth=12;
 function settings(M){
   const numFields=keys=>`<div class="c24fields">${keys.map(k=>{
    const [name,,min,max,step]=M.fields[k];
    return `<label>${name}<input type="number" name="${k}" min="${min}" max="${max}" step="${step||'any'}" required value="${inputs[k]}" aria-describedby="op25warning"></label>`;
   }).join('')}</div>`;
   const choice=(name,label,options)=>`<label>${label}<select name="${name}">${options.map(([v,t])=>`<option value="${v}" ${inputs[name]===v?'selected':''}>${t}</option>`).join('')}</select></label>`;
   return `<form class="c24card c24adjust" id="op25form"><div class="c24flex"><h2>Mission plan</h2><button class="textlink" id="op25reset" type="button">Reset</button></div>
     <div class="op25control"><div class="op25row">${choice('days','Duration',[[14,'14 days'],[30,'30 days'],[90,'90 days']])}${choice('runs','Missions / year',runs(M,inputs.days))}</div>
     ${choice('always','Two staffed seats',[[0,'During missions'],[1,'All year']])}
     ${choice('dim','Sunlight',[[0,'Reference year'],[1,'Dim December']])}
     ${choice('grid','Energy charges',[[0,'Buy hourly shortfalls'],[1,'Buy all electricity']])}</div>
     <p id="op25calendar" class="c24fine"></p>
     ${details('Staffing and labor',numFields(['operator','relief','trade','pro','field','stipend','prep','share','mentor']),'labor')}
     ${details('Facilities and utilities',numFields(['space','standby','electric','water','sewer']),'rates')}
     ${details('Storage and replacement',numFields(['battery','life','renew'])+'<p>Renewal prices scale all 22 replacement estimates. Battery life changes the bank schedule only.</p>','storage')}
     ${details('Crops, crew and research',numFields(['seeds','pantry','study','experiment']),'food')}
     <div role="alert" id="op25warning"></div><button type="button" id="op25csv" class="outline">${ico('Download',16)}Save scenario CSV</button>
     <p class="c24fine">Changes stay in this tab until reload. The PDF and review files use the original assumptions.</p></form>`;
 }
 function runs(M,d){return Array.from({length:M.maxRuns(d)+1},(_,i)=>[i,i?String(i):'0 · Idle'])}
 function headline(v){
   const raw=[['Uncrewed year',v.idlePaid,'#83cfd3'],['Crewed missions',v.cashPaid-v.idlePaid,'#4fbda3'],['Replacements',v.annual,'#ffcf69']];
   return `<section class="c24chart"><div class="c24flex"><div class="c24cap">Annual funding · Paid labor</div>
    <div class="c24pick" role="group" aria-label="Cover depth">${[0,12,36].map(d=>`<button type="button" data-opdepth="${d}" aria-pressed="${v.depth===d}">${cover(d)}</button>`).join('')}</div></div>
    <h2 class="op25total">${cash(v.paid)}</h2>
    <div class="op25stack" aria-hidden="true">${raw.map(([,n,c])=>`<span style="background:${c};width:${100*n/v.paid}%"></span>`).join('')}</div>
    <div class="op25key">${raw.map(([name,n,c])=>`<div><span><i style="background:${c}"></i>${name}</span><b>${cash(n)}</b></div>`).join('')}</div>
    <p>${v.days?`One ${inputs.days}-day mission adds <strong>${cash(v.added)}</strong> on average. Allocating the entire year across ${inputs.runs===1?'that mission':'all '+inputs.runs+' missions'} gives <strong>${cash(v.allocated)}</strong> per mission.`:'The farm, routine staff, maintenance and asset renewals stay funded without a crew. Select a mission count to see the added cost.'}</p></section>`;
 }
 function budget(v){
   const rows=[['Year without missions',v.idlePaid,v.idleStudent],['Added per mission¹',v.added,v.addedStudent],['Recurring annual expenses',v.cashPaid,v.cashStudent],['Annual replacement provision',v.annual,v.annual],['Annual funding',v.paid,v.student],['Allocated per mission',v.allocated,v.allocatedStudent]];
   const delta=v.paid-v.student;
   return card('Two ways to staff the same plan',makeTable(['Cost basis','All paid','With volunteers'],rows.map(([l,p,s])=>[l,cash(p),cash(s)]),'Staffing comparison')+`<p>Students donating ${fmt(v.donated)} hours of preparation require ${fmt(v.oversight)} paid supervision hours. Annual funding ${Math.abs(delta)<.01?'stays the same':(delta>0?'falls':'rises')+' by <strong>'+cash(Math.abs(delta))+'</strong>'}. Operators, professional reviews and field duties stay paid.</p>
    <p class="c24fine">¹ Average change from the uncrewed year, excluding the replacement provision. The allocated figure includes all annual costs. Initial construction and startup purchases are in the ${link('#costs','capital budget')}.</p>`);
 }
 function comparison(all){
   const [,b,c]=all,delta=c.capital-b.capital+30*(c.paid-b.paid);
   const horizon=`<p>With identical annual plans for 30 years, the 36-inch design needs <strong>${cash(Math.abs(delta))} ${delta>=0?'more':'less'}</strong> total funding than the 12-inch design, including construction and annual provisions. This comparison assumes constant prices and no interest.</p>`;
  return card('Annual costs by cover depth',makeTable(['Cover','Recurring · paid','Replacements','Paid total','With volunteers'],all.map(r=>[cover(r.depth),...['cashPaid','annual','paid','student'].map(k=>cash(r[k]))]),'Costs for each cover depth')+
   '<p>Each depth uses its Stage 24 battery size and inspection hours. Both covered designs use the upper panels. The annual figures exclude cover construction. Compare the '+link('#costs/cover','one-time cost of each cover')+' before choosing a depth.</p>'+horizon);
 }
 function staffing(v){
   return `<p>Mission Control staffs two seats in three shifts with 15 minutes of overlap. Operational cameras stay available to authorized operators whenever linked, including during uncrewed periods.</p>`+
   makeTable(['Workload','Hours / year'],[['Two seats · '+v.watch+' days',fmt(v.seatH)],['Handover time',fmt(v.overlap)],['Relief allowance',fmt(v.relief)],['Control coverage',fmt(v.control)],['All paid roles, including control',fmt(v.paidHours)],['Paid hours with volunteers',fmt(v.studentHours)],['Volunteer preparation',fmt(v.donated)]],'Annual person-hours')+
   `<p>Control coverage requires ${fmt(v.control/2080,2)} equivalent full-time years at 2,080 h each. Actual shift coverage, credentials and emergency staffing need a separate roster. Contract work and crew participation are outside these hour totals.</p>`;
 }
 function utilities(v,D){
   const e=v.energy,water=D.resources[v.depth+'/'+inputs.days],h=inputs.grid;
   return `<p>Each year starts December 1. Hourly solar serves loads first, then charges the working bank at 85% round-trip efficiency. Protected banks are excluded from routine use. The ending charge equals the starting charge. The dim case reduces December solar output by 29%. Surplus export earns no revenue.</p>`+
   makeTable(['Annual energy','MWh'],[['Demand',fmt(e.load/1000,2)],['Available PV',fmt(e.pv/1000,2)],['Storage losses',fmt(e.loss/1000,2)],['Unused solar',fmt(e.spill/1000,2)],['Import needed with PV and storage',fmt(e.imported/1000,2)],['Billed in this scenario',fmt(v.bought/1000,2)]],'Energy comparison')+
   `<p>${h?'Buying all electricity changes the bill only. The equipment remains installed and maintained. ':''}The modeled PV and battery shortfall spans ${e.gapHours} hours, including ${fmt(e.december/1000,2)} MWh of December imports. Peak backup is ${fmt(e.peak)} kW. Energy charges total ${cash(v.bought*inputs.electric)} plus ${cash(inputs.standby*12)} for standby.</p>
    <p>All ${v.bank.cams} active cameras and weekly brush sweeps are included. The uncrewed model keeps the farm, thermal loads and core equipment running. It removes galley, laundry, rover charging and lock use. The existing hourly climate profile is held fixed.</p>
    <p>For a ${inputs.days}-day mission, Stage 21 gives ${fmt(water.water_L)} L of fresh water, including ${fmt(water.farm_L)} L for crops, plus ${fmt(water.N2_need_kg)} kg of nitrogen and ${fmt(water.CO2_feed_kg)} kg of carbon dioxide. Crop water replaces the uncrewed allowance for those days. Between missions the model assumes outside air with no purchased process gas. The farm runs all year.</p>`;
 }
 function renewals(v){
   return `<p>Set aside ${cash(v.annual)} per year for selected equipment. The largest modeled replacement year is year ${v.peak.year} at ${cash(v.peak.cost)}. Pay replacements from the provision to avoid counting them twice.</p>
    <div class="op25years" aria-hidden="true">${v.years.map(y=>`<span title="Year ${y.year} · ${cash(y.cost)}" style="height:${100*y.cost/(v.peak.cost||1)}%;background:${y.cost===v.peak.cost?'#ae6a08':'#00756e'}"></span>`).join('')}</div>
    <div class="op25axis"><span>Year 1</span><span>15</span><span>30</span></div>`+
    details('30-year cash schedule',makeTable(['Year','Replacement cost','Items due'],v.years.map(y=>[y.year,cash(y.cost),y.items||'—']),'Replacement schedule'),'years')+
    details('22 equipment groups',makeTable(['Equipment','Share','Life in years','At renewal','Annual'],v.assets.map(x=>[x.name,fmt(100*x.fraction)+'%',x.life,cash(x.cost),cash(x.annual)]),'Equipment service lives'),'lives')+
    `<p>Each provision equals a share of the Stage 24 direct or purchase cost times the renewal price factor, divided by useful life. Service includes interim battery augmentation. Bank replacement is priced separately at retirement. The estimates exclude shell reconstruction, inflation, interest and salvage.</p>`;
 }
 function ledger(v){
   return v.groups.map(g=>{
    const rows=v.lines.filter(x=>x.q===g.q);
    const t=makeTable(['Item','Quantity','Rate','Paid','With volunteers'],rows.map(x=>[x.name,fmt(x.qty,3)+' '+x.unit,x.unit==='USD basis'?fmt(x.price*100,3)+'%':'$'+fmt(x.price,4),cash(x.paid),cash(x.student)]),g.name);
    return details(g.q+' · '+g.name+' · '+cash(g.paid),t+rows.map(x=>`<p class="c24fine"><strong>${x.name}</strong> · ${x.note}</p>`).join(''),g.q);
   }).join('');
 }
 function exportFile(v,all){
   const out=[['ASTRO-USA O25','Zucrow concept','USD',OPERATING25.asof],['Cover in',v.depth],['Assumptions','Value'],...Object.entries(inputs).map(([key,x])=>[OperatingModel.fields[key]?.[0]||key,x]),['dim 1 = dim December','always 1 = staffed all year','grid 1 = buy full load'],[],
    ['Cover in','No crew paid','No crew volunteer case','Added per mission paid','Added per mission volunteer case','Recurring paid','Recurring volunteer case','Provision','Total paid','Total volunteer case','Allocated paid','Allocated volunteer case'],
    ...all.map(r=>[r.depth,r.idlePaid,r.idleStudent,r.added,r.addedStudent,r.cashPaid,r.cashStudent,r.annual,r.paid,r.student,r.allocated,r.allocatedStudent]),[],
    ['Selected cover','Total paid hours','Paid h with volunteers','Volunteer h','Control h','Billed kWh'],[v.depth,v.paidHours,v.studentHours,v.donated,v.control,v.bought],['Annual PV / storage simulation','kWh except peak kW and hours'],...Object.entries(v.energy)];
   for(const [label,group] of [['Annual USD',v.lines],['Renewals',v.assets],['Years',v.years]]){
    out.push([],[label],Object.keys(group[0]),...group.map(x=>Object.values(x)));
   }
   const csv=out.map(row=>row.map(x=>'"'+String(typeof x==='number'?+x.toFixed(8):x??'').replaceAll('"','""')+'"').join(',')).join('\r\n');
   const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8'}));
   a.download=`ASTRO-USA_O25_${v.depth}in_${inputs.runs}x${inputs.days}d.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
 }
 function show(){
  const M=OperatingModel,D=OPERATING25,caps=CapitalModel.run(CAPITAL24);
  inputs=inputs||{...M.defaults};
  const sourceList=M.sources.map(([name,url,note])=>`<p>${outside(url,name)} · ${note}</p>`).join('');
  main.innerHTML=`<div class="sheet c24 op25">${toolbar('Operating budget','Six-person Earth analog · Proposed Zucrow plot · Planning estimates in USD',outside(root+'ASTRO-USA_Operating25.pdf','Base report','outline')+download(root+'Stage25-Review.zip','Review files','primary'),'ASTRO-USA · Stage 25')}${Capital24.tabs('operating')}
   <div class="c24grid"><div id="op25top"></div>${settings(M)}</div>
   <span class="op25sr" id="op25live" role="status"></span>
   <div id="op25more"></div>
   ${card('Basis and open quotes',`<p>All 55 lines are planning estimates. Confirm rates, service lives, duty coverage, utility agreements and disposal with Purdue and suppliers. The cost model uses the published capital assumptions, independent of edits on other pages. See the ${link('#costs/requests','quote register')} for Q49–Q57.</p><p>The 4% battery service allowance is a major uncertainty. Its benchmark assumes a four-hour system. Use the storage controls to test other terms.</p>${details('Sources and assumptions',sourceList,'sources')}`)}
   <p class="c24foot">January 1, 2027 · The preferred Zucrow plot is hypothetical. It has not been confirmed or secured. ${link('#plan/queue','Review queue')}</p></div>`;
  const form=el('op25form'),read=k=>form.elements.namedItem(k);
  function paint(){
    const all=M.compare(D,caps,inputs),v=all.find(x=>x.depth===depth);
    const opened=[...main.querySelectorAll('details[open]')].map(s=>s.id);
    el('op25top').innerHTML=headline(v)+budget(v);
    el('op25calendar').textContent=`${v.days} crewed days · ${v.idle} uncrewed days. ${v.days?'Missions start December 1 and are spaced evenly with at least two days between runs.':'The farm stays active all year.'}`;
    el('op25live').textContent=`${cover(depth)}. Annual funding ${cash(v.paid)}. ${v.days?'Added per mission '+cash(v.added):'No missions.'}`;
    el('op25more').innerHTML=comparison(all)+
     `<div class="op25pair">${card('Hours and utilities',details('Staffing by role',staffing(v),'roles')+details('Power, water and gases',utilities(v,D),'utilities'))}
      ${card('Replacement schedule',renewals(v))}</div>`+
      card('Annual cost details',`<p>Open a category to review quantities, rates and assumptions for ${cover(depth).toLowerCase()}. Totals shown here use paid labor.</p>`+ledger(v));
    for(const id of opened)if(el(id))el(id).open=true;
    el('op25csv').onclick=()=>exportFile(v,all);
    for(const b of main.querySelectorAll('[data-opdepth]'))b.onclick=()=>{
      depth=+b.dataset.opdepth;paint();main.querySelector('[data-opdepth][aria-pressed=true]').focus({preventScroll:true});
    };
  }
  function schedule(count){
    const list=runs(M,+read('days').value);
    read('runs').innerHTML=list.map(([n,l])=>`<option value="${n}">${l}</option>`).join('');
    read('runs').value=String(Math.min(count,list.length-1));
  }
  form.onsubmit=e=>e.preventDefault();
  form.oninput=e=>{
    if(e.target===read('days'))schedule(+read('runs').value);
    const bad=[...form.querySelectorAll('input')].find(x=>!x.validity.valid||!Number.isFinite(x.valueAsNumber));
    el('op25warning').textContent=bad?`${M.fields[bad.name][0]} requires ${bad.step==='1'?'a whole number':'a value'} between ${bad.min} and ${bad.max}. Showing the last valid plan.`:'';
    el('op25csv').disabled=!!bad;
    if(bad)return;
    inputs=Object.fromEntries(Object.keys(M.defaults).map(k=>[k,+read(k).value]));
    paint();
  };
  el('op25reset').onclick=()=>{
    depth=12;
    for(const [k,v] of Object.entries(M.defaults))read(k).value=String(v);
    schedule(M.defaults.runs);form.oninput({});
  };
  paint();
 }
 return {show};
})();
