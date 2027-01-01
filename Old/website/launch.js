
'use strict';
// Profiles are historical mission planning aids. Null always means unverified.
const LaunchMath=(()=>{
 function minGap(profile,z,d){
  for(let i=1;i<profile.length;i++){
   const [x,r]=profile[i-1],[x1,r1]=profile[i];
   if(z>=x&&z<=x1)return 1000*(r+(z-x)*(r1-r)/(x1-x)-d/2);
  }
  return null;
 }
 function evaluate(p,r,kg,kit,length=p.l){
  const {a,limits:L,ss,ng}=LAUNCH;
  const d=p.d+2*r,h=length+2*a.end,top=h+a.below;
  const m=Number.isFinite(kg)&&kg>0?kg*(1+kit):null;
  const delta=x=>m===null?null:x-m;
  return {d,length:h,top,road:(p.code==='S'?p.outD*Math.sin(Math.PI/a.sectors):p.d)+2*r,cg:a.below+h/2,
    m,ss:minGap(ss,top,d),ng:minGap(ng,top,d),ngMass:delta(L.ng),ngTLI:delta(L.ngtli),fh:delta(L.f2),lo:delta(L.moon[0]),hi:delta(L.moon[1])};
 }
 function section(d,w,t){
  const diag=Math.hypot(w,LAUNCH.a.height),id=d-2*t;
  return {diag,id,margin:500*(id-diag),gap:LAUNCH.a.pitch-d};
 }
 return {evaluate,section};
})();
const lxFmt=(v,n=2)=>v.toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n});
const lxDif=(v,n=1)=>v==null?'Unweighed':(v>=0?'+':'−')+lxFmt(Math.abs(v),n)+' kg';
const lxRadial=g=>g==null?'Above profile':(g<0?'−':'+')+lxFmt(Math.abs(g),1)+' mm';
function lxMarkup(){
 const {packages,refs,gates,tags}=LAUNCH;
 const root='primary-habitat/launch/',stem=root+'ASTRO-USA_Launch_Review';
 const link=(id,label)=>outside(root+id,label,'textlink');
 const pkgOptions=packages.map(p=>`<option value="${p.code}">${p.code} · ${p.title}</option>`).join('');
 const pick=(id,name,opts)=>`<label for="${id}">${name}</label><select id="${id}">${opts}</select>`;
 const slide=(id,name,min,max,value,step)=>`<label class="lxSplit" for="${id}">${name}<output id="${id}Out" for="${id}"></output></label><input id="${id}" type="range" min="${min}" max="${max}" value="${value}" step="${step}">`;
 return `<section class="lx">
 <div class="lxMain">
  <article class="lxDraft">
   <div class="lxTop"><h2>Will the bay fit?</h2><span>AXIAL SECTION &nbsp; / &nbsp; m</span></div>
   <div id="lxDrawing"></div>
   <div class="lxLegend"><span>Study envelope</span><span>Stowed hardware</span><span>Support reserve</span></div>
   <div class="lxStats" id="lxStats"></div>
  </article>
  <aside class="paper lxControls">
   <div class="lxSplit"><h2>Transport case</h2><button id="lxReset" class="textlink" type="button">Reset</button></div>
   ${pick('lxPkg','Module or packing option',pkgOptions)}
   <p id="lxExplain"></p>
   ${slide('lxRad','Restraint per side',0,700,100,10)}
   ${slide('lxLen','Stowed length',3,18,8.5,.01)}
   <label for="lxMass">Bare payload, kg</label>
   <input type="number" step="1" min="1" max="150000" inputmode="numeric" id="lxMass" placeholder="Unweighed">
   <p id="lxBasis"></p>
   ${slide('lxKit','Transport kit carried to landing',0,40,10,1)}
   <div id="lxOutcome" role="status"></div>
  </aside>
 </div>
 <div class="lxHeading"><div><span class="overline">01 &nbsp; / &nbsp; Limits by mission leg</span><h2>Check the mass after the hardware fits</h2></div>
 <div>${pick('lxLeg','Destination','<option value="moon">Moon</option><option value="mars">Mars</option><option value="earth">Purdue</option>')}</div></div>
 <div class="paper lxLeg"><div id="lxLegCopy"></div><div id="lxLegBars"></div></div>
 <div id="lxMatrix"></div>
 <p class="lxFine">Deltas are limit minus packed mass. Each vehicle and interface is independent. A positive difference leaves geometry, loads, center of gravity and delivery unresolved. Propellant and additional transfer hardware remain unallocated.</p>
 <div class="lxHeading"><div><span class="overline">02 &nbsp; / &nbsp; A-102 clearance</span><h2>Check the corners of the finished room</h2></div>${outside(stem+'.pdf#page=3','Section T-102','outline')}</div>
 <section class="paper lxSection"><div id="lxRoom"></div><div class="lxControls">
 ${pick('lxPlan','Cross section','<option value="0">4.30 m shell · 12 × 8 ft room</option><option value="1" selected>4.30 m shell · 3.20 m wide</option><option value="2">4.70 m shell · 12 × 8 ft room</option>')}
 ${slide('lxWall','Radial wall and services',0,250,120,5)}
 <div id="lxCorners" role="status"></div><p>Independent of the transport case. This ideal rectangle is centered. Floor supports, racks, tolerances, door swings and service paths need a physical mock-up.</p>
 </div></section>
 <div class="lxHeading"><div><span class="overline">03 &nbsp; / &nbsp; Route and handover</span><h2>From the shipping frame to the site</h2></div>${download(root+'Handover-checks.csv','Open checks')}</div>
 <div class="paper lxChecks"><div id="lxGateButtons" class="lxButtons">${gates.map(([id,name],i)=>`<button type="button" data-idx="${i}" aria-pressed="${!i}">${id} &nbsp; ${name}</button>`).join('')}</div><div id="lxGate" aria-live="polite"></div></div>
 <div class="lxHeading"><div><span class="overline">04 &nbsp; / &nbsp; Review package</span><h2>Drawings and evidence</h2></div>
 ${download(stem+'.zip','Complete set')}</div>
 <div class="paper lxDocs"><p><b>Baseline sheets</b> &nbsp; The downloads keep the published assumptions. Changes above apply only to this page. Pilot and expanded layouts have ${tags.filter(t=>t[0]==='pilot').length} and ${tags.filter(t=>t[0]==='expanded').length} transport positions respectively. Both include a hub and airlock. The access void and detached ground buildings are excluded.</p>
 <div class="subnav">${outside(stem+'.pdf','6-sheet review PDF','outline')}${download(root+'Transport-register.csv','Every position')}${download(root+'Package-options.csv','All packing options')}${download(root+'Clearance-study.csv','Section calculations')}</div>
 <div class="subnav">${['T-101','T-102','T-103'].map(t=>link(t+'.dxf',t+' DXF')).join('')}${link('Envelope-stations.csv','Profile stations')}${link('Launch-sources.csv','Source register')}<a href="#site/zucrow" class="textlink">Zucrow plan</a><a href="#plan/queue" class="textlink">Review queue</a></div>
 <details><summary>Sources and limitations</summary>${refs.map(([id,source,detail,url])=>`<p>${outside(url.startsWith('..')?root+url:url,id+' · '+esc(source))} &nbsp; ${esc(detail)}</p>`).join('')}</details>
 <p class="lxFine">Transport study P01 · Review use only. The PDF uses 36 × 24 in sheets. T-series DXF drawings use metres. The separate campus drawings use feet. No fabrication, occupancy, lifting or flight release.</p></div></section>`;
}

