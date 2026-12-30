
'use strict';
const LayoutMap=(()=>{
 const palette={
    F:['#aadfc8','#185444'],U:['#ddcef9','#4c3a82'],
    C:['#b4d8ff','#184563'],M:['#ffdda5','#733f0a']
 };
 const ink='#10273b',grey='#4a6175',snow='#f4fbff',alert='#ff8971',gold='#ffca58';
 const n=v=>Number(v.toFixed(4));
 function box([x,y,w,h],fill,edge='none',d='',sw=.12){
   return `<rect x="${n(x)}" y="${n(-y-h)}" width="${w}" height="${h}" rx=".13" fill="${fill}" stroke="${edge}" stroke-width="${sw}" stroke-dasharray="${d||'none'}"/>`;
 }
 const line=(path,color,width,d='')=>`<polyline points="${path.map(([x,y])=>`${x},${-y}`).join(' ')}" stroke="${color}" fill="none" stroke-width="${width}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="${d||'none'}"/>`;
 const word=(x,y,label,color=snow,size=1.38,ang=0)=>`<text transform="translate(${x} ${-y}) rotate(${ang})" font-size="${size}" text-anchor="middle" dominant-baseline="central" font-weight="700" fill="${color}">${label}</text>`;
 const named=(b,label,c,fc,fs=1.35)=>box(b,c)+word(b[0]+b[2]/2,b[1]+b[3]/2,label,fc,fs);
 const door=([x,y],axis,lit=false)=>line(axis==='Y'?[[x-.65,y],[x+.65,y]]:[[x,y-.65],[x,y+.65]],lit?gold:'#ed8952',.43);
 function bay(b,chosen,roof,deck){
   const [x,y,w,h]=b.box,[u,v]=b.mid,vert=b.axis==='Y';
   const [face,trim]=palette[b.tag[0]], wide=vert?0:1;
   let data=box(b.box,chosen?gold:face,chosen?'#fff':trim,'',chosen?.31:.15);
   if(roof){
      for(const t of [-.31,0,.31])data+=line(vert?[[u+t*w,y+.4],[u+t*w,y+h-.4]]:[[x+.4,v+t*h],[x+w-.4,v+t*h]],trim,.09);
      return data+named([u-1.25,v-1,2.5,2],'L'+b.level,face,trim,1.3);
   }
   if(b.tag[0]==='F'){
      for(const sign of [-1,1]){
         const k=(deck/2-.3)*sign;
         data+=box(vert?[u+k-.3,v-3,.6,6]:[u-3,v+k-.3,6,.6],chosen?'#c48c22':'#6db79e');
      }
   }
   for(let i=0;i<2;i++)data+=door(b.doors[i],b.axis,chosen);
   const label=b.tag+' · '+b.use;
   return `<g data-room="${b.tag}" class="lmBay" role="button" aria-label="${label}" aria-pressed="${chosen}" tabindex="0"><title>${label}</title>${data}${word(u,v,b.tag,ink,1.46,wide?0:-90)}</g>`;
 }
 function draw(s,b,view,mode,count){
   const top=view==='roof',up=view==='upper',lo=!up,x0=s.pad[0],cn=x0+45;
   let drawing=box(s.pad,'url(#lmGrid)','#90aec2','.75 .45',.17)+box([x0+3,-32,84,64],'none','#607d94','.35 .65');
   const footprints=new Set(s.bays.filter(t=>t.level===2).map(t=>String(t.mid)));
   if(!top)for(const t of up?s.bays.filter(t=>t.level===1):s.future)drawing+=box(t.box,up?'#233c51':'none',grey,'.5 .35');
   let segments=s.lines[up?1:0].concat(lo?s.hubLinks:[],top?s.lines[1]:[]);
   for(const seg of segments)drawing+=line(seg,'#71899c',4);
   for(const seg of segments)drawing+=line(seg,'#a6bdcf',.115,'.45 .52');
   if(lo){
     drawing+=`<circle r="2.15" fill="#b4d8ff" stroke="#0e4263" stroke-width=".16"/>`+word(0,0,'HUB',ink,1.3);
     if(!top)for(const sign of [-1,1]){
       drawing+=door([0,sign*2.15],'Y');
       if(s.kind==='R')drawing+=door([sign*2.15,0],'X');
     }
     drawing+=named(s.lock,'AL','#b4d8ff',ink)+named(s.apron,'Rover','#3f4d54','#ffda89',1.67)+box(s.apron,'none',gold,'.5 .4');
     if(!top){
       drawing+=door([s.lock[0],0],'X')+door([s.apron[0],0],'X');
       s.racks.forEach((z,i)=>{
         if(count===8||(count===4&&i%2===0))drawing+=box(z.reach,'#596580')+box(z.box,'#9efcd0');
       });
     }
     s.exits.forEach((a,i)=>drawing+=named(a,'X'+(i+1),'#ffe2d8','#832c15'));
     s.dual.forEach(t=>{
       drawing+=box(t.apron,mode==='extra'?gold:ink,gold,'.34 .23',.15);
       drawing+=word(t.apron[0]+1.5,t.apron[1]+1.5,t.id,mode==='extra'?ink:gold,1.39);
     });
   }
   drawing+=named(s.void.box,'V','#354656','#bdcfdd');
   s.stairs.forEach((a,i)=>drawing+=named(a,'S'+(i+1),'#dfccfa','#41296e')+line(s.landings[i],'#d8bafe',.32));
   for(const item of s.bays){
      if(top?(item.level===1&&footprints.has(String(item.mid))):item.level!==(up?2:1))continue;
      drawing+=bay(item,!top&&item===b,top,s.stats.deck);
   }
   let paths=[];
   if(!top){
     paths=mode==='both'?b.routes.pair:[mode==='loss'?b.routes.worst:mode==='extra'?b.four:b.routes.via[mode==='a'?0:1]];
     drawing+='<g pointer-events="none">';
     for(const z of paths){
       const idx=z.door==='A'?0:1,end=z.path.at(-1);
       const chosen=idx?'#ffc343':'#84fffa';
       const points=[b.doors[idx],...z.path.slice(1)];
       drawing+=line(points,ink,.83)+line(points,chosen,.43,idx?'.66 .34':'');
       drawing+=`<circle cx="${end[0]}" cy="${-end[1]}" r=".48" fill="${chosen}" stroke="${ink}" stroke-width=".2"/>`;
       const [x,y]=points[0];
       drawing+=`<circle cx="${x}" cy="${-y}" r="1.05" fill="${ink}" stroke="${chosen}" stroke-width=".16"/>`+word(x,y,z.door,chosen,1.41);
       if(z.cut){
          const [start,finish]=z.cut,x=(start[0]+finish[0])/2,y=(start[1]+finish[1])/2;
          drawing+=line(z.cut,'#a5291c',.86);
          for(const sign of [1,-1])drawing+=line([[x-.92,y-sign*.92],[x+.92,y+sign*.92]],alert,.52);
       }
     }
     drawing+='</g>';
   }
   const svg=`<svg viewBox="${x0-7} -45 104 90" role="group" aria-label="${s.key} ${view} plan, fixed 90 by 70 metre study pad"><defs><pattern id="lmGrid" patternUnits="userSpaceOnUse" width="5" height="5"><path d="M 0 5 V 0 H 5" fill="none" stroke="#1f4059" stroke-width=".13"/></pattern></defs>${drawing}</svg>`;
   return {paths,svg};
 }
 function neighbor(s,b,i){
    const eq=t=>t.tag!==b.tag&&t.ends.some(end=>String(end)===String(b.ends[i]));
    const beyond=s.bays.find(t=>t.level===b.level&&eq(t));
    const slot=b.level===1&&s.future.find(eq);
    const x=i===1&&s.dual.find(t=>t.tag===b.tag);
    if(beyond)return 'Across gallery to '+beyond.tag;
    if(x)return x.id+' proposal'+(slot?' · future '+slot.tag:' · perimeter');
    return slot?'Future '+slot.tag:'Gallery · check space for a new link';
 }
 return {draw,neighbor};
})();

