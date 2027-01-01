'use strict';
const Tour30=(()=>{
 const chapters=[
 ['Mission',[
 ['overview','A home for six','Follow one crew from the habitat drawing to its daily resource budget. Use the stop list to jump ahead, or pause to explore any page.'],
 ['mission','One crew day','Choose 14, 30 or 90 days. Each person needs food, oxygen and water every day, even if a farm wing goes offline.'],
 ['mission/gaps','Research questions','Search for an air or water requirement. Its evidence column identifies the measurement or review the team still needs.'],
 ['mission/assets','What can be reused','The inventory distinguishes reported equipment from verified assets. Check ownership and condition before counting a contribution.']]],
 ['Habitat',[
 ['habitat','Read the assembly','Rotate the fitted M23 model. Three tunnels lead to farms and a fourth runs north to the rover and EVA lock.'],
 ['mission/layout','Trace the floor plan','Find the central hub, then follow one tunnel to a farm. Two banks of eleven bays make one wing.'],
 ['habitat/areas/C','Six people in the core','Three shared cabins house two people each. The other 13 central rooms support meals, research and crew services.'],
 ['habitat/assembly/rover','Two ways outside','Look for the rover sleeve on the north side and the separate EVA door and ramp on the east side of the shared lock.'],
 ['mission/expansion','Can another bay fit?','The uncovered margins shrink to half a meter on three sides with the level mound. Check tray access and available utilities before extending a wing.'],
 ['mission/launch','Pack a reinforced shell','Switch from room to hub. The diameter check and the mass limit answer separate questions. Even the bare shells exceed the study’s lunar cargo allowance.'],
 ['habitat/food/cargo','Freight to the Moon','Add contingency food and vary the resupply interval. The study compares landed costs for three transport scenarios and still includes nutrient supplements.']]],
 ['Zucrow',[
 ['site','The preferred plot','Zucrow is a hypothetical site we hope to secure. Follow the proposed fence around the yard, rover course, ground solar fields and detached Mission Control.'],
 ['habitat/assembly/zucrow/cover','See the entire mound','Compare 12 and 36 inches of cover. The level crest carries the upper panels. Change the ground material to see the Moon or Mars treatment.'],
 ['site/handover','Check the drawings','Match the site plan and deck drawing at the hub. The perimeter follows an image trace and still needs a survey and permission.'],
 ['site/handover/engineering','One set of checks','Compare the bare and covered cases. The handover ties the drawing extents to winter energy, shell loads and crew resources.']]],
 ['Structure and airflow',[
 ['habitat/pressure','Pressure across the shell','Select 0.5 or 1 atmosphere inside against vacuum. Compare the load direction with 1 atmosphere outside. The internal range is absolute.'],
 ['habitat/structure','Reinforce the shell','The P11 study uses an 80 mm wall and external rings. Review the shell FEA with soil, solar hardware and support motion before interpreting airflow.'],
 ['habitat/whole','Follow the connected assembly','Trace the frame and connected air zones across the habitat. The model simplifies joints, supports and leaks. Those details still need independent checks.'],
 ['habitat/flow','Inspect the room CFD','Compare air distribution through occupied rooms and farm racks. Check where low velocities persist when a supply path fails.']]],
 ['Life support',[
 ['systems','Trace the loops','Select a line in the systems drawing to follow its endpoints. The drawing represents proposed flows. The mass balances use separate assumptions.'],
 ['systems/register','Check flow direction','Filter the interfaces by resource. A two-way path has two entries. Review the flagged directions before using the register for a balance.'],
 ['habitat/food/campus','Walk the farm layout','Each of the three wings grows all seven products. Inspect how the racks fit and where a crew member can reach them.'],
 ['habitat/food','Lose a farm bay','Change the yield or take a bay offline. Watch food and oxygen respond separately, then compare with the mission simulator’s losses.'],
 ['habitat/food/diet','Check the menu','Meeting the calorie target still leaves nutrient gaps. Inspect the individual reference portions and the six-person totals.'],
 ['habitat/food/resource','Count farm inputs','Compare light energy and crop gas exchange. The rack cost here is only one part of the capital bill.'],
 ['habitat/food/research','Release food for meals','Follow each lot through inspection in PK-01. Held material stays separate from crew food and laboratory samples.'],
 ['habitat/cookbook','Cook for the crew','Open a recipe, check the quantities and trace its ingredients to the farm plan. The galley worksheets and full cookbook are available here.'],
 ['habitat/water','Account for makeup water','Compare recovered condensate with farm and crew demand. Identify the remaining supply and the storage needed during interruptions.'],
 ['habitat/waste','Account for waste','Change the recovery assumptions. Carbon returned to the farm also changes oxygen demand and material held in storage.'],
 ['habitat/air','Protect the air supply','Compare the routine crop balance with emergency support. The crew needs independent air handling through a crop or ventilation failure.']]],
 ['Energy',[
 ['habitat/thermal','Compare heating and cooling','Change the environment and mound depth. Look at both peak conditioning power and annual energy. These are preliminary thermal estimates.'],
 ['habitat/electrical','Follow the electrical loads','Compare the full load with critical service. Short startup peaks affect the distribution equipment even when daily energy is adequate.'],
 ['habitat/solar','Can December balance?','Two fields of 4,256 panels and 1,530 upper panels total 4.418 MWp at 440 W each. The covered December estimate exceeds demand, but some days still need backup.'],
 ['habitat/brush','Clear a panel row','Follow the brush carriage along the track. Its width spans the other axis. Check travel limits and clearance to the next row.'],
 ['habitat/battery','Bridge the dark hours','Watch storage discharge during low generation. Compare converter limits, backup demand and protected reserves with the monthly solar total.'],
 ['habitat/battery/moon','The lunar night','A long night can exhaust the working battery. Scaled surface fission is a potential future supply. The baseline credits no reactor power.'],
 ['habitat/sim','Run an integrated mission','Select a 90-day case and compare a lost wing. Surplus calories in the base case coexist with oxygen, nitrogen and water makeup.']]],
 ['Budget',[
 ['habitat/materials','Inspect the materials bill','Filter the bill by room or system. Quantities from drawings and allowances for unresolved equipment carry different levels of evidence.'],
 ['habitat/materials/rooms','Room by room','Match a room tag to the floor plan. Compare its use and equipment with another room in the same wing.'],
 ['habitat/materials/MC','Equip Mission Control','Check the separate building’s furnishings and equipment against the operator positions.'],
 ['costs','Separate purchases and labor','Compare purchases alone with the paid project total. The student case keeps supervision and specialist work. Vendor packages can include labor.'],
 ['costs/cover','Price the mound','Change cover depth and compare supports, earthwork, solar hardware and battery costs.'],
 ['costs/ledger','Open a cost line','Trace a quantity through its unit price, labor hours and reserve. Unpriced requests still require supplier evidence.'],
 ['costs/basis','Check the assumptions','Inspect the estimating basis before treating a scenario total as a budget. Select another rate to test sensitivity.'],
 ['costs/requests','What needs a quote','Filter the Zucrow requests to find an owner for a package. A planning allowance can coexist with an unpriced quote request.'],
 ['costs/operating','Run the habitat','Compare recurring costs with one mission. Include the ground team, replacement cycles, utilities and consumables.'],
 ['costs/funding','Plan delivery','Follow the work packages and first 90 days. Check which decisions depend on a supplier quote, site access or committed funds.']]],
 ['Control and safety',[
 ['control/instruments','Map the instruments','Select a station on the plan and follow its instrument tags to the proposed mounts.'],
 ['control','Take the ground console','The console uses simulated data. Select a channel and check its trend before trying a fault scenario.'],
 ['control/ground/sensors','Read the sensor list','Filter by station and inspect a channel. The register includes instrument points, controls and cameras.'],
 ['control/ground/cameras','Review camera coverage','Select a simulated view. Ground can select available views without a crew approval prompt. A failed feed still needs an alternate check.'],
 ['control/ground/lights','Lighting and cabin displays','Change a simulated lighting zone or cabin scene. The cabin display is independent of the monitoring cameras.'],
 ['control/ground/log','Read the event log','Review recorded actions and alarms. Compare event times with the affected channel’s history.'],
 ['control/crew','Switch to the crew','Compare local actions with the ground console. Local procedures remain important when a link goes down.'],
 ['control/building','Enter Mission Control','Explore the detached building. Find the operator desks, video wall, equipment area, restroom and break space.'],
 ['habitat/operations','Test an exit route','Trace a blocked path. Two proposed ramp pairs overlap and the 14 discharge routes still require verification at grade.']]],
 ['Practice',[
 ['habitat/assembly/walk','Inspect an interior','Move between the cabins, crop wings and rover port. Use Explore next for free movement outside.'],
 ['game','Walk and drive','Walk with WASD. Jump with Space or Jump, then walk onto or off the mound. Press F beside the rover to board. Drive off the track with WASD. Pause the tour for a clear view.'],
 ['training','Choose a training track','All three tracks use multiple-choice checks with explanations. Practical demonstrations require separate sign-off.'],
 ['training/crew','Practice as crew','Review a daily routine, then try a response to an alarm. Pause the tour to complete a quiz.'],
 ['training/ground','Practice as an operator','Look for the distinction between a lost signal and an actual equipment fault.'],
 ['training/build','Practice as a builder','Review the evidence a student needs before work begins. Completion here grants no site access or construction authorization.']]],
 ['Documents and work plan',[
 ['habitat/files','Download the CAD','Use the common origin for habitat and site. Choose one matched set of cover, upper array and brush files.'],
 ['site/handover/models','Check the STEP register','Match the chosen case to the file list. The separate building detail has an offset and duplicates the building in the site assembly.'],
 ['library','Find a document','Search by name, topic or format. Conference and challenge sources preserve earlier research. Use the handover for current dimensions.'],
 ['site/handover/reviews','What remains open','Filter the evidence register. Each open item needs an owner and a way to demonstrate that it has been resolved.'],
 ['plan','Assign team actions','Filter the 35 team actions by phase, then open an action to see prerequisites, evidence and blockers.'],
 ['plan/queue','Review the full sequence','All 30 design reviews are published. Site permission, detailed engineering and physical tests remain open. Finish to return to the overview.']]]
 ];
 const stops=chapters.flatMap(([chapter,rows])=>rows.map(([path,title,text])=>({chapter,path:'#'+path,title,text})));
 const aliases={'#habitat/archive':'#habitat','#habitat/assembly/stacked':'#habitat','#mission/layout/archive':'#mission/layout','#mission/land':'#site','#mission/field':'#site','#mission/bill':'#habitat/materials','#mission/mockup':'#habitat/operations','#habitat/mockup/cover':'#habitat/assembly/cover','#control/windows':'#control/ground/lights','#control/kit':'#habitat/materials','#control/links':'#control/ground/sensors','#control/instruments/budget':'#habitat/materials','#habitat/structure/p10':'#habitat/structure','#systems/structure/p10':'#habitat/structure','#costs/history':'#costs/basis','#site/drawings/archive':'#habitat/files','#site/drawings':'#habitat/files','#habitat/food/harvest':'#habitat/food'};
 const key='astro.30.guide';
 let index=0,mode='idle',pending=false,upper=false;
 function canonical(h){
   if(h==='#tour'){index=0;mode='active';pending=true;return '#overview'}
   if(!h||h==='#')return '#overview';
   if(Object.hasOwn(aliases,h))return aliases[h];
   if(/^#habitat\/mockup(?:\/|$)/.test(h))return '#habitat/operations';
   if(/^#habitat\/(?:farm(?:\/|$)|food\/(?:P0[56]|air|food|power))/.test(h))return '#habitat/food';
   if(/^#site\/(?!zucrow(?:\/|$)|handover(?:\/|$))/.test(h))return '#site';
   if(/^#habitat\/(?!assembly|areas|food|materials|sim|operations|structure|whole|flow|cfd|air|thermal|electrical|power|solar|brush|battery|cookbook|pressure|water|waste|files)/.test(h))return '#habitat';
   if(!/^#(?:overview|habitat|mission|systems|site|control|costs|training|game|plan|library|main)(?:\/|$)/.test(h))return '#overview';
   return h;
 }
 function save(){try{sessionStorage.setItem(key,JSON.stringify({index,mode}))}catch{}}
 function go(i){
   index=i;mode='active';pending=true;upper=false;
   if(i>=stops.length){index=0;mode='idle';pending=false}
   save();
   if(location.hash!==stops[index].path)location.hash=stops[index].path;else sync();
 }
 function start(){go(mode==='paused'?index:0)}
 function init(){
   try{const s=JSON.parse(sessionStorage.getItem(key));if(s&&stops[s.index]&&['paused','active'].includes(s.mode)){index=s.index;mode=s.mode}}catch{}
   el('guideStart').onclick=()=>mode==='active'?pause():start();
   el('guided').onclick=e=>{
     const b=e.target.closest('button');if(!b)return;
     switch(b.dataset.step){
       case 'prev':go(Math.max(0,index-1));break;
       case 'next':go(index+1);break;
       case 'skip':{const i=stops.findIndex((s,i)=>i>index&&s.chapter!==stops[index].chapter);go(i<0?stops.length:i);break}
       case 'pause':pause();break;
       case 'restart':go(0);break;
       case 'move':upper=!upper;sync();break;
     }
   };
   el('guided').onchange=e=>{if(e.target.id==='stop30')go(+e.target.value)};
 }
 function pause(){mode='paused';sync()}
 function sync(){
   const h=location.hash,card=el('guided');
   if(!pending&&mode==='active'&&h!==stops[index].path){
     const i=stops.findIndex(s=>s.path===h);
     if(i<0)mode='paused';else index=i;
   }
   pending=false;save();
   const show=mode==='active',resume=mode==='paused',b=el('guideStart');
   $('span',b).textContent=show?'Pause':resume?'Resume':'Tour';
   b.setAttribute('aria-label',show?'Pause guided tour':resume?'Resume guided tour':'Start guided tour');
   if(el('begin30')){el('begin30').textContent=show?'Next stop →':resume?'Resume guided tour':'Start guided tour';el('begin30').onclick=show?()=>go(1):start}
   card.hidden=!show;document.body.classList.toggle('guiding30',show);card.classList.toggle('upper30',upper);
   if(!show){card.replaceChildren();return}
   const s=stops[index],last=index===stops.length-1;
   const button=(cmd,name,props='')=>`<button data-step="${cmd}" ${props}>${name}</button>`;
   card.innerHTML=`<div class="track30"><div style="width:${100*(index+1)/stops.length}%"></div></div>
    <div class="meta30"><label><select aria-label="Go to tour stop" id="stop30">${stops.map((o,i)=>`<option value="${i}" ${i===index?'selected':''}>${i+1} / ${stops.length} · ${esc(o.chapter)} — ${esc(o.title)}</option>`).join('')}</select><span>${index+1} / ${stops.length} &nbsp; ${esc(s.chapter)} ⌄</span></label>
     ${button('move',upper?'↓':'↑','aria-label="Move tour panel"') }${button('pause','Pause')}</div>
    <div role="status" aria-live="polite"><h2>${esc(s.title)}</h2><p>${esc(s.text)}</p></div>
    <div class="steps30">${button('restart','Restart')}${button('skip','Skip','title="Skip this chapter"')}<span></span>${button('prev','Previous',index?'':'disabled')}${button('next',last?'Finish':'Next')}</div>`;
 }
 return {init,sync,start,canonical,stops};
})();