function lxRoom(){
 const {a}=LAUNCH,fmt=lxFmt;
 const i=+el('lxPlan').value,r=+el('lxWall').value,d=i===2?4.7:4.3,w=i===1?a.width2:a.width;
 const v=LaunchMath.section(d,w,r/1000),k=60,h=a.height,ok=v.margin>=0;
 el('lxWallOut').textContent=r+' mm';
 el('lxRoom').innerHTML=`<svg role="img" aria-label="${fmt(d)} metre shell, ${fmt(v.margin,1)} millimetre radial margin" viewBox="0 0 432 326">
 <circle cx="216" cy="162" r="${d*k/2}" fill="#e0ecf5" stroke="#265478" stroke-width="2"/><circle cx="216" cy="162" r="${v.id*k/2}" fill="#fff" stroke="#265478" stroke-dasharray="5 3"/>
 <rect x="${216-w*k/2}" y="${162-h*k/2}" width="${w*k}" height="${h*k}" fill="${ok?'#dcf3ea':'#fee3d7'}" stroke="${ok?'#006b5f':'#a33e2e'}" stroke-width="2"/>
 ${[-1,1].flatMap(i=>[-1,1].map(j=>`<circle cx="${216+i*w*k/2}" cy="${162+j*h*k/2}" r="4.5" fill="${ok?'#006b5f':'#a33e2e'}"/>`)).join('')}
 <text x="216" y="149" text-anchor="middle" font-weight="700" font-size="18">${fmt(w,3)} × ${fmt(h,3)} m</text><text x="216" y="181" text-anchor="middle" font-size="14">${fmt(v.diag,4)} m diagonal</text></svg>`;
 el('lxCorners').innerHTML=`<strong class="${ok?'lxOk':'lxOver'}">${fmt(Math.abs(v.margin),1)} mm ${ok?'left at each corner':'outside the clear wall'}</strong><p>Inside diameter ${fmt(v.id,3)} m. Bare shells leave ${fmt(v.gap*1000,0)} mm between them on 4.80 m centers.</p>`;
}
function lxDiagram(v,p){
 const k=19,zero=413,axis=z=>zero-z*k,top=axis(v.top),w=v.d*k;
 const label=(x,y,t,col='#eaf2fe',s=14,weight=400)=>`<text text-anchor="middle" x="${x}" y="${y}" fill="${col}" font-size="${s}" font-weight="${weight}">${t}</text>`;
 const draw=(profile,x,name,sub,gap)=>{
   const points=[...profile.map(([z,r])=>[x-r*k,axis(z)]),...[...profile].reverse().map(([z,r])=>[x+r*k,axis(z)])];
   const ok=gap!==null&&gap>=0,edge=ok?'#70e5cb':'#ffaf8f';
   const side=x+w/2+13;
   return `<path d="M${points.map(p=>p.join(' ')).join(' L')}Z" fill="#4178a6" fill-opacity=".32" stroke="#90c4f3" stroke-width="2"/>
   <path d="M${x} ${axis(profile.at(-1)[0])} V${zero}" stroke="#94aecc" stroke-dasharray="5 5"/>
   <rect x="${x-w/2}" y="${axis(.40)}" width="${w}" height="${.4*k}" fill="#ffc341"/>
   <rect x="${x-w/2}" y="${top}" width="${w}" height="${v.length*k}" fill="${edge}" fill-opacity=".35" stroke="${edge}" stroke-width="2"/>
   <rect x="${x-p.d*k/2}" y="${top+.15*k}" width="${p.d*k}" height="${(v.length-.3)*k}" rx="4" fill="#102d3c" stroke="${edge}"/>
   ${Array.from({length:3},(_,i)=>`<path d="M${x-p.d*k/2} ${top+(v.length*.5+(i-1)*.30*v.length)*k} h${p.d*k}" stroke="${edge}" stroke-opacity=".6"/>`).join('')}
   <circle cx="${x}" cy="${axis(v.cg)}" r="13" fill="${edge}"/>${label(x,axis(v.cg)+5,p.code,'#0c2234',14,700)}
   <path d="M${side-5} ${top} h10 m-5 0 V${zero} m-5 0 h10" stroke="#b9cfe0"/>
   <g transform="translate(${side+16} ${(top+zero)/2}) rotate(-90)">${label(0,0,lxFmt(v.top)+' m','#f4f7fc',13)}</g>
   ${label(x,443,name,'#ffffff',18,700)}${label(x,465,sub,'#bbd0e0',13)}
   ${label(x,497,gap==null?'Beyond height¹':lxRadial(gap)+' radial',edge,16,700)}`;
 };
 return `<svg viewBox="0 0 608 517" role="img" aria-label="${esc(p.title)}, top ${lxFmt(v.top)} metres. Starship ${lxRadial(v.ss)}. New Glenn high capacity ${lxRadial(v.ng)}.">
 ${Array.from({length:11},(_,i)=>`<path d="M48 ${axis(i*2)}H590" stroke="#8da9c6" stroke-opacity=".19"/>${label(25,axis(i*2)+5,String(i*2),'#c0cfdd',13)}`).join('')}
 ${draw(LAUNCH.ss,177,'Starship','2020 profile',v.ss)}
 ${draw(LAUNCH.ng,450,'New Glenn','2018 high capacity',v.ng)}
 </svg>`;
}
function lxResults(v,p,kit){
 const L=LAUNCH.limits,leg=el('lxLeg').value,fmt=lxFmt;
 const earth=leg==='earth',moon=leg==='moon',q=earth?v.road:v.m;
 const rows=earth?[['Road width reference',LAUNCH.a.road]]:moon?[['GS3 7×2 · lunar injection',L.ngtli],['Lunar cargo · low case',12000],['Lunar cargo · high case',15000]]:[['Falcon Heavy · Mars trajectory',16800],['Mars · study threshold',L.mars]];
 const header=earth?'Check the complete vehicle width':moon?'What can reach the lunar surface?':'Arrival and landing are separate checks';
 const body=earth?`The load alone measures ${fmt(v.road,3)} m ${p.code==='S'?'with the panel laid flat':'across'}. Screen the trailer, edge protection and route against Indiana requirements [16–17]. A carrier must verify the entire combination.`:
  moon?`NASA’s 2024 cargo concepts span 12–15 t [13]. At ${kit}% added mass, the bare payload targets are ${fmt(12000/(1+kit/100),0)}–${fmt(15000/(1+kit/100),0)} kg. The GS3 injection figure [08] is a separate transfer scenario. No lander service is assigned.`:
  'Mars trajectory mass [10] must also cover mission hardware. A 20 t comparison illustrates the scale of a human-class entry, descent and landing study [14]. No verified surface allocation exists.';
 el('lxLegCopy').innerHTML=`<h3>${header}</h3><p>${body}</p>`;
 const scale=Math.max(q||0,...rows.map(x=>x[1]))*1.06;
 el('lxLegBars').innerHTML=rows.map(([t,b])=>`<div class="lxBar">
 <div class="lxSplit"><b>${t}</b><span>${fmt(b,earth?4:0)} ${earth?'m':'kg'}</span></div>
 <div class="lxTrack"><div style="width:${100*(q??0)/scale}%;background:${q>b?'#b84e31':'#087669'}"></div><i style="left:${100*b/scale}%"></i></div>
 <p class="${q===null?'':q>b?'lxOver':'lxOk'}">${q==null?'Enter a mass to compare':fmt(Math.abs(q-b)*(earth?1000:1),1)+(earth?' mm':' kg')+(q>b?' over':' remaining')}</p></div>`).join('')+`<p class="lxFine">Bar shows ${earth?'load width':'packed mass'}. The line marks the comparison value.</p>`;
 const mass=b=>lxDif(v.m===null?null:b-v.m);
 el('lxMatrix').innerHTML=missionTable(['Launcher','Radial gap','Mass comparison','Evidence needed'],[
 ['Starship',lxRadial(v.ss),'Over 100 t to low Earth orbit in the 2020 guide','Current access opening, payload release and offload path [05]'],
 ['New Glenn HC',lxRadial(v.ng),v.m!==null&&v.m<L.ngmin?'Below 2,300 kg single-manifest minimum':lxDif(v.ngMass)+' vs 37.2 t interface','Current provider drawing and separation kit. Straight section only [06–07]'],
 ['Falcon Heavy','CAD needed',mass(L.f1)+' / '+mass(L.f2)+' vs 10.885 / 19.05 t','Fitting selection, exact payload volume and center of gravity [09–10]'],
 ['SLS Block 1','Unallocated','No dedicated bay mass credited','Confirm mission allocation. Block 1B was canceled [11–12]']
 ]);
}
function launchStudy(host){
 host.innerHTML=lxMarkup();
 const {a,packages,gates}=LAUNCH;
 const current=()=>packages.find(p=>p.code===el('lxPkg').value);
 function showGate(i){
  const [id,stage,owner,evidence,limit]=gates[i];
  for(const b of el('lxGateButtons').querySelectorAll('button'))b.setAttribute('aria-pressed',String(+b.dataset.idx===i));
  el('lxGate').innerHTML=`<div class="overline">OPEN &nbsp; / &nbsp; ${esc(owner)}</div><h3>${id} &nbsp; ${esc(stage)}</h3><p>${esc(evidence)}</p><p><b>Hold if</b> &nbsp; ${esc(limit)}.</p>`;
 }
 el('lxGateButtons').onclick=e=>{const b=e.target.closest('button');if(b)showGate(+b.dataset.idx)};
 showGate(0);
 el('lxPlan').onchange=lxRoom;el('lxWall').oninput=lxRoom;lxRoom();
 function refresh(){
  const p=current(),kg=+el('lxMass').value,kit=+el('lxKit').value,r=+el('lxRad').value,length=+el('lxLen').value;
  const v=LaunchMath.evaluate(p,r/1000,kg<=150000&&Number.isInteger(kg)?kg:null,kit/100,length);
  el('lxRadOut').textContent=r+' mm';el('lxKitOut').textContent=kit+'%';el('lxLenOut').textContent=lxFmt(length)+' m';
  el('lxExplain').textContent=p.note;
  el('lxBasis').textContent=v.m===null?(el('lxMass').value?'Use a whole number between 1 and 150,000 kg.':'Mass unknown. Enter a study value to compare.'):(p.kg===kg?'ISS reference ['+p.ref+']. Replace with weighed mass.':'Your study value. No measurement recorded.');
  el('lxDrawing').innerHTML=lxDiagram(v,p);
  el('lxStats').innerHTML=[['Packed Ø',lxFmt(v.d,3)+' m'],['Length',lxFmt(v.length)+' m'],['Packed mass',v.m===null?'Unknown':lxFmt(v.m/1000)+' t']].map(([t,val])=>`<div><span>${t}</span><b>${val}</b></div>`).join('');
  const above=v.ng===null||v.ss===null,wide=v.ss<0||v.ng<0;
  el('lxOutcome').innerHTML=`<b>${above?'Beyond a modeled height':wide?'Radial interference':'Inside both study outlines'}</b><p>${above?'¹ The New Glenn nose is excluded. Verify the full geometry. ':''}Top ${lxFmt(v.top)} m including a 0.40 m base and 0.15 m per end. ${length===p.l?'':'Custom length. '}Launch and landing remain unverified.</p>`;
  lxResults(v,p,kit);
 }
 function preset(){const p=current();el('lxMass').value=p.kg??'';el('lxLen').value=p.l;refresh()}
 el('lxPkg').onchange=preset;
 for(const id of ['lxLen','lxRad','lxKit','lxMass'])el(id).oninput=refresh;
 el('lxLeg').onchange=refresh;
 el('lxReset').onclick=()=>{el('lxPkg').value='R';el('lxRad').value=a.r*1000;el('lxKit').value=a.kit*100;el('lxLeg').value='moon';preset()};
 preset();
}
