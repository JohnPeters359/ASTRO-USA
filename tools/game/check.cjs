'use strict';
// Run from the repository root with Node. Use the same CAD, site datum and scripts as the page.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8'),html=read('index.html'),main=read('website/main.js');
const scripts=[...html.matchAll(/<script defer src="([^"]+)"/g)].map(r=>r[1]);
assert.equal(scripts.pop(),'website/main.js');
const {J,S,G,R,M,UI,walk,terrain,CAD}=vm.runInNewContext(scripts.map(read).join('\n')+
  '\n;({J:Motion29,S:Scene29,G:HANDOVER27,R:RADIAL12,M:Control23,UI:Game29,walk:Walk17,terrain:Terrain13,CAD:HabitatCAD})',{});
assert(html.includes('href="#game"')&&main.includes('game:Game29.show'));
const stage=+main.match(/const reviewed=(\d+)/)[1];
assert(stage>=29);
if(stage===29)assert(read('REVIEW_QUEUE.md').includes('| 1 | 30 |'));
const keys=Object.keys(J.spots);
assert.equal(new Set([...UI.groups().matchAll(/<option value="([^"]+)"/g)].map(v=>v[1])).size,keys.length);
assert.equal(G.bays.length,82);
for(const z of ['W','E','S'])assert.equal(G.bays.filter(b=>b[5]===z).length,22);
assert.equal(G.racks.length,412);
assert.equal(G.racks.filter(b=>!b[0].startsWith('PV')).length,108);
const close=(a,b,t=.08)=>assert(Math.abs(a-b)<t,`${a} vs ${b}`);
const go=(s,k)=>assert.equal(J.jump(s,k),'',k);
const to=(s,x,y)=>{J.move(s,x-s.player.x,y-s.player.y);close(s.player.x,x);close(s.player.y,y)};
const walkDoor=(s,id)=>{assert.equal(J.closestDoor(s)?.id,id);assert(J.toggle(s));assert(s.open.has(id))};
const simulate=(s,time,i,fps=30)=>{for(let n=0;n<time*fps;n++)J.step(s,1/fps,i)};
const worlds=['Earth','Moon','Mars'],depths=[0,.3048,.9144];
for(const world of worlds)for(const depth of depths){
 const s=J.start(world,depth);
 assert(J.free(s,s.player.x,s.player.y)&&J.canBoard(s));
 for(const k of keys){
    const u=J.start(world,depth);go(u,k);
    assert(J.free(u,u.player.x,u.player.y),k);
    assert(J.place(u));
 }
 // Route every bay from the hub through the one-floor centerline network.
 for(const bay of R.bays){
   go(s,'HUB');to(s,0,0);
   for(const [x,y] of bay.walk)to(s,x,y);
   close(s.player.x,bay.mid[0]);close(s.player.y,bay.mid[1]);
 }
 go(s,'YARD');to(s,148.65,-50);
 s.player.a=0;simulate(s,2,{w:true});assert(s.player.y< -46);
 walkDoor(s,'front');to(s,148.65,-45.94);
 assert(!J.toggle(s),'cannot close through player');
 to(s,148.65,-44.56);J.move(s,0,3);
 assert(s.player.y< -43.45,'chair collision');
 assert(J.seat(s)&&s.seat==='systems');assert(J.seat(s)&&!s.seat);
 for(const [id,x,y] of [['wc',152.35,-44.69],['break',152.35,-41.42]]){
    assert(!J.free(s,x,y,'ground'));
    go(s,id==='wc'?'MC-wash':'MC-break');
    walkDoor(s,id);assert(J.free(s,x,y,'ground'));
 }
 go(s,'MC-desk');to(s,150.8,-44.55);
 assert(J.seat(s)&&s.seat==='communications');J.seat(s);
 assert(!M.clear(1.6,3));assert(!J.free(s,148.6,-43,'ground'));
 assert(!J.free(s,107.275,-35.725,'ground'),'yard gantry');
 assert(!J.free(s,0,320,'ground'),'site perimeter');
 for(const [,a,b,c,d] of G.sweeps.filter(r=>r[0].startsWith('PV')))assert(!J.free(s,(a+c)/2,(b+d)/2,'ground'));
 go(s,'AL');J.move(s,0,4);walkDoor(s,'transfer');to(s,0,42.86);
 J.move(s,4.05,0);assert(s.player.x<2);walkDoor(s,'eva');to(s,4.05,42.86);
 to(s,4.05,52.5);to(s,34.8,52.5);assert.equal(s.player.zone,'ground');
 to(s,4.05,52.5);assert.equal(s.player.zone,'deck');
 to(s,4.05,42.86);to(s,0,42.86);J.move(s,0,3);walkDoor(s,'dock');to(s,0,45);
 assert(J.canBoard(s));assert.equal(J.board(s),'');assert.equal(J.board(s),'');
 go(s,'WEST');const prev=JSON.stringify(s.player);
 assert(J.cover(s,.3048));close(J.height(s.player,s.depth),6.3948);
 assert(J.cover(s,.9144));close(J.height(s.player,s.depth),7.0044);
 assert.equal(JSON.stringify(s.player),prev);
 for(const next of worlds){
    s.world=next;assert.equal(JSON.stringify(s.player),prev);assert(s.open.has('front')&&s.open.has('dock'));
    for(const [,a,b,c,d] of G.sweeps.filter(r=>!r[0].startsWith('PV')))assert(!J.free(s,(a+c)/2,(b+d)/2,'roof'));
 }
 // Step off the west array and drop into the open cut by the south service lane.
 J.move(s,0,-14);simulate(s,2,{});assert.equal(s.player.zone,'ground');assert(J.free(s,s.player.x,s.player.y));
 for(const d of [.3048,.9144]){
   assert(J.cover(s,d));go(s,'BANK');assert(J.leap(s));assert(!J.leap(s));
   simulate(s,.5,{});assert(s.player.air>1);simulate(s,.65,{});assert.equal(s.player.air,undefined);
   simulate(s,2,{w:true});assert.equal(s.player.zone,'roof');assert(J.height(s.player,d)>0&&J.height(s.player,d)<J.worldZ(d));
   simulate(s,4,{w:true});close(J.height(s.player,d),J.worldZ(d));
   assert(J.leap(s));simulate(s,1.3,{});assert.equal(s.player.air,undefined);
   simulate(s,6,{s:true});assert.equal(s.player.zone,'ground');assert(!s.bump);close(s.player.x,77);
   to(s,-1+77,0);to(s,68,0);assert(J.leap(s));simulate(s,2,{s:true,fast:true});
   assert.equal(s.player.zone,'ground');assert.equal(s.player.air,undefined);
 }
 go(s,'TOP');
 assert(J.cover(s,0));assert.equal(s.player.zone,'deck');
}
console.log(keys.length,'locations × 9 settings, 82 routes, ramp, doors, both desks, arrays and outer fence OK');
for(const [i,w] of worlds.entries()){
 const s=J.start(w,depths[i]);assert.equal(J.board(s),'');
 assert(!s.assist);assert(J.assistance(s));assert(!J.leap(s));
 const fps=[10,30,60][i];
 simulate(s,3,{w:true},fps);
 assert(!J.park(s));assert(J.board(s));assert(s.drive);assert(J.jump(s,'MC'));
 for(let n=0;n<80*fps;n++){
   if(n%fps===0)s.world=worlds[(n/fps)%3];
   J.step(s,1/fps,{w:true});
   assert(!s.bump);assert(J.onRoad(s.rover));assert(s.rover.v<=9);
 }
 assert(s.rover.laps>=2);simulate(s,1.25,{brake:true},fps);assert.equal(s.rover.v,0);
 assert(J.board(s),'exit requires park');assert(J.park(s));assert(J.board(s,()=>false));assert(s.drive);
 assert.equal(J.board(s),'');assert(!s.drive);assert(J.free(s,s.player.x,s.player.y));
 go(s,'ROVER');assert(J.canBoard(s));assert(J.reset(s));go(s,'ROVER');assert.equal(J.board(s),'');
 s.assist=false;simulate(s,2,{w:true,d:true});assert(s.rover.a>0&&s.bump);assert(!J.onRoad(s.rover));assert(J.driveClear(s,s.rover));
 const y=s.rover.y;simulate(s,.5,{s:true});assert(s.rover.v<0&&s.rover.y<y);
 assert(J.reset(s));simulate(s,2,{w:true,a:true});assert(s.rover.a<0&&!s.bump);assert(!J.onRoad(s.rover));assert(!J.assistance(s));
 simulate(s,1,{brake:true});assert(J.park(s));assert.equal(J.board(s),'');assert(J.free(s,s.player.x,s.player.y));
 assert.equal(J.board(s),'');assert(J.reset(s));simulate(s,9,{w:true});assert(!J.onRoad(s.rover));assert(!s.bump);
 assert(s.rover.y>105);simulate(s,17,{w:true});assert(s.bump);assert(J.driveClear(s,s.rover));
 assert(J.inPoly(G.trace,s.rover.x,s.rover.y,3.2));
 assert(J.reset(s)&&s.rover.park);assert.equal(J.board(s),'');
}
for(const [x,y] of [[117,-25],[0,-100],[149,-100],[4.05,52.5],[0,45],[148,-44],[0,121],[3,60]])assert(!J.onRoad({x,y,a:0}));
const driveState=J.start('Earth',.9144);
for(const [x,y] of [[107.275,-35.725],[148,-44],[4,52],[70,0],[0,45],[0,300],[149,-100]])assert(!J.driveClear(driveState,{x,y,a:.25}));
for(const [x,y] of [[20,65],[86,4],[-79,10]])assert(J.driveClear(driveState,{x,y,a:.35}));
assert(J.board(driveState)==='');assert(J.assistance(driveState));simulate(driveState,2,{w:true,a:true});
assert(!driveState.assist&&!J.onRoad(driveState.rover));assert.equal(driveState.rover.gates,0);
console.log('Jump, slope ascent and descent, off-track driving, fence and obstacle checks OK');
console.log('Assisted laps at 10, 30 and 60 Hz, manual steering, reverse, parking and blocked exits OK');
const scene=S.build(),draw=CAD.renderer(),s=J.start();
function frame(){
 const c=S.camera(s,1.5),m=scene(s,c);
 assert(m.v.every(Number.isFinite));
 const r=draw(m,{game:true,walk:true,fast:true,far:560,target:[c.x,c.y,c.z],scale:164,pitch:c.tilt,yaw:-c.a},240,160);
 assert(r.depth.some(x=>x>0));assert(r.image.some(x=>x>0));
}
for(const id of ['ROVER','YARD','MC','MC-desk','EVA','AL','PORT','HUB','F-E01','F-W17','F-S20','PV1','PV2','EAST','WEST','SOUTH','TOP']){
 go(s,id);frame();
}
for(const world of worlds){
 s.world=world;assert(J.cover(s,.9144));frame();
 go(s,'ROVER');J.board(s);
 for(const cam of ['cab','chase']){s.cam=cam;frame()}
 J.board(s);go(s,'TOP');
}
console.log('Rendered 26 representative views. Site exploration checks passed.');