function layoutStudy(host){
 const prefix='primary-habitat/layout/',docs=prefix+'ASTRO-USA_Layout_Review';
 const selectBox=(name,label,entries)=>`<label>${label}<select id="lm${name}">${entries.map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select></label>`;
 const metric=(k,v)=>`<div><dt>${k}</dt><dd>${v}</dd></div>`;
 const fmt=m=>m.toFixed(2)+' m',edge=m=>m<0?fmt(-m)+' outside':fmt(m)+' left';
 const buttons=[['both','Separate routes'],['a','A only'],['b','B only'],['loss','Block one link'],['extra','Add X3 + X4']];
 host.innerHTML=`<div class="lm">
  <div class="lmBar">
   ${selectBox('Pattern','Arrangement',[['L','Linear'],['R','Radial']])}
   ${selectBox('Phase','Build phase',[['2','Expanded · 39'],['1','Pilot · 19']])}
   ${selectBox('Shell','Cylinder OD',[['R','4.30 m · R'],['W','4.70 m · W']])}
   ${selectBox('View','Drawing',[['lower','Lower floor'],['upper','Upper floor'],['roof','Roof']])}
   ${selectBox('Count','Wall farms',[['4','4 pockets'],['8','8 pockets'],['0','Off']])}
  </div>
  <div class="lmWork">
   <figure class="lmFigure">
    <div class="lmBanner"><h2 id="lmTitle"></h2><span>90 × 70 m pad &nbsp; / &nbsp; 5 m grid</span></div>
    <div id="lmMap"></div>
    <figcaption id="lmLegend"></figcaption>
   </figure>
   <div class="lmSide paper">
    <div id="lmTest">
     <div class="overline">Door and route study</div>
     <label class="lmRoom">Choose a bay on the plan or here<select id="lmRoom"></select></label>
     <div role="group" aria-label="Route options" class="lmSwitch">${buttons.map(([k,t])=>`<button type="button" id="lm${k}">${t}</button>`).join('')}</div>
    </div>
    <div id="lmReport" aria-live="polite"></div>
    <div id="lmEdge"></div>
   </div>
  </div>
  <section class="paper">
   <h2>Linear or radial?</h2>
   <p>Each round passage and its ports reserve 4.00 m. Linear R leaves just 0.75 m at the closest edge with the two extra landings. The radial option has a shorter worst detour in the expanded two-exit case. Both need a continuous route from each landing to safety.</p>
   <div id="lmCompare"></div><p id="lmInterpret"></p>
  </section>
  <div class="lmPair">
   <section class="paper">
    <h2>Extend a bay without losing an exit</h2>
    <p>Every horizontal cylinder has an opaque, connectable door at each end. People can enter and leave through either one. A faces inward and B faces outward. Both connect to circulation space. Only a separate, protected path to the outside can count toward evacuation.</p>
    <div id="lmTransfer"></div>
    <p>The hub has two axial door positions and side portals. Keep top and bottom doors secured until connected to a protected receiving space. The airlock has habitat and rover doors with a separate operating sequence. Neither the hub nor the lock is needed for the routes on this plan.</p>
    <div class="subnav">${outside(docs+'.pdf#page=13','Door detail · A-212')}${download(prefix+'End-doors.csv','Door schedule')}${download(prefix+'Exit-transitions.csv','Exit changes')}</div>
   </section>
   <section class="paper"><h2>What fits in this footprint?</h2><div id="lmSpace"></div>
    <p>These plans compare all options on a common 90 × 70 m pad. The <a href="#habitat/assembly/zucrow">Zucrow assembly</a> now reserves 148 × 132 m for the P09 habitat and rover apron. Neither arrangement fits the current ADM reservation. Keep Mission Control in ADM or in a separate building on the larger plots.</p>
    <div class="subnav"><a class="textlink" href="#site">Compare sites</a><a class="textlink" href="#mission/launch">Check transport</a>${download(prefix+'Wall-farms.csv','Wall farms')}</div>
   </section>
  </div>
  <section class="paper">
   <h2>Layout review package</h2>
   <p>Print at actual size on 36 × 24 inch sheets. The DXF files use metres. The PDF includes floor plans, roofs, elevations, sections, end doors, access checks, calculations and source notes. These preliminary drawings support team and builder review. Construction, occupancy and flight approvals remain open.</p>
   <div class="subnav">${download(docs+'.zip','Complete package','primary')}${outside(docs+'.pdf','19-sheet PDF','outline')}${download(prefix+'Layout-comparison.csv','Eight layouts')}${download(prefix+'Route-trials.csv','Route tests')}${download(prefix+'Module-positions.csv','Bay positions')}<a class="textlink" href="#plan/queue">Review queue</a></div>
   <details><summary>Planning references and scope</summary>${LAYOUTS.refs.map(([i,t,d,u])=>`<p>${i} &nbsp; ${outside(u,esc(t))} &nbsp; ${esc(d)}</p>`).join('')}</details>
  </section>
 </div>`;
 const e=id=>el('lm'+id);
 let active='F-C1',mode='both',previous='';
 function show(){
    const key=e('Pattern').value+e('Shell').value+e('Phase').value;
    const s=LAYOUTS.cases[key],v=s.stats,count=Number(e('Count').value),view=e('View').value;
    const roof=view==='roof',upper=view==='upper',idx=+upper;
    const names=s.bays.filter(b=>b.level===idx+1).sort((a,b)=>a.tag.localeCompare(b.tag));
    if(!names.some(b=>b.tag===active))active=upper?'U-A3':s.dual[0].tag;
    if((upper||roof)&&mode==='extra')mode='both';
    const b=names.find(b=>b.tag===active),test=mode==='extra'&&!roof;
    const type=s.kind==='L'?'Linear':'Radial',face=upper?'stair reserve':'exterior face';
    if(previous!==key+view){
       previous=key+view;
       e('Room').innerHTML=names.map(({tag,use})=>`<option value="${tag}">${tag} · ${esc(use)}</option>`).join('');
    }
    e('Room').value=active;
    e('Title').textContent=type+'   /   '+key+'   ·   '+(roof?'Roof':upper?'Level 2':'Level 1');
    e('Test').hidden=roof;
    e('Count').disabled=roof||upper;
    e('extra').hidden=upper;
    buttons.forEach(([k])=>e(k).setAttribute('aria-pressed',String(mode===k)));
    const {svg,paths}=LayoutMap.draw(s,b,view,mode,count);
    e('Map').innerHTML=svg;
    const map=e('Map');
    if(!roof && map.scrollWidth>map.clientWidth){
       map.scrollLeft=(b.mid[0]-s.pad[0]+3)/96*map.scrollWidth-map.clientWidth/2;
    }
    e('Legend').innerHTML=`<span class="lmCrop">F · Farm</span><span class="lmCore">C · Core</span><span class="lmDry">U · Upper</span><span class="lmFungi">M · Fungi</span><span>AL · Lock</span><span>V · Void</span><span>S · Stairs</span><span>X1–2 · Base</span><span>X3–4 · Options</span>`+(s.phase==='pilot'&&!roof&&!upper?'<span>Dashes · Future bays</span>':'');
    if(roof){
      e('Report').innerHTML=`<div class="overline">Roof projection</div><h2>${v.roof.toFixed(2)} m² of shell projection</h2><p>Count the uppermost barrel once in each stack. L2 marks six taller crowns. This excludes links, stairs, hub and lock.</p><dl class="lmStats">${metric('Highest crown',fmt(v.peak))}${metric('PV credited','0 kW')}</dl><p>Preserve ground access for cleaning and repairs. Establish loads, snow, shading, safe access, anchorage and rescue before assigning any generation to the roof.</p>`;
    }else{
      const detail={
        both:'A and B reach different targets without sharing a gallery junction. This pair has the shortest combined length. One door alone can have a shorter route.',
        a:'B is unavailable. Trace the shortest route through A.',
        b:'A is unavailable. Trace the shortest route through B.',
        loss:'The red cross marks the single blocked link that gives this bay its longest detour.',
        extra:'The trial adds two proposed landings. Neither has approved exit status.'
      };
      e('Report').innerHTML=`<div class="lmResult">${paths.map(z=>`<div class="lmPath ${z.door==='B'?'lmB':''}"><span>${z.door} → ${z.to}</span><strong>${fmt(z.m)}</strong></div>`).join('')}</div>
        <p>${detail[mode]} Distances run from the bay centre to the ${face}.</p>
        <div class="lmPorts">${[0,1].map(i=>`<div><b>${active}-${'AB'[i]}</b> ${LayoutMap.neighbor(s,b,i)}</div>`).join('')}</div>
        <p>Each door allows entry, exit and future connection. The 1.20 × 2.10 m opening still needs a fit and clearance check.</p>`;
    }
    const margin=test?v.opt:v.margin;
    e('Edge').innerHTML=`<div class="lmMargin ${margin<3?'tight':''}"><b>${edge(margin)}</b><span>${margin<0?'Beyond the study pad':margin<3?'Inside the 3 m edge allowance':'Minimum gap to pad edge'}</span></div>`;
    const cases=['L','R'].map(k=>LAYOUTS.cases[k+key.slice(1)]);
    e('Compare').innerHTML=missionTable(['Pattern','Width × depth','Base edge','With X3 + X4','L1 nearest¹','L1 link lost¹','Lost link with X3 + X4¹','L2 to stair¹'],cases.map(({kind,stats:z,levels:l})=>[kind==='L'?'Linear':'Radial',z.width.toFixed(2)+' × '+fmt(z.depth),edge(z.margin),edge(z.opt),fmt(l[0].normal),fmt(l[0].worst),fmt(z.worst4),fmt(l[1].normal)]));
    e('Interpret').innerHTML=`¹ Longest of the nearest paths from bay centres. A link loss removes one connection at a time. Upper paths end at the stair entry. The lower floor is ${(v.frame-1.2192).toFixed(2)} m above local grade. Travel down to safety, ramps, door swings, protected routes and smoke still need review. The dashed 3 m inset is a planning assumption.`;
    e('Transfer').innerHTML=missionTable(['Trial','Pilot end','Expanded end'],s.dual.map(t=>[t.id,t.inner+'-B',t.outer+'-B']))+`<p>Verify a replacement route before converting an exit to a connection. For two more bare cylinders beyond those ends, the closest edge is ${v.extension<0?fmt(-v.extension)+" beyond the pad":fmt(v.extension)+" inside the pad"}. A new gallery and landing would need more space.</p>`;
    e('Space').innerHTML=`<dl class="lmStats">${metric('Bays + hub & lock',v.lo+v.hi+2)}${metric('Horizontal end doors',2*(v.lo+v.hi+1))}${metric('Farm bays',v.farm)}${metric('Farm aisle',fmt(v.aisle))}${metric('Stack height',fmt(v.peak))}${metric('Gallery strips',(v.gradeGallery+v.upperGallery).toFixed(1)+' m²')}</dl><p>${v.farm} crop bays × 21.6 m² each + ${count} wall pockets × 2.7 m² each = <b>${(v.canopy+count*2.7).toFixed(1)} m²</b> of growing surface against a ${v.target} m² target. The three-tier test excludes fungi, handling space and crop losses. Yield and food independence remain unverified.</p>`;
    e('Map').querySelectorAll('[data-room]').forEach(item=>{
      const pick=()=>{active=item.dataset.room;show()};
      item.onclick=pick;
      item.onkeydown=evt=>{if(evt.key==='Enter'||evt.key===' '){evt.preventDefault();pick();e('Map').querySelector('[data-room="'+active+'"]').focus()}};
    });
 }
 for(const k of ['Pattern','Phase','Shell','View','Count'])e(k).onchange=show;
 e('Room').onchange=()=>{active=e('Room').value;show()};
 buttons.forEach(([k])=>e(k).onclick=()=>{mode=k;show()});
 show();
}
