'use strict';
const Whole20=(()=>{
 const data=ASSEMBLY20;
 const folder='primary-habitat/flow/';
 const dl=(p,t)=>download(folder+p,t);
 const docs=()=>outside(folder+'ASTRO-USA_Assembly20.pdf','Assembly report','outline')+dl('Stage20-Review.zip','Review package');
 const titles={Duty:'Earth · train A',Backup:'Earth · train B',Moon:'Moon A · train A',West:'West dryers off',Off:'All fans off',Coarse:'Duty · coarse grid',Fine:'Duty · fine grid',WestFine:'West dryers off · fine grid','Pair-36':'Two tunnel piers','Pier-36':'All proposed piers','Pier-12':'All piers · 12 in',Settle:'5 mm settlement',Suction:'Upward wind','Soft-feet':'Half spring stiffness','Stiff-feet':'Double spring stiffness'};
 const fields={FEA:[['Total displacement','mm',2],['Downward movement','mm',2],['Equivalent section stress','MPa',2],['Bending moment','kN·m',1]],CFD:[['Mean air speed','m/s',3],['Peak hourly CO₂','mmHg',2],['Peak moisture at 22 °C','%',1],['Original air remaining','%',1],['Startup temperature rise','K',2]]};
 const pal=['#204a79','#1f74a5','#0b99a3','#58bda8','#d7d976','#f2ab50','#e06941','#be3941'];
 const id=n=>document.getElementById('whole'+n);
 const opts=a=>a.map(([k,t])=>`<option value="${k}">${t}</option>`).join('');
 const sel=(k,label,options='')=>`<label>${label}<select id="whole${k}">${options}</select></label>`;
 function title(key,r) {
    if(titles[key])return titles[key];
    return (r.Wet==='True'?'Wet Earth':r.World)+' · '+r['Cover in']+' in · '+(r['Inside absolute kPa']/101.325).toFixed(3).replace(/\.?0+$/,'')+' atm';
 }
 function page({frame,fmt,metrics,a},detail){
   frame('Whole habitat assembly','whole',`<div class="c20">
   <div class="cfpresets wholepresets"><span>Compare</span><button data-wh="Wet-36-1">36 in wet cover</button><button data-wh="Pair-36">Two tunnel piers</button><button data-wh="Moon-36-1">1 atm in vacuum</button><button data-wh="Duty">Normal ventilation</button><button data-wh="West">West dryers off</button><button data-wh="Off">All fans off</button></div>
   <div class="cfsel">${sel('Type','Analysis',opts([['FEA','Structural FEA'],['CFD','Airflow CFD']]))}${sel('Case','Load or operating case')}${sel('Field','Map value')}${sel('Tag','Inspect a location',opts(data.tags.map(([k,t],i)=>[i,k+' · '+t])))}</div>
   <div class="zgrid"><section class="paper cfmap"><div class="zey" id="wholeEyebrow"></div><h2 id="wholeTitle"></h2>
   <div id="wholeMap"></div><div class="wholebar"></div><div id="wholeScale"></div>
   <p id="wholeRead" class="cfsmall"></p></section>
   <aside class="zpanel"><div class="zey">Across 269 zones</div><h2 id="wholeCaseTitle"></h2>
   <div id="wholeValues"></div><div class="wholefocus" aria-live="polite"><div class="zey">Selected location</div><h2 id="wholeLocation"></h2><div id="wholeLocal"></div></div>
   <button id="wholeMax">Find highest value</button><p class="cfsmall" id="wholeNote"></p></aside></div>
   <section class="paper zafter"><div class="zey">Support alternatives · 36 inches of wet cover · 1 atm inside and out</div><h2>The long transfer tunnels move most</h2>
   <div class="cftable"><table><thead><tr><th>Support model</th><th>Seats</th><th>Peak movement</th><th>Location</th><th>Highest reaction</th><th>Location</th></tr></thead><tbody>${['Wet-36-1','Pair-36','Pier-36'].map((key,i)=>{const r=data.FEA[key].r;return `<tr><td><button data-wh="${key}">${['Baseline','Two tunnel piers','184 added piers'][i]}</button></td><td>${r['Active seats']}</td><td>${fmt(r['Peak displacement mm'],2)} mm</td><td>${r['Movement tag']}</td><td>${fmt(r['Max reaction kN'],0)} kN</td><td>${r['Reaction tag']}</td></tr>`}).join('')}</tbody></table></div>
   <p>One extra support at each long tunnel shifts the largest movement to the south wing. It also raises the largest support reaction. The 184-pier alternative places one seat at each gallery segment, side spine, transfer tunnel and dock sleeve. Neither alternative changes the construction drawings.</p>
   <div class="zlinks">${dl('Assembly-FEA.csv','73 load cases')}${dl('Assembly-zone-FEA.csv','Zone results')}${dl('Assembly-frame.zip','Frame VTK and reactions')}${dl('Assembly-refinement.csv','Mesh checks')}${a('#habitat/structure','Local shell FEA')}</div></section>
   <div class="zgrid"><section class="paper"><div class="zey">Six people · 37 lit bays · 29 dark bays</div><h2>Moisture reaches the galleries</h2>
   <p>All farm bays, central rooms, passages and the rover sleeve share one air domain. With west-wing drying offline, four rice bays reach the 22 °C saturation reference after six minutes on both grids. Gallery cells first reach it at 12 to 13 minutes. The model keeps tracking vapor demand after that point. It cannot predict liquid water or a safe outage time.</p>
   <p>Local room models resolve smaller features and different door conditions. Keep the isolated exercise and wheat cases when evaluating backup equipment.</p>
   <div class="zlinks">${dl('Assembly-CFD.csv','Airflow cases')}${dl('Assembly-zone-CFD.csv','Zone results')}${dl('Assembly-links.csv','362 connections')}${dl('Assembly-Duty.zip','Duty VTK')}${dl('Assembly-West.zip','Outage VTK')}${a('#habitat/flow','Room CFD')}</div></section>
   <aside class="zpanel"><div class="zey">Scope of the calculations</div><h2>What the maps represent</h2>
   <p>The equivalent frame connects the pressure vessels, passages and sleeve with elastic beam elements. The direct cover case includes the varying soil depth, panel and brush loads, and the assumed rack wind loading. It excludes slope loads and local shell details. The separate bridge concept has its own load path.</p>
   <p>The airflow study opens the internal hatches at equal pressure and closes all exterior boundaries, including the far end of the pressurized sleeve. It uses a coarser grid than the room studies. Neither model qualifies the habitat for pressure testing or occupancy.</p></aside></div></div>`,docs());
   let mode,key,k,current,hi,lo,best;
   const value=(n,q=k)=>{const [name,unit,dp]=fields[mode][q];return mode==='CFD'&&q===2&&n>=100?'≥100%':fmt(n,dp)+(unit==='%'?'':' ')+unit};
   function inspect(j){
     id('Tag').value=j;
     const z=current.z[j],[tag,t]=data.tags[j];
     const loc={Room:'Bay',Spine:'Spine',Tunnel:'Transfer tunnel',Hall:'Gallery',Dock:'Rover sleeve',Lock:'Airlock',Hub:'Hub'};
     id('Location').textContent=tag+' · '+loc[t];
     const items=fields[mode].map(([n],i)=>[n,value(z[i],i)]);
     if(mode==='CFD')items.push(['First saturation',z[5]?fmt(z[5],0)+' min':'None in 1 h']);
     id('Local').innerHTML=metrics(items);
     const u=id('Map');u.querySelectorAll('.picked').forEach(b=>b.classList.remove('picked'));
     const block=u.querySelector('[data-id="'+j+'"]');block.classList.add('picked');u.querySelector('svg').append(block);
     id('Read').textContent='Select a bay or passage to inspect it. The white outline marks '+tag+' at '+value(z[k])+'. Each color represents one zone. The scale updates with the case.';
   }
   function paint(){
     const r=current.r,fea=mode==='FEA',v=current.z.map(q=>q[k]);
     lo=Math.min(0,...v);hi=Math.max(...v);best=v.indexOf(hi);
     if(!fea&&k===1)lo=Math.min(...v);
     if(!fea&&k===2){lo=50;hi=100}if(!fea&&k===3)hi=100;
     const f=fields[mode][k];
     id('Eyebrow').textContent=fea?'3,187 frame elements  /  3,094 nodes':fmt(r.Cells,0)+' air cells  /  '+r['Pitch m']+' m grid';
     id('Title').textContent=f[0]+' · '+f[1];id('CaseTitle').textContent=title(key,r);
     const labels=fea?[['Cover',r['Cover in']+' in'+(r.Wet==='True'?' · wet':'')],['Inside / outside',fmt(r['Inside absolute kPa'],2)+' / '+fmt(r['Outside absolute kPa'],2)+' kPa'],['Total vertical load',fmt(r['Total down MN'],2)+' MN'],['Peak reaction',fmt(r['Max reaction kN'],0)+' kN'],['Largest movement',fmt(r['Peak displacement mm'],2)+' mm']]:
     [['Main flow',fmt(r['Supply m3h'],0)+' m³/h'],['Dryer flow',fmt(r['Dry m3h'],0)+' m³/h'],['Local peak CO₂',fmt(r['Peak 1h CO2 mmHg'],2)+' mmHg'],['First saturation',r['First saturation min']?r['First saturation min']+' min':'None in 1 h'],['Zones reaching saturation',r['Zones crossing saturation']+' / 269']];
     id('Values').innerHTML=metrics(labels);
     id('Note').textContent=fea?'Absolute pressures. Cover depth is measured above the hub. Section stress excludes concentrations at joints, cutouts and bearings.':'The airflow calculation covers 45 seconds of startup, then one hour of gas transport at the final 15-second mean flow.';
     const tags=data.tags.map(([tag,t,z,x,y,deg,L,R],j)=>{
       const i=Math.min(pal.length-1,Math.max(0,Math.floor(pal.length*(v[j]-lo)/Math.max(1e-8,hi-lo))));
       return `<g data-id="${j}" transform="translate(${x} ${-y}) rotate(${-deg})" fill="${pal[i]}"><title>${tag} · ${value(v[j])}</title>${t==='Hub'?'<circle r="2.09"/>':`<rect x="${-L/2}" y="${-R}" width="${L}" height="${R*2}" rx=".32"/>`}</g>`;
     });
     id('Map').innerHTML=`<svg viewBox="-71 -56 142 131" role="img" aria-label="P11 connected habitat. West and east wings flank the central habitat. The south wing is below the core and the rover port is north."><defs><pattern id="abgrid" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 5V0H5" fill="none" stroke="#24445a" stroke-width=".12"/></pattern></defs><rect x="-72" y="-56" width="144" height="132" fill="url(#abgrid)"/><g fill="#ccdfeb" font-size="2.2" text-anchor="middle" font-weight="bold" letter-spacing=".18"><text x="0" y="-50">ROVER PORT</text><text x="-50" y="-37.5">WEST · 22</text><text x="50" y="-37.5">EAST · 22</text><text x="0" y="71.5">SOUTH · 22</text><text x="-11" y="-34">CORE</text><text x="61" y="-48">N ↑</text><path d="M0 -2.75V2.75" stroke="#84aebe" stroke-width="1.2"/><path d="M-63 64v1h20v-1" fill="none" stroke="white" stroke-width=".32"/><text x="-53" y="69">20 m</text></g>${tags.join('')}</svg>`;
     id('Scale').innerHTML=[0,.25,.5,.75,1].map(t=>`<span>${fmt(lo+t*(hi-lo),f[2])}</span>`).join('');
     id('Map').onclick=e=>{const a=e.target.closest('[data-id]');if(a)inspect(+a.dataset.id)};
     document.querySelectorAll('[data-wh]').forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.wh===key)));
     inspect(best);
   }
   function set(t,s){
     mode=t;id('Type').value=t;
     id('Case').innerHTML=opts(Object.entries(data[t]).map(([key,o])=>[key,title(key,o.r)]));key=s;
     current=data[t][s];id('Case').value=s;
     k=t==='FEA'?0:2;
     id('Field').innerHTML=opts(fields[t].map(([n],i)=>[i,n]));id('Field').value=k;paint();
   }
   const jump=s=>set(Object.hasOwn(data.FEA,s)?'FEA':'CFD',s);
   document.querySelectorAll('[data-wh]').forEach(b=>b.onclick=()=>jump(b.dataset.wh));
   id('Type').onchange=e=>jump(e.target.value==='FEA'?'Wet-36-1':'Duty');
   id('Case').onchange=e=>{key=e.target.value;current=data[mode][key];paint()};
   id('Field').onchange=e=>{k=+e.target.value;paint()};
   id('Tag').onchange=e=>inspect(+e.target.value);
   id('Max').onclick=()=>inspect(best);
   jump(Object.hasOwn(data.FEA,detail)||Object.hasOwn(data.CFD,detail)?detail:'Wet-36-1');
 }
 return {page,docs,title};
})();
