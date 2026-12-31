'use strict';
// Local, precomputed study. No connection to equipment or live telemetry.
const Air14=(()=>{
 const D='primary-habitat/air/',pdf=D+'ASTRO-USA_Air14.pdf',base='#habitat/air';
 const file=(n,t)=>download(D+n,t),csv=(n,t)=>file(n+'.csv',t);
 const actions=()=>outside(pdf,'Air review sheets','outline')+file('Stage14-Review.zip','Stage 14 package');
 const select=(id,label,rows,sel=0)=>`<label class="zselect">${label}<select id="${id}">${rows.map((x,i)=>`<option value="${i}" ${i===sel?'selected':''}>${x}</option>`).join('')}</select></label>`;
 const idx=k=>+el('air'+k).value;
 function draw(series,xlabel,n,unit,level){
    const vals=series.flatMap(s=>s[0]),lo=Math.min(...vals,level??0),hi=Math.max(...vals,level??0);
    const pad=Math.max((hi-lo)*.09,unit==='%'?.25:.02),bottom=lo-pad,top=hi+pad;
    const X=i=>62+664*i,Y=v=>32+188*(top-v)/(top-bottom);
    let html=`<svg viewBox="0 0 752 268" role="img" aria-label="${xlabel}, ${series.map(s=>s[1]).join(' and ')} in ${unit}"><text x="62" y="17">${unit}</text>`;
    for(let i=0;i<=4;i++){
       let v=bottom+(top-bottom)*i/4,y=Y(v);
       html+=`<path d="M62 ${y}H726" stroke="#ffffff30"/><text x="53" y="${y+5}" text-anchor="end">${v.toFixed(top-bottom<3?2:1)}</text>`;
    }
    for(let i=0;i<=4;i++)html+=`<text x="${X(i/4)}" y="247" text-anchor="middle">${n===24?i*6:Math.round(1+(n-1)*i/4)}</text>`;
    if(level!==null)html+=`<path d="M62 ${Y(level)}H726" stroke="#ffdb99" stroke-width="2" stroke-dasharray="6 6"/>`;
    for(const [values,,color] of series){
       const points=values.map((v,i)=>n===24?`${X(i/96)},${Y(v)} ${X((i+1)/96)},${Y(v)}`:`${X(i/(n-1))},${Y(v)}`);
       html+=`<polyline points="${points.join(' ')}" fill="none" stroke="${color}" stroke-width="3" stroke-linejoin="round"/>`;
    }
    return `<div class="airchart">${html}</svg><div>${series.map(([,name,color])=>`<span style="color:${color}">━ &nbsp;${name}</span>`).join('')}${level===null?'':`<span style="color:#ffdb99">┄ &nbsp;${level}${level?'% goal':''}</span>`}</div><p>${xlabel}</p></div>`;
 }
 function loss(s,leak,recovery,events){
    const fraction=leak/100+AIR14.lock*events*(1-recovery/100)/AIR14.V;
    return {o:s.O2*fraction,n:s.N2*fraction,c:s.CO2*fraction};
 }
 function p11loss(s,leak,recovery,events){
    const volume=INVENT20.V*leak/100+INVENT20.lock*events*(1-recovery/100);
    const q=volume/INVENT20.V0;
    return {o:s.O2*q,n:s.N2*q,c:s.CO2*q};
 }
 function page({frame,metrics,fmt,deckSVG,a},detail){
    const m=AIR14, tabs=[['','Crop cycle'],['inventory','Pressure & gas'],['routes','Air routes'],['backup','Backup & failures']];
    if(!tabs.some(x=>x[0]===detail))detail='';
    const nav=`<nav class="airnav" aria-label="Air study">${tabs.map(([k,n])=>`<a href="${base+(k?'/'+k:'')}" ${k===detail?'aria-current="page"':''}>${n}</a>`).join('')}<a href="#habitat/flow">Airflow CFD</a></nav>`;
    const links=(...items)=>`<div class="zlinks">${items.join('')}</div>`;
    const mount=(inside)=>frame('Ventilation and air management','air',nav+inside+`<section class="paper zafter airrefs"><strong>Stage 14 · Engineering study</strong><p>All values are modeled. The habitat has no approved occupied pressure, breathing mixture, fire protection system or verified emergency duration.</p>${links(csv('Air-sources','Technical references'),csv('Evidence-log','Blank verification log'),a('#habitat/files','All drawings'),a('#plan/queue','Review queue'))}</section>`,actions());
    const bind=(ids,f)=>{ids.forEach(k=>el('air'+k).onchange=f);f()};
    if(!detail){
       mount(`<div class="zgrid">
       <section class="zblue" id="airGraph" aria-live="polite"></section>
       <aside class="zpanel"><div class="zey">Six crew · 1,360 active trays</div><h2>Change the load</h2>
       ${select('airCase','Crop and crew scenario',m.cases.map(x=>x.name),1)}
       ${select('airDays','Mission window',['14 days','30 days','90 days'],2)}
       ${select('airView','Plot',['Daily oxygen coverage','Peak deficit day · O₂','Peak deficit day · CO₂'])}
       <div id="airMetrics"></div></aside></div>
       <div class="zgrid"><section class="paper"><h2>Gas storage and makeup</h2><p>Storage shifts gas between hours. A sustained deficit needs an external supply. These ideal working capacities assume a constant correction at the chosen mission’s average rate and lossless storage. The 72-hour reserve is separate.</p><div id="airStore"></div>
       ${links(csv('Mission-balances','36 mission cases'),csv('Daily-cycle','Daily totals'),csv('Peak-day','15-minute traces'),a(base+'/backup','Emergency reserve'))}</section>
       <section class="paper"><div class="zey">90 days · staggered harvest</div><h2>Where oxygen goes</h2><p>Gross production averages 17.55 kg/day. Processing consumes 12.66 kg/day before any crew demand. With only 1% lost from the gross stream, the remaining oxygen covers <strong>${fmt(m.transfer[2][3],2)}%</strong> of crew use.</p>
       <p>The 99% goal needs at least ${fmt(m.required,3)}% delivery in this model. Actual gas separation and transfer losses remain unmeasured.</p>
       ${links(csv('Transfer-loss','Transfer losses'),a('#habitat/waste','Check processing'))}</section></div>
       <section class="paper zafter"><h2>How the estimate works</h2><p>The P07 planting calendar provides tray counts, harvest phases and staggered light periods. Assumed growth by age and dark respiration vary the earlier 99.53% daily estimate. Six people sleep, work and exercise on a 15-minute schedule. The light outage affects noon to 18:00 on day one. A negative value means the modeled processes use more oxygen than the crops release. Wing outages assume processing stocks stay available.</p><p>The crop cycle plots exclude leakage, lock cycles and transfer losses. Matching CO₂ production and consumption by mass does not establish safe breathing conditions.</p>${links(csv('Bay-cycles','66 bay profiles'),csv('Crew-profile','Crew demand'),a(base+'/inventory','Include leakage'),a('#habitat/food','Food model'))}</section>`);
       bind(['Case','Days','View'],()=>{
          const s=m.cases[idx('Case')],r=s.rows[idx('Days')],v=idx('View'),n=r.days,green='#82ebce',yellow='#ffd991';
          const chart=v===0?draw([[s.daily.slice(0,n),'Net oxygen / crew demand',green]],'Mission day',n,'%',99):draw(v===1?[[s.traces[r.day][0],'Available after processing',green],[s.traces[r.day][1],'Crew demand',yellow]]:[[s.traces[r.day][2],'Excess (+) or deficit (−)',green]],`Local hour · largest O₂ deficit in ${n} days, day ${r.day}`,24,'kg/h',0);
          el('airGraph').innerHTML=`<div class="zey">${s.name} · ${n} days</div><div class="znum">${fmt(r.O2pct,2)}<span>%</span></div><p>Average crew oxygen demand covered after processing. Without shifting production across 15-minute intervals, the overlap is <strong>${fmt(r.unshiftedO2pct,2)}%</strong>.</p>${chart}`;
          el('airMetrics').innerHTML=metrics([['Net oxygen',fmt(r.netO2,3)+' kg/day'],['Crew use',fmt(r.crewO2,3)+' kg/day'],['Lowest day',fmt(r.minDayPct,2)+'%'],['Days below 99%',r.daysBelow99+' of '+n],['Net CO₂ removal¹',fmt(r.CO2pct,2)+'%']])+`<p>¹ Share of exhaled mass offset after process returns, capped at 100%.</p>`;
          el('airStore').innerHTML=metrics([['O₂ swing / starting mass',fmt(r.O2swing,2)+' / '+fmt(r.O2start,2)+' kg'],['CO₂ swing / starting mass',fmt(r.CO2swing,2)+' / '+fmt(r.CO2start,2)+' kg'],['O₂ '+(r.O2export?'surplus':'makeup')+' over '+n+' days',fmt(r.O2add+r.O2export,2)+' kg'],['CO₂ '+(r.CO2remove?'removal':'makeup')+' over '+n+' days',fmt(r.CO2remove+r.CO2add,2)+' kg'],['Peak O₂ shortfall',fmt(r.peakO2shortPerH,3)+' kg/h']]);
       });
    }else if(detail==='inventory'){
       mount(`<div class="zgrid"><section id="airGas" class="zblue" aria-live="polite"></section>
       <aside class="zpanel"><div class="zey">Closed-volume comparison</div><h2>Atmosphere and leakage</h2>
       ${select('airMix','Internal absolute pressure',['Zucrow · 99.2 kPa','Standard air · 1 atm','Lunar A · 8.2 psia / 34% O₂','Lunar B · 10.2 psia / 26.5% O₂','Structural only · 0.5 atm','Structural only · 2 atm'],2)}
       ${select('airLeak','Volume lost per day',['0.01%','0.1%','0.5%'],1)}
       ${select('airRecover','Airlock gas recovery',['0%','95%','99%'],1)}
       ${select('airEvents','Shared outer lock cycles per day',['None','One','Two'],1)}
       <p>Leak and lock scenarios assume a pressure sink. Zucrow normally exchanges air with the outdoors. The P11 rover hatch and east EVA door share one outer chamber. Count complete gas exchanges across both routes. A return may need a second cycle.</p></aside></div>
       <div class="zgrid"><section class="paper"><h2>Makeup at constant pressure</h2><div id="airLost"></div>
       <p>Uniform composition at 22 °C, 50% RH and 2 mmHg CO₂. The P11 estimate uses revised room and hub voids, porous crop volumes and both lock air solids. Galleries, sleeves and tunnels retain Stage 14 estimates. Each event counts only the 24.84 m³ outer chamber. The earlier 20.09 m³ allowance understated exchange by 23.6% relative to that allowance. Recheck after final equipment and occupant displacement. No crop credit for nitrogen.</p>
       ${links(download('primary-habitat/flow/Inventory.csv','P11 inventory'),download('primary-habitat/flow/Volumes.csv','269 zones'),download('primary-habitat/flow/Loss.csv','162 loss cases'),download('primary-habitat/flow/Makeup.csv','P11 makeup'),a('#habitat/flow','Flow and tracer maps'),a('#habitat/pressure','Vacuum and shell loads'),a('#habitat/structure','P11 geometry'))}</section>
       <section class="paper"><h2>Medical and fire review</h2><p>The two candidate lunar mixtures give 128.2 and 127.3 mmHg inspired oxygen. Both are below NASA’s 145–155 mmHg normoxia target and near its monitored mild hypoxia limit. Medical review must address exposure duration, monitoring, exercise, suit transitions and rescue.</p><p>Each enriched mixture needs separate ignition and flame propagation testing at its actual pressure. Review oxygen equipment, contaminants, detection and compartment isolation. Keep the terrestrial analog at local ambient conditions pending formal review.</p>
       ${links(outside(m.sources[0][3],'NASA human systems standard'),outside(m.sources[2][3],'Flammability research'),csv('Atmospheres','Six gas cases'))}</section></div>`);
       bind(['Mix','Leak','Recover','Events'],()=>{
          const k=idx('Mix'),v=m.atm[k],s={...v},ratio=INVENT20.V/INVENT20.V0;for(const j of ['O2','N2','CO2','H2O'])s[j]*=ratio;const {o,n,c}=p11loss(v,[.01,.1,.5][idx('Leak')],[0,95,99][idx('Recover')],idx('Events'));
          el('airGas').innerHTML=`<div class="zey">${s.name} · ${s.basis}</div><div class="znum">${fmt(s.P,2)} <span>kPa abs</span></div><p>${k>3?'Structural load only. This gas inventory is hypothetical.':k>1?'Lunar study mixture. No crew setpoint has been selected.':'Air comparison at local or standard barometric pressure.'}</p>`+metrics([['Estimated free volume',fmt(INVENT20.V,0)+' m³'],['Dry O₂ fraction',fmt(s.f*100,2)+'%'],['Cabin O₂ / N₂ partial pressures',fmt(s.ppO2,2)+' / '+fmt(s.ppN2,2)+' kPa'],['Inspired O₂',fmt(s.inspired,1)+' mmHg'],['O₂ inventory',fmt(s.O2,1)+' kg'],['N₂ inventory',fmt(s.N2,1)+' kg'],['CO₂ / water vapor',fmt(s.CO2,1)+' / '+fmt(s.H2O,1)+' kg']]);
          el('airLost').innerHTML=metrics([['O₂ lost each day',fmt(o,3)+' kg'],['N₂ lost each day',fmt(n,3)+' kg'],['CO₂ lost each day',fmt(c,3)+' kg'],['90 days of lost O₂ / N₂',fmt(90*o,1)+' / '+fmt(90*n,1)+' kg'],...(k>3?[]:[['90-day O₂ need with P07 crop gap',fmt(90*o+m.cases[1].rows[2].O2add,2)+' kg'],['90-day CO₂ need with P07 crop gap',fmt(90*c+m.cases[1].rows[2].CO2add,2)+' kg'],['Crop share including lost O₂',fmt(100*m.cases[1].rows[2].netO2/(4.92+o),2)+'%']])]);
       });
    }else if(detail==='routes'){
       const keys=Object.keys(m.routes);
       mount(`<div class="zgrid"><section class="zstage light"><div class="zcaption"><span>Plan · North up</span><span class="airkey"><b>A —</b> &nbsp; <b>B ┅</b></span></div><div id="airDeck" class="airmap"></div><div class="zfoot">Circles mark the two supply origins. Squares mark opposite terminals.</div></section>
       <aside class="zpanel"><div class="zey">82 bays + hub</div><h2>Trace both air paths</h2>
       ${select('airRoom','Destination',keys.map(k=>k+' · '+m.routes[k].name),keys.indexOf('C-A5'))}
       ${select('airFail','Availability',['Both available','A unavailable','B unavailable'])}<div id="airRun"></div>
       <p>Each loop reserves separate supply and return ducts. The routes share no graph junctions. Installed clearances, smoke separation and fan performance remain open.</p></aside></div>
       <div class="zgrid"><section class="paper"><h2>Earlier mixed-room comparison</h2><div class="zlinks">${a('#habitat/flow','View P11 room gradients') }${download('primary-habitat/flow/Terminals.csv','P11 flow planes')}</div>
       <p>Compare a mixed room with the NASA one-hour CO₂ limit of 3 mmHg. Inlet CO₂ is fixed at 2 mmHg. These estimates cannot resolve stagnant pockets. Stage 20 will model circulation using P11, including the split divider and duct boundaries.</p><div class="airfields">${select('airRoomTest','Occupied room',['U-A3 · Cabin','U-A4 · Cabin','CQ-03 · Cabin','U-B4 · Dining','C-A5 · Exercise'],4)}${select('airFlow','Delivery',['One full path','Pair exercising','Half flow','No flow for a day'])}</div><div id="airMixing"></div>
       ${links(csv('Room-mixing','All room checks'),csv('Paths','Route coordinates'),file('M-1403.dxf','Plan DXF'))}</section>
       <section class="paper"><h2>Earth outdoor air</h2>${select('airOut','Outdoor flow per person',['5 L/s','10 L/s','15 L/s'],1)}<div id="airFresh"></div><p>Six crew, staggered exercise and 420 ppm at the intake. A qualified reviewer must determine actual outdoor ventilation and local source capture. Moon and Mars modes isolate all outdoor connections.</p></section></div>
       <section class="paper zafter"><h2>Above the level mound</h2><p>Two Earth intakes sit at 9.0 m and two discharges at 10.5 m, leaving 2.00 m and 3.50 m above the deep crest. A separate subgrade vent serves the soil-gas barrier. Check radon, wind recirculation, drainage, maintenance access and roof support in the field.</p>
       ${links(csv('Earth-risers','Positions and clearances'),file('M-1404.dxf','Section DXF'),a('#site/zucrow/cover','Covered site'),a('#habitat/assembly/zucrow/cover','3D site'))}</section>`);
       bind(['Room','Fail'],()=>{
          const k=keys[idx('Room')],r=m.routes[k],dead=idx('Fail'),parts=['A','B'].map((j,i)=>{
             if(dead===i+1)return '';
             const ps=r[j],col=i?'#993850':'#005c89',[x,y]=ps[0],[u,v]=ps[ps.length-1];
             return `<polyline points="${ps.map(([a,b])=>a+','+-b).join(' ')}" stroke="${col}" stroke-width="1.05" stroke-linecap="round" stroke-linejoin="round" fill="none" stroke-dasharray="${i?'1.7 1.2':'none'}"/><circle cx="${x}" cy="${-y}" r="1.3" fill="${col}" stroke="white" stroke-width=".25"/><rect x="${u-.75}" y="${-v-.75}" width="1.5" height="1.5" fill="${col}"/>`;
          });
          el('airDeck').innerHTML=deckSVG({active:k,zone:r.zone,small:true}).replace('</svg>',parts.join('')+'</svg>');
          el('airRun').innerHTML=metrics([['Service',r.boundary],['Route A',dead===1?'Isolated':fmt(r.lenA,2)+' m'],['Route B',dead===2?'Isolated':fmt(r.lenB,2)+' m'],['Supply on one path',r.q+' m³/h'],['Branch ID each',r.diam+' mm'],...(r.local?[['Local drying flow',fmt(r.local,0)+' m³/h']]:[])]);
       });
       bind(['RoomTest','Flow'],()=>{const r=m.mix[idx('RoomTest')*4+idx('Flow')];el('airMixing').innerHTML=metrics([['Supply',r[3]+' m³/h'],['Maximum hour',fmt(r[6],2)+' mmHg'],['Result',r[7]]])});
       bind(['Out'],()=>{const r=m.air[idx('Out')*2];el('airFresh').innerHTML=metrics([['Core supply',r[2]+' m³/h'],['Maximum hour',fmt(r[8],0)+' ppm']])});
    }else{
       mount(`<div class="zgrid"><section class="zblue" id="airFaultOut" aria-live="polite"></section><aside class="zpanel"><div class="zey">Independent ECLSS</div><h2>Review a failure</h2>${select('airFault','Challenge',m.faults.map(r=>r[0]),2)}
       <p>Two power feeds each need two CO₂ units, one oxygen generator and independent mixing, sensing, humidity control and heat rejection. Equipment ratings are comparison values.</p>${links(csv('Equipment','Equipment schedule'),csv('Failure-review','14 failure reviews'))}</aside></div>
       <div class="zgrid"><section class="paper"><h2>P11 emergency inventory · 72 hours</h2><p>No biological credit. Six-person demand includes 15% margin. The whole habitat uses one outer lock cycle each day at 95% recovery. Core isolation assumes no cycles.</p>
       <div class="airfields">${select('airSpace','Scope',['Whole habitat','Core only'])}${select('airAtm','Atmosphere',m.atm.slice(0,4).map(r=>r.name),2)}${select('airLoss','Daily leak',['0.01%','0.1%','0.5%'],1)}</div><div id="airReserve"></div><p>The generator is an alternative supply. Its maximum rating requires verification. Usable gas excludes residuals and tank hardware. Keep an independent 60.03 L drinking and hygiene reserve.</p></section>
       <section class="paper"><h2>Moisture and heat</h2>${select('airWet','Area',['West wing','East wing','South wing','Core · crew only'],1)}<div id="airHum"></div>
       <p>With all three wings and six crew, the concurrent latent load peaks at ${fmt(m.peak,1)} kW. Each bay needs its own drying loop. The rise from 50% to 60% RH assumes constant temperature, perfect mixing and no moisture removal.</p></section></div>
       <section class="paper zafter"><h2>Containment and trace gases</h2><p>Keep raw farm, laboratory, hygiene and process air out of the crew return. Credit only independently monitored clean gas transfers. The four tunnels, both lock chambers and docking sleeve need isolated local loops. Trace-media life and contaminant limits depend on the source, exposure duration and actual removal efficiency.</p>
       ${links(download('primary-habitat/flow/Reserve.csv','P11 reserve cases'),csv('Humidity','Humidity loads'),csv('Moisture-profile','Thermal handoff'),csv('Trace-cleanup','Trace removal'))}</section>`);
       bind(['Fault'],()=>{const [name,status,why,action]=m.faults[idx('Fault')];el('airFaultOut').innerHTML=`<div class="zey">${status}</div><h2>${name}</h2><p>${why}</p><div class="airevidence"><b>What still needs verification</b><p>${action}</p></div>`});
       bind(['Space','Atm','Loss'],()=>{
          const r=INVENT20.reserves[6*idx('Atm')+2*idx('Loss')+idx('Space')];
          el('airReserve').innerHTML=metrics([['Usable O₂',fmt(r[8],2)+' kg'],['Usable N₂',fmt(r[9],2)+' kg'],['CO₂ removal capacity',fmt(r[10],3)+' kg'],['One generator margin',fmt(r[7],3)+' kg/day'],['Alternative water feed',fmt(r[11],2)+' L']]);
       });
       bind(['Wet'],()=>{const i=idx('Wet'),r=m.wet[i];el('airHum').innerHTML=metrics([['Water vapor',fmt(r.kgDay,1)+' kg/day'],['Peak removal',fmt(r.peakKgH,2)+' kg/h'],['Peak latent heat',fmt(r.maxLatentKW,2)+' kW'],['Air-only RH rise',fmt(r.minutesTo60,1)+' min'],...(i<3?[['Peak 6 h capture',fmt(m.pairs[i][1],1)+' / 550 L']]:[])])});
    }
 }
 return {page,actions,loss,p11loss};
})();
