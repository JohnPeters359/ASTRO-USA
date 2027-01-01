'use strict';

const missionTable=(headers,rows)=>`<div class="tabular"><table><thead><tr>${headers.map(x=>`<th>${esc(x)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(v=>`<td>${esc(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
function mission(){
 const pages={'':'Crew brief',layout:'Floor plan',expansion:'Expansion',launch:'Launch packaging',gaps:'Requirements',assets:'Asset audit'};
 const id=location.hash.split('/')[1]||'', key=Object.hasOwn(pages,id)?id:'';
 const src='primary-habitat/mission/', rows=BRIEF30;
 main.innerHTML=`<div class="sheet z12 brief30">${toolbar('Mission design','', '<a class="outline" href="#habitat/sim">Mission simulator</a><a class="primary" href="#control">Mission Control</a>','Research program   /   Crew of six')}
 <nav class="ztabs" aria-label="Mission sections">${Object.entries(pages).map(([s,v])=>`<a href="#mission${s?'/'+s:''}" ${s===key?'aria-current="page"':''}>${v}</a>`).join('')}</nav>
 <div id="mbody"></div></div>`;
 const host=el('mbody'),link=(url,l)=>`<a class="outline" href="${url}">${l}</a>`;
 const paper=(title,s)=>`<section class="paper zafter"><h2>${title}</h2>${s}</section>`;
 if(key==='launch'){
   host.innerHTML=paper('One reinforced shell per package',`<p>Start with the P11 skin, rings and local courses. Add your estimate for closures, furnishings, services and other hardware. The handling allowance applies to the combined mass. Each package has 0.10 m radial protection and 0.15 m on each end.</p>
   <div class="zlinks"><label>Shell <select id="pkg30"><option>Room</option><option>Hub</option><option>Lock</option></select></label>
   <label>Extra hardware (kg) <input id="extra30" type="number" min="0" max="1000000" step="any" value="0"></label>
   <label>Handling (%) <input id="kit30" type="number" min="0" max="100" step="any" value="10"></label></div>
   <div id="packed30" aria-live="polite"></div>
   <p>Radial gaps use the study profiles at the top of the package, including 0.4 m beneath it. A negative gap indicates interference. The profiles are approximate planning inputs. Confirm current interfaces, adapter loads, center of gravity, transfer, landing and offload limits with providers. A geometric fit alone does not establish deliverability.</p>
   <div class="zlinks">${download('primary-habitat/reinforce/P11-masses.csv','Shell masses')}${download('primary-habitat/launch/Envelope-stations.csv','Study profiles')}${link('#habitat/structure','P11 analysis')}</div>`)
   +paper('Lunar freight sensitivity',`<p>These scenarios multiply packaged mass by low, central and high lunar delivery rates from the Moon Base Challenge study. They assume divisible cargo and omit integration and fixed mission costs. They are illustrative estimates, not provider quotes.</p><div id="shipping30"></div><div class="zlinks">${link('#habitat/food/cargo','Food and supplement shipments')}${link('#library','Research sources')}</div>`);
   function update(){
     const k=el('pkg30').value, m=P11_INFO.mass[k],extra=el('extra30'),kit=el('kit30');
     el('shipping30').replaceChildren();
     if(![extra,kit].every(o=>o.validity.valid&&Number.isFinite(o.valueAsNumber))){
       el('packed30').textContent='Enter nonnegative hardware mass up to 1,000,000 kg and a handling allowance from 0 to 100%.';return;
     }
     const a=LaunchMath.evaluate({code:'R',d:k==='Lock'?4:4.3,l:k==='Room'?8.5:5.49},.1,m+extra.valueAsNumber,kit.valueAsNumber/100);
     const gap=g=>g===null?'Outside profile':num(g)+' mm';
     el('packed30').innerHTML=`<div class="kpi30">${[['Shell',num(m)+' kg'],['Packaged',num(a.m)+' kg'],['Diameter × length',a.d.toFixed(2)+' × '+a.length.toFixed(2)+' m'],['Starship gap',gap(a.ss)],['New Glenn gap',gap(a.ng)]].map(([l,v])=>`<div><small>${l}</small><b>${v}</b></div>`).join('')}</div>
      <p>Even the empty shell exceeds the study’s 15,000 kg upper lunar cargo allowance. This package exceeds it by <strong>${num(-a.hi)} kg</strong>. Review segmented construction, assembly and offloading before assigning flights.</p>`;
     el('shipping30').innerHTML=missionTable(['Study case','Central $/kg','Low','Central','High'],CARGO11.price.map(([name,lo,mid,hi])=>[name,money(mid),...[lo,mid,hi].map(v=>money(v*a.m))]));
   }
   host.oninput=update;update();return;
 }
 if(key==='expansion'){
   host.innerHTML=paper('What fits on the proposed pad',`<p>The bare M23 assembly spans 130.00 × 121.24 m. On the 148 × 132 m pad that leaves these nominal distances to the edge.</p>
   <div class="kpi30">${[['West','9.00'],['East','9.00'],['South','6.00'],['North','4.76']].map(([k,v])=>`<div><small>${k}</small><b>${v} m</b></div>`).join('')}</div><p>The level mound uses nearly all the west, east and south margins. The north connection serves the rover and EVA ramp. None of these margins counts as approved expansion space.</p><div class="zlinks">${link('#habitat/assembly/zucrow/cover','Check the covered site')}${download('primary-habitat/handover/Extents.csv','Measured CAD extents')}</div>`)
     +paper('Adding crop capacity',`<p>Check the 120 unused tray positions before adding floor area. Verify crop spacing, light and access, then rerun power, cooling, water and gas balances. More racks alone cannot guarantee a complete diet.</p><p>If another bay is needed, survey the available land and recheck ramp conflicts, brush travel, emergency access and buried services. A longer wing changes the tunnel, shell supports, cover and solar footprints.</p><div class="zlinks">${link('#habitat/food','Test harvests')}${link('#site/handover/reviews','Open reviews')}</div>`);return;
 }
 if(key==='assets'||key==='gaps'){
   const name=key==='assets'?'Asset_audit':'Mission_requirements',[headers,...data]=rows[name];
   host.innerHTML=paper(key==='assets'?'Evidence before reuse':'Mission requirements',`<p>Reported assets and proposed roles require confirmation. Match each record to its supporting evidence.</p><div class="filters">${search('Find a requirement, asset or owner')}${download(src+name+'.csv','Save table')}<span id="count"></span></div><div id="hits"></div>`);
   filters(()=>{const hit=data.filter(row=>matches(row,el('filter').value));el('count').textContent=hit.length+' of '+data.length;el('hits').innerHTML=hit.length?missionTable(headers,hit):empty()});return;
 }
 host.innerHTML=paper('Six people, three shared cabins',`<p>SEARCH proposes a single-deck Earth analog to study how much food, water and oxygen a crew can recover on site. Compare a routine mission with poor harvests, a lost farm wing and interruptions to power or air handling. Each scenario needs independent reserves.</p>
 <div class="zlinks"><label>Mission duration <select id="days30">${[14,30,90].map(n=>`<option value="${n}">${n} days</option>`).join('')}</select></label>${link('#habitat/sim','Test loss scenarios')}${download(src+'Crew_totals.csv','Crew demand')}</div><div id="totals30" aria-live="polite"></div>
 <p>These figures describe crew demand before recycling. Two continuously staffed ground seats require separate staffing and relief coverage.</p>`)+paper('One day in the habitat',missionTable(rows.Crew_day[0],rows.Crew_day.slice(1))+`<div class="zlinks">${download(src+'Crew_day.csv','Daily schedule')}${link('#habitat/operations','Emergency routes')}</div>`);
 function day(){const r=rows.Crew_totals.find(r=>r[0]===el('days30').value);el('totals30').innerHTML=`<div class="kpi30">${[[1,'Crew-days'],[2,'Planning kcal'],[4,'O₂ (kg)'],[5,'CO₂ (kg)'],[8,'Ground seat-hours']].map(([i,l])=>`<div><small>${l}</small><b>${num(+r[i])}</b></div>`).join('')}</div>`}
 el('days30').onchange=day;day();
}
