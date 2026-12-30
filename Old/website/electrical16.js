'use strict';
const Electrical16=(()=>{
 const V=POWER16,P='primary-habitat/power/';
 const docs=()=>outside(P+'ASTRO-USA_Power16.pdf','Electrical report','outline')+download(P+'Stage16-Review.zip','Review package');
 const dl=(name,title)=>download(P+name,title);
 const file=(name,title)=>dl(name+'.csv',title);
 const names=['Farm lights, pumps and controls','Farm fans','Core life support','Core services and processes','Mission Control','Rover and yard','Trim heating','Cooling and drying','Heat transport','Conversion losses'];
 const panels=['West farm','East farm','South farm','West thermal','East thermal','South thermal','Core services','Water and process','Yard and rover','Mission Control','Essential A','Essential B'];
 const paths=['Normal','Protected A','Protected B'],hues=['#32689a','#00816e','#d39936'];
 const options=(id,label,items,value)=>`<label>${label}<select id="${id}">${items.map(([k,t])=>`<option value="${k}" ${k==value?'selected':''}>${t}</option>`).join('')}</select></label>`;
 function sheet(a){return `<section class="paper zafter"><h2>Stage 16 · Electrical distribution</h2>
 <p>Trace normal and protected supplies, compare hourly demand and check the effect of delayed wing shutdown. The two editable single lines show functional connections. Equipment selection and electrical approval remain open.</p>
 <div class="zlinks">${a('#habitat/electrical','Electrical explorer')}${docs()}${dl('E-1603.dxf','Normal and protected supplies')}${dl('E-1604.dxf','Essential branches')}</div>
 <div class="zfilegrid">${['Operating loads','Panels and protection','Outages and startup'].map((n,i)=>`<div><h3>${n}</h3>${POWER_FILES.filter(([p])=>p.endsWith('.csv')&&!/P08-|P04-|PV-|Crest-/.test(p)&&(/(Failure|Reserve|Transition|Warm-up|Starting|Life-support)/.test(p)?2:/(Circuit|Farm-branches|Feeder|Panel|Evidence|Power-sources)/.test(p)?1:0)===i).map(([p])=>download(p,p.split('/').pop().replaceAll('-',' ').replace('.csv',''))).join('')}</div>`).join('')}</div></section>`}
 const table=(heads,body)=>`<div class="e16table"><table><thead><tr>${heads.map(t=>`<th scope="col">${t}</th>`).join('')}</tr></thead><tbody>${body.map(([k,...vs])=>`<tr><th scope="row">${k}</th>${vs.map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const cover=d=>['Exposed','12 in','3 ft'][[0,12,36].indexOf(d)];
 function plot(arr,fmt){
    const [start,n,a,b,total]=arr,m=total.length,s=650/m;
    const high=Math.ceil(Math.max(...total)/20)*20,y=v=>245-208*v/high;
    const bars=total.map((v,i)=>{
       const x=58+i*s;let base=0;
       return `<g><title>Hour ${start+i} · ${fmt(v)} kW</title>${[n[i],a[i],b[i]].map((val,j)=>{const prior=base;base+=val;return `<rect x="${x}" y="${y(base)}" width="${s*.86}" height="${Math.max(0,y(prior)-y(base))}" fill="${hues[j]}"/>`}).join('')}${i%(m/6)===0?`<text x="${x}" y="269">${start+i}</text>`:''}</g>`;
    }).join('');
    return `<svg viewBox="0 0 724 279" aria-label="Input power in kW by hour, stacked by path. The table below lists all values." role="img">
    <text x="12" y="17">kW</text>
    ${[0,.25,.5,.75,1].map(f=>`<text x="48" y="${y(high*f)+5}" text-anchor="end">${high*f}</text><path d="M58 ${y(high*f)}H708" stroke="#c7d3dc" />`).join('')}
    ${bars}<rect id="e16focus" x="58" y="24" width="${s*.90}" height="223" stroke="#152b43" stroke-width="2.2" stroke-dasharray="5 3" fill="none"/>
    </svg>`
 }
 function ground(d,fmt,a){
    const s=SOLAR16.summary[d],ac=s.one*1.406,dec=s.one*2.27,pair=s.per*2;
    const row=(n)=>[n===1?'PV1':'PV1 + PV2',fmt(n*s.per,0),fmt(n*s.one,1),fmt(n*ac,0),fmt(n*dec,0),fmt(s.day-n*dec,0)];
    const pct=(x,y)=>fmt(x/y*100,1)+'%';
    return `<section class="paper zafter"><div class="zey">West Lafayette   /   Full service   /   ${cover(d)}</div>
     <h2>PV2 closes the annual energy gap</h2>
     <p>PV1 alone would provide ${pct(ac,s.year)} of the year's electricity. Another <b>${fmt(s.minAnnual-s.per,0)} panels at PV2</b> would balance the annual estimate before storage losses. The site plan shows the full proposed field of 3,120 to help in winter.</p>
     ${table(['Ground fields','440 W panels','kWp DC','MWh/year','Dec kWh/day','Dec gap kWh/day¹'],[row(1),row(2),['Site demand','—','—',fmt(s.year,0),fmt(s.day,0),'—']])}
     <p>¹ Daily December shortfall in kWh at the site inputs. Both fields cover ${pct(2*dec,s.day)} of that month. The average gap is <b>${fmt((s.day-2*dec)/1000,2)} MWh/day</b>, equivalent to ${fmt(s.minDec-pair,0)} more modules at the same yield. A yearly surplus cannot run the site through a winter night.</p>
     <p><b>Keep the mound clear.</b> Three areas above the farms reserve 4,320 m² for future study with zero generation assigned. Compare backup supply, winter tilt, additional ground space and storage before committing that area.</p>
     <details><summary>How the December estimates differ</summary>
     <p>The unshaded south-facing estimate at 34° uses 1,406 kWh per kWp each year and 2.27 kWh per kWp each December day. The site input already includes distribution losses. An independent off-grid estimate uses 520 Wp per daily kWh at the outlets. Against ${fmt(s.socket,0)} kWh/day of end use, the two fields would deliver about 5,280 kWh/day, leaving ${fmt((s.socket-5280)/1000,2)} MWh/day. These are alternative estimates.</p>
     <p>They use monthly climate averages and the full-service load for the selected cover. Hourly weather, snow, inter-row shade, inverter sizing, usable storage and input availability require further study. No electrical source has been qualified.</p></details>
     <div class="zlinks">${a('#site/zucrow/cover','See the two fields and reserve')}${outside(P+'ASTRO-USA_Site16.pdf','Site review','outline')}${file('PV-demand','Panel counts')}${file('PV-months','Monthly balance')}${file('PV-tables','Row coordinates')}${a('https://solarposition.org/solar/west-lafayette-us/','Solar reference')}</div></section>`;
 }
 function page({frame,fmt,metrics,a}){
   const kW=x=>fmt(x)+' kW',MWh=x=>fmt(x/1000,2)+' MWh',energy=x=>fmt(x,0)+' kWh';
   frame('Electrical demand','electrical',`<div class="e16">
     <div class="e16options">
     ${options('e16world','Destination',[['Earth','Earth · Purdue'],['Moon','Moon'],['Mars','Mars']],'Earth')}
     ${options('e16cap','Cover over hub',[[0,'Exposed'],[12,'12 in · 0.3048 m'],[36,'3 ft · 0.9144 m']],12)}
     ${options('e16mode','Operation',[['Full','Full service'],['Peak','Peak stress'],['Critical','Critical · core only']],'Full')}
     ${options('e16view','Display',[['day','24 h around peak'],['trace','Highest 72 h energy']],'day')}</div>
     <div id="e16summary"></div>
     <div class="zgrid"><section class="zpanel" id="e16main"></section><aside class="zpanel" id="e16flows"></aside></div>
     <div id="e16pv"></div><div id="e16bottom"></div>
     <section class="paper zafter"><h2>Distribution drawings and data</h2><p>Each protected input has a local controller, air equipment and heat removal path. Wing fans can be disconnected separately. An alternate normal supply is still needed for the wet transition. Equipment sizes, starts, fault protection and source independence require review.</p>
     <div class="zlinks">${docs()}${dl('E-1603.dxf','Service single line')}${dl('E-1604.dxf','Essential single line')}${file('Evidence','Verification needs')}${file('Stage17-18-inputs','Solar and storage inputs')}</div>
     <p>The review ZIP includes the drawings, report and CSV summaries. Download each chronological file beside its chart. These are estimates for design review. No hardware or occupied test is approved.</p>
     <div class="zlinks">${a('#habitat/thermal','Thermal cases')}${a('#habitat/air/backup','Air failures')}${a('#habitat/cookbook','Galley')}${a('#habitat/files','Drawing index')}${file('Power-sources','Source register')}</div></section>
    </div>`,docs());
   function paint(){
     const w=el('e16world').value,d=+el('e16cap').value,mode=el('e16mode').value,v=el('e16view').value;
     el('e16pv').innerHTML=w==='Earth'&&mode==='Full'?ground(d,fmt,a):'<section class="paper zafter"><h2>Generation comparison</h2><p>Select Earth and Full service to compare PV1 and PV2. Purdue yields only apply to that site. The power model assigns no solar credit to the core survival case.</p></section>';
     const set=V.runs.filter(x=>x.w===w&&x.d===d),r=set.find(x=>x.mode===mode);
     const arr=r[v],days=arr[4].length,initial=v==='day'?r.hour-arr[0]:arr[4].indexOf(Math.max(...arr[4])),tr=r.transition;
     const desc={Full:'Scheduled farm lighting, cooking and crew activity with local heat recovery and cooling COP 3.',Peak:'Severe weather, higher equipment duty, both life-support trains at full power, cooling COP 2 and no heat recovery. This is a stress test.',Critical:'One surviving protected input serves a sealed core at 22 °C with no crop, kitchen, rover or ground loads. The wings are assumed isolated.'}[mode];
     const cards=[['Peak input',kW(r.peak),'Hour '+fmt(r.hour,0)],['Mean per day',energy(r.days),'Including '+energy(r.loss)+' lost'],['Worst 72 hours',MWh(r.windows[2][1]),'From hour '+fmt(r.windows[2][0],0)],['Apparent peak',fmt(r.peak/.92)+' kVA','Assumed power factor 0.92']];
     el('e16summary').innerHTML=`<div class="e16cards" aria-live="polite">${cards.map(([k,x,b])=>`<div><small>${k}</small><strong>${x}</strong><span>${b}</span></div>`).join('')}</div>`;
     el('e16main').innerHTML=`<div class="zey">${w}   /   ${cover(d)}   /   ${mode}</div><h2>${v==='day'?'Demand around the peak':'Highest-energy 72 hours'}</h2>
     <p>${desc}</p><div class="e16chart">${plot(arr,fmt)}</div>
     <div class="e16key">${paths.map((s,j)=>`<span><i style="background:${hues[j]}"></i>${s}</span>`).join('')}</div>
     <label class="e16scrub">Inspect an hour <output id="e16time" for="e16cursor"></output><input type="range" id="e16cursor" min="0" max="${days-1}" step="1" value="${initial}"></label>
     <div class="zlinks">${dl(w+'-'+d+'in-'+mode+'.zip','All '+fmt(r.hours,0)+' hours')}${file('Load-cases','Compare 27 runs')}</div>
     <details><summary>Hourly chart values in kW</summary>${table(['Hour','Normal','A','B','Total'],arr[4].map((x,i)=>[i+arr[0],...arr.slice(1).map(k=>fmt(k[i],2))]))}</details>`;
     el('e16flows').innerHTML=`<div class="zey">Supply inputs   /   kW</div><h2>Power paths</h2><div class="e16tree" id="e16tree"></div><p>Normal conversion is 97% efficient. Protected inputs use 94% each. The core case shows B offline. Loss of A gives the same modeled total on B.</p><div class="zlinks">${outside(P+'ASTRO-USA_Power16.pdf#page=3','View single lines')}${file('Feeder-map','Meter map')}</div>`;
     const move=()=>{
        const i=+el('e16cursor').value,hh=arr[0]+i;
        el('e16time').textContent=fmt(hh,0)+' · '+kW(arr[4][i]);el('e16cursor').setAttribute('aria-valuetext','Hour '+hh+', '+kW(arr[4][i]));
        el('e16focus').setAttribute('x',58+650*i/days);
        el('e16tree').innerHTML=`<div class="e16bus"><span>Hour ${fmt(hh,0)}</span><b>${kW(arr[4][i])}</b></div>${paths.map((s,j)=>`<div class="e16path" style="--path:${hues[j]}"><strong>${s}</strong><b>${kW(arr[j+1][i])}</b><small>${['Farm, services, yard and wing HVAC','EA · Core and interruptible fans','EB · Independent duplicate'][j]}</small></div>`).join('')}`;
     };
     el('e16cursor').oninput=move;move();
     const tests=r.tests.filter(x=>!['A lost','B lost'].includes(x[0]));
     const gas=V.gas.filter(x=>x[0]===(w==='Earth'?'Zucrow air':'Lunar A')&&+x[1]===.1);
     el('e16bottom').innerHTML=`<div class="zgrid"><section class="zpanel"><div class="zey">${w}   /   ${cover(d)}   /   supply side</div><h2>Operating cases</h2>
     ${table(['Mode','Peak kW','kWh/day','72 h MWh'],set.map(t=>[t.mode,fmt(t.peak),fmt(t.days,0),fmt(t.windows[2][1]/1000,2)]))}
     <p>Full service uses the normal climate. Peak and critical use ${w==='Earth'?'cold and hot spells':w==='Moon'?'continuous lunar shadow':'a seasonal dust event'}. Source energy includes conversion losses. It excludes storage losses, aging and reserve.</p>
     <h3>Where the electricity goes</h3>
     ${table(['End use · '+mode,'At peak kW','kWh/day'],[...names.map((t,i)=>[t,fmt(r.peaks[i],2),fmt(r.cost[i])]),['Total input',fmt(r.peak,2),fmt(r.days)]])}
     <p>Galley equipment is in core services. Wing fans are separate from farm power. The original thermal study estimated ${kW(r.baseline)} at the load. This revision replaces its plug allowance and separates heat recovery by zone.</p>
     <div class="zlinks">${file('Reconciliation','Stage 15 comparison')}${file('Annual-bridge','Heat recovery and P08 changes')}${file('Farm-clock','Farm clock')}${file('Coincident-peak','Peak breakdown')}</div>
     </section><aside class="zpanel">
     <div class="zey">Loss of power   /   72 h</div><h2>Can the wings shut down?</h2>
     <p>Six hours of full moisture removal after the lights go out still need wing heating and cooling. Then the model isolates the farms and protects the central habitat for 66 hours.</p>
     <div class="e16notice"><b>${MWh(tr[1])} for the transition</b><p>${MWh(tr[2])} during the first six hours and ${MWh(tr[3])} for the remaining 66. An alternate normal input must carry up to ${kW(tr[5])} while the wings are drying.</p></div>
     ${metrics([['Core only, 72 h',MWh(tr[7])],['All lamps fault',kW(tr[9])],['12 h warm-up¹',kW(r.cold/.97)]])}
     <p>¹ Heating input only, from 5 to 22 °C with 97% conversion. Evaluate it separately from steady operation.</p>
     <h3>Single generator margin</h3><p>${w==='Earth'?'Sealed Zucrow fault test':'Lunar A comparison'} at 0.1% gas leakage per day, one 9.2 kg/day generator. Whole volume includes one lock cycle.</p>
     ${metrics(gas.map(x=>[x[2],(+x[5]>=0?'+':'')+fmt(+x[5],3)+' kg O₂/day']))}
     <p>${w==='Earth'?'The whole-volume case needs stored oxygen or additional generation.':(w==='Mars'?'Mars uses the lunar cabin assumption pending gas selection. ':'')+'The whole-volume margin is very small.'} The power model alone cannot establish safe isolation.</p>
     <div class="zlinks">${file('Transition-hours','Outage trace')}${file('Reserve-test','Gas reserve')}${file('Warm-up','Warm-up loads')}</div></aside></div>
     <section class="paper zafter"><div class="zey">${mode}   /   panel terminals</div><h2>Panel schedule</h2>
     ${table(['Panel','Service','Panel max kW','At site peak kW','Mean kWh/day'],r.panel.map(([k,x,y,z],i)=>[k,panels[i],fmt(x,2),fmt(y,2),fmt(z,1)]))}
     <p>Individual maxima can occur at different hours. The middle power column shows each panel at the site peak, before conversion. The six-person life-support process peaks at ${kW(r.life[0])} electrical and ${kW(r.life[1])} of estimated local heat. Core thermal power is separate.</p>
     <div class="zlinks">${file('Panel-schedule','Panel loads')}${file('Circuit-schedule','71 load groups')}${file('Farm-branches','198 bay groups')}${file('Life-support-power','Life support and heat')}</div>
     <details><summary>Stress tests and conversion losses</summary><p>Each test defines its own operating state. Weather alone retains full service. The lamp fault uses the peak case. Wet and dry wings are independent shutdown comparisons. Stored oxygen and generator tests cover the isolated core.</p>
     ${table(['Test','Peak kW','Worst 72 h kWh'],tests.map(t=>[t[0],fmt(t[1]),fmt(t[2],0)]))}
     ${table(['Normal / protected efficiency','Peak kW','kWh/day'],r.sens.map(([x,y],i)=>[['99% / 97%','97% / 94%','93% / 88%'][i],fmt(x),fmt(y,0)]))}
     <div class="zlinks">${file('Efficiency','Conversion cases')}${file('Failure-tests','Failure cases')}${file('Starting-sensitivity','Motor starts')}</div></details>
     </section>`;
   }
   ['e16world','e16cap','e16mode','e16view'].forEach(k=>el(k).onchange=paint);paint();
 }
 return {page,sheet};
})();
