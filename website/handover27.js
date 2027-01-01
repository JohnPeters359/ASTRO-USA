'use strict';
const Handover27=(()=>{
 const g=HANDOVER27,root='primary-habitat/handover/',slug='#site/handover',n=(x,d=2)=>Number(x).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
 const lk=(url,txt)=>`<a class="textlink" href="${url}">${txt}</a>`;
 const file=(k,name=k)=>`<a class="textlink" href="${root+k}" download>${name}</a>`;
 const row=(a,b)=>`<div class="z27row"><span>${a}</span><strong>${b}</strong></div>`;
 const hint=t=>`<p class="z27fine">${t}</p>`;
 const table=(title,cols,data)=>`<div class="z27scroll" role="region" aria-label="${title}" tabindex="0"><table><thead><tr>${cols.map(c=>`<th scope="col">${c}</th>`).join('')}</tr></thead><tbody>${data.map(r=>`<tr><th scope="row">${r[0]}</th>${r.slice(1).map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const fold=(title,t)=>`<details class="z27fold"><summary>${title}</summary>${t}</details>`;
 const opts=(list,id)=>list.map(([k,l])=>`<option value="${k}" ${String(k)===String(id)?'selected':''}>${esc(l)}</option>`).join('');
 const field=(s,id,choices,value)=>`<label>${s}<select id="z27${id}">${opts(choices,value)}</select></label>`;
 const el27=id=>el('z27'+id);
 const cover=()=>field('Habitat cover','cover',[[0,'Uncovered'],[12,'12 inches'],[36,'36 inches']],depth);
 const views=[['site','Whole site'],['habitat','Habitat'],['roof','Panels and brushes'],['access','Rover and EVA']];
 const pages=[['','Site drawings'],['engineering','Loads and winter power'],['reviews','Verification register'],['models','CAD and downloads']];
 let depth=12,view='site',focus='H',room='F-W01',weather='Reference';
 const ink='#163b56',teal='#107b72',blue='#376a90',amber='#b66b13',red='#b5402b';
 const poly=(p,f,c,w=.3)=>`<polygon points="${p.join(' ')}" fill="${f}" stroke="${c}" stroke-width="${w}" stroke-linejoin="round"/>`;
 const box=(x,y,w,h,f,c='none',s=.2)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" stroke="${c}" stroke-width="${s}"/>`;
 const line=(x,y,u,v,c,w=.3)=>`<path d="M${x} ${y}L${u} ${v}" stroke="${c}" stroke-width="${w}" stroke-linecap="round"/>`;
 const label=(x,y,t,k,c=ink,anchor='middle',bg='#f6f8fb')=>`<text transform="translate(${x} ${y}) scale(1 -1)" font-size="${k}" text-anchor="${anchor}" font-weight="700" fill="${c}" stroke="${bg}" stroke-width="${k*.28}" paint-order="stroke">${t}</text>`;
 const leg=(c,t)=>`<span><i style="background:${c}"></i>${t}</span>`;
 function map(){
   const site=view==='site',roof=view==='roof',access=view==='access',plan=view==='habitat';
   const bounds=site?'-121 -300 412 564':access?'-13 -61 52 27':'-82 -67 164 147';

   let b='',txt='',rings='';
   if(site){
     b+=poly(g.trace,'#e2eee8','#267967',1.6);
     g.trace.forEach(([x,y],i)=>{b+=box(x-2,y-2,4,4,teal);txt+=label(x+4,y+6,'V'+(i+1),8,teal)});
     for(const z of g.site){
       const f=z.id==='RV'||z.id==='Y'?'#f1ddbd':z.id==='MC'?ink:z.id==='H'?'#eff5f8':'#ccdde8';
       b+=box(z.x,z.y,z.width,z.depth,f,blue,.8);
       const active=z.id===focus;
       if(active)rings+=box(z.x-1,z.y-1,z.width+2,z.depth+2,'none',amber,2.7);
     }
     const t=g.track;
     for(const [r,c] of [[38,'#aa7845'],[30,'#f1ddbd']])b+=`<rect x="${t.x-r}" y="${t.y-r-13.5}" height="${2*r+27}" width="${2*r}" rx="${r}" fill="${c}"/>`;
     b+=box(...t.approach,'#aa7845')+box(-3,54.24,6,6.76,'#aa7845');
     for(const [x,y,s]of [[0,-154,'PV1'],[150,-154,'PV2'],[-29,119,'Rover'],[108,-40,'Yard'],[0,-9,'Habitat']])txt+=label(x,y,s,10);
     txt+=line(155,-43,173,-30,ink,1)+label(176,-29,'Control',8,ink,'start');
     txt+=line(106,4,139,32,ink,1)+label(141,34,'Response',8,ink,'start');
     txt+=label(142,230,'ZC01  /  M23',10,teal,'start')+label(142,208,'28.27 acres',17,ink,'start')+label(142,189,'Image trace',9,blue,'start');
     txt+=line(-78,-245,-28,-245,ink,2)+label(-53,-257,'50 m',9);
   }else{
     b+=box(-74,-73,148,132,'#eef3f4',blue,.42);
     if(!access)txt+=label(-73,62,'148 × 132 m pad',3,blue,'start')+label(73,62,'N ↑',3,ink,'end')+line(-73,-76,-53,-76,ink,.55)+label(-49,-77,'20 m',2.55,ink,'start');
   }
   if(depth){
     b+=poly(g.toe,'#e2c9a1','#af7b39',site?.65:.21)+poly(g.rim,'#f4e7cf','#9e7947',site?.5:.15);
   }
   if(!roof||!depth){
     for(const r of g.paths)b+=line(...r,'#879fa6',site?1.7:.82);
     for(const [id,x,y,w,h,z]of g.bays){
       const active=plan&&id===room;
       b+=`<g data-room="${id}"><title>${id}</title>${box(x-w/2,y-h/2,w,h,active?'#e5a92d':z==='C'?ink:teal,'white',.17)}</g>`;
       if(active)rings+=box(x-w/2-.38,y-h/2-.38,w+.76,h+.76,'none','#983809',.42);
     }
   }
   if(site||roof){
     for(let i=0;i<g.racks.length;i++){
       const [k,x,y,w,d]=g.racks[i],ground=k.startsWith('PV');
       if(ground&&!site||!ground&&!depth)continue;
       if(roof){
         const [,l,s,u,v]=g.sweeps[i];b+=box(l,s,u-l,v-s,'none',amber,.16);
       }
       b+=box(x,y,w,d,blue);
     }
   }
   for(const [i,p]of g.lock.entries())b+=i?line(...p[0],...p[1],red,.22):poly(p,ink,ink);
   for(const r of g.rover)b+=poly(r,'#c3d1dc',ink,.14);
   for(const r of g.eva)b+=poly(r,'#fbcc77',amber,.15);
   if(access){
     b+=box(-3,54.24,6,6.76,'#c3d1dc',blue,.2);
     txt+=label(0,57,'Rover lane',.88)+label(-1,49.8,'Rover',1)+label(-3,42.4,'Outer chamber',1,ink,'end')+label(-3,39.5,'From core',1,ink,'end');
     txt+=label(6.2,42.55,'EVA port',1,ink,'start')+line(2.2,42.86,5.8,42.86,red,.17);
     txt+=label(18.5,55.1,'Three runs at 7.09%',1.25)+label(31.6,49.8,'Grade',1)+label(18.5,47,'27.60 m including landings',1,blue);
   }
   if(plan){
     for(const [k,x,y,l,s,u,v]of g.exits)b+=box(l,s,u-l,v-s,'#f9d8a0',amber,.23);
     for(const [j,r]of g.conflicts.entries()){
       rings+=box(r.west,r.south,r.east-r.west,r.north-r.south,red);
       txt+=label((r.west+r.east)/2,-49,'X'+(j+1),3,red);
     }
     for(const [x,y,s]of [[-51,48,'West · 22'],[51,48,'East · 22'],[0,-71,'South · 22'],[0,5.5,'Core · 16']])txt+=label(x,y,s,3);
   }
   if(roof){
     for(const [tag,x,y]of g.risers)b+=box(x-.6,y-.6,1.2,1.2,red),txt+=label(x,y+1.4,tag,2.1,red);
     if(depth)for(const [x,y,s]of [[-51,37,'378'],[51,37,'378'],[-22,7,'153'],[22,7,'153'],[0,-69,'468']])txt+=label(x,y,s,3);
   }
   if(site){
     for(const z of g.site)rings+=`<rect data-zone="${z.id}" x="${z.x}" y="${z.y}" width="${z.width}" height="${z.depth}" fill="transparent"><title>${z.use}</title></rect>`;
     txt+=label(-104,244,'N ↑',9);
   }
   return `<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${views.find(x=>x[0]===view)[1]} plan. Study north up. Use selector for details." viewBox="${bounds}" class="z27map"><g transform="scale(1 -1)">${b+rings+txt}</g></svg>`;
 }
 function drawings(){
   const site=view==='site',roof=view==='roof',plan=view==='habitat';
   const z=g.site.find(x=>x.id===focus),u=g.bays.find(x=>x[0]===room);
   const p=g.extent.find(r=>r.depth===depth);
   const title=site?'C-2701':roof?'C-2703':'A-2702';
   const choice=site?field('Inspect a site zone','zone',g.site.map(x=>[x.id,x.id+' · '+x.use]),focus):plan?field('Inspect a room','room',g.bays.map(x=>[x[0],x[0]+' · '+x[6]]),room):'';
   const card=site?`<h2>${z.use}</h2>${row('Plan dimensions',z.width+' × '+z.depth+' m')}${row('Assigned area',n(z.m2,0)+' m²')}${row('West and south coordinates',z.x+' / '+z.y+' m')}${row('Gap to trace',n(z.gap)+' m')}${hint('Hub-relative coordinates. The trace is an estimate from imagery. A field survey must establish the boundary, easements and setbacks.')}`:
    plan?`<h2>${esc(u[6])}</h2>${row('Room',room)}${row('Center X / Y',u[1]+' / '+u[2]+' m')}${row('Active trays',u[7]||'—')}${row('Nominal envelope',u[3]+' × '+u[4]+' m')}${hint('82 room envelopes match the material schedule and both plans. Select another room on the drawing or in the list.')}`:
    roof?`<h2>${depth?'Level cover':'Uncovered habitat'}</h2>${row('Upper modules',depth?'1,530':'0')}${row('Upper sweep drives',depth?108:0)}${row('Modeled crest',depth?n(p.topCover,4)+' m':'—')}${row('Highest brush',depth?n(p.topSite,3)+' m':'Ground only')}${row('Brush to rim, minimum',depth?n(g.minSweep.Rim)+' m':'—')}${hint('The two 4,256-panel fields remain in every case. Red points mark five separate air services with planned heights up to 10.50 m.')}`:
    `<h2>North transfer lock</h2>${row('Deck rise','1.5308 m')}${row('Ramp width','2.00 m')}${row('Rover approach','5.50 m')}${row('Track centerline',n(g.track.length,1)+' m')}${hint('The north sleeve connects to the rover. The east door reaches a separate ramp. Both use the same outer chamber. Neither counts as an independent escape route.')}`;
   const warn=site?['Response access is incomplete','The strip stops 1 m before the pad. The crew yard lies 8 m away and the control building 41 m away. A road tie, vehicle turns and gates remain open.']:
    plan?['Two ramp conflicts','X1 and X2 each mark 19.36 m² shared by two folded ramp studies. All 14 routes still need a verified discharge to grade.']:
    roof?['Support design is open','The STEP skin omits structure. The separate 0.92 m deck allowance would change heights, slopes, service and support locations.']:
    ['Check the approach','The nominal lane edge and walkway have only 0.05 m between them. Verify vehicle movement, assisted return, guardrails and traction.'];
   const legend=site?leg(teal,'Plot trace')+leg(blue,'Solar tables')+leg(amber,'Selected zone'):plan?leg(teal,'Farm bay')+leg(ink,'Core')+leg(amber,'Ramp study')+leg(red,'Overlap'):roof?leg(blue,'Panels')+leg(amber,'Brush travel')+leg(red,'Air service'):leg(blue,'Rover')+leg(amber,'EVA ramp')+leg(ink,'Lock');
   return `<div class="z27controls">${field('Drawing view','view',views,view)}${cover()}${choice}</div>
   <div class="z27split"><section class="z27figure"><div class="z27cap"><span>${title} · ${'Study north ↑'}</span>${file(title+'.dxf','DXF ↓')}</div>${map()}<div class="z27legend">${legend}</div></section>
    <aside class="z27side"><section class="z27card" aria-live="polite">${card}</section><div class="z27alert"><h3>${warn[0]}</h3><p>${warn[1]}</p></div><section class="z27card"><h3>Space on the pad</h3>${row('Habitat','130 × 121.24 m')}${row('Pad','148 × 132 m')}${row('West / east',n(p.west)+' / '+n(p.east)+' m')}${row('South / north',n(p.south)+' / '+n(p.north)+' m')}${hint(depth?'Margins use the cover toe. Verify retaining works and drainage.':'Margins use the bare habitat STEP including the apron.')}<div class="z27refs">${lk('#habitat/assembly/zucrow','3D site')}${lk('#control/building','Mission Control')}${lk('#habitat/operations','Crew safety')}</div></section></aside></div>
   <div class="z27pair"><section class="z27card"><h2>Site coordinates</h2><p>All drawings use meters from the central hub. Add 91 m east and 231 m north for the plot grid. The proposed fence follows only the outer trace of approximately ${n(g.perimeter,0)} m.</p>
   ${fold('Ten allocated zones',table('Zone dimensions',['ID','Use','Area m²','Gap to trace m'],g.site.map(r=>[r.id,r.use,n(r.m2,0),n(r.gap)])))}
   ${fold('Connections to verify',table('Edge gaps',['From','To','Plan gap m'],g.links.map(t=>[t.first,t.second,n(t.separation_m)]))+hint('A zero gap indicates touching edges. Access and grade remain open.'))}</section>
   <section class="z27card"><h2>Habitat access</h2><p>Three tunnels connect the west, east and south farms. The fourth leads north to the shared rover and EVA lock. The two yards remain separate.</p>
   ${fold('Four tunnel spans',table('Tunnel lengths',['Tunnel','Length m'],g.tunnels.map(t=>[t.tag,n(t.length)])))}
   ${fold('Southern ramp conflicts',table('Folded envelopes',['Pair','First','Second','Overlap m²'],g.conflicts.map((r,j)=>['X'+(j+1),r.first,r.second,n(r.m2)]))+hint('The 24.47 m straight study exceeds every 12 or 16 m opening. Folded rectangles show space claims only.'))}</section></div>`;
 }
 function engineering(){
    const w=g.winter.find(r=>r.depth===depth&&r.solar===weather),ds=g.daily.filter(r=>r[0]===depth&&r[1]===weather).slice(0,31),mm=v=>n(v/1000)+' MWh';
    const path=[w.start,...ds.map(r=>r[3])].map((v,i)=>[52+i*18,168-136*v/w.accessible]);
    const chart=`<svg class="z27chart" viewBox="0 0 640 205" role="img" aria-label="Working charge by day of December. Daily closing levels are shown in blue. Orange marks days with a shortfall.">
    ${[0,.5,1].map(f=>line(52,168-f*136,610,168-f*136,'#c1d2dc',1)+`<text x="43" y="${172-f*136}" text-anchor="end">${100*f}%</text>`).join('')}
    <polygon points="52,168 ${path.join(' ')} 610,168" fill="#daecf4"/><polyline points="${path.join(' ')}" stroke="${blue}" stroke-width="3" fill="none"/>
    ${ds.map((r,i)=>r[4]>.005?box(53+i*18,172,16,5,amber):'').join('')}
    ${[1,7,14,21,28,31].map(v=>`<text x="${52+18*v}" y="197" text-anchor="middle">${v}</text>`).join('')}</svg>`;
    const z=g.extent.find(a=>a.depth===depth),f=g.frame.filter(x=>x[0]==='Earth-'+depth+'-1'||x[0]==='Wet-'+depth+'-1'),sh=g.shell.filter(x=>x.depth===depth&&x.env!=='Vacuum');
    const res=g.resources.filter(r=>r.depth===depth);
    return `<div class="z27controls">${cover()}${field('December sunlight','weather',[['Reference','Reference year'],['Dim','Dim month · 71%']],weather)}</div>
      <div class="z27split"><section class="z27card"><div class="z27cap">December · Working battery</div>
      <h2>${w.short>0?mm(w.short)+' shortfall':'All modeled hours supplied'}</h2>
      <p>${n(w.panels,0)} panels at 440 W generate ${mm(w.decPV)} against ${mm(w.decLoad)} of December load. That covers <b>${n(w.pct,1)}%</b> before losses and storage.</p>
      ${chart}<div class="z27legend">${leg(blue,'End of day · usable charge')+leg(amber,'Days with unmet load')}</div>
      ${hint('A 90-day mission for six starts December 1. The model repeats an 8,760-hour year, keeps the farm running and includes cameras, two watch seats during the mission and weekly brush cycles. The working bank returns to its starting charge.')}
      ${fold('Daily energy checks',table('Daily charge',['Dec','Low MWh','Close MWh','Unmet MWh'],ds.map(r=>[r[2],n(r[5]/1000),n(r[3]/1000),n(r[4]/1000)])))}</section>
      <aside class="z27card"><h2>Working storage</h2>
      ${row('Nameplate',mm(w.working))}${row('Usable window',mm(w.accessible))}${row('Opening charge',mm(w.start))}${row('Lowest hour',mm(w.low))}${row('December close',mm(w.end))}${row('December hours short',w.shortHours)}${row('Full year shortfall',mm(w.yearShort))}
      ${hint('Total nameplate including protected banks is '+mm(w.allBanks)+'. The protected banks do not supply routine demand.')}
      <div class="z27alert"><h3>${w.short?'First missed load at hour '+w.firstHour:'Keep a backup plan'}</h3><p>${w.short?'The same power profile needs at least '+mm(w.nameplateFloor)+' of working nameplate to cover the repeating year with storage alone. That adds '+mm(w.addWorking)+' before a design margin.':'One reference year cannot establish reliability. Test lower sunlight, snow, outages and seasonal demand with metered data.'}</p></div></aside></div>
      <div class="z27pair"><section class="z27card"><h2>Cover loads</h2>
      ${depth?table('Alternative independent deck',['Case','Down MN','Mean kPa'],g.loads.filter(r=>r.depth===depth).map(r=>[r.case,n(r.total_kN/1000),n(r.mean_kPa)]))+`<p>The independent deck estimate covers the 10,603 m² level top. It includes the soil, upper panels, deck, snow and downward wind. The wet case adds ponded water. Check lateral wind, slopes and retaining works separately.</p>
      ${row('Surface in CAD',n(z.topCover,4)+' m')}${row('Highest sweep drive',n(z.topSite,3)+' m')}${row('Drive with trial deck lift',n(z.deckSensitivity,3)+' m')}${hint('The 0.92 m increase is a planning sensitivity. Reissue elevations and recheck the five air points, which reach 10.50 m.')}`:'<p>Without cover there is no fill, supporting deck or upper array. The two ground arrays remain in the model.</p>'}
      ${fold('Connected frame comparison',table('Stage 20 frame',['Case','Total down MN','Stress MPa','Peak mm'],f.map(r=>[r[0],n(r[1]),n(r[2]),n(r[3])]))+hint('Stage 20 assumes direct cover on the structural frame and 1 atm inside and outside for these rows. It includes the frame’s weight and projects a different area. Use one load path only.'))}</section>
      <section class="z27card"><h2>Pressure and supports</h2><p>The P11 trial uses 80 mm walls and 40 mm raised bands. The selected depth has <b>${sh.reduce((s,x)=>s+x.uplift,0)} negative reaction cases</b> across the two Earth exterior pressures. Restraint, joint and foundation behavior remain open.</p>
      ${table('Pressure differences',['Inside atm','Outside atm','Δ kPa','Door kN'],g.pairs.map(r=>[r.inside_atm,r.outside_atm,n(r.difference_kPa,3),n(r.outward_kN)]))}
      ${hint('Pressures are absolute. Force uses a 2.52 m² opening. Positive acts outward. Vacuum is a separate calculation. The lunar operating pressure still needs selection.')}
      ${lk('#habitat/whole','Assembly FEA and CFD')}</section></div>
      <section class="z27card"><h2>Evidence for self-sufficiency</h2>
       ${table('Operating evidence',['90 days','Calories vs menu','Net O₂ after losses','O₂ makeup','Water makeup'],res.map(r=>[r.mission==='base'?'Mature harvest':'West farm offline',n(r.kcal_pct,1)+'%',n(r.O2_after_losses_pct,1)+'%',n(r.O2_need_kg,1)+' kg',n(r.water_L,0)+' L']))}
       <p>The reference run starts with ${n(g.pantry,1)} kg of food stock and uses ${n(res[0].N2_need_kg,1)} kg of nitrogen makeup and ${n(res[0].CO2_feed_kg,1)} kg of CO₂ feed. The nutrition screen flags water in food, vitamins D and B12, choline, sodium, iodine and chloride. Confirm intake, supplements, recovery and resupply over complete crop cycles.</p>
       <p>In the Stage 20 west drying outage, 29 modeled zones reach saturation. The first crossing occurs at six minutes. Review independent drying and loss alarms before a crew trial.</p>
       <div class="z27refs">${lk('#habitat/sim','Mission cases')}${lk('#costs/operating','Operating budget')}${lk(slug+'/reviews','Acceptance evidence')}${file('Winter-check.csv','Energy calculations')}</div></section>`;
 }
 function reviews(){
   return `<div class="z27controls">${field('Review phase','group',[['All','All phases'],...g.stages.map(k=>[k,k])],'All')}
    <label>Search evidence<input id="z27query" type="search" placeholder="Try drainage or Z12"></label>${file('Evidence-register.csv','Download register ↓')}</div>
    <section class="z27card"><h2 id="z27count" aria-live="polite"></h2><p>Each entry names a proposed lead and the record needed for a decision. Document the responsible person, revision, reviewer and outcome in a private working copy. Only an authorized reviewer can close a finding.</p><div id="z27list"></div></section>
    <section class="z27card"><h2>Open material items</h2>${fold('31 unconfirmed lines from M23',table('Material issues',['ID','Scope','Review'],g.open))}<p>${file('Open-materials.csv','Item worksheet')} · ${lk('#habitat/materials','Full materials bill')} · ${lk('#costs/funding','Funding schedule')}</p></section>
    <section class="z27card"><h2>Review references</h2><p>Confirm jurisdiction, applicability and current requirements with each reviewer. No approval is implied.</p><div class="z27refs">${g.refs.map(([,n,url])=>outside(url,n)).join('')}</div></section>`;
 }
 function refresh(){
    const f=el27('group').value,q=el27('query').value.trim().toLowerCase();
    const hits=g.reviews.filter(r=>(f==='All'||r.stage===f)&&Object.values(r).join(' ').toLowerCase().includes(q));
    el27('count').textContent=hits.length+' of 24 open reviews';
    el27('list').innerHTML=hits.map(r=>fold(r.id+' · '+r.topic,`<div class="z27cap">${r.stage} / ${r.lead} / Packages ${r.packages}</div><p>${r.basis}</p><p><strong>Evidence needed</strong> · ${r.evidence}</p><div class="z27refs">${g.refs.filter(([k])=>r.refs.split(' ').includes(k)).map(([,n,u])=>outside(u,n)).join('')}</div>`)).join('')||'<p>No matching records. Try another term or phase.</p>';
 }
 function models(){
    const items=g.cad.filter(x=>x.Case==='All'||Number(x.Case)===depth);
    return `<div class="z27controls">${cover()}${file('STEP-register.csv','STEP register ↓')}</div>
     <section class="z27card"><h2>Assemble ${items.length} model files</h2><p>Use the original millimeter origins for the members below. Extract only the listed member from each ZIP. The ZC01 file already includes the control building and ground panels.</p>
     ${table('CAD package',['Model','Select from archive','Top m','Solids'],items.map(r=>[r.Role,`<a class="textlink" href="primary-habitat/${r.Archive}" download>${r.Member} ↓</a>`,n(r['Max Z'],4),+r.Solids?n(+r.Solids,0):'Open skin']))}
     <p>The plan drawings use meters. Multiply by 1,000 for STEP. The standalone control detail uses a local origin. Move it +147 m east and 46 m south for comparison only. It duplicates the site building.</p>
     <div class="z27refs">${lk('#control/building','Control building')}${lk('#habitat/assembly/zucrow','3D overview')}${lk('#habitat/materials','M23 quantities')}</div></section>
     <section class="z27card"><h2>Builder drawing index</h2><div class="z27refs">${file('C-2701.dxf','C-2701 · Site')}${file('A-2702.dxf','A-2702 · Rooms and exits')}${file('C-2703.dxf','C-2703 · Upper array')}${file('Room-match.csv','Room coordinates')}${file('Interfaces.csv','Access gaps')}${file('Stage27-Review.zip','All review records')}</div><p>Keep A-2301 for furniture, A-2302 for Mission Control and C-1701 for panel positions. These overlays flag coordination issues. Signed design drawings, survey information and inspection records remain open.</p></section>`;
 }
 function show(part){
   const current=pages.some(([id])=>part===id)?part:'';
   main.innerHTML=`<div class="sheet z27">${toolbar('Zucrow handover','ZR7 M23 habitat · ZC01 M23 site · Six crew',outside(root+'ASTRO-USA_Handover27.pdf','Handover brief','outline')+download(root+'Stage27-Review.zip','Review files','primary'),'ASTRO-USA  /  Stage 27')}
   <div class="z27notice"><b>Proposed location</b><span>Zucrow is the preferred plot we hope to secure and build on. It remains hypothetical, unconfirmed and unsecured. These plans are for review only.</span></div>
   <nav class="z27nav" aria-label="Handover sections">${pages.map(([k,name])=>`<a href="${slug+(k?'/'+k:'')}" ${current===k?'aria-current="page"':''}>${name}</a>`).join('')}</nav>
   <div id="z27body"></div><div class="z27footer">${lk('#site/zucrow/cover','Inspect cover and terrain')}<div class="z27refs">${lk('#site/zucrow','Full site map')}${lk('#costs/funding','Funding plan')}${lk('#plan/queue','Work plan')}</div></div></div>`;
   function draw(id){
      el27('body').innerHTML=current==='engineering'?engineering():current==='models'?models():current==='reviews'?reviews():drawings();
      if(current==='reviews'){el27('query').oninput=refresh;el27('group').onchange=refresh;refresh();return}
      el27('cover').onchange=e=>{depth=Number(e.target.value);draw('cover')};
      if(current==='engineering')el27('weather').onchange=e=>{weather=e.target.value;draw('weather')};
      if(!current){
        el27('view').onchange=e=>{view=e.target.value;draw('view')};
        if(el27('zone'))el27('zone').onchange=e=>{focus=e.target.value;draw('zone')};
        if(el27('room'))el27('room').onchange=e=>{room=e.target.value;draw('room')};
        main.querySelector('.z27map').onclick=e=>{
           const a=e.target.closest('[data-zone],[data-room]');
           if(!a)return;
           if(a.dataset.zone)focus=a.dataset.zone;
           else if(view==='habitat')room=a.dataset.room;
           else return;
           draw();
        };
      }
      if(id)el27(id).focus({preventScroll:true});
   }
   draw();
 }
 return {show};
})();
