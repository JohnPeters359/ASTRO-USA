
'use strict';
// Stage 03. One local, unregistered coordinate frame per supplied image.
function siteStudy(route){
 const files='primary-habitat/site/drawings/',pdf=files+'ASTRO-USA_Site_Review.pdf';
 const options={pilot:'ADM pilot',expanded:'ADM expanded',discovery:'Discovery Park',zucrow:'Proposed Zucrow plot',drawings:'Drawing set'};
 const key=Object.hasOwn(options,route)?route:'pilot';
 const head='<div class="sheet sStudy">'+toolbar('Purdue site plans','Earlier site studies. Stage 27 focuses on the existing Zucrow plan only.',casesBar('earth'),'Stage 03  /  Site feasibility')+
 `<div class="snav"><nav class="seg" aria-label="Site plan">${Object.entries(options).map(([slug,name])=>`<a href="#site/${slug}" ${slug===key?'aria-current="page"':''}>${name}</a>`).join('')}</nav>
 <div class="actions">${outside(pdf,'Open PDF','outline')}${download(files+'ASTRO-USA_Site_Review.zip','Builder review ZIP','primary')}</div></div>`;
 const warn=`<div class="note">${ico('Info')}<p><b>Preliminary drawings for feasibility and budgeting only.</b> The <a href="#mission/layout" class="textlink">connected layout study</a> adds galleries at both ends of each bay and supersedes the simplified habitat fit shown here. The site traces come from team imagery. Field survey, property rights, design reviews and approvals remain open. No construction, procurement or staking release. <a href="#site/drawings" class="textlink">Review drawing status</a></p></div>`;
 if(key==='drawings'){
    const panel=(title,extension)=>`<div class="paper"><h2>${title}</h2>${SITE_FILES.filter(([p])=>p.endsWith('.'+extension)).map(([p])=>{
       const n=p.split('/').pop().split('.')[0];return `<a class="sdoc" href="${p}" download><span>${docnames[n]||n}</span><small>${extension.toUpperCase()} ${ico('Download',16)}</small></a>`;
    }).join('')}</div>`;
    main.innerHTML=head+warn+`<div class="sdocs">${panel('Editable CAD · 12 drawings','dxf')}${panel('Takeoffs and review forms','csv')}</div>
    <div class="paper"><h2>Review issue P02 · 14 sheets</h2><p>Use the PDF at 100% on 36 × 24 in ARCH D paper. The check bar should measure four inches. DXF model space uses one international foot per unit. C-101 through C-103 and A-101 share a local origin. C-108 and C-109 share the Zucrow frame. Other files use independent coordinates.</p>
    <h3>Before setting dimensions</h3><a class="textlink" href="#mission/launch">Try the updated cross sections and packaging</a><p>A-102 shows why a 12 × 8 ft clear rectangle cannot fit the 4.30 m reference shell. Use the drawing register to track later sections, connections, specifications and service drawings. Submit estimate assumptions separately for professional and student-assisted work. The team must obtain applicable engineering and campus releases.</p><div class="actions">${outside(pdf+'#page=6','Open section A-102','outline')}${outside(pdf+'#page=12','Rover and yard','outline')}${outside(pdf+'#page=13','Mission Control','outline')}${outside(pdf+'#page=14','Verification checklist','outline')}<a href="#plan/queue" class="outline">Next reviews</a></div></div></div>`;
    return;
 }
 const G=SITE_GEOMETRY,dp=key==='discovery',zc=key==='zucrow',outer=dp||zc;
 const d=dp?G.tract:zc?G.zucrow:G.cases[key],base=outer?d:G.base;
 const [sheet,page]=dp?['C-106',9]:zc?['C-108',11]:key==='pilot'?['C-102',3]:['C-103',4];
 const acreage=v=>(v/G.acre).toFixed(2)+' ac';
 const area=v=>outer?acreage(v):Math.round(v).toLocaleString('en-US')+' m²';
 const rows=items=>`<dl class="readings">${items.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
 const cpy=dp?'The full outline replaces the earlier 9.82-acre measurement. The team reports the internal road was removed. Its old alignment crosses the solar field. Verify buried services and rights.':zc?'A dedicated 110 × 120 m rover Moon/Mars yard, 50 × 60 m crew yard and response corridor add 4.12 acres. Verify access control. Confirm current land use, testing restrictions, airport compatibility, noise and emergency access. Security status is unverified.':'The one-acre shape is a uniform inset from the traced grass, with no surveyed setbacks. The numbered approach strips stop short of verified road connections.';
 const tally=outer?[['Full outline',area(d.area)],['Habitat and primary field',area(33750)],['Optional field',area(17956)],['Detached Mission Control','48 m²'],['Unallocated',area(d.left)]]:[['Habitat with lock',area(d.core)],['Other reservations',area(d.occupied-d.core)],['Unassigned',area(d.left)],['Separate solar land',acreage(d.fieldArea)]];
 const peak=outer?G.cases.expanded:d;
 if(zc)tally.splice(3,0,['Rover, yard and response',area(d.extra)]);
 const keys=d.blocks.map(b=>`<option value="${b.id}">${b.id} · ${esc(b.name)}</option>`).join('');

 const limit=outer?30:12;
 const opts=outer?`<label><input id="sOptional" type="checkbox" checked> Include PV2 in this earlier study</label>`:`<label><input type="checkbox" id="sBays" checked> Cylinder bays</label>`;
 main.innerHTML=head+(zc?Walk17.notice:'')+`<div class="sgrid">
 <div class="splot">
 <div class="sbar"><b>${sheet} &nbsp; / &nbsp; ${options[key]}</b><a class="textlink" href="${pdf}#page=${page}" target="_blank" rel="noreferrer">View sheet</a></div>
 <div id="sScene"></div>
 <div class="sbar slegend">${opts}
 ${zc?'':`<label><input type="checkbox" id="sTrace" ${dp?'checked':''}>${dp?' 2023 road trace':' Original outline'}</label>`}
 <label><input type="checkbox" id="sMarks" checked> Labels</label><button id="sZoom" class="textlink">Enlarge plan</button>
 </div></div>
 <aside class="paper sInspector">
 <div class="smetrics" id="smetrics"></div>
 <label class="slab" for="sChoice">Inspect a reservation</label><select id="sChoice">${keys}</select>
 <div id="sInfo" aria-live="polite"></div>
 <div class="sthresh"><label for="sRange">Test edge distance <output id="sDist"></output></label>
 <input aria-label="Test edge distance in metres" type="range" min="0" step=".1" value="${outer?10:4.7}" max="${limit}" id="sRange">
 <p id="sTest" aria-live="polite"></p><small>Distance from the image trace. No legal setback is assumed.</small></div>
 </aside></div>
 <div class="scols"><div class="paper"><h2>Land allocation</h2><div id="sTable">${rows(tally)}</div><p>${cpy}</p>
 <div class="actions">${zc?'<a class="primary" href="#habitat/assembly/zucrow">Open the P05 site and 148 × 132 m pad</a>':''}${download(files+(outer?dp?'Discovery-zones':'Zucrow-zones':'Site-allowances')+'.csv','Area schedule')}${download(files+sheet+'.dxf','CAD drawing')}</div></div>
 <div class="paper"><h2>${outer?'Primary solar field':'Crop lighting and solar'}</h2>
 ${rows([['Daily lamp load',num(peak.lights)+' kWh'],['December power estimate',num(peak.target)+' kWp'],['Ground test strip','9.58 kWp'],['20 × 20 m field blocks',peak.pads]])}
 <p>The ${peak.field.join(' × ')} m field covers a crop-lighting estimate only. This early estimate excluded heating, pumps, storage and upper panels. See <a class="textlink" href="#habitat/solar">current solar production</a> and <a class="textlink" href="#habitat/battery">winter storage</a>.</p>
 <div class="actions">${outside(pdf+'#page=7','Solar calculation','outline')}<a class="outline" href="#mission/land">Farm scenarios</a></div></div></div>
 ${siteSupport(outer,zc,pdf,files)}
 ${warn}<div class="srefs"><a href="#site/outline">ADM imagery</a><a href="#site/profile">Elevation profile</a><a href="#site/overview">Site overview</a><a href="#plan/queue">Stage 27 · Zucrow verification</a></div></div>`;
 const colors={building:['#e0eaf2','#365d7d'],entry:['#f9e0cd','#944922'],control:['#efe5f6','#754a91'],access:['#fceabc','#8e5a14'],solar:['#d3eafa','#2e698d'],yard:['#eee9d8','#72633d'],F:['#c4e7d9','#176653'],C:['#bdcee3','#2f4b69'],V:['white','#646d76'],M:['#e2cbe9','#694086']};
 function model(){
    const show=el('sMarks').checked,old=el('sTrace')?.checked,pv2=el('sOptional')?.checked;
    const pick=el('sChoice').value;
    const test=Number(el('sRange').value);
    const blocks=d.blocks.filter(g=>g.id!=='PV2'||pv2);
    const bad=blocks.filter(g=>g.distance<test&&(!outer||['D','PV2','RV','Y','L','MC'].includes(g.id))).map(g=>g.id);
    const s=dp?1.86:zc?1.15:5.84,ox=dp?60:zc?285:234,oy=dp?580:zc?620:575;
    const x=n=>ox+n*s,y=n=>oy-n*s;
    const pts=p=>p.map(([u,v])=>x(u)+','+y(v)).join(' ');
    const label=(u,v,l,c='#234761',z=15,more='')=>`<text x="${x(u)}" y="${y(v)}" fill="${c}" font-size="${z}" text-anchor="middle" dominant-baseline="central" ${more}>${l}</text>`;
    const rect=([i,j,w,h],fill,edge,more='')=>`<rect x="${x(i)}" y="${y(j+h)}" width="${w*s}" height="${h*s}" fill="${fill}" stroke="${edge}" ${more}/>`;
    let m=`<svg xmlns="http://www.w3.org/2000/svg" role="group" aria-label="${options[key]} study. Choose a block or use the inspection list." class="sPlan" viewBox="0 0 1000 660">
      <defs><pattern width="25" height="25" patternUnits="userSpaceOnUse" id="sGrid"><path d="M0 25 V0 H25" stroke="#dde5ec" fill="none"/></pattern></defs>
      <rect width="1000" height="660" fill="url(#sGrid)"/>`;
    if(!outer){
       m+=`<polyline points="${pts(base.road)}" fill="none" stroke="#cdd5dc" stroke-width="18"/><polyline points="${pts(base.rail)}" fill="none" stroke="#798993" stroke-width="3" stroke-dasharray="10 5"/><polygon points="${pts(base.adm)}" fill="#e0e7ee" stroke="#91a6b3" stroke-width="2"/>`;
       if(show)m+=label(48,97,'RAIL CORRIDOR','#495f74',14)+label(106,44,'ADM CENTER','#55697c',17)+label(106,39,'MC INSIDE · TBD','#55697c',13)+label(3,2,'ROAD','#526880',14);
    }
    m+=`<polygon points="${pts(base.trace)}" fill="#e4f1eb" stroke="#176457" stroke-width="2.6"/>`;
    if(!outer)m+=`<polygon points="${pts(base.nominal)}" fill="white" stroke="#35658a" stroke-dasharray="8 5" stroke-width="2.2"/>`;
    for(const b of blocks){
       const [u,v,w,h]=b.box;
       const [fill,c]=colors[b.cat||({D:'building',T:'access',H:'building',RV:'control',Y:'yard',L:'access',MC:'control'}[b.id]||'solar')];
       m+=`<g role="button" class="sZone" aria-label="${b.id} ${esc(b.name)}" aria-pressed="${pick===b.id}" tabindex="0" data-zone="${b.id}"><title>${esc(b.name)} · ${w} × ${h} m</title>`;
       m+=rect(b.box,b.id==='D'?'white':fill,c,`stroke-width="1.6" ${b.id==='PV2'?'stroke-dasharray="8 4"':''}`);
       if(b.id.startsWith('PV'))for(let i=0;i<6;i++)for(let j=0;j<6;j++)m+=rect([u+4+20*i+(i>=3?6:0),v+4+20*j+(j>=3?6:0),20,20],'none','#a5c9e1');
       if(b.id==='H'&&!outer&&el('sBays').checked){
          for(const a of d.modules){
             const [bx,by,bw,bh]=a.box,[color,e]=colors[a.code];
             m+=rect(a.box,color,e);
             if(a.upper)m+=rect([bx+.35,by+.35,bw-.7,bh-.7],'none','#78426f','stroke-dasharray="3 2" stroke-width="1.4"');
             if(show)m+=label(bx+bw/2,by+bh/2,a.code,e,13);
          }
          m+=`<circle cx="${x(41.2)}" cy="${y(46.5)}" r="${s*2.15}" fill="#355b7c"/>`;
       }else if(show&&b.id!=='S3'&&b.id!=='D'){
          let n=outer?(b.id==='H'?'Habitat':b.id==='PV1'?'PV 1':b.id==='PV2'?'PV 2':b.id):b.id;
          if(!outer&&n==='P')n='PV test';
          if(outer&&n==='MC'){
            const end=zc?315:58;
            m+='<path d="M'+x(u+w/2)+' '+y(v+h/2)+' H'+x(end)+'" stroke="#623582" fill="none" stroke-width="2"/>'+label(end,v+h/2+10,'MC · 48 m²','#623582',16);
            n='';
          }
          if(zc&&n==='RV')n='Rover yard';
          if(zc&&n==='Y')n='Crew';
          m+=label(u+w/2,v+h/2,n,c,outer&&!['T','L'].includes(n)?19:Math.min(16,w*s/n.length*1.16));
       }
       m+='</g>';
    }
    if(!outer&&old)m+=`<polygon points="${pts(base.patch)}" fill="none" stroke="#b74428" stroke-dasharray="11 5" stroke-width="2.6" pointer-events="none"/>`;
    if(zc&&show)m+=label(226,380,'ZC-01','#176457',23)+label(226,355,'28.27 ac','#176457',19);
    if(dp&&old)for(const line of base.road)m+=`<polyline points="${pts(line)}" fill="none" stroke="#b74428" stroke-dasharray="9 4" stroke-width="3" pointer-events="none"/>`;
    for(const b of blocks)if(b.id===pick||bad.includes(b.id))m+=rect(b.box,'none',bad.includes(b.id)?'#be3728':'#db8c04','stroke-width="5" pointer-events="none"');
    const bar=outer?100:20;
    m+=`<path d="M44 603v8h${bar*s}v-8" stroke="#25485f" stroke-width="3" fill="none"/><text x="44" y="591" fill="#25485f" font-size="17">${bar} m</text>
       <text x="958" y="643" text-anchor="end" font-size="14" fill="#465e71">${outer?'IMAGE AXES':'APPROX. NORTH ↑'}   ·   P02   /   STUDY ONLY</text></svg>`;
    el('sScene').innerHTML=m;
    const used=outer?d.occupied-(pv2?0:17956):d.occupied,avail=outer?d.area:G.acre;
    el('smetrics').innerHTML=`<div><small>${outer?'Full trace':'Assumed land'}</small><b>${outer?area(avail):'1 acre'}</b></div><div><small>Reserved</small><b>${area(used)}</b></div>`;
    if(outer){tally[2][1]=area(pv2?17956:0);tally[tally.length-1][1]=area(avail-used);el('sTable').innerHTML=rows(tally)}
    const b=blocks.find(b=>b.id===pick);
    const [,,w,h]=b.box;
    el('sInfo').innerHTML=rows([['Dimensions',`${w} × ${h} m`],['Plan area',num(w*h)+' m²'],['To trace edge',b.distance.toFixed(2)+' m']])+`<p>${esc(b.note)}</p>`;
    el('sDist').textContent=test.toFixed(1)+' m';
    el('sTest').textContent=bad.length?'Inside test distance · '+bad.join(', '):'No reservation crosses the test distance.';
    el('sTest').classList.toggle('sFail',!!bad.length);
 }
 el('sChoice').value=outer?'D':'H';
 function choose(e){
    let node=e.target.closest('[data-zone]');if(!node)return;
    el('sChoice').value=node.dataset.zone;model();
    if(e.type==='keydown')$(`#sScene [data-zone="${node.dataset.zone}"]`).focus();
 }
 el('sScene').onclick=choose;
 el('sScene').onkeydown=e=>{if(e.key===' '||e.key==='Enter'){e.preventDefault();choose(e)}};
 for(const id of ['sMarks','sTrace','sBays','sRange','sOptional','sChoice']){
    if(el(id))el(id).oninput=()=>{
       if(id==='sOptional'){
          const val=el('sOptional').checked;
          if(!val&&el('sChoice').value==='PV2')el('sChoice').value='D';
          $('#sChoice option[value="PV2"]').disabled=!val;
       }
       model();
    };
 }
 el('sZoom').onclick=()=>pop(options[key],'<div class="zoomimage sZoom">'+el('sScene').innerHTML.replaceAll('sGrid','sZoomGrid').replaceAll('tabindex="0"','').replaceAll('role="button"','role="img"')+'</div>'+outside(pdf+'#page='+page,'Open sheet '+sheet));
 model();
}

