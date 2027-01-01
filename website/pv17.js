'use strict';
const Solar17=(()=>{
 const root='primary-habitat/solar/',eff=Math.sqrt(.9);
 const docs=()=>outside(root+'ASTRO-USA_Solar17.pdf','Review sheets','outline')+download(root+'Rack-layout.csv','Rack layout');
 const file=(f,label)=>download(root+f+'.csv',label);
 const sheet=a=>`<section class="paper zafter"><h2>Stage 17 · Solar generation and storage</h2>
 <p>Each hourly ZIP includes demand, proposed AC generation, adverse generation and storage change. The proposed Purdue layout uses both fields, plus the upper array when covered. The Moon and Mars files use fixed ground panels. Hours start at zero.</p>
 <div class="zlinks">${a('#habitat/brush','Automatic solar brush')}${a('#habitat/solar','Run a comparison')}${docs()}${file('December','Winter cases')}${file('December-dispatch','Storage trials')}${file('Stage18-windows','Backup windows')}${file('Spacing-sweep','Spacing trials')}</div>
 <div class="zfilegrid">${Object.keys(PV17.worlds).map(w=>`<div><h3>${w}</h3>${[0,12,36].map(d=>download(root+w+'-'+d+'in-PV17.zip',d?d+' in cover':'Exposed')).join('')}</div>`).join('')}</div></section>`;
 const sum=a=>a.reduce((x,y)=>x+y,0);
 const options=(id,title,items,v)=>`<label>${title}<select id="${id}">${choices(items,v)}</select></label>`;
 const choices=(a,v)=>a.map(([k,n])=>`<option value="${k}" ${k==v?'selected':''}>${n}</option>`).join('');
 const months='January February March April May June July August September October November December'.split(' ');
 function solve(w,d,layout,condition,period,cap,seed){
    const e=w==='Earth',s=PV17.worlds[w],t=s.traces,tr=layout==='track',h=+period===0?0:sum(s.period.slice(0,period-1)),end=+period?h+s.period[period-1]:s.loads[d].length;
    const cover=!!+d&&layout!=='pads'&&layout!=='original';
    const count=e?((layout==='original'||layout==='add'?6240:layout==='dense'?8320:8512)+(cover?1530:0)):s.rating[d][tr?1:0];
    const q=s.loads[d].slice(h,end).map(v=>v/100),pv=q.map((_,i)=>{
       const j=i+h;
       if(!e)return t[layout+(condition==='bad'?'Bad':'')][j]*count*.44/100000;
       const g=t[layout==='original'||layout==='add'?'p04':layout==='dense'?'tight':'pads'][j],r=cover?t.crest[j]:0;
       const scale=condition==='snow'&&j>=8424&&j<8496?0:condition==='dim'&&j>=8016?.71:1;
       return scale*(g*(condition==='lost'?.5:1)+r)/100;
    });
    const charge=[cap*seed],def=[],spill=[],level=[0];let direct=0,excess=0,remaining=0,peak=0,draw=0,minimum=0;
    for(let j=0;j<q.length;j++){
        const x=pv[j]-q[j],z=charge[j],n=x>0?x*eff:x/eff;
        direct+=Math.min(q[j],pv[j]);excess+=Math.max(0,x);remaining+=Math.max(0,-x);
        const next=level[j]+n;level.push(next);peak=Math.max(next,peak);draw=Math.max(draw,peak-next);minimum=Math.max(minimum,-next);
        def.push(Math.max(0,-x-z*eff));spill.push(Math.max(0,x-(cap-z)/eff));charge.push(Math.min(cap,Math.max(0,z+n)));
    }
    return {q,pv,count,charge,def,spill,direct,excess,remaining,draw,minimum,balance:excess*.9-remaining,start:h};
 }
 function plot(v,cap,fmt){
   const n=v.q.length,days=Math.ceil(n/24),stride=Math.max(1,Math.ceil(days/80)),bars=[];
   for(let i=0;i<n;i+=24*stride){
     const energy=a=>sum(a.slice(i,i+24*stride))/1000;
     bars.push([energy(v.q),energy(v.pv),energy(v.def),i]);
   }
   const max=Math.max(...bars.map(r=>Math.max(r[0],r[1])))*1.06;
   const x=i=>58+742*i/bars.length,y=k=>206-158*k/max,cy=z=>328-65*z/Math.max(1,cap);
   const width=742/bars.length;
   const points=v.charge.map((a,i)=>[58+742*i/n,cy(a)].map(z=>z.toFixed(2)).join(',')).join(' ');
   return `<div class="pv17-key"><b>Energy · MWh per ${stride===1?'day':stride+' days'}</b><span>Solar AC</span><span>Demand</span><span>Unserved</span></div>
   <svg viewBox="0 0 820 366" role="img" aria-label="Demand, available solar and unmet energy above hourly usable battery energy">
   ${[0,.5,1].map(f=>`<path d="M58 ${y(max*f)}H800" stroke="#cfdae0"/><text x="49" y="${y(max*f)+5}" text-anchor="end">${fmt(max*f,1)}</text>`).join('')}
   ${bars.map(([q,p,b,i],k)=>`<g><title>From day ${1+i/24} · ${fmt(p,2)} solar · ${fmt(q,2)} load · ${fmt(b,2)} unserved MWh</title>
    <rect x="${x(k)+width*.14}" width="${width*.72}" y="${y(p)}" height="${206-y(p)}" fill="#167c73"/>
    <rect x="${x(k)+width*.14}" width="${width*.72}" y="${y(b)}" height="${206-y(b)}" fill="#b64b28"/></g>`).join('')}
   <path d="${bars.map(([q],i)=>`${i?'V':'M58 '}${y(q)}H${x(i+1)}`).join('')}" fill="none" stroke="#162f4a" stroke-width="3"/>
   <text x="58" y="244" style="font-weight:700">Usable energy in storage · MWh</text>
   <rect x="58" width="742" y="263" height="65" fill="#eaf1f7"/><polyline points="${points}" stroke="#285f9a" fill="none" stroke-width="2.4"/>
   <text x="49" y="270" text-anchor="end">${fmt(cap/1000,1)}</text><text x="49" y="332" text-anchor="end">0</text>
   <text x="58" y="353">Start</text><text x="800" text-anchor="end" y="353">${fmt(n,0)} hours</text></svg>`;
 }
 function page({frame,fmt,metrics,a}){
    frame('Solar and storage','solar',`<div class="e16 pv17">
      <div class="b18tip">Stage 17 assumes 90% round-trip efficiency and unlimited converter power. ${a("#habitat/battery","Check Stage 18 at 85% with power limits and emergency reserves →")}</div>
      <div class="e16options">${options('p17world','Study',[['Earth','Purdue · Earth'],['Moon','Moon'],['Mars','Mars']],'Earth')}
      ${options('p17cover','Cover depth',[[0,'Exposed'],[12,'12 inches'],[36,'3 feet']],12)}
      ${options('p17period','Time window',[],0)}${options('p17array','Array layout',[],'')}
      ${options('p17case','Supply case',[],'')}${options('p17start','Starting charge',[100,75,50,25,0].map(n=>[n,n+'%']),100)}
      <label class="pv17range">Usable battery <output id="p17value" for="p17cap"></output><input id="p17cap" type="range" step=".5" min="0" max="150" value="12.5"></label></div>
      <div class="e16cards" id="p17cards" aria-live="polite"></div>
      <div class="zgrid"><section class="paper pv17plot"><div class="zey" id="p17title"></div><div id="p17plot"></div><p id="p17explain"></p><div class="zlinks">${a('#habitat/brush','Automatic solar brush')}${a('#habitat/battery/moon','See the lunar charge cycle and future fission study →')}</div></section>
      <aside class="zpanel"><div class="zey">Hourly dispatch</div><h2 id="p17result"></h2><div id="p17metrics"></div><div id="p17trace" class="zlinks"></div></aside></div>
      <section class="paper zafter"><h2>Why the Zucrow plan uses both fields and the cover</h2><p>With 12 inches of cover the electrical reference uses 236.79 MWh in December. The <a class="textlink" href="#site/handover/engineering">integrated handover</a> includes additional loads and uses 238.43 MWh. The model generates 259.88 MWh, or 109.0% of that monthly demand. Each proposed field measures 142 × 142 m and carries 4,256 panels. Together they supply 219.70 MWh. Another 1,530 panels on the mound supply 40.18 MWh. All three arrays face south at 67°. The P11 cleaning concept adds a full-height brush to each of 412 tables. Budget 7.79 kWh per site cycle separately. The generation model assumes no cleaning benefit.</p>
      <p>Only 84.32 MWh goes straight to the load. At 90% round-trip efficiency, shifting the excess leaves a 5.53 MWh margin before storage limits. A dim December reverses that margin to a 62.54 MWh deficit. The repeating base year needs at least 12.05 MWh of usable storage in the idealized model. Keep independent backup in the design.</p>
      <div class="zlinks">${a('#habitat/battery/moon','Lunar night and surface fission')}${a('#site/zucrow/cover','See panel placement')}${a('#habitat/assembly/rover','Rover and EVA access')}${a('#habitat/electrical','Review demand')}${file('Purdue-layouts','Compare layouts')}${file('Yield-basis','Yield inputs')}</div></section>
      <section class="paper zafter"><h2>What this test can establish</h2><p>The model matches the Stage 16 full-service load to a synthetic solar series. It serves immediate demand first, then stores surplus subject to the selected usable capacity. Starting charge comes from outside the selected window. Both charging and discharging are 94.87% efficient. Net margin assumes unlimited storage. Unserved energy includes the selected battery limit and starting charge.</p>
      <p>Changing the window resets the battery. The minimum start and largest draw assume unrestricted power and no aging, cold derating, standby loads or reserve. The chart groups energy by Earth days from the start. The last group can be shorter. Hourly files retain additional precision. Stage 18 checks backup needs across the complete record without resetting the battery each month. Confirm weather, roof loads, docking clearance, wiring and fire access before using this layout.</p></section>
      ${sheet(a)}</div>`,docs());
    const get=k=>el('p17'+k),v=k=>get(k).value,energy=n=>fmt(n/1000,2)+' MWh';
    function paint(){
       const w=v('world'),d=+v('cover'),layout=v('array'),cond=v('case'),period=+v('period'),cap=+v('cap')*1000,seed=+v('start')/100;
       const z=solve(w,d,layout,cond,period,cap,seed),q=sum(z.q),pv=sum(z.pv),gap=sum(z.def),hours=z.def.filter(n=>n>.00001).length;
       get('value').textContent=fmt(cap/1000,1)+' MWh';
       get('cards').innerHTML=[['Demand',energy(q),'Full service'],['Solar AC',energy(pv),fmt(pv/q*100,1)+'% of demand'],['Net after shifting',(z.balance>0?'+':'')+energy(z.balance),'Before storage limits'],['Unserved',energy(gap),fmt(hours,0)+' short hours']].map(([t,k,b])=>`<div><span>${t}</span><strong>${k}</strong><small>${b}</small></div>`).join('');
       get('title').textContent=fmt(z.count,0)+' × 440 W  /  '+fmt(z.count*.44/1000,3)+' MWp DC';
       get('result').textContent=hours?'Backup needed':'Every hour served';
       get('metrics').innerHTML=metrics([['Used directly',energy(z.direct)],['Start → end',fmt(seed*cap/1000,1)+' → '+energy(z.charge.at(-1))],['Curtailed',energy(sum(z.spill))],['Minimum start¹',energy(z.minimum)],['Largest draw¹',energy(z.draw)],['Worst shortfall',fmt(Math.max(...z.def),1)+' kW']]);
       get('plot').innerHTML=plot(z,cap,fmt);
       get('explain').textContent=(w==='Earth'?((!d?'Exposed removes the upper array. ':'')+(cond==='dim'?'Only December generation falls by 29%. ':cond==='snow'?'All panels are unavailable December 18–20 only. ':cond==='lost'?'One ground field is offline. ':'Typical monthly sunlight with modeled clouds, row shading and snow. ')):'Ground panels only. Twelve equal-duration bins span '+(w==='Moon'?'12 lunar cycles. The adverse case adds dust and a 10° horizon. ':'one modeled Mars year. The adverse case includes a dust storm on Earth days 300–330. '))+'¹ With unrestricted storage, the first figure is the charge needed at the start and the second is the largest drop from any previous high. A negative net balance needs a new energy source or an earlier surplus.';
       get('trace').innerHTML=download(root+w+'-'+d+'in-PV17.zip','Base hourly data')+(w==='Earth'?file('December-dispatch','December tests'):file('Offworld-options','Compare arrays'));
    }
    function change(){
      const w=v('world'),e=w==='Earth';
      get('period').innerHTML=choices([[0,'Full record'],...months.map((name,i)=>[i+1,e?name:'Period '+(i+1)])],e?12:0);
      get('array').innerHTML=choices(e?[['both','P05 + available cover'],['pads','P05 fields only'],['dense','Tighter rows + cover']]:[['fixed','Fixed horizontal'],['track','Tracking']],e?'both':'fixed');
      get('case').innerHTML=choices(e?[['base','Typical month'],['dim','Dim December'],['snow','3 days of snow'],['lost','One field offline']]:[['base','Nominal'],['bad',w==='Moon'?'Horizon and dust':'Dust storm']],'base');
      get('cap').value=w==='Moon'?130:12.5;
      paint();
    }
    get('world').onchange=change;
    for(const k of ['cover','period','case','array','start'])get(k).onchange=paint;
    get('cap').oninput=paint;
    change();
 }
 return {solve,page,sheet};
})();
