'use strict';
const Capital24=(()=>{
 const path='primary-habitat/capital/',report=path+'ASTRO-USA_Capital24.pdf';
 const pages={'':'Capital budget',operating:'Operating budget',funding:'Funding plan',cover:'Cover options',ledger:'Cost details',basis:'Assumptions',requests:'Quote requests'};
 const captions={metal:'Delivered plate · $/kg',shop:'Fabrication · h/t',cell:'Battery · $/kWh',pcs:'Converters · $/kW',ground:'Ground PV · $/W',upper:'Upper PV · $/W',deck12:'12 in deck · $/m²',deck36:'36 in deck · $/m²',soil:'Placed soil · $/m³',prep:'Preparation · $/h',trade:'Qualified trade · $/h',pro:'Professional · $/h',share:'Eligible hours donated · %',supervise:'Oversight hours per 100 h',gift:'Equipment gift · $',escalation:'Price uplift · %',risk:'Reserve scale · %',kwh:'Energy value · $/kWh'};
 const f=(x,n=1)=>x.toLocaleString('en-US',{maximumFractionDigits:n}),mil=(x,n=2)=>'$'+(x/1e6).toFixed(n)+'M',usd=x=>Math.abs(x)>=1e6?mil(x):money(x);
 const label=d=>d?d+' in':'No cover',diff=x=>(x>0?'+':x<0?'−':'')+usd(Math.abs(x)),link=(p,s)=>`<a class="textlink" href="${p}">${s}</a>`;
 const tabs=part=>`<nav class="c24nav" aria-label="Cost sections">${Object.entries(pages).map(([k,n])=>`<a href="#costs${k?'/'+k:''}" ${part===k?'aria-current="page"':''}>${n}</a>`).join('')}</nav>`;
 let inputs=null,depth=12,current=[],workFilter='',pagination=0;
 const table=(heads,rows,legend='')=>`<div class="c24scroll" tabindex="0" role="region" aria-label="${esc(legend||heads[0])}"><table><thead><tr>${heads.map(s=>`<th scope="col">${s}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map((s,i)=>i?`<td>${s}</td>`:`<th scope="row">${s}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const panel=(name,body)=>`<section class="c24card"><h2>${name}</h2>${body}</section>`;
 const kv=(key,value)=>`<div class="c24line"><span>${key}</span><strong>${value}</strong></div>`;
 const heading=(k)=>`<div class="c24cap">${k}</div>`;
 const disclosure=(name,content,opened=false)=>`<details class="c24fold" ${opened?'open':''}><summary><b>${name}</b>${ico('ChevronDown',18)}</summary><div>${content}</div></details>`;
 const options=()=>`<div class="c24pick" role="group" aria-label="Cover depth">${[0,12,36].map(d=>`<button data-depth="${d}" aria-pressed="${d===depth}">${label(d)}</button>`).join('')}</div>`;
 function fields(keys){
    return `<div class="c24fields">${keys.map(k=>{
      const [min,max]=CapitalModel.limits[k];
      return `<label>${captions[k]}<input type="number" name="${k}" min="${min}" max="${max}" step="any" required value="${inputs[k]}" aria-describedby="c24error"></label>`;
    }).join('')}</div>`;
 }
 function ratePanel(part){
    const labor=['share','gift','prep','supervise','trade','pro'],power=['cell','pcs','ground','upper','deck12','deck36','soil','kwh'],shell=['metal','shop','risk','escalation'];
    return `<form id="c24form" class="c24card c24adjust"><div class="c24flex"><h2>Test assumptions</h2><button class="textlink" type="button" id="c24reset">Reset</button></div><p id="c24state"></p>
      ${disclosure('Labor and gifts',fields(labor)+'<p>Only loose equipment and selected stock qualify for a gift. Use a documented value. The same credit applies to both cases.</p>',part==='')}
      ${disclosure('Power and cover',fields(power)+'<p>Deck rates include independent framing and supports. The electricity rate affects only annual comparisons.</p>',part==='cover')}
      ${disclosure('Shell and risk',fields(shell)+'<p>100% uses the full reserve schedule. A zero scale removes it. Price uplift applies once after reserve.</p>')}
      <div id="c24error" role="alert"></div><button type="button" class="outline" id="c24snapshot">${ico('Download',16)}Save scenario</button>
      </form>`;
 }
 function compare(rows,v){
   const max=Math.max(...rows.map(a=>a.gross));
   const parts=[['Shell & access','#ffca5d',s=>['Pressure shell','Passages & doors','Foundations & finishes'].reduce((t,k)=>t+s.groups[k].direct,0)],['Power','#68d3c4',s=>s.power],['Cover works','#baabf4',s=>s.works],['Other direct','#92b5d6',s=>s.direct-parts[0][2](s)-s.works-s.power],['Risk & uplift','#52697e',s=>s.reserve+s.uplift]];
   const best=rows.reduce((a,b)=>a.paid<b.paid?a:b);
   return `<section class="c24chart">
     <div class="c24flex">${heading('Construction and equipment · USD')}<span>Before gifts</span></div>
     <h2>Capital by cover depth</h2>
     <p class="subtotal30">Purchases alone come to <b>${mil(v.purchases)}</b> for ${label(v.depth).toLowerCase()}. This excludes separately priced labor and reserves. Vendor labor bundled into packages stays in the purchase price.</p><div class="c24bars">${rows.map(s=>`<button type="button" data-depth="${s.depth}" aria-pressed="${v.depth===s.depth}" aria-label="Select ${label(s.depth)}, gross ${money(s.gross)}"><span>${label(s.depth)}</span><span class="c24track">${parts.map(([name,color,get])=>`<i title="${name} · ${money(get(s))}" style="background:${color};width:${100*get(s)/max}%"></i>`).join('')}</span><b>${mil(s.gross)}</b></button>`).join('')}</div>
     <div class="c24legend">${parts.map(([name,color])=>`<span><i style="background:${color}"></i>${name}</span>`).join('')}</div>
     <p><strong>${label(best.depth)}</strong> has the lowest paid cash requirement at these rates. ${best.depth===0?'The larger battery bank costs less than adding the cover and upper field in this scenario.':'With the upper array, modeled storage falls from 165.5 MWh to '+f(best.energy/1000,2)+' MWh in that configuration.'}</p></section>`;
 }
 function summary(rows,v){
   const stronger=v.saved>=0;
   return `<div class="c24card"><div class="c24flex"><h2>Cash required</h2>${options()}</div>
   <div class="c24money"><div><span>All labor paid</span><b>${mil(v.paid)}</b></div><div><span>With students</span><b>${mil(v.student)}</b></div><div><span>${stronger?'Net savings':'Added cost'}</span><b>${money(Math.abs(v.saved))}</b></div></div>
   <p>${f(v.donatedH)} donated hours replace ${money(v.credit)} of preparation work. Additional paid oversight costs ${money(v.mentor)}. ${v.gift?'Both cases include a '+money(v.gift)+' equipment credit.':'No equipment donations are assumed.'} ${inputs.gift>v.eligible?'Gift capped at eligible purchases.':''}</p></div>`;
 }
 function overview(rows,v){
  const work=Object.entries(v.groups).sort((a,b)=>b[1].direct-a[1].direct);
  return compare(rows,v)+summary(rows,v)+panel('Where the money goes',`<p>${label(v.depth)} · Select a work package to inspect its quantities, rates and quote requests.</p>${table(['Work package','Purchases¹','Paid hours²','Direct','Reserve'],work.map(([k,g])=>[`<a class="textlink" href="#costs/ledger/${encodeURIComponent(k)}">${esc(k)}</a>`,usd(g.purchases),f(g.proH+g.tradeH+g.prepH,0),usd(g.direct),usd(g.reserve)]).concat([['<b>All packages</b>',usd(v.purchases),f(v.tradeH+v.proH+v.prepH,0),usd(v.direct),usd(v.reserve)]]))}
  <p class="c24fine">¹ Includes ${mil(v.vendor)} in installed packages. Vendor installation stays inside those prices. ² Shown hours cover separately estimated work in the paid case. Totals use unrounded values.</p>`);
 }
 function cashTable(rows,v){
   return panel('Paid and donated work',`<p>${label(v.depth)} · Cash after eligible equipment gifts. The reserve stays intact in both labor cases.</p>${table(['Cost element','Paid build','Student support'],[
     ['Equipment, stock and packages',money(v.purchases),money(v.purchases)],
     ['Qualified trades · '+f(v.tradeH,0)+' h',money(v.tradeCost),money(v.tradeCost)],
     ['Design and professional review · '+f(v.proH,0)+' h',money(v.proCost),money(v.proCost)],
     ['Paid preparation',money(v.prepCost),money(v.prepCost-v.credit)],['Extra supervision',money(0),money(v.mentor)],
     ['Risk reserve',money(v.reserve),money(v.reserve)],['Price uplift',money(v.uplift),money(v.uplift)],['Equipment credit',money(-v.gift),money(-v.gift)],
     ['<b>Cash required</b>',money(v.paid),money(v.student)]])}
     <p>Student tasks include dry rack preparation, labels, inventory, documentation and loose furnishings. Qualified staff retain all pressure work, rigging, electrical and wet connections, controls, tests and sign-off. No volunteer hours or gifts have been committed.</p>`)+
     panel('All three configurations',table(['Cover depth','Direct build','Paid cash','Student cash','Net savings'],rows.map(r=>[label(r.depth),mil(r.direct),mil(r.paid),mil(r.student),money(r.saved)]))+
     `<p>One-time build through commissioning with initial stores. Explore ${link('#costs/operating','annual expenses and mission consumables')} in Stage 25. See ${link('#costs/basis','pricing sources and exclusions')}.</p>`);
 }
 function cover(rows,v){
    const mat=(name,entries)=>panel(name,table(['Measure','No cover','12 in','36 in'],entries.map(([h,fn])=>[h,...rows.map(fn)])));
    const direct=k=>s=>usd(s.groups[k]?.direct||0),g=rows[0],s=rows[1],point=CapitalModel.crossing(CAPITAL24,inputs,0,1);
    return compare(rows,v)+summary(rows,v)+
     mat('Cover construction and inspection',[
       ['Flat cap volume · m³',x=>f(x.prism,0)],['Soil with edge allowance · m³',x=>f(x.soil,0)],['Wet top load · MN',x=>x.wet?f(x.wet/1000,2):'No deck'],
       ['Supply and placement',direct('Earthwork')],['Drainage and membrane',direct('Drainage')],['Support deck and retention',direct('Deck & retention')],['Monitoring',direct('Cover monitoring')],['<b>Direct cover works</b>',x=>usd(x.works)],['First survey and inspection',direct('First inspection')]])+
     panel('What the cover price assumes',`<p>Use an independent deck over the full 10,603 m² plateau. The flat prism uses 0.3048 or 0.9144 m depth. The trial estimate adds 25% for edge grading. The underside stays clear. Direct burial and full void filling require a separate takeoff.</p><p>The wet load comes from the ${link('#habitat/structure','P11 screening study')}. Deck, supports, groundwater, drainage, settlement and routes to grade need engineering. The earlier thermal simulations do not resolve the proposed bridge gap.</p>`)+
     mat('Solar and battery packages',[
       ['440 W panels',x=>f(x.panels,0)],['Array · MW DC',x=>f(x.panels*.00044,3)],['Storage · MWh',x=>f(x.energy/1000,2)],['Combined converters · kW',x=>f(x.pcsKW,0)],['Ground PV and brushes',direct('Ground solar')],['Upper PV and brushes',direct('Upper solar')],['Battery package and site extras',direct('Storage')],['<b>Direct power packages</b>',x=>usd(x.power)]])+
     panel('What changes the ranking',`<p>Moving from no cover to 12 inches changes the direct storage cost by <b>${diff(s.groups.Storage.direct-g.groups.Storage.direct)}</b>. The upper field adds ${usd(s.groups['Upper solar'].direct)} and the cover adds ${usd(s.works)} before initial inspection and reserve.</p><p>${point>0?'The two paid cases break even near <b>'+money(point)+'/kWh</b> with the other inputs fixed. Higher storage prices favor the 12-inch case.':'At these rates the 12-inch case costs less for all positive storage rates.'} This comparison couples cover and power layout. It cannot isolate the economic value of insulation.</p><p>The ${link('#habitat/battery','storage model')} uses a working bank, two protected trains and a transition bank. Long discharge durations exceed the benchmark range. Confirm vendor sizing and campus backup before budgeting.</p>`);
 }
 function annual(rows){
   return panel('Annual thermal and inspection effects',`<p>Operating sensitivity only. Positive numbers indicate additional cost relative to no cover. These amounts are excluded from capital.</p>${table(['Annual measure','No cover','12 in','36 in'],[
     ['Heat delivered · MWh thermal',...rows.map(x=>f(x.heat))],['Heating avoided · MWh thermal',...rows.map(x=>f(rows[0].heat-x.heat))],
     ['Cooling duty · MWh thermal',...rows.map(x=>f(x.cool))],['HVAC electricity · MWh',...rows.map(x=>f(x.hvac))],
     ['Electricity value change',...rows.map(x=>diff(x.hvacDelta*1000*inputs.kwh))],['Inspection hours',...rows.map(x=>f(x.annualH))],
     ['Annual inspection allowance',...rows.map(x=>money(x.annualInspection))],['<b>Combined change</b>',...rows.map(x=>diff(x.annualDelta))]])}
     <p>Cover reduces winter heating and traps more internal heat. The earlier ${link('#habitat/thermal','ZR7 Earth model')} predicts more annual HVAC electricity. The value above assumes $${f(inputs.kwh,4)}/kWh and ${money(inputs.pro)}/h. Actual bills depend on solar timing and campus rates.</p>`);
 }
 function linkSource(key){
    const [title,url]=CAPITAL24.sources[key];return url?outside(url,esc(title)):esc(title);
 }
 function basis(){
    const keys=['AL','PV','B18','LAB','KWH','W12','C','S','M23','P11','PL','T15','PWR','PCS','LOAD','A'];
    return panel('Estimate boundaries',`<p>Prepared December 31, 2026 for the six-person ZR7 M23 Earth analog. Zucrow is a preferred hypothetical plot. It has not been confirmed or secured. There are no committed donations or supplier bids in the model.</p>
     <p>Costs include the P11 trial shell, 82 rooms, three wings of 22 farm bays, air and water equipment, the separate ground building, field systems, solar, storage, site work, first stores and commissioning. The simulation does not certify pressure performance or occupancy.</p>
     <p>Excluded costs include land acquisition, major off-site service upgrades, remediation, borrowing, tax adjustments, operating staff, replacement cycles and launch. The dedicated 24-hour watch battery and full crop-loss menu remain alternatives. Source-year dollars are mixed. No inflation normalization or subsidy is assumed.</p>`)+
     panel('How to read a total',`<p>Quantity × unit price plus paid trade, professional and preparation time gives direct cost. The model adds 20% for benchmark-based lines, 35% for custom work and 50% for provisional scopes. These rates reflect judgment. They carry no statistical confidence level. Set the reserve scale to 0% to see the direct build alone with zero uplift.</p>
       <p>Price uplift applies to direct cost and its reserve. Equipment credit cannot exceed eligible hardware at base rates. The student case deducts preparation value, retains the same reserve and adds paid supervision. Donated and paid preparation use equal productivity as a test assumption.</p>
       <p>All 443 M23 rows are mapped. Of the 31 open scopes, the PV inverter scope sits inside installed PV. The others have explicit allowances. All 30 Zucrow ${link('#costs/requests','quote requests')} remain unpriced. Q22–Q38 cover freestanding packages and Q39 carries risk and uplift. See the ${link('#habitat/materials','source bill')}.</p>`)+
     panel('Price and quantity references',keys.map(k=>`<div class="c24src">${linkSource(k)}<p>${esc(CAPITAL24.sources[k][2])}</p></div>`).join(''))+
     panel('Priority quotes',`<p>Start with Q25. Request formed stock prices and fabrication hours for 3,106 t of net shell, ring and closure mass. Quote the 975.5 m of gallery and door assemblies separately. Ask Q32 suppliers to price all four battery banks, converters and installed PV for each depth.</p>
     <p>Request the deck, retained edges, waterproofing and drainage together under Q24. Confirm foundations, route clearance for heavy deliveries, and utility terms. Review all 14 exit discharges and independent generator water access before fixing the design.</p>`);
 }
 function file(name,content,type){
    const url=URL.createObjectURL(new Blob([content],{type})),a=document.createElement('a');
    a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),20000);
 }
 function downloadLines(v){
    const columns=['id','bom','quote','group','name','scope','n','unit','rate','purchases','tradeH','tradeCost','proH','proCost','prepH','prepCost','direct','risk','reserve','uplift','gross','eligible','donatedH','credit','mentorH','mentor','saved','source','note'];
    const cell=x=>typeof x==='number'?String(Math.round(x*1e8)/1e8):'"'+String(x).replaceAll('"','""')+'"';
    file('C24-'+v.depth+'in-lines.csv','\ufeff'+[columns,...v.lines.map(r=>columns.map(k=>r[k]))].map(row=>row.map(cell).join(',')).join('\r\n')+'\r\n','text/csv;charset=utf-8');
 }
 function register(initial){
    const optionsList=unique(CAPITAL24.ledger.map(r=>r.group)).sort();
    workFilter=optionsList.includes(initial)?initial:'';
    return `<section class="c24card"><div class="c24flex"><h2>Materials and costs</h2>${options()}<button type="button" id="c24lines" class="outline">${ico('Download',17)}All active lines · CSV</button></div>
      <p>Search all 443 original bill lines. Expand a row to check how it was priced. Export includes every active extension at the current depth, before project-wide equipment gifts.</p>
      <div class="c24filters">${search('Search by item, ID or quote') }${select('c24group',optionsList,'All packages') }${select('c24status',['Priced here','Open scope','Already included','Inactive at depth','Reference only','Stage 25 operating supply','Alternative excluded'],'All dispositions')}</div>
      <div id="c24items"></div></section><section id="c24cross" class="c24card"></section>`;
 }
 function inventory(v){
   const filter=el('filter').value,group=el('c24group').value,status=el('c24status').value;
   const byId=new Map(v.lines.map(r=>[r.id,r]));
   const all=CAPITAL24.audit.map(a=>{
     const active=a.rows.map(k=>byId.get(k)).filter(Boolean);
     const other=a.treatment.startsWith('Included');
     const state=!CapitalModel.applies(a.scope,v.depth)&&a.basis!=='Reference'&&!a.id.startsWith('90-')?'Inactive at depth':active.length?'Priced here':other?'Already included':a.treatment;
     const related=CAPITAL24.ledger.filter(x=>x.bom===a.id||other&&a.treatment.split(/[\s/]+/).includes(x.id));
     return {a,active,state,related};
   }).filter(({a,related,state})=>matches([a.id,a.item,a.category,a.note,...related.flatMap(r=>[r.quote,r.group,r.id,r.name])],filter)&&(!group||related.some(r=>r.group===group))&&(!status||(status==='Open scope'?a.basis==='Open':state===status)));
   const end=Math.ceil(all.length/20);pagination=Math.min(Math.max(0,end-1),pagination);
   const chunk=all.slice(pagination*20,pagination*20+20);
   const pager=`<div class="c24flex c24pager"><b>${all.length?pagination*20+1:0}–${pagination*20+chunk.length} of ${all.length} lines</b><div><button class="outline" id="c24prev" ${!pagination?'disabled':''}>Previous</button><button class="outline" id="c24next" ${pagination+1>=end?'disabled':''}>Next</button></div></div>`;
   el('c24items').innerHTML=pager+chunk.map(({a,active,state})=>`<details class="c24fold"><summary><span class="mono">${esc(a.id)}</span><b>${esc(a.item)}<small>${a.basis==='Open'?'Open scope · ':''}${state} · ${esc(a.category)}</small></b><strong>${active.length?money(active.reduce((s,x)=>x.direct+s,0)):'—'}</strong>${ico('ChevronDown',16)}</summary><div>
     <p><b>M23</b> · ${a.total?f(+a.total,5)+' '+esc(a.unit):'Quantity open'} · ${esc(a.schedule)} · ${esc(a.treatment)}</p><p>${esc(a.note)}</p>
     ${active.map(r=>`<div class="c24calc">${heading(r.quote+' · '+esc(r.group))}<h3>${esc(r.name)}</h3>
       ${kv(f(r.n,5)+' '+esc(r.unit)+' × $'+f(r.rate,4)+(r.bundle?' installed':''),money(r.purchases))}
       ${kv('Trade · '+f(r.tradeH,2)+' h',money(r.tradeCost))}${kv('Professional · '+f(r.proH,2)+' h',money(r.proCost))}
       ${kv('Preparation · '+f(r.prepH,2)+' h',money(r.prepCost))}${kv('Direct',money(r.direct))}
       ${kv('Risk reserve · '+r.risk,money(r.reserve))}${kv('Price uplift',money(r.uplift))}${kv('Paid before gifts',money(r.gross))}
       ${kv('Student case before gifts',money(r.gross-r.saved))}${r.eligible?kv('Gift ceiling',money(r.eligible)):''}
       <p>${esc(r.note)} ${linkSource(r.source)}</p></div>`).join('')}</div></details>`).join('')+(all.length?'':`<p>No matches. Try a different item or clear the filters.</p>`);
   el('c24prev').onclick=()=>{pagination--;inventory(v)};
   el('c24next').onclick=()=>{pagination++;inventory(v)};
   el('c24cross').innerHTML=`<h2>Freestanding quote requests</h2><p>Direct estimates for ${label(v.depth).toLowerCase()}. Q39 collects risk and uplift once. These are allowances pending supplier response.</p>`+table(['Request','Scope','Paid','Student support'],ASTRO.quotes.filter(r=>r[0]>='Q22'&&r[0]<='Q39').map(r=>{
      const t=v.quotes[r[0]],cost=t?.direct??(r[0]==='Q39'?v.reserve+v.uplift:0);
      return [r[0],esc(r[3]),money(cost),money(cost-(t?.saved||0))];
    }).concat([['Credit','Equipment',money(-v.gift),money(-v.gift)],['Total','Cash required',money(v.paid),money(v.student)]]));
 }
 function show(part){
   const D=CAPITAL24;
   if(!inputs)inputs={...D.defaults};
   const ledger=part==='ledger',sources=part==='basis',coverPage=part==='cover';
   let initial='';try{initial=decodeURIComponent(location.hash.split('/')[2]||'')}catch{}
   pagination=0;
   main.innerHTML=`<div class="sheet c24">${toolbar(pages[part], 'Six-person Earth analog at the proposed Zucrow site. Planning estimates only.',outside(report,'Base report','outline')+download(path+'Stage24-Review.zip','Review files','primary'),'ASTRO-USA · Stage 24')}${tabs(part)}
      ${sources?basis():ledger?register(initial):`<div class="c24grid"><div id="c24body"></div>${ratePanel(part)}</div><div id="c24tail"></div>`}
      <p class="c24foot">ZR7 M23 · December 31, 2026 · Zucrow remains a hypothetical preferred plot. No site commitment or construction approval. ${link('#plan/queue','Review queue')}</p></div>`;
   if(sources)return;
   function draw(){
     current=CapitalModel.run(D,inputs);
     const v=current.find(c=>c.depth===depth);
     if(ledger)inventory(v);
     else{
       el('c24body').innerHTML=coverPage?cover(current,v):overview(current,v);
       el('c24tail').innerHTML=coverPage?annual(current):cashTable(current,v);
       el('c24state').textContent=(Object.keys(inputs).some(k=>inputs[k]!==D.defaults[k])?'Edited scenario':'Base assumptions')+' · Changes stay in this tab until reload.';
     }
     for(const b of main.querySelectorAll('[data-depth]')){
       b.setAttribute('aria-pressed',String(+b.dataset.depth===depth));
       b.onclick=()=>{const type=b.closest('.c24bars')?'.c24bars':'.c24pick';depth=+b.dataset.depth;pagination=0;draw();main.querySelector(type+' [aria-pressed=true]')?.focus({preventScroll:true})};
     }
   }
   if(ledger){
      el('c24group').value=workFilter;
      for(const id of ['filter','c24group','c24status'])el(id).oninput=()=>{pagination=0;inventory(current.find(r=>r.depth===depth))};
      el('c24lines').onclick=()=>downloadLines(current.find(r=>r.depth===depth));
   }else{
      const form=el('c24form');
      form.onsubmit=e=>e.preventDefault();
      form.oninput=()=>{
        const invalid=[...form.querySelectorAll('input')].find(n=>!n.validity.valid||!Number.isFinite(n.valueAsNumber));
        el('c24error').textContent=invalid?captions[invalid.name]+' must be between '+invalid.min+' and '+invalid.max+'. Showing the last valid result.':'';
        el('c24snapshot').disabled=!!invalid;
        if(invalid)return;
        inputs=Object.fromEntries([...form.querySelectorAll('input')].map(x=>[x.name,x.valueAsNumber]));
        draw();
      };
      el('c24reset').onclick=()=>{for(const x of form.querySelectorAll('input'))x.value=D.defaults[x.name];form.oninput()};
      el('c24snapshot').onclick=()=>file('C24-scenario.json',JSON.stringify({date:D.asof,inputs,reserves:D.reserves,results:current},null,2),'application/json');
   }
   draw();
 }
 return {show,tabs};
})();
