'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=p=>fs.readFileSync(p,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [W,V,O,R,D,A,files,ops,M]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n;[Watch22,WATCH22,Operator9,ROUTES22,STATIONS12,RADIAL12,OPS_FILES,typeof Ops22==="undefined"?null:Ops22,MISSION]');
const s=O.create(),root='primary-habitat/operations/';
assert.equal(W.tags.length,3987);assert.equal(W.byID.size,W.tags.length);assert.equal(W.cam.length,112);assert.equal(W.stations.length,122);
assert.equal(W.byCam.size,W.cam.length);
assert.equal(M.Control_equipment[0][2],'112');
const privateZones=['CQ-03','U-A3','U-A4','C-A3','C-A5','U-A6'];
const all=(who,state)=>W.cam.forEach(([id,k])=>{assert.equal(O.viewCam(s,id,who),state);assert(!privateZones.includes(k));assert(W.centers[k]);assert.equal(W.tags[W.byID.get(id)][2],k)});
for(const k of [...A.bays.filter(q=>q.z!=='C').map(q=>q.tag),...Object.keys(A.exits)])assert(W.cam.some(v=>v[1]===k),k);
all('Ground','Preview');all('Crew','Preview');O.advance(s,15*3600+1);all('Ground','Preview');
for(const [id]of W.cam){
 assert(!O.command(s,'Crew','Camera',id,false).ok);
 assert(!O.command(s,'Ground','Camera',id,true).ok);
 assert(O.drill(s,'Camera',id));assert.equal(O.viewCam(s,id,'Ground'),'Signal lost');
 assert(O.drill(s,'Camera',id));assert.equal(O.viewCam(s,id,'Ground'),'Preview');
 assert(O.command(s,'Ground','Acknowledge',id).ok);
}
assert.equal(O.viewCam(s,'CAM-0','Ground'),'Unknown channel');
assert(O.command(s,'Ground','Request','CQ-03',75).ok);
assert.equal(O.light(s,'CQ-03').cmd,10);
assert(O.drill(s,'Link'));all('Ground','No link');all('Crew','Preview');
assert(!O.command(s,'Ground','Request','CQ-03',75).ok);
const freeze=O.state(s,'Ground').t;O.advance(s,390);assert.equal(O.state(s,'Ground').t,freeze);
O.drill(s,'Camera','CAM-112');O.drill(s,'Link');assert.equal(O.viewCam(s,'CAM-112','Ground'),'Signal lost');
O.drill(s,'Camera','CAM-112');all('Ground','Preview');assert(!O.light(s,'CQ-03').request);
assert(O.command(s,'Ground','Request','CQ-03',56).ok);assert(O.command(s,'Crew','Accept','CQ-03').ok);
assert.equal(O.light(s,'CQ-03').cmd,56);O.advance(s,900);assert.equal(O.light(s,'CQ-03').cmd,10);
const field=[['Tag','Station','Class','Quantity or status','Unit','Exercise behavior','Accuracy and calibration','Transport delay']];
for(const [i,q]of W.tags.entries()){
 const [id,fam,station]=q;
 assert(W.centers[station]&&W.label(q)&&V.category[i],id);assert(W.matches([id.toLowerCase()],i,station,V.category[i],fam,false,s));
 for(const r of W.readings(s,q)){
   assert(r.name&&r.value!==null&&r.value!==undefined&&(typeof r.value==='string'||Number.isFinite(r.value)),id);
   const numeric=typeof r.value==='number',desc=numeric?'Synthetic, 2 s clock':r.value;
   field.push([id,station,V.category[i],fam==='CAM'?'CAD view':r.name,r.unit,desc,numeric?'Unverified':'Review pending','Unverified']);
 }
 if(['Cameras','Equipment'].includes(V.category[i]))continue;
 assert(O.drill(s,'Sensor',id));assert(W.readings(s,q).every(x=>x.value===null));
 assert(O.drill(s,'Sensor',id));assert(W.readings(s,q).every(x=>x.value!==null));
 O.command(s,'Ground','Acknowledge',id);
}
for(const [j,[,name,,,tag]]of D.channel.entries())assert.equal(W.readings(s,W.tags[W.byID.get(tag)]).find(v=>v.name===name).value,O.sample(s,j));
const table='\ufeff'+field.map(row=>row.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n';
if(process.argv.includes('--write'))fs.writeFileSync(root+'Point-model.csv',table);
else {
 assert.equal(read(root+'Point-model.csv'),table);
 assert.equal(files.length,fs.readdirSync(root).length);
 for(const [f,size] of files)assert.equal(fs.statSync(f).size,size);
 assert(ops);assert.equal(Object.keys(R.rooms).length,82);
 for(const [id,r]of Object.entries(R.rooms)){
   for(const row of [r.normal,r.edge,r.door,...r.pair,...(r.remote?[r.remote]:[])]){
     const pts=row[2],length=pts.slice(1).reduce((acc,p,i)=>acc+Math.hypot(pts[i][0]-p[0],pts[i][1]-p[1]),0);
     assert(Math.abs(length-row[0])<.01,id);
     assert.equal(String(pts.at(-1)),String(A.exits[row[1]]));
     assert(!/NaN|undefined|Infinity/.test(ops.drawing(id,row,r,'edge')));
   }
 }
 assert.equal(R.rooms['PW-01'].edge[0],64.5);
}
console.log(W.cam.length,'camera loss + recoveries,',W.tags.length,'tags,',field.length-1,'signals and states,',Object.keys(R.rooms).length,'room records');
