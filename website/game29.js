'use strict';
const Game29=(()=>{
 const J=Motion29,G=HANDOVER27;
 let session;
 const visible=(node,yes)=>node.hidden=!yes;
 const svg=(paths)=>`<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">${paths}</svg>`;
 const pin=svg('<path d="M12 22s8-8 8-13a8 8 0 1 0-16 0c0 5 8 13 8 13Z"/><circle cx="12" cy="9" r="3"/>');
 const exit=svg('<path d="M10 4H4v16h6m-2-8h13m-5-5 5 5-5 5"/>');
 const help=svg('<circle cx="12" cy="12" r="9.5"/><path d="M9.5 9a2.5 2.5 0 1 1 4 2c-1.5 1-1.5 1.5-1.5 2.2M12 16.5v.1"/>');
 const reset=svg('<path d="M4 11a8 8 0 1 1 1.5 6M4 5v6h6"/>');
 function groups(){
   return [['Grounds',['ROVER','COURSE','OVAL','YARD','MC','PV1','PV2','OUT','BANK']],
     ['Hub, ramp and airlock',['HUB','AL','PORT','EVA']],
     ['Mission Control',Object.keys(J.spots).filter(k=>k.startsWith('MC-'))],
     ['Walk on cover · minimum 12 in',Object.keys(Walk17.pin)],
     ...['C','W','E','S'].map((z,i)=>[['Central rooms','West farms','East farms','South farms'][i],RADIAL12.bays.filter(b=>b.z===z).map(b=>b.tag).sort()])]
     .map(([name,keys])=>`<optgroup label="${name}">${keys.map(k=>`<option value="${k}">${J.spots[k][5]}</option>`).join('')}</optgroup>`).join('');
 }
 function map(canvas,s,large){
   const ctx=canvas.getContext('2d'),w=canvas.width,h=canvas.height,actor=s.drive?s.rover:s.player;
   const p=actor,x=large?67:p.x,y=large?25:p.y;
   const span=large?534:s.drive?136:p.zone==='deck'?38:p.zone==='roof'?86:122;
   const k=h/span,u=a=>(a-x)*k+w/2,v=b=>h/2-(b-y)*k;
   const point=(x,y,r,c)=>{ctx.beginPath();ctx.arc(u(x),v(y),r,0,2*Math.PI);ctx.fillStyle=c;ctx.fill()};
   const line=(a,b,x,y,c,r)=>{ctx.strokeStyle=c;ctx.lineWidth=r;ctx.beginPath();ctx.moveTo(u(a),v(b));ctx.lineTo(u(x),v(y));ctx.stroke()};
   const label=(str,x,y,c='#fff')=>{ctx.textAlign='center';ctx.fillStyle=c;ctx.font='bold '+(large?17:19)+'px Inter,sans-serif';ctx.lineWidth=5;ctx.strokeStyle='#10212b';ctx.strokeText(str,u(x),v(y));ctx.fillText(str,u(x),v(y))};
   const face=(path,c,b)=>{ctx.beginPath();path.forEach(([a,d],i)=>ctx[i?'lineTo':'moveTo'](u(a),v(d)));ctx.closePath();ctx.fillStyle=c;ctx.fill();ctx.strokeStyle=b;ctx.lineWidth=2;ctx.stroke()};
   ctx.fillStyle='#142534';ctx.fillRect(0,0,w,h);face(G.trace,'#203841','#91a8a6');
   for(const z of G.site){
     ctx.fillStyle=({H:'#374950',Y:'#816847',RV:'#604e3d',MC:'#d3e7ef',PV1:'#375978',PV2:'#375978'})[z.id]||'#586569';
     ctx.fillRect(u(z.x),v(z.y+z.depth),z.width*k,z.depth*k);
   }
   const t=G.track;ctx.beginPath();ctx.strokeStyle='#ead09e';ctx.lineWidth=8*k;
   ctx.arc(u(t.x),v(t.y+13.5),34*k,pi,2*pi);ctx.arc(u(t.x),v(t.y-13.5),34*k,0,pi);ctx.closePath();ctx.stroke();
   line(0,48,0,91,'#ead09e',5.5*k);
   if(s.depth&&p.zone!=='deck')face(G.toe,'#7b6647','#d5b78c');
   for(const r of RADIAL12.links)line(...r,'#7fa7b7',Math.max(1.3,k*1.48));
   for(const [,a,b,c,d,j] of G.bays){
     ctx.fillStyle=({W:'#71c8ad',S:'#f2b859',C:'#d1dce0',E:'#7ab4e7'})[j];
     ctx.fillRect(u(a-c/2),v(b+d/2),c*k,d*k);
   }
   if(s.depth&&p.zone!=='deck'||large||p.y< -30)for(const [tag,a,b,c,d] of G.racks){
     if(!tag.startsWith('PV')&&(!s.depth||p.zone==='deck'))continue;
     line(a,b,a+c,b,'#93b4d5',Math.max(.74,d*k));
   }
   if(large){
     for(const r of [['PV1',0,-151],['PV2',147,-151],['Crew yard',115,-16],['Control',167,-43],['Rover track',-29,122],['Habitat',0,3],['Ramp',35,60],['N',116,249]])label(...r);
   }else{
     if(p.zone==='deck'||p.zone==='roof')label('Hub',0,1);
     if(p.zone==='ground'||s.drive)for(const r of [['MC',151,-43],['EVA',25,57],['Port',0,42],['Track',-29,121],['Yard',116,-24],['PV1',0,-104],['PV2',149,-104]])label(...r);
   }
   if(!s.drive){point(s.rover.x,s.rover.y,10,'#17232b');point(s.rover.x,s.rover.y,7,'#ffc553')}
   ctx.save();ctx.translate(u(p.x),v(p.y));ctx.rotate(p.a);ctx.beginPath();ctx.moveTo(0,-17);ctx.lineTo(11,12);ctx.lineTo(0,7);ctx.lineTo(-11,12);ctx.closePath();ctx.fillStyle='#fff';ctx.fill();ctx.strokeStyle='#152739';ctx.lineWidth=3;ctx.stroke();ctx.restore();
 }
 const pi=Math.PI;
 function show(){
   const s=session||=J.start(Terrain13.world,Terrain13.depth);
   s.world=Terrain13.world;J.cover(s,Terrain13.depth);
   const stop=location.hash.split('/')[1];
   if(stop&&!s.drive&&Object.hasOwn(J.spots,stop))J.jump(s,stop);
   Terrain13.set(s.world,s.depth);
   const sim=Operator9.create();
   main.innerHTML=`<section class="gx" aria-label="Interactive Zucrow site">
   <canvas id="gView" tabindex="0" aria-label="Walk or drive. Drag to look. Press H for controls."></canvas>
   <div class="gxTop">
    <div class="gxPlace"><small>ASTRO-USA &nbsp; / &nbsp; ZUCROW</small><h1 id="gTitle"></h1></div>
    <div class="gxSets">
     <div aria-label="Ground, yard and cover material" title="Change ground, rover course, yard and habitat cover together" role="group">${['Earth','Moon','Mars'].map(w=>`<button data-world="${w}"><i></i>${w}</button>`).join('')}</div>
     <div aria-label="Habitat cover depth" role="group">${['No cover','12 in','36 in'].map((d,i)=>`<button data-depth="${[0,.3048,.9144][i]}">${d}</button>`).join('')}</div>
    </div>
    <div class="gxTools"><button id="gLocations">${pin}Locations</button><button id="gHelp" aria-label="Controls" title="Controls (H)">${help}</button></div>
   </div>
   <div id="gNotice" role="status"></div>
   <div class="gxFoot">
     <button id="gMini" aria-label="Show full site map"><canvas width="342" height="274"></canvas><b>N ↑</b><span id="gCoord"></span></button>
     <div class="gxBar">
       <div id="gSpeed"></div><div class="gxActs"><div id="gAction"></div><button id="gLeap" data-do="leap" title="Jump (Space)"><span aria-hidden="true">↑</span>Jump</button></div>
       <div class="gxKeys" id="gKeys"></div>
     </div>
     <div id="gSteps"><button data-go="HUB">Central hub</button><button data-go="MC">Mission Control</button><button data-go="TOP">Walk on cover</button><button data-go="OUT">${exit} Go outside</button></div>
     <div id="gDrive"><button id="gCam"></button><button id="gAssist"></button><button id="gReset">${reset} Reset rover</button></div>
   </div>
   <div class="gxTouch"><button data-hold="a" aria-label="Turn left">↶</button><button data-hold="w" aria-label="Forward">↑</button><button data-hold="s" aria-label="Reverse">↓</button><button data-hold="d" aria-label="Turn right">↷</button></div>
   <div class="gxNote">Zucrow is our preferred hypothetical plot. It has not been confirmed or secured.</div>
   <aside id="gPanel" hidden aria-label="Site navigation"></aside><section id="gDesk" hidden aria-label="Operator station"></section>
   </section>`;
   const $=k=>document.getElementById('g'+k),view=$('View'),root=main.querySelector('.gx'),panel=$('Panel'),desk=$('Desk');
   const paint=Scene29.create(view);
   let pressed={},frame=0,drag=null,active=false,prev=0,dirty=true,timer=0,feedback='',sheet='',oldKey='',focusReturn=null,feed='F-W01',lastTick=0;
   const notify=(msg,ms=2200)=>{
     clearTimeout(timer);feedback=msg;
     $('Notice').textContent=feedback||s.bump;
     if(msg)timer=setTimeout(()=>{feedback='';$('Notice').textContent=s.bump},ms);
   };
   const clear=()=>{pressed={};drag=null;prev=0};
   // Accumulate held input independently of frame rate. Include short taps between paints.
   function advance(now){
     if(!prev||sheet||s.seat){prev=now;return}
     const dt=Math.min(.55,Math.max(0,(now-prev)/1000));prev=now;
     if(dt>0&&(Object.keys(pressed).length||s.drive&&s.rover.v||s.player.air!=null)){
       J.step(s,dt,pressed);dirty=true;
     }
   }
   function hold(name,on){
     if(on===!!pressed[name])return;
     const now=performance.now();advance(now);
     if(on)pressed[name]=true;
     else{
       delete pressed[name];
       if(!s.drive&&(name==='a'||name==='d')){
         const axis=Math.round(s.player.a/(pi*.5))*pi*.5;
         if(Math.abs(s.player.a-axis)<.08)s.player.a=axis;
       }
     }
     refresh();
   }
   const stopRover=()=>{if(s.drive){s.rover.v=0;s.rover.park=true;s.rover.steer=0}};
   const refresh=()=>{dirty=true;if(!frame)frame=requestAnimationFrame(tick)};
   const showDesk=()=>{
     visible(desk,s.seat);
     if(!s.seat)return;
     const sys=s.seat==='systems';
     desk.innerHTML=`<div class="gxDeskTop"><strong>Mission Control</strong><small>SIMULATION</small><button data-do="desk">Stand up ×</button></div>
       <div class="gxSwitch"><button data-seat="systems" aria-pressed="${sys}">Systems</button><button data-seat="communications" aria-pressed="${!sys}">Cameras</button></div>
       ${sys?'<dl id="gData"></dl><a href="#control/ground">Open ground console ↗</a>':`<select id="gFeed" aria-label="Simulated camera">${RADIAL12.bays.map(b=>`<option value="${b.tag}" ${feed===b.tag?'selected':''}>${J.spots[b.tag][5]}</option>`).join('')}</select><canvas id="gPreview" aria-label="Synthetic room view"></canvas><a href="#control/ground/cameras">Open all camera views ↗</a>`}`;
     if(!sys){
       const renderCam=()=>ZR7.preview($('Preview'),feed,'room');
       $('Feed').onchange=()=>{feed=$('Feed').value;renderCam()};renderCam();
     }else samples();
   };
   function samples(){
     Operator9.advance(sim,1);
     $('Data').innerHTML=[0,1,2,3,4,6].map(i=>{
       const [tag,name,unit]=STATIONS12.channel[i];return `<div><dt>${tag} · ${name}</dt><dd>${Operator9.sample(sim,i).toFixed(i===2?0:1)} <small>${unit}</small></dd></div>`;
     }).join('');
   }
   function travel(id){
     const msg=J.jump(s,id);if(msg){notify(msg);return}
     Terrain13.set(s.world,s.depth);clear();showDesk();close();notify('');refresh();
   }
   function close(){
      visible(panel,false);sheet='';root.classList.remove('gxOpen');
      (focusReturn?.isConnected?focusReturn:view).focus({preventScroll:true});focusReturn=null;clear();refresh();
   }
   function open(id){
     if(id===sheet){close();return}
     if(!sheet)focusReturn=document.activeElement;
     clear();stopRover();sheet=id;root.classList.add('gxOpen');visible(panel,true);
     const loc=id==='map';
     panel.innerHTML=`<div class="gxSheetTop"><h2>${loc?'Zucrow site':'Controls'}</h2><button id="gClose" aria-label="Close panel">×</button></div>
     ${loc?`<div class="gxMapRow"><canvas id="gMap" width="482" height="590" aria-label="Site boundary, arrays, rover and player"></canvas><div><p>North is up. The white arrow marks your position. The gold dot marks the rover.</p>
     ${s.drive?'<p>Rover parked. Exit to change location.</p><button data-do="board">Exit rover</button>':`<label for="gJump">Change module or location</label><select id="gJump">${groups()}</select><button id="gGo" class="gxPrime">Go to location →</button>
     <div class="gxQuick"><button data-go="ROVER">Find rover</button><button data-go="AL">Airlock</button><button data-go="YARD">Crew yard</button><button data-go="MC">Control</button><button data-go="PV1">PV1</button><button data-go="PV2">PV2</button><button data-go="BANK">East slope</button><button data-go="TOP">Mound top</button></div>`}
     <button data-do="reset">${reset} Reset rover</button></div></div>
     <p>One fence follows the proposed outer boundary. The interior is open. This preferred site has not been confirmed or secured.</p>`:
     `<div class="gxInstructions"><h3>On foot</h3><p>W / S moves forward or back. A / D turns. Drag to look around. Hold Shift to run. Press Space or tap Jump to hop. Q / X steps sideways. Use the arrow buttons on a touchscreen.</p>
     <p>Farm and cabin doors slide open as you approach. Use E at the airlock and Mission Control. Press T at the operator desks. From the crew yard, walk east to the south apron and enter Mission Control. All readings and camera views are simulated.</p>
     <p>Choose Locations (M) for all 82 rooms. Take the north lock to the connector or turn east through the EVA door and walk down the ramp. Walk up or down the sloped banks at either depth. Choose Cover slope · east base to start at ground level. This and Walk on cover select 12 inches if the habitat is bare. Removing cover while on it returns you to the hub.</p>
     <h3>In the rover</h3><p>Press F to board. W accelerates and S reverses. A / D steers. Free drive is the default. Explore the open ground inside the fence. Turn on Course assist while on the approach or oval to follow it automatically. Steer off the lane to return to free drive. Press C for the cab or chase view.</p>
     <p>Hold Space to brake. At a stop, press P to park, then F to step out. R resets the vehicle at the port. Buildings, solar banks, piles, ramps, the mound and fence still block the rover. Leaving the track clears your partial lap. Opening this panel or switching tabs parks it.</p>
     <p>H opens controls. Esc closes a panel or leaves a desk. Earth, Moon and Mars change both ground and cover materials while keeping the same layout and motion. This is a virtual model of a proposed site.</p></div>`}`;
     if(loc){
        map($('Map'),s,true);
        if(!s.drive)$('Go').onclick=()=>travel($('Jump').value);
     }
     $('Close').onclick=close;$('Close').focus();refresh();
   }
   
   function act(key){
     let msg='';
     switch(key){
       case 'door': if(!J.toggle(s))msg=J.closestDoor(s)?'Step clear of the door.':'Stand closer to a door.';else s.bump='';break;
       case 'desk':if(J.seat(s)){clear();showDesk()}else msg='Move closer to the operator desks.';break;
       case 'board':msg=J.board(s);clear();if(!msg&&sheet)close();break;
       case 'park':if(!J.park(s))msg='Brake to a stop to engage park.';break;
       case 'brake':stopRover();clear();break;
       case 'reset':msg=J.reset(s)?'Rover parked at the north port.':'Step clear of the parking space.';if(sheet)close();break;
       case 'leap':if(J.leap(s)){prev=performance.now();view.focus({preventScroll:true})}break;
       case 'assist':if(!J.assistance(s))msg='Return to the lane or reset at the port for course assist.';break;
       case 'cam':s.cam=s.cam==='cab'?'chase':'cab';s.look=s.tilt=0;break;
     }
     notify(msg);refresh();
   }
   function hud(){
      const b=s.rover,p=s.drive?b:s.player,d=J.closestDoor(s),heading=(Math.round(p.a*180/pi)%360+360)%360;
      $('Title').textContent=J.place(s);$('Coord').textContent=String(heading).padStart(3,'0')+'° · '+Math.abs(Math.round(p.x))+(p.x<-.5?' W / ':' E / ')+Math.abs(Math.round(p.y))+(p.y<-.5?' S':' N');
      map($('Mini').querySelector('canvas'),s,false);
      if(!feedback)$('Notice').textContent=s.bump;
      visible($('Leap'),!s.drive&&!s.seat);
      $('Leap').classList.toggle('inAir',s.player.air!=null);
      visible($('Speed'),s.drive);visible($('Steps'),!s.drive&&!s.seat);visible($('Drive'),s.drive);
      if(s.drive)$('Speed').textContent=`${b.park?'P':b.v<0?'R':'D'}  ·  ${Math.abs(b.v*3.6).toFixed(1)} km/h   /   ${Math.round(b.dist)} m   /   ${J.lane(b.x,b.y)?'Lap '+(b.laps+1):'Off track'}`;
      const btn=(key,text,short)=>`<button class="gxPrime" data-do="${key}"><kbd>${short}</kbd>${text}</button>`;
      const body=s.drive?(b.park?btn('board','Exit rover','F'):Math.abs(b.v)>.14?btn('brake','Brake & park','␣'):btn('park','Park rover','P')):
        s.seat?'':(J.canBoard(s)?btn('board','Board rover','F'):'')+(d?btn('door',(s.open.has(d.id)?'Close ':'Open ')+d.name,'E'):'')+(J.atDesk(s)?btn('desk','Use desk','T'):'');
      if(body!==oldKey){$('Action').innerHTML=oldKey=body}
      visible($('Keys'),!s.seat);
      $('Keys').textContent=s.drive?'W / S  Drive   ·   A / D  Steer   ·   Space  Brake   ·   P  Park':'W A S D  Walk   ·   Space  Jump   ·   Shift  Run   ·   Drag to look';
      $('Cam').textContent=s.cam==='cab'?'Chase view':'Cab view';$('Assist').textContent=s.assist?'Course assist on':'Course assist off';$('Assist').setAttribute('aria-pressed',s.assist);
      for(const node of root.querySelectorAll('[data-world],[data-depth]'))node.setAttribute('aria-pressed',node.hasAttribute('data-world')?node.dataset.world===s.world:+node.dataset.depth===s.depth);
   }
   root.addEventListener('click',e=>{
      const node=e.target.closest('button');if(!node)return;
      const {world,depth,go,do:action,seat}=node.dataset;
      if(world||depth){
         if(world)s.world=world;
         else if(!J.cover(s,+depth)){notify('Move yourself or the rover clear of the mound first.');return}
         Terrain13.set(s.world,s.depth);
         const material=Terrain13.palettes[s.world].name;
         notify(material+' · ground, yard and course'+(s.depth?' · '+Math.round(s.depth/.0254)+' in cover':' · no cover'));
         refresh();
      }else if(go)travel(go);
      else if(action)act(action);
      else if(seat){s.seat=seat;showDesk();refresh()}
   });
   $('Mini').onclick=$('Locations').onclick=()=>open('map');$('Help').onclick=()=>open('help');
   $('Reset').onclick=()=>act('reset');$('Cam').onclick=()=>act('cam');$('Assist').onclick=()=>act('assist');
   const keys={w:'w',s:'s',a:'a',d:'d',arrowup:'w',arrowdown:'s',arrowleft:'a',arrowright:'d',shift:'fast',q:'west',x:'east',' ':'brake'};
   function key(e){
      if(e.altKey||e.metaKey||e.ctrlKey)return;
      const k=e.key.toLowerCase(),name=keys[k];
      if(e.type==='keyup'){if(name)hold(name,false);return}
      if(k==='escape'){if(sheet)close();else if(s.seat)act('desk');else if(s.drive)act('brake');return}
      if(e.target.tagName==='SELECT'||e.target.tagName==='INPUT')return;
      if(k==='m'||k==='h'){if(!e.repeat)open(k==='m'?'map':'help');return}
      if(sheet)return;
      if(name){
        if(e.key===' '&&!s.drive){
          if(s.seat)return;
          e.preventDefault();if(!e.repeat)act('leap');return;
        }
        e.preventDefault();if(!s.seat)hold(name,true);
        return;
      }
      const action={e:'door',t:'desk',f:'board',p:'park',c:'cam',r:'reset'}[k];
      if(!e.repeat&&action)act(action);
   }
   for(const node of root.querySelectorAll('[data-hold]')){
      const name=node.dataset.hold;
      node.onpointerdown=e=>{e.preventDefault();node.setPointerCapture(e.pointerId);hold(name,true)};
      node.onlostpointercapture=node.onpointerup=node.onpointercancel=()=>hold(name,false);
   }
   view.onpointerdown=e=>{
      if(sheet){close();return}
      if(s.seat)return;
      view.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY];view.focus({preventScroll:true});
   };
   view.onpointerup=view.onpointercancel=()=>drag=null;
   view.onpointermove=e=>{
     if(!drag)return;
     const dx=(e.clientX-drag[0])*.005,dy=(e.clientY-drag[1])*.005;drag=[e.clientX,e.clientY];
     if(s.drive){s.look=J.clamp(s.look+dx,-1.43,1.43);s.tilt=J.clamp(s.tilt+dy,-.54,.62)}
     else{s.player.a=J.wrap(s.player.a+dx);s.player.tilt=J.clamp(s.player.tilt+dy,-1.23,1.37)}
     refresh();
   };
   function tick(time){
     frame=0;
     advance(performance.now());
     const moving=!sheet&&!s.seat&&(Object.keys(pressed).length>0||s.drive&&!!s.rover.v||s.player.air!=null);
     
     if(dirty||moving||active){
       paint(s,!!moving||!!drag);hud();dirty=false;active=moving||!!drag;
     }
     if(s.seat==='systems'&&time-lastTick>=1000){samples();lastTick=time}
     if(moving||active||s.seat==='systems')frame=requestAnimationFrame(tick);
     else prev=0;
   }
   const blur=()=>{clear();stopRover();refresh()};
   const size=new ResizeObserver(refresh);size.observe(view);
   window.addEventListener('keydown',key);window.addEventListener('keyup',key);window.addEventListener('blur',blur);
   clean=()=>{
     clear();stopRover();if(frame)cancelAnimationFrame(frame);clearTimeout(timer);size.disconnect();
     window.removeEventListener('keydown',key);window.removeEventListener('keyup',key);window.removeEventListener('blur',blur);
   };
   showDesk();hud();refresh();
 }
 return {show,groups};
})();
