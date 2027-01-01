'use strict';
const Funding26=(()=>{
 const base='primary-habitat/funding/';
 const usd=v=>money(Math.abs(v)<.005?0:v),mil=n=>Math.abs(n)<1e6?usd(n):'$'+(n/1e6).toFixed(2)+'M';
 const link=(href,n)=>`<a class="textlink" href="${href}">${n}</a>`;
 const fold=(id,n,body,open=false)=>`<details id="f26-${id}" class="c24fold" ${open?'open':''}><summary><b>${n}</b>${ico('ChevronDown',17)}</summary><div>${body}</div></details>`;
 const kv=(k,v)=>`<div class="c24line"><span>${k}</span><strong>${v}</strong></div>`;
 const card=(title,body)=>`<section class="c24card"><h2>${title}</h2>${body}</section>`;
 const table=(title,cols,rows)=>`<div class="c24scroll" tabindex="0" role="region" aria-label="${title}"><table><thead><tr>${cols.map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr><th scope="row">${r[0]}</th>${r.slice(1).map(x=>`<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const windowLabel=p=>`M${p.start+1}–${p.end}`;
 const span=q=>`Q${q.quarter} · M${q.first}–${q.last}`;
 const fresh=()=>({...FundingModel.defaults,cash:{},goods:{},delay:{}});
 let a=null,selected='M',v;
 const opts=(rows,value)=>rows.map(([k,label])=>`<option value="${k}" ${String(k)===String(value)?'selected':''}>${label}</option>`).join('');
 const select=(id,name,rows,val)=>`<label>${name}<select id="f26${id}">${opts(rows,val)}</select></label>`;
 const field=(id,name,max,step='.01')=>`<label>${name}<input type="number" id="f26${id}" min="0" max="${max}" step="${step}" required value="0" aria-describedby="f26error"></label>`;
 const runs=()=>Array.from({length:OperatingModel.maxRuns(a.days)+1},(_,i)=>[i,i||'0 · Idle']);
 const selector=()=>select('Package','Selected package',v.packs.map(p=>[p.id,p.id+' · '+p.name]),selected);
 function top(){
   return `<div class="f26settings">
    ${select('Cover','Cover depth',[[0,'No cover'],[12,'12 inches'],[36,'36 inches']],a.depth)}
    ${select('Labor','Labor plan',[[0,'All paid'],[1,'Student preparation']],a.student)}
    ${select('Length','Mission length',[[14,'14 days'],[30,'30 days'],[90,'90 days']],a.days)}
    ${select('Runs','Missions in year one',runs(),a.runs)}
    ${field('Pool','Flexible build cash · $',1e10)}
    <button type="button" id="f26reset" class="textlink">Reset plan</button></div>
    <div id="f26error" role="alert"></div><div id="f26summary"></div>`;
 }
 function summary(){
   const first=v.first,k=a.student?'withStudents':'paid';
   return `<section class="c24chart f26banner">
    <div><div class="c24cap">${v.key.S.wait||v.key.M.wait?'Study and trial':'First 90 days'} · Funding gap</div><h2>${usd(first.gap)}</h2>
      <div class="f26duo"><span>Feasibility <b>${usd(v.key.S[k])}</b></span><span>Fit trial <b>${usd(v.key.M[k])}</b></span></div>
      <p>${usd(first.expenses)} in planned work plus ${usd(first.hold)} held for uncertainty. ${usd(first.assigned)} in scenario cash applied.</p></div>
    <div><div class="c24cap">Delivery plan · ${v.handover} months to handover</div>
      ${[['Build including the trial',mil(v.build.need)],['First operating year',mil(v.key.Y.need)],['Scenario cash applied',mil(v.total.assigned)],['Remaining through year one',mil(v.total.gap)]].map(r=>kv(...r)).join('')}
    </div></section>
    <div class="f26context"><span>Verified Zucrow funding credited <b>$0</b>. Entries model possible support only. The preferred plot remains hypothetical, unconfirmed and unsecured.</span><button class="outline" type="button" id="f26export">${ico('Download',16)}Scenario CSV</button></div>`;
 }
 function timeline(){
   const end=v.key.Y.end,order=FUNDING26.packages.map(([id])=>v.key[id]).filter(Boolean);
   const ticks=Array.from({length:Math.floor((end-1)/12)+1},(_,i)=>`<span style="left:${100*i*12/end}%">Y${i+1}</span>`).join('');
   return `<div class="c24flex"><h2>Delivery schedule</h2><span class="f26time">M1 starts at study authorization</span></div>
   <div class="f26legend"><span>Controls handover</span><span>Parallel work</span><span>Operating year</span></div>
   <div class="f26scale"><b>Package</b><div>${ticks}</div><b>Months</b></div>
   ${order.map(p=>`<button type="button" class="f26bar" data-fid="${p.id}" aria-label="${p.name}, ${windowLabel(p)}, gap ${usd(p.gap)}" aria-pressed="${p.id===selected}"><span><i>${p.id}</i>${p.name}</span>
     <span class="f26rail" aria-hidden="true" style="background-size:${1200/end}% 100%"><span style="left:${100*p.start/end}%;width:${100*p.len/end}%;background:${p.id==='Y'?'#b0720f':p.critical?'#123b56':'#13877a'}"></span></span><b>${windowLabel(p)}</b></button>`).join('')}
    <p class="c24fine">Select any bar to check costs and dependencies. The critical work is ${v.critical.join(', ')}. Planning durations include lead times. Handover requires separate approvals and acceptance tests.</p>
    <p class="c24fine">${a.depth?'The covered plan includes the deck and upper array.':'The uncovered plan omits the deck and upper array and uses a larger battery bank.'} Month numbers are relative. No start date or contractor commitment is assumed.</p>`;
 }
 function editor(){
  return `<aside class="c24card f26edit"><div id="f26pick">${selector()}</div><div id="f26stats"></div>
   <div class="f26inputs">${field('Cash','Cash restricted to this package · $',1e10)}${field('Gift','Equipment contribution · $',1e10)}${field('Wait','Wait before start · months',24,1)}</div>
   <div id="f26detail"></div></aside>`;
 }
 function editInfo(p){
   el('f26stats').innerHTML=`<div class="c24cap">Package gap · ${windowLabel(p)}</div><h2>${usd(p.gap)}</h2>
    ${kv(p.id==='Y'?'Recurring expenses':'Direct work',usd(p.direct-p.saving*a.student))}
    ${kv(p.id==='Y'?'Annual provision':'Risk reserve',usd(p.hold+p.renewal))}
    ${kv('Equipment applied',usd(p.gift))}${kv('Cash applied',usd(p.assigned))}`;
   const extra=p.requestedCash-p.restricted+p.requestedGoods-p.gift;
   el('f26detail').innerHTML=`<p class="c24fine">${p.giftMax?'Equipment ceiling '+usd(p.giftMax)+'.':'No equipment credit for this scope.'} ${extra>.005?usd(extra)+' above the useful limit is excluded.':''} ${p.id==='Y'?'Annual support stays separate from build funding.':usd(p.flex)+' of flexible cash applied.'}</p>
   <div class="f26terms"><b>${p.owner}</b><p>${p.scope}</p><p><strong>Potential support</strong> · ${p.partner}</p>
   <p><strong>Timing</strong> · ${p.id==='P'?'Runs from the start of detailed design through acceptance.':`${p.before.length?'After '+p.before.join(', ')+'. ':'From kickoff. '}${p.wait?p.wait+' months of added wait. ':''}${p.lead?p.lead+' months of lead time included. ':''}${p.id==='Y'?'12-month cost period.':p.float===0?'A delay here moves handover.':p.float+' months of available delay.'}`}</p>
   <p><strong>Decision</strong> · ${p.gate}</p><p><strong>If funding stops</strong> · ${p.stop}</p><p class="c24fine">${p.tasks} · ${p.quotes.join(' / ')}</p></div>`;
 }
 function forecast(){
   const gap=v.peakGap;
   const chart=`<div class="f26cols" role="img" aria-label="Quarterly expenses and reserves. Highest total ${usd(v.peak.total)} in quarter ${v.peak.quarter}.">
     ${v.quarters.map(q=>`<span title="${span(q)} · ${usd(q.total)}"><i style="height:${100*(q.hold+q.renewal)/v.peak.total}%"></i><i style="height:${100*q.expenses/v.peak.total}%"></i><b>${q.quarter===1||q.quarter%4===0||q.quarter===v.peak.quarter?'Q'+q.quarter:''}</b></span>`).join('')}</div>`;
   return card('When the money is needed',`<p>Plan for the full package before it starts. Payments follow the work. The two views describe the same money.</p>
     <div class="f26peaks"><div><span>Largest unfunded release</span><b>${mil(gap.gap)}</b><small>${gap.gap>.005?span(gap):'Covered in scenario'}</small></div><div><span>Peak payments</span><b>${mil(v.peakCash.expenses)}</b><small>${span(v.peakCash)}</small></div><div><span>Peak with reserves</span><b>${mil(v.peak.total)}</b><small>${span(v.peak)}</small></div></div>
     <div class="f26legend f26money"><span>Payments</span><span>Risk and renewal set-asides</span></div>${chart}
     ${fold('quarter','Quarterly cash requirements',table('Quarterly budget',['Quarter','Approval target','Gap at start','Payments','Set aside','Total','Cumulative'],v.quarters.map(q=>[span(q),usd(q.release),usd(q.gap),usd(q.expenses),usd(q.hold+q.renewal),usd(q.total),usd(q.cumulative)])))}
     <p class="c24fine">For construction packages, allow 20% at start, distribute 70% across the work and retain 10% for completion. Studies, management, verification and operations are spread evenly. Hold construction risk at release and accrue renewals monthly. Delays move dates without adding inflation or standby charges.</p>`);
 }
 function tail(){
   const sorted=v.quotes.filter(q=>q.counted&&q.kind==='Direct').sort((x,y)=>y.amount-x.amount);
   const links=FUNDING26.references.map(([t,u,d])=>`<p>${outside(u,t)} · ${d}</p>`).join('');
   const summary=v.packs.map(p=>[p.id+' · '+p.name,windowLabel(p),usd(p.paid),usd(p.withStudents),usd(p.gift),usd(p.assigned),usd(p.gap)]);
   const qp=v.quotes.map(p=>[p.id+' · '+p.name,p.kind,'M'+p.by,p.ids,usd(p.amount),p.owner]);
   return forecast()+card('Funding by package',`<p>The totals include ${usd(v.base.paid)} for the paid construction plan, including its studies, plus ${usd(v.key.M.paid)} for the additional fit trial. The study hours come from the existing capital budget. The operating year uses the Stage 25 reference weather with two staffed seats during missions.</p>
     ${fold('costs','Paid and student labor by package',table('Package funding',['Scope','Months','All paid','Student help','Equipment','Cash applied','Gap'],summary)+`<p>Both labor columns show the same scope before gifts. The last three columns reflect your selected plan. Student contributions cover preparation with paid supervision. Qualified assignments stay paid.</p>`)}
     ${fold('rules','How support is credited',`<p>Each restricted contribution applies to one package. Equipment can offset only eligible Stage 24 purchases. Flexible build cash follows start order and then the package order in the source plan. It never pays for operations. Excess funding remains unassigned. When you remove the cover, any support entered for the upper array stays unused until you restore the cover. No award, existing project pledge, reusable asset or supplier agreement is assumed.</p>
       ${kv('Unassigned scenario cash',usd(v.unallocated))}${kv('Equipment above eligible ceilings',usd(v.rejected))}<p>Confirm dates, permitted costs, restrictions, custody, supplier terms and award documents before using the funding figures. Changes stay in this tab until reload. Use the CSV for a copy.</p>`)}
    <p class="c24fine">Compare the ${link('#costs','capital estimate')} and ${link('#costs/operating','annual budget')}. This plan reads their published assumptions independently of unsaved edits on those pages.</p>`)+
    card('Evidence and decisions',`<p>All 30 applicable requests remain open. The largest direct estimates are ${sorted.slice(0,3).map(q=>q.name.toLowerCase()+' ('+q.id+', '+mil(q.amount)+')').join(', ')}. Start pricing the shell and power packages during design.</p>
    ${fold('steps','First 90 days',FUNDING26.actions.map(([t,id,o,d])=>`<div class="f26step"><b>${t} · ${o}</b><p>${d} <small>${id}</small></p></div>`).join('')+`<p>Only the sheet and tape prices are carried forward from the preliminary trial. The new fit allowance uses current two-berth geometry. No pressure or load testing is included.</p>`)}
    ${fold('bids','Quote coverage and first release',table('Quote coverage',['Request','Treatment','First use','Packages','Estimate','Lead role'],qp)+`<p>Q01 and Q02 are included in professional lines. Q39 is a reserve and Q52 is the annual replacement provision. The first-use month marks the earliest package, not a quoted delivery date. Collect evidence before authorization.</p>`)}
    ${fold('limits','Scope, sources and limits',`<p>The full estimate excludes land purchase, major off-site service changes, unpriced remedial work, financing and escalation. SP-2, SP-6, SP-4, SP-1 and PM hours are split once. The two southern ramp conflicts and the shell, soil and panel load reviews require documented closure.</p>${links}`)}
     <p>${link('#site/zucrow','Existing Zucrow plan')} · ${link('#costs/requests','Quote register')} · ${link('#plan/queue','Review queue')}</p>`);
 }
 function csv(){
   const output=[['ASTRO-USA F26',FUNDING26.date,'Planning only · USD'],['Cover in',a.depth],['Labor',a.student?'Student preparation':'Paid'],['Operating year runs',a.runs],['Days per run',a.days],['Flexible build cash',a.flex],['Unallocated cash',v.unallocated],['Equipment outside ceiling',v.rejected],['Baseline verified support',0],['Remaining gap',v.total.gap],['Handover month',v.handover],[]];
   for(const [label,group]of [['Packages',v.packs.map(({before,quotes,start,...p})=>({id:p.id,name:p.name,firstMonth:start+1,predecessors:before.join(' '),requests:quotes.join(' '),...p}))],['Monthly plan',v.months],['Quarterly plan',v.quarters],['Quote coverage',v.quotes],['Item basis',v.lines]]){
      output.push([label],Object.keys(group[0]),...group.map(r=>Object.keys(group[0]).map(key=>r[key])),[]);
   }
   const data=output.map(row=>row.map(x=>'"'+String(typeof x==='number'?+x.toFixed(8):x??'').replaceAll('"','""')+'"').join(',')).join('\r\n');
   const a1=document.createElement('a');
   a1.href=URL.createObjectURL(new Blob(['\uFEFF',data],{type:'text/csv;charset=utf-8'}));
   a1.download='ASTRO-USA_F26_'+a.depth+'in_'+(a.student?'student':'paid')+'.csv';a1.click();setTimeout(()=>URL.revokeObjectURL(a1.href),3000);
 }
 function show(){
    a=a||fresh();v=FundingModel.run(a);
    main.innerHTML=`<div class="sheet c24 f26">${toolbar('Funding and delivery','Six-person Zucrow proposal · Planning estimates in USD',outside(base+'ASTRO-USA_Funding26.pdf','Funding brief','outline')+download(base+'Stage26-Review.zip','Review files','primary'),'ASTRO-USA · Stage 26')}${Capital24.tabs('funding')}
    <form id="f26form">${top()}<div class="f26grid"><section id="f26chart" class="c24card"></section>${editor()}</div></form>
    <div id="f26live" class="op25sr" role="status"></div><div id="f26more"></div>
    <p class="c24foot">January 1, 2027 · F26 uses the existing Zucrow layout only. Proposed sponsors and lead roles are unconfirmed. Funding alone cannot authorize construction or occupancy.</p></div>`;
    const get=k=>el('f26'+k),form=get('form');
    form.onsubmit=e=>e.preventDefault();
    function pull(){
       const p=v.key[selected];
       get('Package').value=selected;
       get('Cash').value=p.requestedCash;
       get('Gift').value=p.requestedGoods;get('Gift').disabled=!p.giftMax;
       get('Wait').value=p.wait;get('Wait').disabled=p.id==='P';
       editInfo(p);
       for(const b of main.querySelectorAll('[data-fid]'))b.setAttribute('aria-pressed',String(b.dataset.fid===selected));
    }
    function redraw(reload){
       v=FundingModel.run(a);
       if(!v.key[selected])selected='M';
       const expanded=[...main.querySelectorAll('#f26more details[open]')].map(x=>x.id);
       get('summary').innerHTML=summary();get('chart').innerHTML=timeline();
       get('more').innerHTML=tail();get('export').onclick=csv;
       for(const id of expanded)el(id).open=true;
       if(reload){
          get('Package').innerHTML=opts(v.packs.map(p=>[p.id,p.id+' · '+p.name]),selected);
          pull();
       }else editInfo(v.key[selected]);
       get('live').textContent='Handover in month '+v.handover+'. First study and trial gap '+usd(v.first.gap)+'. Remaining funding '+usd(v.total.gap);
       for(const b of main.querySelectorAll('[data-fid]'))b.onclick=()=>{
          selected=b.dataset.fid;pull();
          if(window.matchMedia('(max-width:950px)').matches)get('Package').scrollIntoView({block:'center'});
       };
    }
    function valid(){
       const bad=[...form.querySelectorAll('input')].find(x=>!x.disabled&&(!x.validity.valid||!Number.isFinite(x.valueAsNumber)));
       get('error').textContent=bad?`${bad.parentElement.firstChild.textContent} requires a value from 0 to ${bad.max} in ${bad.step==='1'?'whole months':'dollars and cents'}. Showing the last valid plan.`:'';
       for(const node of form.querySelectorAll('select,[data-fid],#f26export'))node.disabled=!!bad;
       return !bad;
    }
    form.oninput=e=>{
       const t=e.target;
       if(!valid())return;
       if(t===get('Package')){selected=t.value;pull();return}
       a.cash[selected]=+get('Cash').value;a.goods[selected]=+get('Gift').value;a.delay[selected]=+get('Wait').value;
       a.depth=+get('Cover').value;a.student=+get('Labor').value;a.days=+get('Length').value;a.flex=+get('Pool').value;
       a.runs=Math.min(+get('Runs').value,OperatingModel.maxRuns(a.days));
       if(t===get('Length'))get('Runs').innerHTML=opts(runs(),a.runs);
       redraw(t.tagName==='SELECT');
    };
    get('reset').onclick=()=>{a=fresh();selected='M';show();el('f26reset').focus({preventScroll:true})};
    get('Pool').value=a.flex;
    redraw(true);
 }
 return {show};
})();
