'use strict';
const Review15=(()=>{
 const G=GALLEY15,T=THERMAL15,H='primary-habitat/thermal/',K='primary-habitat/galley/';
 const book=()=>outside(K+'ASTRO-USA_Crew_Cookbook.pdf','Cookbook PDF','outline')+download(K+'Galley-worksheets.zip','Kitchen worksheets');
 const report=()=>outside(H+'ASTRO-USA_Thermal15.pdf','Thermal report','outline')+download(H+'Stage15-Review.zip','Review package');
 const menu=(id,label,pairs,val)=>`<label class="zselect">${label}<select id="${id}">${pairs.map(([k,v])=>`<option value="${k}" ${k==val?'selected':''}>${v}</option>`).join('')}</select></label>`;
 const tbl=(labels,rows)=>`<div class="r15scroll"><table><thead><tr>${labels.map(l=>`<th scope="col">${l}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr><th scope="row">${row[0]}</th>${row.slice(1).map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const refList=rows=>`<details><summary>Sources and reading</summary><ul>${rows.map(([n,t,l])=>`<li>${outside(l,n+' · '+t)}</li>`).join('')}</ul></details>`;
 const csv=(files,regex)=>files.filter(([p])=>regex.test(p)).map(([p])=>download(p,p.split('/').pop().replaceAll('-',' ').replace('.csv',''))).join(' ');
 function library(a){
   return `<section class="paper zafter"><h2>Stage 15 · Thermal loads and crew meals</h2>
    <p>Compare two layouts at three destinations and three cover depths. Open any case to download the hourly loads and weather. The review package includes both PDFs, the methods and summary worksheets.</p>
    <div class="zlinks">${a('#habitat/cookbook','Crew cookbook')}${a('#habitat/thermal','Heating and cooling')}${book()}${report()}</div>
    <div class="zfilegrid"><div><h3>Galley</h3>${csv(GALLEY_FILES,/csv$/)}</div><div><h3>Thermal study</h3>${csv(THERMAL_FILES,/(Thermal-|Stage16|Sensitivities|Faults|Seasons|Zone-|Radiator|Purdue-weather).*csv$/)}</div><div><h3>Inputs and checks</h3>${csv(THERMAL_FILES,/(Envelope|Internal|Protected|Purdue-normals|Column|Convergence).*csv$/)}</div></div></section>`;
 }
 function cookbook({frame,metrics,fmt,a},day,slot){
   let d=/^[1-7]$/.test(day)?+day:1,s=Math.max(0,G.slots.findIndex(x=>x.toLowerCase()===slot));
   frame('Crew cookbook','cookbook',`<div class="r15">
    <section class="r15choose">
      ${menu('g15day','Seven-day rotation',G.daily.map(([i])=>[i,'Day '+i]),d)}
      <div class="r15meals" id="g15meals" role="group" aria-label="Meals"></div>
    </section>
    <div class="zgrid">
     <article class="zpanel" id="g15method" aria-live="polite"></article>
     <aside class="zpanel">
       <div id="g15ingredients"></div>
       <div class="r15box"><h3>Divide the cooked soybeans</h3><p>Enter the full drained weight after cooking 612 g dry. For tomorrow’s batch, start the refrigerated soak at 05:00 and begin cooking at 13:00.</p>
        <label class="zselect">Drained batch in grams<input type="number" id="g15yield" min="1" step="1" inputmode="numeric" placeholder="Example 1500"></label>
        <div id="g15split" aria-live="polite"></div>
       </div>
     </aside>
    </div>
    <section class="paper zafter"><div class="zey">Galley handbook</div><h2>Before you start</h2><p>${G.caution}</p>
      <div class="r15prep">${G.guides.map(([n,t],i)=>`<details ${i===1?'open':''}><summary>${n}</summary><p>${t}</p></details>`).join('')}</div></section>
    <div class="zgrid"><section class="zpanel"><div class="zey">P07   /   66 bays</div><h2>Pull list for six</h2>
      ${tbl(['Edible crop','Daily g','Week kg','Yield kg','Spare kg'],G.stock.map(v=>[v[0],fmt(v[1],0),...v.slice(2,5).map(n=>fmt(n,3))]))}
      <p>Each day uses all seven crops. Quantities vary by meal. The weekly yield is a farm average. Keep starter and outage stock available between harvests. The smallest weekly surplus is about 260 g of peanuts.</p>
      <div class="zlinks">${a('#habitat/food','Crop plan')}${a('#habitat/water','Water budget')}${a('#habitat/thermal','Galley heat')}${a('#habitat/electrical','Electrical demand')}${download(K+'Weekly-pull.csv','Pantry CSV')}</div></section>
     <section class="zpanel"><div id="g15dayinfo"></div><p>Includes soaking and cooking. Add drinking water, washing, extra simmer water and other losses separately. Cooking times and electricity are planning estimates that need kitchen trials.</p></section>
    </div>
    <section class="paper zafter"><h2>Print and plan</h2><p>The 36-page PDF includes the full rotation, one recipe per page, a preparation guide, nutrition estimates and a blank galley log.</p><div class="zlinks">${book()}${download(K+'Per-serving.csv','Nutrition CSV')}</div>${refList(G.refs)}</section>
   </div>`,book());
   const today=()=>G.meals.slice(4*(d-1),4*d);
   function split(){
     const weight=el('g15yield').valueAsNumber,portions=today().filter(m=>m.g[1]>0);
     let sum=0,assigned=0;
     el('g15split').innerHTML=metrics(portions.map(m=>{
       sum+=m.g[1];const cumulative=Math.round(weight*sum/102),qty=cumulative-assigned;assigned=cumulative;
       return [m.slot,Number.isSafeInteger(weight)&&weight>0?fmt(qty,0)+' g cooked':fmt(m.g[1]*100/102,1)+'% of batch'];
     }));
   }
   function show(){
     const m=today()[s],v=G.daily[d-1];
     el('g15meals').innerHTML=today().map((b,i)=>`<button type="button" aria-pressed="${s===i}" data-meal="${i}"><small>${b.slot}</small>${b.name}</button>`).join('');
     el('g15meals').querySelectorAll('button').forEach(b=>b.onclick=()=>{s=+b.dataset.meal;show();el('g15meals').querySelectorAll('button')[s].focus({preventScroll:true})});
     el('g15method').innerHTML=`<div class="zey">Day ${d}   /   ${m.slot}   /   6 servings</div><h2>${m.name}</h2><p>${m.cue}</p>
     <div class="r15pills"><span>${m.mins} min</span><span>${fmt(m.n[0],0)} kcal per serving</span><span>${fmt(m.n[1])} g protein</span><span>${fmt(m.kwh,2)} kWh per batch</span></div>
     <p><b>Equipment</b> · ${m.gear}</p><p class="r15notice"><b>${m.allergens==='Check shared tools'?m.allergens:'Contains '+m.allergens}.</b> This galley handles wheat, soy and peanuts. Use only released ingredients and potable water at normal Earth pressure.</p>
     <h3>Method</h3><p>${m.g[1]?'Use fully cooked soybeans. Allow for overnight soaking and cooking before this recipe. ':''}${m.riceWater&&m.code!=='D5-B'?'Allow 15–18 minutes for covered rice and 10 minutes to rest. ':''}See the preparation notes below.</p>
     <ol class="r15steps">${m.steps.map(t=>`<li>${t}</li>`).join('')}</ol>
     <details><summary>Nutrition per serving</summary>${metrics(['Energy','Protein','Fat','Carbohydrate','Fiber','Iron'].map((n,i)=>[n,fmt(m.n[i],1)+[' kcal',' g',' g',' g',' g',' mg'][i]]))}<p>Estimates use the crop inputs before cooking losses. The optional seasoning is excluded.</p></details>
     <p>${G.guides[5][1]}</p>
     <div class="zlinks">${outside(K+'ASTRO-USA_Crew_Cookbook.pdf#page='+(6+4*(d-1)+s),'Open printable recipe')}${a('#habitat/cookbook/'+d+'/'+m.slot.toLowerCase(),'Link to this recipe')}</div>`;
     el('g15ingredients').innerHTML=`<div class="zey">Weigh for all six</div><h2>Ingredients</h2>
     ${metrics([...m.g.flatMap((g,i)=>g?[[G.names[i],fmt(g*6,0)+' g']]:[]),...(m.riceWater?[['Rice water',fmt(m.riceWater,0)+' mL']]:[]),['Other recipe water',fmt(m.water,0)+' mL']])}
     <p>Use trimmed produce, dry rice, fully cooked beans by dry equivalent and ready-to-eat dry-roasted peanuts.</p><p><b>Optional from stores</b> · ${m.flavor}</p>`;
     el('g15dayinfo').innerHTML=`<div class="zey">Day ${d}   /   all four meals</div><h2>Daily totals</h2>
     ${metrics([['Energy per person',fmt(G.mac[0],0)+' kcal'],['Protein per person',fmt(G.mac[1])+' g'],['Iron per person',fmt(G.mac[5])+' mg'],['Water for six',fmt(v[11],2)+' L'],['Cooking electricity',fmt(v[12],2)+' kWh'],['Peak hourly average',fmt(v[13],2)+' kW']])}`;
     split();
   }
   el('g15day').onchange=e=>{d=+e.target.value;el('g15yield').value='';show()};
   el('g15yield').oninput=split;show();
 }
 function chart(series,labels,peak){
    const colors=['#ac492c','#2262a0','#007260'],ceiling=Math.max(25,Math.ceil(Math.max(...series.flat())/25)*25),x=i=>60+592*i/(labels.length-1),y=v=>227-190*v/ceiling;
    return `<svg viewBox="0 0 678 266" class="r15graph" role="img" aria-label="${peak?'Hourly loads around selected peak':'Seasonal mean loads'} in kilowatts. Values follow in the data table.">
     ${[0,.25,.5,.75,1].map(t=>`<path d="M60 ${y(t*ceiling)}H652" stroke="#cfdae2"/><text x="51" y="${y(t*ceiling)+5}" text-anchor="end">${+(t*ceiling).toFixed(1)}</text>`).join('')}
     <text x="20" y="17">kW</text>
     ${peak?`<path d="M${x(12)} 20V227" stroke="#96703a" stroke-dasharray="4 3"/><text x="${x(12)+6}" y="18">peak hour</text>`:''}
     ${labels.map((l,i)=>!peak||i%3===0?`<text x="${x(i)}" y="251" text-anchor="middle">${l}</text>`:'').join('')}
     ${series.map((arr,j)=>`<polyline fill="none" stroke="${colors[j]}" stroke-width="3" stroke-linejoin="round" stroke-dasharray="${['none','10 3','4 3'][j]}" points="${arr.map((n,i)=>x(i)+','+y(n)).join(' ')}" />${arr.map((n,i)=>`<circle cx="${x(i)}" cy="${y(n)}" r="3" fill="${colors[j]}"><title>${labels[i]} · ${['Heat','Cool','Electric'][j]} · ${n.toFixed(1)} kW</title></circle>`).join('')}`).join('')}
     </svg><div class="r15key">${['Gross heating','Cooling','HVAC electric'].map((l,i)=>`<span style="color:${colors[i]}">${['━','┅','···'][i]} ${l}</span>`).join('')}</div>`;
 }
 function thermal({frame,metrics,fmt,a}){
    frame('Heating and cooling','thermal',`<div class="r15">
     <div class="r15controls">
     ${menu('t15design','Habitat',[['ZR7','ZR7 P07 · thermal reference'],['ZR1','ZR1 P05 · 26 farm bays']],'ZR7')}
     ${menu('t15world','Environment',[['Earth','Earth · Purdue'],['Moon','Moon'],['Mars','Mars']],'Earth')}
     ${menu('t15cover','Depth over hub',[[0,'Exposed'],[12,'12 in · 0.3048 m'],[36,'3 ft · 0.9144 m']],12)}
     ${menu('t15view','Time window',[['all','Seasonal means'],[0,'Peak heating'],[1,'Peak cooling'],[2,'Peak electricity']],'all')}
     </div>
     <div id="t15case" aria-live="polite"></div>
     <section class="paper zafter"><h2>How the model works</h2>
     <p>Every hour, a windowless envelope exchanges heat with the sky, ground and surrounding air. The estimate holds rooms at 22 °C. Lighting, fans, crew, equipment and cooking add heat. Evaporation cools the rooms and shifts demand to the moisture coils. Recovered heat is limited to 75% of cooling and the simultaneous heating need. Electric trim supplies the rest. Cooling COP is 3.</p>
     <p>Earth uses synthetic days based on Purdue airport normals. The lunar case models 12 day and night cycles and Mars covers 687 Earth days. Annual comparisons scale mean power to 8,760 hours. Each peak is an hourly maximum. Fans are counted separately in total power. All cases need measured weather, materials, crop loads and equipment performance before design use.</p>
     <div class="zlinks">${report()}${download('primary-habitat/flow/Exchange-heat.csv','P11 exchange correction')}${a('#habitat/flow','Airflow study')}${download(H+'Stage16-handoff.csv','Original thermal inputs')}${a('#habitat/electrical','Stage 16 electrical demand')}${a('#habitat/air','Air and humidity')}${a('#habitat/cookbook','Crew cookbook')}${a('#site/zucrow/cover','Covered site')}</div>
     <p>The Stage 15 hourly results retain the original 20.09 m³ exchange assumption. Stage 20 gives 24.84 m³ before loose equipment. Only the off-world lock sensible term changes in this comparison. The package includes both reports and the summary CSVs. Use the case links above for hourly data.</p>${refList(T.refs)}</section>
    </div>`,report());
    function paint(){
      const w=el('t15world').value,id=el('t15design').value,depth=+el('t15cover').value,v=el('t15view').value,all=v==='all',earth=w==='Earth';
      const r=T.runs.find(t=>t.w===w&&t.id===id&&Math.round(t.d/.0254)===depth),m=r.m,peak=all?null:r.peaks[+v],group=T.runs.filter(t=>t.w===w&&t.id===id);
      const series=all?[0,1,2].map(i=>r.bins.map(t=>t[i])):peak.window.slice(0,3),labels=all?(earth?'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' '):r.bins.map((_,i)=>i+1)):series[0].map((_,i)=>i-12);
      const title=all?earth?'Monthly mean demand':'Twelve equal periods':['Heating','Cooling','Electricity'][+v]+' peak at hour '+peak.hour;
      const weather=earth?'Purdue · cold snap and hot spell':w==='Moon'?'Continuous lunar shadow':'30 days of Martian dust';
      const small=(i)=>fmt(i)+' kW';
      el('t15case').innerHTML=`<div class="zgrid">
       <section class="zpanel"><div class="zey">${id}   /   ${w}   /   ${r.level}   /   22 °C</div><h2>${title}</h2>
       <p>${all?earth?'Monthly averages from a synthetic Purdue year.':w==='Moon'?'Each interval averages roughly one full lunar day and night. Select a peak to see hourly demand.':'The Martian year is divided into twelve intervals of about 57 Earth days.':'Hours relative to the selected peak, from 12 hours before to 11 hours after. The trace wraps at period boundaries.'}</p>
       ${chart(series,labels,!all)}
       <details><summary>Read chart values in kW</summary>${tbl([all?'Period':'Hour offset','Heating','Cooling','Electric'],labels.map((l,i)=>[l,...series.map(t=>fmt(t[i],2))]))}</details>
       <div class="zlinks">${download(H+id+'-'+w+'-'+depth+'in.zip','Hourly loads')}${download(H+'Environment-'+w+'.zip','Environment data')}</div>
       </section>
       <aside class="zpanel"><div class="zey">Normal cycle   /   separate maxima</div><h2>Plant demand</h2>
       ${metrics([['Gross heating',small(m.heat)],['Heat after recovery',small(m.trim)],['Cooling',small(m.cool)],['Moisture removal',small(m.latent)],['Heat rejection',small(m.sink)],['HVAC electric',small(m.electric)],['Whole bus',small(m.source)],['HVAC per 8,760 h',fmt(m.annual)+' MWh'],['Full cycle',fmt(m.periodMWh)+' MWh']])}
       <p>Moisture removal is part of cooling. The modeled bus already includes fans, galley, farm and HVAC loads. These maxima occur at different hours.</p></aside>
      </div>
      <div class="zgrid"><section class="zpanel"><div class="zey">Side by side   /   ${w}</div><h2>Does cover help?</h2>
       ${tbl(['Hub cover','Heat kW','Cool kW','ZR7 MWh','ZR1 MWh'],group.map(t=>[t.level,fmt(t.m.heat),fmt(t.m.cool),...['ZR7','ZR1'].map(design=>fmt(T.runs.find(u=>u.id===design&&u.w===w&&t.d===u.d).m.annual))]))}
       <p>Thermal peaks are for ${id}. Both electricity columns compare annualized conditioning demand. ZR1 has a smaller farm and the same modeled galley. The cookbook assumes the ZR7 harvest.</p>
       <p>${depth?`The level mound reaches ${fmt(6.09+r.d,3)} m above datum, leaving ${fmt(1.19+r.d,3)} m over a typical bay. Keep the rover approach, egress cuts and Earth risers clear.`:'The exposed case has no soil or regolith over the shell.'} Stage 15 retains the original openings. The electrical cases keep the P08 closure adjustment. The P09 EVA hatch and shading on the cover still need a new thermal calculation. The model uses ${fmt(T.areas[id==='ZR7'?0:1],0)} m² of envelope.</p>
       </section><aside class="zpanel"><div class="zey">Stress test</div><h2>${weather}</h2>
       ${earth?metrics(T.weather.filter(t=>t[0]===id&&+t[1]===r.d).flatMap(t=>[[t[2]+' heat',small(t[3])],[t[2]+' cooling',small(t[5])]])):metrics([['Weather peak heat',small(r.tests[1][1])],['Weather peak cooling',small(r.tests[1][2])],['Clean radiator',fmt(r.rad[0],0)+' m²'],['Dusty radiator',fmt(r.rad[1],0)+' m²']])}
       <p>${earth?'Separate 72-hour events reach −20 °F and 120 °F.':'The radiator estimates use the normal trace and separate clean and dusty surfaces. They assume a shaded 315 K panel and 85% sky view.'}</p>
       </aside></div>
      <section class="paper zafter"><div class="zey">One change per case</div><h2>Failures and sensitivity</h2>
      <p>For this layout the separate 12 h cold-start estimate is ${small(r.startup)} from 5 to 22 °C. Without active control the bulk energy estimate spans ${fmt(r.drift[0],2)} to ${fmt(r.drift[1],2)} K over one hour. Local temperatures and safe response times require further analysis.</p>
      ${tbl(['Case','Heat kW','Cooling kW','Electric kW','HVAC MWh','Trim kW','Sink kW'],r.tests.map(t=>[t[0]==='Annual'?'Normal cycle':t[0]==='Weather'?weather:t[0],...t.slice(1).map(n=>fmt(n,1))]))}
      <p>Electricity is annualized. Lights out removes six hours of farm lighting. Standby turns the farms off and maintains room temperature. Lower and higher k halve and double conductivity. Contact resistance, soil moisture and flank depth only apply under cover.</p>
      <div class="zlinks">${download(H+'Sensitivities.csv','All cases')}${download(H+'Faults-startup.csv','Faults and cold start')}${download(H+'Convergence.csv','Numerical checks')}</div></section>`;
    }
    ['t15world','t15design','t15cover','t15view'].forEach(k=>el(k).onchange=paint);paint();
 }
 return {library,cookbook,thermal};
})();
