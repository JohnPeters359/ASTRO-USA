'use strict';
const Reinforce=(()=>{
 const root='primary-habitat/reinforce/',id=k=>document.getElementById('r11'+k);
 const get=(n,t)=>download(root+n,t),table=(n,t)=>get(n+'.csv',t);
 const doc=()=>outside(root+'ASTRO-USA_P11.pdf','P11 report','outline')+get('P11-Review.zip','Review package');
 const names={Room:'Room barrel',Lock:'Rover and EVA lock',Hub:'Central hub'};
 const env={Earth:'Earth · 1 atm',Site:'Zucrow · 99.2 kPa',Vacuum:'Moon · vacuum',Mars:'Mars · 0.6 kPa','High Mars':'Mars · 1 kPa'};
 const method={Open:'Exposed',Bridge:'Independent deck',Soil:'Soil alone',Mapped:'Mapped PV · F-S06',Direct:'Full PV allowance',Side:'Full PV + side load',Half:'Half placement A','Other half':'Half placement B',Wet:'Wet soil + PV',Combined:'Wet + settlement · fixed',Tilt:'Wet + settlement · tilt',Settle:'5 mm settlement','Bridge wet':'Separate deck · fixed settlement'};
 const gas=['Evacuated · loss case','0.5 atm','8.2 psia · lunar A','10.2 psia · lunar B','1 atm','2 atm'];
 const options=(items,v)=>Object.entries(items).map(([k,t])=>`<option value="${k}" ${k==v?'selected':''}>${t}</option>`).join('');
 const select=(k,label,items,v)=>`<label>${label}<select id="r11${k}">${options(items,v)}</select></label>`;
 const lines=(m,fmt)=>m.map(([t,v,u,n=2])=>`<div><span>${t}</span><b>${fmt(v,n)} ${u}</b></div>`).join('');
 const paths=(k,e,d)=>[...new Set(P11_MODEL[k].rows.filter(v=>v[0]===e&&v[1]===d).map(v=>v[2]))];
 const lookup=(k,e,d,p,i)=>P11_MODEL[k].rows.find(v=>v[0]===e&&v[1]===d&&v[2]===p&&v[3]===i);
 const sheet=a=>`<section class="paper zafter"><div class="zey">Stage 19 revision · pressure structure</div><h2>P11 reinforced habitat</h2>
 <p>All 82 room barrels, the hub and the airlock use a continuous 80 mm aluminum wall. The full rings add 40 mm outward at their stations. The end plates and center divider are 170 mm thick. Import STEP geometry in millimeters. Keep the air volumes separate from material takeoffs.</p>
 <div class="zlinks">${a('#habitat/structure','Combined load cases')}${doc()}${get('ASTRO-USA_ZR7_P11.zip','P11 habitat STEP')}${get('P11-Sections.zip','Pressure shells and lock')}${get('Airlock-P11.zip','CFD air volumes')}${table('P11-rings','Ring locations')}${table('P11-masses','Barrel masses')}${table('P11-closures','End plates')}${table('P11-changes','Design decisions')}${a('#habitat/whole','Whole assembly FEA and CFD')}${a('#habitat/flow','View airflow results')}${table('P11-CFD','CFD inputs')}</div></section>`;
 function diagram(k,r){
   const b=P11_MODEL[k],X=z=>60+(z-b.start)*612/b.length;
   const bars=b.rings.map(([a,z,m])=>`<rect x="${X(a)}" y="90" width="${X(z)-X(a)}" height="124" fill="${m==='Hoop'?'#246772':'#956121'}" rx="2"/>`).join('');
   const n=b.rings.filter(a=>a[2]==='Hoop').length;
   const top=r[1]?`<path d="M36 43H696V68H36Z" fill="#a88864"/><text x="366" y="61" text-anchor="middle" fill="#fff">${r[1]} in above the hub · ${r[17]?'direct transfer':'separate structure'}</text>
    ${(r[17]?[100,231,366,501,632]:[36,696]).map(x=>`<path d="M${x} 68v${r[17]?16:152}m-6 -7l6 7 6 -7" stroke="#995511" fill="none" stroke-width="2.5"/>`).join('')}`:'<text x="366" y="60" text-anchor="middle" fill="#436276">Exposed structure</text>';
   return `<svg viewBox="0 0 732 266" role="img" aria-label="${n} complete rings on the ${names[k]}. End plates and opening bands shown in axial order.">
   <text x="366" y="24" text-anchor="middle" fill="#24445b">${k==='Hub'?'Vertical hub shown on its side · axial positions only':'Longitudinal view · ring stations to scale'}</text>
   ${k==='Hub'?'<text x="366" y="60" text-anchor="middle" fill="#436276">Base at left · roof at right</text>':top}
   <rect x="60" y="99" width="612" height="106" rx="3" fill="#cddee5"/>${bars}
   <path d="M60 103H672M60 201H672" stroke="#18394a" stroke-width="4"/>
   <path d="M60 99V205M672 99V205" stroke="#112f45" stroke-width="9"/>
   ${k==='Room'?'':`<rect x="${X(k==='Hub'?.9308:.765)}" y="124" width="${X(k==='Hub'?3.0308:1.965)-X(k==='Hub'?.9308:.765)}" height="55" fill="#fafafa" stroke="#a95e13" stroke-width="2"/><text x="${X(k==='Hub'?1.9808:1.365)}" y="158" fill="#774813" text-anchor="middle">Port</text>`}
   <path d="M60 232H672M60 226v12M672 226v12" stroke="#6c8698" fill="none" stroke-width="1.5"/>
   <text x="366" y="256" fill="#203743" text-anchor="middle">${b.length.toFixed(2)} m · ${n} complete rings</text></svg>`
 }
 function map(k,r,fmt){
   const raw=P11_MODEL[k].maps[r[4]],can=id('map'),ctx=can.getContext('2d');
   id('mapbox').hidden=!raw;
   if(!raw)return;
   const bytes=atob(raw),pal=[[15,47,76],[26,98,126],[19,149,143],[163,199,137],[247,204,92],[223,112,48],[155,42,33]];
   for(let i=0;i<bytes.length;i++){
     const v=bytes.charCodeAt(i),f=Math.min(5.99999,(v-1)/254*6),j=Math.floor(f);
     ctx.fillStyle=v?'rgb('+pal[j].map((a,q)=>Math.round(a+(pal[j+1][q]-a)*(f-j))).join(',')+')':'#f4f7f8';
     ctx.fillRect(i%64*16,Math.floor(i/64)*10,16,10);
   }
   id('scale').innerHTML=[0,.25,.50,.75,1].map(f=>`<span>${fmt(f*f*r[18],1)}</span>`).join('');
 }
 function page({frame,fmt,metrics,a}){
  frame('Reinforced shell','structure',`<div class="e16 b18 s19 r11">
    <div class="s19alert"><b>Engineering study only.</b> No pressure rating or approval for testing or occupancy. The cases below combine pressure, gravity and overhead loads on individual sections. The proposed Zucrow plot remains unsecured.</div>
    <div class="e16options r11controls">${select('part','Section',names,'Room')}${select('world','Outside · absolute',env,'Earth')}${select('gas','Inside · absolute',gas,1)}${select('cover','Cover above hub',{0:'Exposed',12:'12 inches',36:'36 inches'},36)}${select('path','Load path',{},'')}</div>
    <div class="r11presets"><span>Compare</span><button data-test="0">Dirt and mapped PV</button><button data-test="1">Wet soil · fixed</button><button data-test="2">Allow tilt</button><button data-test="3">Vacuum · 2 atm</button><button data-test="4">Separate deck</button></div>
    <div id="r11issue" class="s19alert" role="status" hidden></div>
    <div class="e16cards" id="r11cards"  aria-live="polite"></div>
    <div class="zgrid">
    <section class="paper s19plot"><div class="zey" id="r11section"></div><h2>Wall and ring layout</h2>
    <div id="r11drawing"></div><p id="r11detail"></p><p>The 80 mm skin stays continuous between openings. Teal bands add 40 mm within the existing envelope. Bronze marks a course interrupted by a door. The 170 mm end plates have their own bending check.</p>
    <div id="r11mapbox"><h3>Unwrapped equivalent stress · MPa</h3><canvas id="r11map" width="1024" height="420" aria-label="Unwrapped finite element stress at this load" role="img"></canvas><div class="s19color"></div><div id="r11scale" class="s19legend"></div>
    <p>Left to right follows the circumference. The positive axial end is at the top. White gaps mark ports. Each cell shows the highest sampled stress in its area. The scale changes with the case.</p></div>
    <div class="zlinks" id="r11field"></div></section>
    <aside class="zpanel"><div class="zey">One selected section</div><h2>Forces on the shell</h2>
    <div id="r11load" class="r11list"></div><p id="r11note"></p>
    <h3>Support reactions</h3><div id="r11reaction" class="r11list"></div><p id="r11warning"></p></aside></div>
    <section class="paper zafter"><div class="zey">Separate deck option · entire flat top</div><h2>What the cover supports must carry</h2><div id="r11deck"></div>
    <p>The five upper banks include 1,530 panels on 108 tables. The panels and racking total 53.55 t at an assumed 35 kg per module. The brush rails, moving heads and controls add 8.03 t, for a total of 604.15 kN under Earth gravity. Mapped reactions share that weight equally. The peak post case places the full moving head on the loaded support. The full flat deck spans a projected 10,603 m². The deck comparison assumes a uniform layer and excludes the side slopes. Its 0.92 m height increase would require a new exterior fit check. The existing mound remains the site reference.</p>
    <p>Panel posts are layout markers. The mapped case distributes each reaction over an assumed 1 m² footprint. Direct bearing on loose fill has no approval. Wind reversal, anchorage, lateral force, drainage and site soil data remain open.</p>
    <div class="zlinks">${a('#habitat/brush','Automatic solar brush')}${table('Top-force','Whole deck loads')}${table('PV-contact','Post reactions')}${table('Rack-bays','All 82 bays')}${table('Deck-beams','Deck spans')}${a('#site/zucrow/cover','Site and upper array')}</div></section>
    <section class="paper zafter"><div class="zey">Wall comparison · inward pressure</div><h2>Why the study uses 80 mm</h2><div id="r11buck"></div>
    <p>The thickness comparison uses a long, intact circular strip with no credit for rings. It takes one quarter of the ideal buckling estimate and compares it with 115% of the screening load. Both multipliers are study assumptions. The comparison also includes a separate ring with initial ovality, a stepped shell model and different mesh sizes.</p>
    <h3>How much the reinforcement changes the result</h3>
    <p>In a separate comparison at 2 atm inside and zero outside, the 80 mm hub with smooth walls reached 72.44 MPa and 6.72 mm of movement. With rings and the heavier port courses, those values fell to 36.97 MPa and 2.70 mm. Both runs use the same 160 mm mesh and Earth gravity. Select the mesh checks below for the finer runs.</p>
    <p>Corner peaks at the door openings still depend on the mesh. Joint details, leakage, fatigue, supports, thermal movement, buried contact and pressure hardware need further analysis and independent review. The operating range still requires qualification. Allow about 3,106 tonnes for the modeled aluminum barrels, rings and plates alone. Revisit foundations and transport before adopting this option.</p>
    <div class="zlinks">${table('Thickness','Wall sweep')}${table('P11-ovality','Nonlinear ring')}${table('Refinement','Mesh checks')}${table('Plate-proxies','End plates')}${table('Tilt-check','Support alternatives')}${a('#habitat/structure/p10','Earlier 20 mm study')}</div></section>
    ${sheet(a)}</div>`,doc());
  function render(){
    const k=id('part').value,e=id('world').value,d=+id('cover').value,p=id('path').value,i=+id('gas').value;
    const r=lookup(k,e,d,p,i),b=P11_MODEL[k],m=P11_INFO,wet=['Combined','Wet','Tilt','Bridge wet'].includes(p),deck=m.deck.find(q=>q[0]===(e==='Vacuum'?'Moon':e.endsWith('Mars')?'Mars':'Earth')&&q[1]===d&&q[2]===(wet?'Wet':'Nominal'));
    const separated=p.startsWith('Bridge'),v=p==='Mapped',tilt=m.tilt[r[4]];
    id('issue').hidden=!tilt;
    id('issue').textContent=tilt?'Support uplift · A bearing would lose contact. The restrained model calls for '+fmt(-Math.min(r[22],r[23]),1)+' kN of hold-down force. Check the tilt case before interpreting the shell stresses.':'';
    id('cards').innerHTML=[['Gas difference',fmt(r[5],2)+' kPa',r[5]<0?'Inward':r[5]>0?'Outward':'Balanced'],['Overhead on shell',fmt(r[17],1)+' kN',separated?'Deck carries cover':'Vertical only'],['Peak stress',fmt(r[18],2)+' MPa','Linear elastic'],['Peak movement',fmt(r[20],2)+' mm','Including support shift']].map(([a,u,l])=>`<div><span>${a}</span><strong>${u}</strong><small>${l}</small></div>`).join('');
    id('section').textContent=names[k]+'  /  P11  /  case '+r[4];
    id('drawing').innerHTML=diagram(k,r);
    id('detail').textContent=fmt(m.mass[k]/1000,2)+' tonnes for the cylindrical skin, rings and port course only. '+(k==='Room'?'The same section is used in 66 farm and 16 central bays.':k==='Lock'?'The outer chamber serves the rover connector and the east EVA exit.':'The vertical hub has opposite side openings.');
    map(k,r,fmt);
    id('field').innerHTML=table('P11-combined','All load cases')+get('P11-'+k+'-FE.zip','Section mesh and fields')+table('P11-supports','Farm footing loads');
    id('load').innerHTML=lines([['Barrel weight'+(k==='Hub'?' + lid':''),r[13],'kN'],['Soil or regolith',r[14],'kN'],['Snow and standing water',r[15],'kN'],['PV, brushes and wind',r[16],'kN'],['Overhead total',r[17],'kN'],['Soil at crown',r[7],'kPa'],['Lateral amplitude',r[11],'kPa']],fmt);
    id('note').textContent=!d?'No cover or upper panels.':separated?'The separate structure carries soil and panels. Its reactions are shown below.':(k==='Hub'?'Cover acts on the top plate. ':'A level mound leaves up to '+fmt(r[6],4)+' m of fill at the bare crown and grows deeper toward the sides. ')+(v?'F-S06 shares the highest mapped downward PV load. The calculation clips each post footprint to this room.':p==='Soil'?'This case isolates soil from the added weather and PV loads.':'The peak spread post pressure of '+fmt(r[8],2)+' kPa is repeated across the loaded projection as a stress test. This overstates the weight of the actual array.');
    id('reaction').innerHTML=lines(k==='Hub'?[['Base vertical',r[22],'kN']]:[['First restraint',r[22],'kN'],['Second restraint',r[23],'kN'],['Settlement',r[12],'mm']],fmt);
    id('warning').className=tilt?'s19alert':'';
    id('warning').textContent=tilt?'Uplift at a fixed end. Without a hold-down this assumption fails. Letting the end follow the tilt gives '+fmt(tilt[0],1)+' and '+fmt(tilt[1],1)+' kN. The joint still needs design.':(p==='Tilt'?'Ideal rotation follows the 5 mm settlement. Actual guides, travel and seals remain open. ':'')+'Reactions exclude loose equipment and farm loads. The support file includes separate allowances for the room.';
    id('deck').innerHTML=deck?`<div class="b18banks">${[['Soil',deck[7]],['PV and cleaners',deck[8]],['All vertical loads',deck[14]]].map(([u,t])=>`<div><b>${u}</b><strong>${fmt(t,1)} kN</strong></div>`).join('')}</div><p>${deck[0]} · ${deck[2]} · ${d} inches. The total includes deck mass and any snow, water and downward wind. This hypothetical deck is an alternative to loading the shell. Count the cover only once.</p>`:'<p>Choose a covered case to compare the total load carried by an independent deck.</p>';
    id('buck').innerHTML=`<p>For the ${names[k].toLowerCase()}, the adverse Earth check includes a fully depressurized interior, wet cover and upper panels. The combined screening demand is <b>${fmt(1.15*b.bound,2)} kPa</b> after the extra 15%. The reduced 80 mm ring estimate is <b>${fmt(b.critical,2)} kPa</b>. This comparison stays fixed when the operating controls change.</p>`;
  }
  function refresh(want){
    const keys=paths(id('part').value,id('world').value,+id('cover').value);
    const old=want||id('path').value;
    id('path').innerHTML=options(Object.fromEntries(keys.map(k=>[k,id('part').value==='Room'?method[k]:({Combined:'Wet + side load','Bridge wet':'Separate deck · wet'}[k]||method[k])])),keys.includes(old)?old:keys.includes('Direct')?'Direct':keys[0]);render();
  }
  for(const k of ['world','part','cover'])id(k).onchange=()=>refresh();
  for(const k of ['path','gas'])id(k).onchange=render;
  document.querySelectorAll('.r11presets button').forEach(bt=>bt.onclick=()=>{
    const j=+bt.dataset.test;id('part').value='Room';id('world').value=j===3?'Vacuum':'Earth';id('gas').value=j===3?5:1;id('cover').value=j===3?0:36;refresh(['Mapped','Combined','Tilt','Open','Bridge'][j])
  });
  refresh('Mapped');
 }
 return {page,sheet,lookup,paths,diagram};
})();
