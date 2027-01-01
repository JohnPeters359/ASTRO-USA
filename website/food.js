'use strict';
function foodPage(page){
 const full=true,dir='primary-habitat/food/';
 const fmt=(v,n=2)=>v.toLocaleString('en-US',{maximumFractionDigits:n,minimumFractionDigits:n});
 const cash=v=>'$'+fmt(v,0),pct=n=>fmt(n*100,1)+'%';
 const file=(f,n)=>download((full&&WATER_FILES.some(a=>a[0]==='primary-habitat/water/'+f)?'primary-habitat/water/':dir)+f,n),csv=(n,l)=>file(n+'.csv',l);
 const link=(u,n)=>`<a class="textlink" href="${u}">${n}</a>`;
 const camera=t=>link('#control/views/'+t,'Inside '+t);
 const row=rs=>`<dl class="fRows">${rs.map(([l,r])=>`<div><dt>${l}</dt><dd>${r}</dd></div>`).join('')}</dl>`;
 const stats=rs=>`<dl class="fStats">${rs.map(([l,r])=>`<div><dt>${l}</dt><dd>${r}</dd></div>`).join('')}</dl>`;
 const grid=(h,d)=>`<div class="t11table" tabindex="0"><table><thead><tr>${h.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${d.map(r=>`<tr>${r.map((x,j)=>j?`<td>${x}</td>`:`<th scope="row">${x}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
 const nav={harvest:'Food & oxygen',diet:'Nutrition',cargo:'Resupply',campus:'Farm CAD',resource:'Loads & costs',research:'Food safety',plan:'Core layout'};
 if(!Object.hasOwn(nav,page))page='harvest';
 const go=p=>'#habitat/food/'+p;
 main.innerHTML=`<div class="sheet f10 t11">${toolbar('Food and crew air','', '<a class="outline" href="#habitat/cookbook">Crew cookbook</a><a class="primary" href="#habitat/food/campus">Farm assembly</a>','ZR7    /    Three farm wings')}
 <nav class="fNav">${Object.entries(nav).map(([k,l])=>`<a href="${go(k)}" ${k===page?'aria-current="page"':''}>${l}</a>`).join('')}</nav>
 <div id="tView"></div><section class="paper fPack"><h2>Farm records</h2><div class="subnav">${download('primary-habitat/materials/ASTRO-USA_ZR7_M23.zip','M23 habitat STEP')}${link('#habitat/air','Air and reserve supply')}${link('#control/instruments','Sensor map')}${link('#habitat/sim','Integrated simulator')}</div>
 <p>Preliminary Earth analog. Treat every plant value as a test target. Keep independent six-person air, water and outage supplies. Lunar and Martian liquid handling, loads, atmosphere and power require separate qualification.</p>
</section></div>`;
 const view=el('tView'),put=s=>view.innerHTML=s;
 const panel=(h,s)=>`<section class="paper fBelow"><h2>${h}</h2>${s}</section>`;
 const duo=(h,s)=>`<div class="fPair">${h}<aside class="paper">${s}</aside></div>`;
 const hero=(a,h,s)=>`<section class="fHero"><div class="fSmall">${a}</div><h2>${h}</h2>${s}</section>`;
 const select=(id,l,options)=>`<label>${l}<select id="${id}">${options.map(([k,t])=>`<option value="${k}">${t}</option>`).join('')}</select></label>`;
 const range=(id,l,m,v,s)=>`<label>${l}<output id="${id}Val"></output><input type="range" id="${id}" min="0" max="${m}" step="${s}" value="${v}"></label>`;
 if(page!=='research')return settlement11(page,{duo,panel,link,stats,csv,file,fmt,pct,grid,row,select,range,put,hero});
 if(page==='research'){
   put(duo(hero('FOOD RELEASE   /   THREE CONTROLLED SPACES','Keep research separate',`<p>Edible crops move in closed, identified containers to PK-01. Only accepted lots continue to the meal station. Rejected material stays isolated for waste handling.</p><div class="tChain">${[['F • 66','Crop lots'],['PK-01','Inspect & hold'],['U-B4','Crew meals']].map(([k,l])=>`<span>${k}<br><b>${l}</b></span>`).join('')}</div><p>Sealed culinary mushroom lots require a separate acceptance check. No samples, untreated waste or laboratory tools may enter the food stream.</p>`),
   `<h2>PK-01 · Food release</h2><p>This room in the central habitat is dedicated to receiving, clean handling, inspection and held lots. Keep both exits clear. Separate incoming containers from released food, and document source, time and disposition.</p><div class="subnav">${camera('PK-01')}${camera('U-B4')}</div>`)
   +panel('M-B8 · Culinary mycoponics',`<p>Reserve six enclosed cases with separate air and drains. Verify particulate containment and occupied-zone pressures before use. A 20 kg wet-substrate comparison consumes 67 g O₂/day and releases 92 g CO₂/day. Isolate this exhaust. The mass is a sensitivity assumption independent of edible yield.</p><div class="subnav">${camera('M-B8')}${link('#habitat/air','Air management')}</div>`)
   +panel('U-A5 · Research and repair',`<p>Hold instruments, service benches and research specimens here. Require separately reviewed ventilation, backflow protection, segregated waste collection and a controlled transfer log. No shared room return, process water or product path to the kitchen. Test isolation with doors cycling before any occupied study.</p><div class="subnav">${camera('U-A5')}${csv('Boundaries','Room interfaces')}${csv('Validation','Open test log')}</div>`));
 }
}
