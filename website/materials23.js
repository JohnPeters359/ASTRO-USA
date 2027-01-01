'use strict';
const Materials23=(()=>{
 const path='primary-habitat/materials/',base='#habitat/materials',M=MATERIAL23;
 const dl=(k,n)=>download(path+k,n),doc=(k,n)=>outside(path+k,n,'outline');
 const stats=items=>`<div class="mtStats">${items.map(([v,t])=>`<div><b>${v}</b>${t}</div>`).join('')}</div>`;
 function sheet(a){return `<section class="paper zafter"><div class="zey">Stage 23 · M23</div><h2>Materials and Mission Control</h2>
 <div class="zlinks">${a(base,'Search the bill') }${a('#costs','Capital estimate')}${a(base+'/rooms','Room schedule') }${a('#control/building','Explore Mission Control') }${doc('ASTRO-USA_Materials23.pdf','Design review')}${dl('Mission-Control-M23.zip','Control building STEP')}${dl('A-2302.dxf','Control building DXF')}${dl('A-2301.dxf','Habitat DXF')}${dl('Materials.csv','Master CSV')}${dl('Stage23-Review.zip','Review files')}</div></section>`}
 function page({frame,a,fmt},detail){
    const rooms=detail==='rooms'||Object.hasOwn(M.names,detail),mc=detail==='MC',initial=rooms&&detail!=='rooms'?detail:'';
    const cats=rooms?['Core','West','East','South']:unique(M.bill.map(q=>q[1]));
    const active=rooms?'rooms':mc?'MC':'';
    const sel=(id,label,list,all)=>`<label>${label}<select id="${id}">${opts(list,all)}</select></label>`;
    const summary=rooms?[['82','Rooms on one level'],['2,141.18 m²','Nominal room decks'],['1,077.12 m²','Active tray canopy'],['75','Room camera brackets']]:[['21,840','Habitat solids'],['660','Farm racks'],['10,042','440 W panels with cover'],['48 m²','Ground building footprint']];
    frame(rooms?'Room and area schedule':'Materials and supplies','materials',`
    <nav class="mtBar" aria-label="Materials sections">${[['','Full bill'],['rooms','Room schedule'],['MC','Mission Control']].map(([k,n])=>`<a href="${base}${k?'/'+k:''}" ${active===k?'aria-current="page"':''}>${n}</a>`).join('')}${a('#costs/ledger','Cost details')}${a('#control/building','Explore building')}${a('#habitat','Habitat CAD')}</nav>
    ${stats(summary)}
    <section class="paper zafter">
    <p>${rooms?'Each nominal room deck is 3.20 × 8.16 m before clipping to the floor outline and deducting fixtures. Areas exclude galleries, tunnels, hub and airlock. Crop canopy is stacked. Travel distances end at thresholds.':'Choose a cover depth to keep equipment alternatives separate. Quantities include listed spares. References describe equipment counted elsewhere or operating flows. Open items still need measurements, engineering or quotes. The 90-day mass balance uses the 12-inch case.'}</p>
    <div class="mtFilters"><label>Search<input type="search" id="mtQuery" placeholder="${rooms?'Room, crop or camera':'Name, line or location'}"></label>
    ${sel('mtCategory',rooms?'Area':'Package',cats,rooms?'All areas':'All packages')}
    ${rooms?'':sel('mtBasis','Basis',['Counted','Allowance','Reference','Open','Option'],'All entries')+'<label>Cover<select id="mtDepth"><option value="">All cases</option><option value="0">Exposed</option><option value="12">12 inches</option><option value="36">36 inches</option></select></label>'}</div>
    <div class="mtPages"><span id="mtCount" role="status"></span><button id="mtBack">Previous</button><button id="mtNext">Next</button><button id="mtClear">Clear filters</button></div>
    <div id="mtResults" class="mtList"></div><div class="mtPages"><span id="mtTail"></span><button id="mtPrev2">Previous</button><button id="mtNext2">Next</button></div>
    <div class="zlinks">${dl('Materials.csv','All lines')}${dl('Room-index.csv','All rooms')}${dl('Watch-mounts.csv','3,987 monitoring points')}${dl('Camera-coverage.csv','Camera placement')}${dl('Terminal-check.csv','Air vent checks')}${dl('Stage23-Review.zip','Full review')}</div></section>
    <div class="mtNote zafter"><section class="paper"><h2>Air backup</h2><p>Train A in ECL-01 and train B in C-A6 each have two CO₂ removal units and one oxygen generator. Each train has a nominal margin of 0.224 kg of CO₂ per day and 2.798 kg of oxygen per day at the reference loss rate. A 0.1% daily leak leaves one generator short by 0.907 kg per day.</p>
    <p>The new B branch still starts at PW-01. Separate storage, power, isolation, cooling and testing remain open. The 72-hour reserve is separate.</p><div class="zlinks">${a('#habitat/flow','Airflow study')}${dl('Feed-B.csv','Second feed')}</div></section>
    <section class="paper"><h2>What changed in M23</h2><p>Service rooms now include 60 equipment positions. All 66 farm bays include paired drying and control equipment. The updated geometry clears the 592 room vent planes checked. Another 32 faces are outside the room check.</p>
    <p>The new equipment changes modeled displacement by +${fmt(M.summary.delta,2)} m³. The earlier structural and flow studies have not been repeated for M23. Thresholds still need routes to grade.</p>
    <div class="zlinks">${a('#habitat/whole','Earlier whole assembly study')}${a('#habitat/operations','Crew safety')}</div></section></div>`,doc('ASTRO-USA_Materials23.pdf','Review PDF')+dl(rooms?'Room-index.csv':'Materials.csv',rooms?'Room CSV':'Master CSV'));
    const q=el('mtQuery'),category=el('mtCategory'),basis=el('mtBasis'),depth=el('mtDepth'),size=12;
    q.value=initial;if(mc)category.value='Mission Control';
    let page=0;
    function billRow([id,cat,name,where,qty,unit,sp,total,kind,cfg,rev,src,spec]){
       const how=cfg==='All'?'All layouts':cfg==='Covered'?'Both covers':cfg==='0'?'Exposed':cfg+' in cover';
       return `<article class="mtLine"><div><span class="mtId">${esc(id)}</span><small>${esc(cat)}</small></div><div><b>${esc(name)}</b><small>${esc(where)} · ${how}</small></div>
       <div><b class="${kind==='Open'?'mtWarn':''}">${qty===''?'Unresolved':Number(total).toLocaleString('en-US',{maximumFractionDigits:3})+' '+esc(unit)}</b><small>${kind}${sp?' · includes '+sp+' spare'+(sp>1?'s':''):''}</small></div>
       <div><span>${esc(spec)}</span><small>${esc(rev)} · <a href="primary-habitat/${src}.csv" download>${esc(src.split('/')[1])}</a></small></div></article>`
    }
    function roomRow([id,name,x,y,yaw,group,area,vol,delta,on,off,near,blocked,cam]){
       return `<article class="mtLine"><div><span class="mtId">${id}</span><small>${esc(group)}</small></div><div><b>${esc(name)}</b><small>Hub X ${x} · Y ${y} m · ${yaw}°</small></div><div><b>${fmt(area,2)} m²</b><small>${on?on+' active · '+off+' idle trays':'Core room'}</small></div>
       <div><span>Nearest threshold ${fmt(near)} m · Blocked route ${fmt(blocked)} m</span><small>${a('#habitat/assembly/bay/'+id,'Inspect CAD')} · ${a('#control/walk/'+id,'Walk inside')} · ${a('#control/ground/sensors/station/'+id,'Instruments')} · ${cam?a('#control/ground/cameras/'+cam,cam):'No camera'}</small></div></article>`
    }
    function refresh(){
       const words=strip(q.value).trim().split(/\s+/),zone=category.value,f=depth?.value;
       const rr=(rooms?M.rooms:M.bill).filter(r=>{
          const g=rooms?(r[0].startsWith('F-')?({E:'East',W:'West',S:'South'})[r[0][2]]:'Core'):r[1];
          if(zone&&g!==zone||basis?.value&&r[8]!==basis.value||f&&r[9]!=='All'&&r[9]!==f&&!(f!=='0'&&r[9]==='Covered'))return false;
          const content=strip(r.join(' '));return words.every(w=>content.includes(w))
       });
       page=Math.max(0,Math.min(page,Math.ceil(rr.length/size)-1));
       const i=page*size,count=rr.length?`${i+1}–${Math.min(rr.length,i+size)} of ${rr.length} ${rooms?'rooms':'lines'}`:'No matches. Clear a filter to try again.';
       el('mtCount').textContent=el('mtTail').textContent=count;
       el('mtResults').innerHTML=rr.slice(i,i+size).map(rooms?roomRow:billRow).join('');
       el('mtBack').disabled=el('mtPrev2').disabled=page===0;
       el('mtNext').disabled=el('mtNext2').disabled=i+size>=rr.length;
    }
    for(const input of [q,category,basis,depth].filter(Boolean))input.oninput=()=>{page=0;refresh()};
    el('mtClear').onclick=()=>{for(const i of [q,category,basis,depth].filter(Boolean))i.value='';page=0;refresh()};
    for(const [id,d] of [['mtBack',-1],['mtNext',1],['mtNext2',1],['mtPrev2',-1]])el(id).onclick=()=>{page+=d;refresh();if(id.endsWith('2'))q.scrollIntoView({block:'center'})};
    refresh();
 }
 return {page,sheet};
})();
