'use strict';
// ZR7 uses one shared surface setting. The site coordinates and structure do not move.
const Terrain13=(()=>{
 const palettes={
   Earth:{name:'Earth soil',top:'b99968',face:'715535',slopes:['8b683d','9f7546','a8814e','b18d59'],sand:'b89c66',dune:'ad915a',basalt:'746960',rust:'7c613f',clay:'c7a76d',lane:'dfc795',lip:'8d6a3e',dust:'debe85'},
   Moon:{name:'Lunar regolith',top:'b4b6be',face:'525768',slopes:['727986','828894','9297a4','a3a8b2'],sand:'a3a6ae',dune:'999da7',basalt:'575963',rust:'646775',clay:'bdbec3',lane:'d7d8dd',lip:'777b88',dust:'c4c5cc',dark:'494d5a',light:'efeff3'},
   Mars:{name:'Martian regolith',top:'d48254',face:'733e2d',slopes:['94462e','a75136','b66140','c7734c'],sand:'c97a4e',dune:'bd643e',basalt:'704339',rust:'8b442d',clay:'e99d66',lane:'edb078',lip:'9d4e35',dust:'e79056'}
 };
 for(const p of Object.values(palettes))p.slopes.forEach((v,i)=>p['bank'+i]=v);
 const keys=Object.keys(palettes);
 let world='Earth',depth=0;
 try{
   const a=JSON.parse(sessionStorage.getItem('zr7.surface')||'[]');
   if(keys.includes(a[0])&&[0,.3048,.9144].includes(a[1]))[world,depth]=a;
 }catch{}
 const skin=d=>d?COVER13[d===.3048?0:1]:null;
 function set(w,d){
   if(keys.includes(w))world=w;
   if([0,.3048,.9144].includes(+d))depth=+d;
   try{sessionStorage.setItem('zr7.surface',JSON.stringify([world,depth]))}catch{}
 }
 let solar=true;
 function controls(force=false,plan=false,walk=false){
   if(force)set(world,.9144);
   return `<section class="zc13" aria-label="Surface and cover">
    <div class="zey">${walk?'Ground type · Walkthrough':'Rover course · Crew yard · Cover'}</div>
    <div class="zworld" role="group" aria-label="Surface material">${keys.map(k=>`<button type="button" data-world="${k}" aria-pressed="${k===world}"><i style="background:#${palettes[k].top}"></i>${k}</button>`).join('')}</div>
    <label class="zselect">Habitat cover<select id="zcoat">${[[0,'Exposed'],[.3048,'12 in · 0.3048 m'],[.9144,'36 in · 3 ft · 0.9144 m']].map(([v,n])=>`<option value="${v}" ${depth===v?'selected':''}>${n}</option>`).join('')}</select></label>
    <label class="future16" id="crestLabel" ${!depth?'hidden':''}><input type="checkbox" id="crest16" ${solar?'checked':''}> Show 1,530 panels on the cover</label>
    <div id="zcoatnote" aria-live="polite"></div></section>`;
 }
 function bind(change){
   for(const btn of document.querySelectorAll('[data-world]'))btn.onclick=()=>{set(btn.dataset.world,depth);change(false)};
   const toggle=document.getElementById('crest16');
   if(toggle)toggle.onchange=e=>{solar=e.target.checked;change(false)};
   document.getElementById('zcoat').onchange=e=>{set(world,e.target.value);change(true)};
 }
 function note(hidden=false){
   const p=palettes[world],s=skin(depth);
   for(const btn of document.querySelectorAll('[data-world]'))btn.setAttribute('aria-pressed',String(btn.dataset.world===world));
   const label=document.getElementById('crestLabel');
   if(label)label.hidden=!depth;
   document.getElementById('zcoatnote').innerHTML=`<b>${p.name}</b> · ${s?(hidden?'Hidden for interior inspection. Return to the exterior for the full mound.':`One level top at ${s.z.toFixed(4)} m above grade. Cover measures ${s.depth.toFixed(4)} m at the hub and ${(s.z-4.9).toFixed(4)} m above the bay roofs.`):'The habitat is exposed.'}`;
 }
 function bermSVG(){
   const s=skin(depth),p=palettes[world];
   if(!s)return '';
   const outline=polys=>polys.map(q=>'M'+q.map(([x,y])=>x+','+(-y)).join('L')+'Z').join(' ');
   return `<g fill-rule="evenodd" stroke-linejoin="round" pointer-events="none"><title>${p.name} · one level top at ${s.z} m</title>
     <path d="${outline(s.foot)}" fill="#${p.bank1}" stroke="#${p.face}" stroke-width="0.7"/>
     <path d="${outline(s.rim)}" fill="#${p.top}" stroke="#ffffff" stroke-opacity=".57" stroke-width=".55"/>
     ${solar?PV17.racks.filter(([k])=>!k.startsWith('PV')).map(([k,x,y,w,h,n])=>`<rect data-roof="${k}" x="${x}" y="${-y-h}" width="${w}" height="${h}" fill="#102f57" stroke="#102f57" stroke-width=".44"><title>${k} · ${n} panels on cover</title></rect><rect data-brush="${k}" x="${x-.40}" y="${0-y-h-.12}" width=".56" height="${h+.30}" fill="#e59729"><title>${k} · parked full-height brush</title></rect>`).join(''):''}</g>`;
 }
 function section(){
   const p=palettes[world],s=skin(depth),z=s?s.z:6.09,top=91-9*z,roof=91-9*4.9;
   return `<div class="zsection13">
    <div class="zey">West to east · vertical scale exaggerated</div>
    <svg viewBox="0 0 670 124" role="img" aria-label="${s?'Continuous level '+p.name+' cover across the hub and both farm tunnels':'Exposed habitat roof profile'}">
    ${s?`<path d="M12 91L21 75L37 ${top+5}L46 ${top}H624L633 ${top+5}L649 75L658 91Z" fill="#${p.top}" stroke="#${p.face}" stroke-width="1.6"/>
    <path d="M46 ${top}H624" stroke="#${p.face}" stroke-width="2.6"/><text x="335" y="${top-9}">Level top · +${z.toFixed(4)} m</text>`:''}
    ${s&&solar?[64,131,456,523].map(x=>`<path d="M${x} ${top-7}h53" stroke="#173c64" stroke-width="5"/><path d="M${x+6} ${top-6}v6m41 -6v6" stroke="#152b37" stroke-width="2"/>`).join(''):''}
    <g stroke="#1d415a" stroke-width="1.5" fill="#f7fafd">
    <path d="M60 50H610V79H60Z" fill="#bdcfd9"/>
    ${[[54,124],[269,58],[343,58],[492,124]].map(([x,w])=>`<rect x="${x}" y="${roof}" width="${w}" height="39" rx="9"/>`).join('')}
    <rect x="325" y="${91-9*6.09}" width="20" height="50" rx="7"/>
    <path d="M5 91H665" /></g>
    <text x="116" y="71">West farm</text><text x="554" y="71">East farm</text>
    <text x="335" y="112">Central hub · +6.09 m</text><text x="116" y="112">+4.90 m</text><text x="554" y="112">+4.90 m</text>
    </svg>
    <p>${s?'The same surface covers all 82 rooms, the galleries, four tunnels and the north airlock. Openings reserve the dock and 14 perimeter landings. The 1,530 proposed panels sit on the level top. The central services stay clear.':'Select 12 inches or 3 feet for a single mound over the whole habitat.'} Material changes the appearance of the course, yard and mound. Support, drainage, ventilation and evacuation to grade still need engineering review.</p></div>`;
 }
 return {set,get solar(){return solar},get world(){return world},get depth(){return depth},get colors(){return palettes[world]},controls,bind,skin,palettes,note,bermSVG,section};
})();
