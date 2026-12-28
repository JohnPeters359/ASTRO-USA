'use strict';
// Runs entirely offline. Each test gets a fresh independent exercise.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const scripts=['simulation','assembly-data','zucrow-crew','zucrow-site','assembly','mockup-data','mockup','controls-data','instruments','operator'];
const [o,d,engine,z,lab,prices]=vm.runInNewContext(scripts.map(k=>fs.readFileSync('website/'+k+'.js','utf8')).join('\n')+
 '\n[Operator9,INSTRUMENTS,HabitatCAD,ZUCROW_ONE,FitLab,InstStudy]');
const dir='primary-habitat/controls/',records=[['Case','Exercise','Expected result','Software','Physical check']];
function test(name,result,fn){
 const s=o.create(),crew=(...a)=>o.command(s,'Crew',...a),ground=(...a)=>o.command(s,'Ground',...a);
 fn(s,crew,ground);
 records.push(['OP-'+String(records.length).padStart(2,'0'),name,result,'PASS','Pending']);
}
const near=(a,b)=>assert.ok(Math.abs(a-b)<.00001);
const room='FX-01';
test('Channel mapping','All twelve readings resolve to a scheduled tag.',s=>{
 assert.equal(d.channel.length,12);
 d.channel.forEach((r,i)=>{assert.ok(d.tags.some(t=>t[0]===r[4]));assert.ok(Number.isFinite(o.sample(s,i)))});
});
test('Ground loss','Ground freezes while crew data continues.',s=>{
 o.drill(s,'Link');const frozen=JSON.stringify(s.frozen);
 o.advance(s,70);o.drill(s,'Excursion');
 assert.equal(JSON.stringify(o.state(s,'Ground')),frozen);
 assert.notEqual(o.sample(s,2),o.sample(s.frozen,2));assert.ok(!o.exportLog(s.frozen).includes('TEST-CO2'));
 assert.ok(o.state(s,'Crew').active['TEST-CO2']);
});
test('Offline control','Local overrides work. No ground command is stored.',(s,c,g)=>{
 o.drill(s,'Link');assert.ok(c('Override',room,55).ok);const n=s.seq;
 assert.equal(g('Request',room,75).ok,false);assert.equal(s.seq,n);
 assert.equal(o.light(s,room).feedback,55);assert.ok(!o.light(s.frozen,room).until);
});
test('Reconnection','Current state returns without replay.',(s,c,g)=>{
 g('Request',room,75);o.drill(s,'Link');o.advance(s,5);c('Override',room,30);o.drill(s,'Link');
 assert.equal(o.state(s,'Ground'),s);assert.ok(!s.devices[room].request);
 assert.equal(o.light(s,room).cmd,30);assert.ok(!c('Accept',room).ok);
});
test('Sensor failure','Shared outputs fail together. Other channels continue.',s=>{
 for(const key of new Set(d.channel.map(r=>r[4]))){
  o.drill(s,'Sensor',key);
  d.channel.forEach((r,j)=>assert.equal(o.sample(s,j)===null,r[4]===key));
  o.advance(s,4);o.drill(s,'Sensor',key);
  const i=d.channel.findIndex(r=>r[4]===key);assert.equal(o.sample(s,i,s.t-2),null);
  assert.ok(Number.isFinite(o.sample(s,i)));
 }
});
test('Acknowledge first','An active alarm remains visible until recovery.',(s,c)=>{
 o.drill(s,'Sensor','AIR-U-B4');c('Acknowledge','AIR-U-B4');
 assert.equal(s.active['AIR-U-B4'].ack,'Crew');o.drill(s,'Sensor','AIR-U-B4');
 assert.ok(!s.active['AIR-U-B4']);
});
test('Recover first','An unseen alarm remains until acknowledged.',(s,c,g)=>{
 o.drill(s,'Excursion');o.advance(s,10);const top=o.sample(s,2);
 o.drill(s,'Excursion');near(top-o.sample(s,2),300);assert.equal(s.active['TEST-CO2'].present,false);
 assert.ok(g('Acknowledge','TEST-CO2').ok);assert.ok(!s.active['TEST-CO2']);
});
test('Camera permission','All views start off. Only crew can grant previews.',(s,c,g)=>{
 assert.equal(d.cameras.length,15);assert.equal(d.cameras.filter(r=>r[3]==='Outside').length,9);
 for(const [id,k]of d.cameras){
  assert.ok(![...o.rooms,'C-A3','C-A5'].includes(k));assert.equal(o.viewCam(s,id,'Crew'),'Inhibited');
  assert.ok(!g('Camera',id,true).ok);c('Camera',id,true);assert.equal(o.viewCam(s,id,'Ground'),'Preview');
  c('Camera',id,false);assert.equal(o.viewCam(s,id,'Ground'),'Inhibited');
 }
});
test('Camera failure','Only the failed feed drops. Crew must opt in again.',(s,c)=>{
 for(const [id]of d.cameras)c('Camera',id,true);
 for(const [id]of d.cameras){
  o.drill(s,'Camera',id);assert.equal(o.viewCam(s,id,'Crew'),'Signal lost');
  assert.equal(d.cameras.filter(([x])=>o.viewCam(s,x,'Crew')==='Preview').length,14);
  assert.ok(!c('Camera',id,true).ok);o.drill(s,'Camera',id);
  assert.equal(o.viewCam(s,id,'Ground'),'Inhibited');c('Camera',id,true);
 }
});
test('Video during outage','Blank ground video. Retain crew preview and inhibit.',(s,c)=>{
 c('Camera','CAM-07',true);o.drill(s,'Link');assert.equal(o.viewCam(s,'CAM-07','Ground'),'No link');
 assert.equal(o.viewCam(s,'CAM-07','Crew'),'Preview');c('Camera','CAM-07',false);o.drill(s,'Link');
 assert.equal(o.viewCam(s,'CAM-07','Ground'),'Inhibited');
});
test('Crew approval','Room output changes only after crew approval.',(s,c,g)=>{
 for(const k of o.zones){
  assert.ok(!g('Override',k,55).ok);assert.ok(g('Request',k,60).ok);assert.equal(o.light(s,k).cmd,80);
  assert.ok(c('Accept',k).ok);assert.equal(o.light(s,k).cmd,60);assert.ok(c('Auto',k).ok);assert.equal(o.light(s,k).cmd,80);
 }
});
test('Cancel and timeout','Decline or 120 s expiry closes the request.',(s,c,g)=>{
 g('Request',room,30);c('Decline',room);assert.equal(s.devices[room].request,null);
 g('Request',room,50);o.advance(s,119);assert.ok(s.devices[room].request);o.advance(s,1);assert.ok(!c('Accept',room).ok);
});
test('Automatic return','The 900 s override returns to current schedule.',(s,c)=>{
 c('Override',room,95);o.advance(s,899);assert.equal(o.light(s,room).cmd,95);
 o.advance(s,1);assert.equal(o.light(s,room).cmd,80);
});
test('Readback failure','Show unknown and cancel manual and pending demand.',(s,c,g)=>{
 c('Override',room,65);g('Request',room,90);o.drill(s,'Feedback',room);
 assert.equal(o.light(s,room).feedback,null);assert.ok(!g('Request',room,50).ok&&!c('Override',room,50).ok);
 o.drill(s,'Feedback',room);assert.equal(o.light(s,room).cmd,80);assert.ok(!s.devices[room].request);
});
test('Privacy and sleep','Three displays blank independently and at 22:00.',(s,c,g)=>{
 for(const k of o.rooms){assert.ok(!g('Scene',k,'Moon').ok);c('Scene',k,'Mars')}
 c('Scene','FX-01','Off');assert.equal(s.devices['U-A4'].scene,'Mars');assert.equal(s.devices['FX-01'].scene,'Off');
 o.drill(s,'Excursion');o.advance(s,14*3600);assert.ok(s.active['TEST-CO2']);
 for(const k of o.rooms){assert.equal(s.devices[k].scene,'Off');assert.equal(o.light(s,k).cmd,10);assert.ok(!c('Scene',k,'Moon').ok)}
 o.advance(s,8*3600);assert.equal(o.light(s,room).cmd,45);assert.ok(c('Scene',room,'Moon').ok);
});
test('Bounds and separation','Reject out-of-range values and all unlisted commands.',(s,c)=>{
 for(const v of [NaN,Infinity,-10,9,101,14.5,'40'])assert.ok(!c('Override',room,v).ok);
 for(const k of ['Unlock','Gas','Alarm off','Oxygen'])assert.ok(!c(k,room).ok);
 assert.ok(!c('Override','__proto__',60).ok);assert.equal(o.light(s,room).cmd,80);
});
test('Event retention','Last 500 actions export with a header and no names.',(s,c)=>{
 for(let i=0;i<503;i++)c('Auto',room);assert.equal(s.events.length,500);
 assert.equal(o.exportLog(s).split('\r\n').length,501);assert.equal(s.events[0].seq,503);
});
const file=dir+'Exercise-checks.csv',data=records.map(r=>r.map(v=>'"'+v.replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n';
if(process.argv.includes('--save'))fs.writeFileSync(file,data);else assert.equal(fs.readFileSync(file,'utf8'),data);
assert.equal(d.tags.length,1289);assert.equal(prices.price('Build').sum,81743.76);
assert.equal(z.layout.bays.length,40);assert.equal(z.layout.bays.filter(b=>b.use==='Mission flex').length,2);
assert.equal(Object.values(z.cabin.crew).flat().join(','),'1,2,3,4,5,6');
assert.equal(z.cabin.model.filter(r=>r[0].endsWith('mattress')).length,2);
const render=engine.renderer();
for(const b of z.layout.bays){
 for(const [x,y] of b.ends){
  const p=[...b.mid,0],ang=y>p[1]?0:Math.PI;
  engine.move(z.layout,1,p,ang,6.25);near(p[0],x);near(p[1],y);
  engine.move(z.layout,1,p,ang,-6.25);near(p[1],b.mid[1]);
 }
 for(const dep of [.3048,.9144])assert.ok(engine.relief('ZR1',...b.mid,dep)>4.9+dep);
}
for(const k of o.rooms){
 assert.ok(z.scene.some(r=>r[0]===k&&r[1]==='PAIR'));
 for(const id of ['TV','LUX','DIM','POS','GAS','ALM','CALL','REL'])assert.ok(d.tags.some(r=>r[1]===id&&r[2]===k));
 const b=z.layout.bays.find(x=>x.tag===k);
 for(const cut of [true,false]){
    const m=engine.geometry('ZR1',{mode:'detail',focus:k,cut});
    assert.ok(m.v.every(Number.isFinite)&&m.idx.length);
    assert.ok(render(m,{target:[...b.mid,2.8],scale:25,yaw:-.9,pitch:.6},352,248).image.some(v=>v>0));
 }
}
for(const angle of [0,45,90])assert.ok(lab.mesh('BAY',{angle}).idx.length);
console.log(records.length-1,'operator exercises passed. Verified 3 paired quarters, two flex bays, 80 passage round trips, 6 renders and both covers.');