function siteSupport(outer,zc,pdf,files) {
 const ops=outer?'Mission Control occupies a freestanding 8 × 6 m building outside the habitat pad, within the plot. Its 48 m² counts separately. Confirm its location and independent access with Purdue.':'Place the two operators inside ADM. Confirm a room, staff access, shared restroom and break facilities with the building manager. No outdoor building is counted.';
 return `<div class="paper sSupport">
 <div><span class="overline">A-103 · Ground operations</span><h2>${outer?'Mission Control building':'Mission Control inside ADM'}</h2>
 <p>${ops} The two workstations share four desk monitors and a six-camera display. The crew terminal remains independent during a link outage.</p>
 <div class="actions"><a class="outline" href="#control">Mission Control</a>${outside(pdf+'#page=13','Room plan','outline')}${download(files+'Mission-Control.csv','Schedule')}</div>
 ${zc?`<h3>Two Moon and Mars yards</h3><p>The vehicle-only yard has its own rough terrain loop. The one-story ZR1 plan enlarges H by 6 m within D. The map above is the earlier land reservation. The yard sits 12 m above PV2 on the plan. Mission Control is 14 m to the right of the yard. These are geometric gaps only. Maintain a response route and keep moving vehicles out of the offload area. Operating limits still require review.</p><div class="actions">${'<a class="primary" href="#habitat/assembly/rover">Rover terrain</a>'+outside(pdf+'#page=12','Original land plan','outline')}${download(files+'C-109.dxf','C-109')}</div>`:''}</div>
 <figure><svg viewBox="-16 -26 432 350" class="mcPlan" role="img" aria-label="Standalone building concept, 8 by 6 m. Operations and entry left. Break room and single restroom on the right.">
 <path d="M0 0h245v300H0Z" fill="#e4f0f8"/><path d="M245 0h155v167.5H245Z" fill="#def1e8"/><path d="M245 167.5h155V300H245Z" fill="#ece6f6"/>
 <g fill="none" stroke="#1e4058" stroke-width="3"><path d="M92.5 300H0V0H400V300H152.5M245 0v89m0 55v66m0 55v35M245 167.5H400"/></g>
 <g fill="#fff" stroke="#497188" stroke-width="1.5"><path d="M25 104h82.5v39H25ZM117.5 104H200v39H117.5ZM12 245h37v42H12Z"/>
 <circle cx="66" cy="170" r="14"/><circle cx="159" cy="170" r="14"/><path d="M260 11h128v28H260ZM321 95h39v37h-39ZM357 30v-3M267 46v-1M357 181h28v35h-28ZM267 179h44v24h-44Z"/></g>
 <path d="M52 8h128v6H52ZM31 110h32v4H31ZM69 110h32v4H69ZM124 110h32v4h-32ZM162 110h32v4h-32Z" fill="#30556d"/>
 <g font-family="Inter,sans-serif" fill="#173e57" font-size="14" text-anchor="middle">
 <text x="200" y="-10">8 × 6 m · gross envelope</text>
 <text x="122" y="59" font-weight="bold">Operations</text><text x="122" y="80">29.40 m²</text><text x="122" y="263">Entry</text>
 <text x="323" y="66" font-weight="bold">Break room</text><text x="323" y="84">10.39 m²</text>
 <text x="323" y="247" font-weight="bold">Restroom</text><text x="323" y="267">8.22 m²</text>
 </g></svg><figcaption>${outer?'Standalone building study':'Standalone alternative for the two larger sites'} · Gross areas rounded independently</figcaption></figure>
 </div>`;
}
