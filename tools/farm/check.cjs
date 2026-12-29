'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const scripts=['simulation','assembly-data','zucrow-farm','zucrow-site','assembly','mockup-data','mockup','farm-instruments','instruments','operator','tower-data','farm-data','farm-files','farm'];
const [f,o,d,e,z,t,j,files]=vm.runInNewContext(scripts.map(name=>fs.readFileSync('website/'+name+'.js','utf8')).join('\n')+
 '\n[FarmLab,Operator9,INSTRUMENTS,HabitatCAD,ZUCROW_ONE,TOWER10,FARM10,FARM_FILES]');
const near=(a,b)=>assert.ok(Math.abs(a-b)<.000001,a+' vs '+b);
const read=file=>fs.readFileSync('website/'+file+'.js','utf8');
const index=fs.readFileSync('index.html','utf8');
// P04 geometry and devices are retained as fixtures. The browser loads the P05 replacements.
for(const k of ['zucrow-food','food-instruments','farm-data','farm-files','farm','tower-data'])assert.ok(index.includes('website/'+k+'.js'));
for(const k of ['zucrow-farm','farm-instruments','farm','instruments','operator','console','assembly','mockup'])assert.doesNotMatch(read(k),/FX-0[12]/);
assert.doesNotMatch(read('farm')+read('console'),/getUserMedia|views\/interior\/cam-/);
assert.equal(t.parts.length,92);
assert.equal(f.stations.length,42);assert.equal(f.positions.length,172);
assert.equal(new Set(f.positions.map(s=>s.tag)).size,172);
assert.equal(f.stations.filter(b=>b.tag.startsWith('FX-')).length,1);
assert.equal(f.stations.filter(b=>b.tag.startsWith('F-')).length,26);
assert.equal(d.tags.length,1406);
assert.equal(d.tags.filter(r=>r[1]==='RACK').length,260);
assert.ok(o.zones.includes('CQ-03'));
assert.deepEqual(Array.from(z.cabin.crew['CQ-03']),[5,6]);
assert.equal(d.cameras.filter(r=>z.cabin.crew[r[1]]).length,0);
const draw=e.renderer(),w=248,h=150;
function image(m,cam,scale,id){
 const p=draw(m,{...cam,scale},w,h);
 let pixels=0;const colors=new Set();
 for(let i=0;i<p.image.length;i+=4)if(p.image[i+3]){pixels++;colors.add(p.image[i]*65536+p.image[i+1]*256+p.image[i+2])}
 assert.ok(pixels>w*h*.04&&colors.size>=3,id+': '+pixels+' pixels, '+colors.size+' colors');
}
for(const b of f.positions){
 const m=f.interior(b.tag);
 for(const side of [false,true])image(m,f.camera(b.tag,side),w*.57,b.tag);
}
for(const layer of Object.keys(f.layers))image(e.geometry('T10'+layer),{target:[0,0,950],yaw:.49,pitch:.27},h/2220,layer);
for(const [name,id] of d.cameras.slice(0,6)){
 const mount=d.tags.find(t=>t[0]===name).slice(3,6);
 const cam=f.camera(id,false,0,.5,1,mount);image(f.interior(id),cam,w*.57,name);
 const sim=o.create();assert.notEqual(o.viewCam(sim,name,'Ground'),'Preview');
}
for(const [file,n]of files)assert.equal(fs.statSync(file).size,n);
const a=f.air();
near(a.produce,6.24*540/739);near(a.cPct,100);near(a.a,172.8);
near(f.air(0).needO,4.92);near(f.air(0).needC,6.24);
for(let i=0;i<=20;i++)for(let v=0;v<=100;v+=5){
 const trial=f.air(i,v/100,j.ratio,.1,.1);
 near(trial.o,trial.produce+trial.needO);near(trial.c,trial.remove+trial.needC);
 assert.ok(trial.cap+.000001>=trial.produce&&trial.cPct<=100&&trial.oPct<=100);
}
const backup=f.reserve(72);
assert.ok(backup.pass);near(backup.oxygen,16.974);near(backup.uptake,21.528);near(backup.drink,60.03);
assert.ok(!f.reserve(72,2).pass);assert.ok(!f.reserve(72,1,0,.2).pass);
assert.equal(f.size().bays,36);assert.equal(f.size(.9,50,1,true).bays,32);
assert.equal(f.size(.9,50,1,true).positions,48);
for(const failure of ['Leak','Low','High','Flow','Sensor']){
 let s=f.interlock({trip:false},failure);
 assert.ok(s.trip);assert.ok(f.interlock(s,'reset').trip);
 s=f.interlock(s,'clear');assert.ok(s.trip);assert.ok(!f.interlock(s,'reset').trip);
}
near(f.loads(1,200,16,9.81).kwh,2.424);
near(f.loads(200,540,18,9.81).kwh+f.loads(60,200,16,9.81).kwh,1256.16);
console.log('Stage 10 passed. 344 virtual directions, 6 console mounts, 4 tower layers, 441 gas cases, reserve failures, 5 trips, sizing and file links.');
