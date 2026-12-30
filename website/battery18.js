'use strict';
const Battery18=(()=>{
 const root='primary-habitat/battery/';
 const docs=()=>outside(root+'ASTRO-USA_Battery18.pdf','Battery study','outline')+download(root+'Stage18-Review.zip','Review package');
 const file=(k,t)=>download(root+k+'.csv',t);
 const sheet=a=>`<section class="paper zafter"><h2>Stage 18 · Batteries and backup</h2>
 <p>The review package includes the study, method and calculation tables. Each hourly file below compares the original array, adverse weather and the sizing option. The lunar option adds panels. Hour zero is the first hour of each record.</p>
 <div class="zlinks">${a('#habitat/battery','Run the comparison')}${docs()}${file('Bank-options','Bank sizes')}${file('Protection','Emergency banks')}${file('Outage-traces','72-hour paths')}${file('Dispatch','All scenarios')}${file('Periods','Monthly and off-world results')}${file('Converter','Converter limits')}${file('Alternate','Alternate sources')}${file('Restart','Restart tests')}${file('Recharge','Recharge times')}${file('Sensitivity','Battery performance')}</div>
 <div class="zfilegrid">${Object.keys(B18).map(w=>`<div><h3>${w}</h3>${[0,12,36].map(d=>download(root+w+'-'+d+'in-B18.zip',d?d+' in cover':'Exposed')).join('')}</div>`).join('')}</div></section>`;
 const choices=(arr,sel)=>arr.map(([key,label])=>`<option value="${key}" ${key==sel?'selected':''}>${label}</option>`).join('');
 const menu=(k,label,arr=[],v='')=>`<label>${label}<select id="b18${k}">${choices(arr,v)}</select></label>`;
 const months='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
 const names=(w)=>({'Base':'Reference sunlight','Adverse':w==='Earth'?'Dim December':w==='Moon'?'Dust + 10° horizon':'Dust storm','Snow':'Dec 18–20 snow','One field':'One field offline','No upper PV':'Upper array offline','Extra rows':'More panels','Extra + adverse':'More panels + dust','Stress':'Severe demand','Stress + adverse':'Severe + adverse','Stage 17 severe':'Stage 17 combined test','No PV':'Full load without PV','Core only':'Core without PV'});
 function summary(b,label,span,alt){
    const v=b.cases[label],dec=span==='dec',p=dec?v.periods.slice(-1):v.periods;
    const sum=i=>p.reduce((a,row)=>a+row[i],0),draw=alt===0?0:sum(alt===150?6:7);
    const series=dec?v.dec:p.map(a=>a.slice(3,8));
    const pts=series.map(([min,end,gap,u,r])=>[min,end,gap,alt===0?0:alt===150?u:r]);
    return {q:sum(0),pv:sum(1),start:p[0][2],end:p.at(-1)[4],min:Math.min(...p.map(a=>a[3])),need:sum(5),draw,gap:Math.max(0,sum(5)-draw),peak:Math.max(...p.map(a=>a[8])),pts};
 }
 function plot(z,cap,dec,earth,fmt){
    const n=z.pts.length,step=680/n,x=i=>68+(i+.5)*step,y=v=>171-v*143/cap,peak=Math.max(100,...z.pts.map(r=>r[2]));
    const tick=i=>dec?i+1:earth?months[i]:i+1;
    const rule=(v,label)=>`<path d="M68 ${v}H748" stroke="#cedbe2"/><text x="60" y="${v+5}" text-anchor="end">${label}</text>`;
    return `<div class="b18key"><span>Lowest charge</span><span>End charge</span><span>Backup used</span><span>Unserved</span></div>
    <svg viewBox="0 0 766 355" role="img" aria-label="Working charge as a percentage of accessible energy, then backup used and unserved energy per ${dec?'day':'period'} in MWh">
    ${[0,.5,1].map(v=>rule(y(v*cap),100*v+'%')).join('')}
    <path fill="#d6eee9" d="M${x(0)} 171 ${z.pts.map(([m],i)=>'L'+x(i)+' '+y(m)).join(' ')} L${x(n-1)} 171Z"/>
    <polyline fill="none" stroke="#067466" stroke-width="3" points="${z.pts.map(([m],i)=>x(i)+','+y(m)).join(' ')}"/>
    <text x="68" y="214">Backup and unmet demand · MWh</text>
    ${rule(234,fmt(peak/1000,1))}${rule(309,0)}
    ${z.pts.map(([m,last,g,u],i)=>`<g><title>${tick(i)} · minimum ${fmt(m/1000,2)} · end ${fmt(last/1000,2)} · backup ${fmt(u/1000,2)} · unserved ${fmt((g-u)/1000,2)} MWh</title>
    <rect x="${x(i)-step*.47}" width="${step*.94}" y="20" height="290" fill="transparent"/>
    <circle cx="${x(i)}" cy="${y(last)}" r="4" fill="#173b59"/><circle cx="${x(i)}" cy="${y(m)}" r="3" fill="#007869"/>
    <rect x="${x(i)-step*.34}" width="${step*.68}" y="${309-75*g/peak}" height="${75*(g-u)/peak}" fill="#b44127"/>
    <rect x="${x(i)-step*.34}" width="${step*.68}" y="${309-75*u/peak}" height="${75*u/peak}" fill="#98712b"/>
    ${!dec||i%3===0?`<text x="${x(i)}" y="338" text-anchor="middle">${tick(i)}</text>`:''}</g>`).join('')}
    ${z.need<.01?'<text x="408" y="277" text-anchor="middle">No backup needed</text>':''}</svg>`;
 }
 function page({frame,fmt,metrics,a}){
   frame('Batteries and backup','battery',`<div class="e16 pv17 b18">
   <div class="e16options">${menu('world','Study',[['Earth','Purdue · Earth'],['Moon','Moon'],['Mars','Mars']],location.hash.endsWith('/moon')?'Moon':'Earth')}${menu('depth','Habitat cover',[[0,'Exposed'],[12,'12 inches'],[36,'36 inches']],12)}${menu('weather','Operating case')}${menu('alt','Alternate supply')}</div>
   <div class="e16cards" id="b18summary" aria-live="polite"></div>
   <div class="zgrid"><section class="paper pv17plot"><div class="b18head"><div><div class="zey" id="b18context"></div><h2>Working battery</h2></div>${menu('period','Chart window')}</div>
   <div id="b18plot"></div><div id="n19extra"></div><div id="b18caption"></div><div class="zlinks">${a('#habitat/solar','Check solar inputs')}${a('#habitat/electrical','Check demand')}${file('Periods','Download period data')}</div></section>
   <aside class="zpanel"><div class="zey">Energy balance</div><h2 id="b18verdict"></h2><div id="b18result"></div><p id="b18note"></p></aside></div>
   <div id="n19why"></div><section class="paper zafter"><div class="zey">Independent reserves   /   72 hours without solar</div><h2>What stays on during an outage</h2><div id="b18reserve"></div></section>
   <section class="paper zafter"><div class="zey">Sizing basis   /   full record</div><h2>How much storage is accessible?</h2><div id="b18sizing"></div>
   <p>The base case uses a 10–90% charge window, 80% retained capacity and a 90% temperature factor. Together these leave 57.6% of the nameplate energy accessible before discharge. Charging and discharging each use the square root of 85% efficiency. The design adds 15% to the largest modeled draw and rounds up. Covered layouts share the larger working bank.</p>
   <p>Measured weather, battery performance, backup duration, cooling, fire separation, isolation and restart testing are still open. No grid connection or independent power source is secured. The model does not establish safe occupancy.</p>
   <div class="zlinks">${a('#plan/queue','Review sequence · FEA then CFD')}${outside('https://atb.nlr.gov/electricity/2024/commercial_battery_storage','Efficiency reference')}${file('Sensitivity','All sensitivity tests')}</div></section>
   ${sheet(a)}</div>`,docs());
   const get=k=>document.getElementById('b18'+k),val=k=>get(k).value,put=(k,s)=>get(k).innerHTML=s;
   const m=(k,d=2)=>fmt(k/1000,d)+' MWh',kw=k=>fmt(k,0)+' kW';
   function render(){
     const w=val('world'),d=+val('depth'),alt=+val('alt'),span=val('period'),dec=span==='dec',earth=w==='Earth',label=val('weather');
     const b=B18[w][d],v=b.cases[label],z=summary(b,label,span,alt),e=b.e,add=label.startsWith('Extra'),n=add?b.k:b.n;
     const info={'Base':earth?'Typical monthly yield with synthetic hourly clouds.':w==='Moon'?'The equatorial model includes the full lunar night.':'The model includes seasonal sunlight and periodic panel cleaning.',
     'Adverse':earth?'December solar output falls 29%.':w==='Moon'?'Dust and a 10° local horizon reduce generation.':'A storm starting on Earth day 300 cuts generation for 30 days, followed by ten days of recovery.',
     'Snow':'All fields lose solar output for December 18–20.','One field':'One of the two ground fields stays offline for the entire year.','No upper PV':'The cover stays in place while the upper panels stay offline.',
     'Extra rows':'The trial adds '+fmt(b.k-b.n,0)+' fixed panels to the original lunar array.','Extra + adverse':'The expanded lunar array faces dust and a 10° local horizon.',
     'Stress':'Severe demand with reference sunlight.','Stress + adverse':'Severe demand and the adverse solar case occur together.','Stage 17 severe':w==='Earth'?'Severe demand with 18% of solar output during hours 312–383.':w==='Moon'?'Severe demand with no solar for the entire record.':'Severe demand during the storm scenario.',
     'No PV':'All generation is unavailable for the entire record.','Core only':'Only the isolated core is powered. This extended case excludes solar and keeps emergency banks separate.'};
     put('summary',[['Working bank installed',m(b.name,0),kw(b.pc)+' converter'],['Accessible energy',m(b.use,3),'Before discharge losses'],['Backup used',m(z.draw),alt?kw(alt)+' available':'Supply off'],['Unserved demand',m(z.gap),dec?'December':'Complete record']].map(([s,x,k])=>`<div><span>${s}</span><strong>${x}</strong><small>${k}</small></div>`).join(''));
     get('context').textContent=(dec?'December · daily':earth?'Monthly':w==='Moon'?'12 periods · 8,505 h':'12 periods · 16,488 h')+' / '+(z.pv===0?'No solar':fmt(n,0)+' × 440 W');
     const moon=w==='Moon';
     const cycle=moon&&span.startsWith('cycle')?Number(span.slice(5)):0;
     put('plot',moon?Night19.draw(d,label,cycle,b.use,fmt):plot(z,b.use,dec,earth,fmt));
     document.getElementById('n19extra').innerHTML=moon?`<details><summary>Period minima and backup · all 12 cycles</summary>${plot(z,b.use,false,false,fmt)}</details>`:'';
     document.getElementById('n19why').innerHTML=moon?Night19.describe(d,fmt):'';
     if(cycle)get('context').textContent='Cycle '+cycle+' of 12 · summary totals use the full record';
     put('caption',`<p>${info[label]} ${dec?'The battery carries November’s closing charge into December.':'Start and end charge match over a repeating record.'} The chart shows the working bank only.</p>
     <p>Over the complete record, an empty start leaves ${m(v.empty)} to supply before backup. ${Math.abs(v.empty-v.gap)<.1?'The repeating case needs the same amount.':'With the previous cycle’s closing charge, that falls to '+m(v.gap)+'.'}${v.recharge!==null?' After the first minimum, the battery takes '+fmt(v.recharge,0)+' hours to reach full accessible charge.':' The battery never returns to full charge.'}</p>`);
     get('verdict').textContent=z.gap>.01?'Demand exceeds supply':z.draw>.01?'Backup fills the gap':'Every hour covered';
     put('result',metrics([['Load',m(z.q)],['Solar AC',m(z.pv)],['Start → end',fmt(z.start/1000,2)+' → '+m(z.end)],['Minimum charge',m(z.min)],['Peak backup need',fmt(z.peak,1)+' kW'],['Need before backup',m(z.need)],['Left unserved',m(z.gap)]]));
     get('note').textContent=(v.low===null?'With this supply and converter, a larger battery alone cannot close the recurring gap. ':'')+(alt?'The alternate source serves the remaining load directly. Its availability is hypothetical.':'Select an alternate source to see the remaining shortfall.');
     const A=e['Each protected installed kWh'],N=e['Transition installed kWh'];
     put('reserve',`<p>Immediate isolation uses up to <b>${m(e['Core kWh'])}</b>. Keeping humidity control on for six hours before 66 hours of isolation raises that 72-hour requirement to <b>${m(e['Mixed kWh'])}</b>. Each bank below is sized independently of the working battery.</p>
       <div class="b18banks">${[['A · protected core',A,e['Each protected PCS kW'],'Can support the core alone'],['B · protected core',A,e['Each protected PCS kW'],'Separate backup for A'],['N · farm shutdown',N,e['Transition PCS kW'],'First six wet hours only']].map(([name,u,p,desc])=>`<div><b>${name}</b><strong>${m(u)} · ${kw(p)}</strong><span>${desc}</span></div>`).join('')}</div>
       <p><b>${m(b.name+2*A+N)} installed across all four banks.</b> Loss of the N circuit removes the delayed shutdown option. A shared cooling, switching or control failure could disable multiple banks. These are proposed ratings. The 72-hour calculation assumes charged reserves and functioning equipment.</p>`);
     put('sizing',`<p>With the original array, the Stage 17 model at 90% efficiency needs ${m(b.ref)} usable. At 85%, ${b.orig===null?'the array lacks '+m(-b.margin)+' per record even with unrestricted storage. The sizing trial uses '+fmt(b.k,0)+' panels and needs '+m(b.floor)+' accessible.':'the minimum rises to '+m(b.orig)+' for this layout.'} The table compares battery conditions using the sizing trial, reference sunlight and no alternate source.</p>
       <div class="b18scroll"><table><thead><tr><th>Trial</th><th>Accessible</th><th>Minimum</th><th>Unserved</th></tr></thead><tbody>${b.sens.map(([label,use,gap,min])=>`<tr><th scope="row">${({'Fresh':'New · conditioned','Aged':'Aged · conditioned','Design':'Aged · 90% thermal factor','Cold':'75% thermal factor and converter power','Low efficiency':'80% efficiency','High efficiency':'90% efficiency','Auxiliary':'5 kW continuous auxiliaries','Half converter':'Half converter capacity'})[label]}</th><td>${m(use)}</td><td>${m(min)}</td><td>${m(gap)}</td></tr>`).join('')}</tbody></table></div>`);
   }
   function reset(){
      const w=val('world'),b=B18[w][val('depth')],labels=names(w),c=val('weather'),a=val('alt'),p=val('period');
      put('weather',choices(Object.keys(b.cases).map(k=>[k,labels[k]]),c in b.cases?c:'Base'));
      put('alt',choices([[0,'None'],[150,'150 kW'],[b.rated,kw(b.rated)+' · trial rating']],a>150?b.rated:+a));
      put('period',choices(w==='Earth'?[['dec','December'],['all','Full year']]:w==='Moon'?[['all','All 12 cycles'],...Array.from({length:12},(_,i)=>['cycle'+(i+1),'Cycle '+(i+1)])]:[['all','Full record']],w==='Earth'&&p!=='all'?'dec':w==='Moon'&&p.startsWith('cycle')?p:'all'));
      render();
   }
   for(const k of ['world','depth','weather','alt','period'])get(k).onchange=['world','depth'].includes(k)?reset:render;
   reset();
 }
 return {page,sheet,summary};
})();
