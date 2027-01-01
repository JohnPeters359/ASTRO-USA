'use strict';
require('./navigation.cjs');
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const js=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(js.join('\n'));
const ctx={ImageData:class{constructor(data,w,h){this.data=data;assert.equal(data.length,w*h*4)}}};
const [C,G,M,W,Z,R,O,T,L,A,files]=vm.runInNewContext(js.slice(0,-1).join('\n')+'\n;[Control23,GROUND23,MATERIAL23,Watch22,ZR7,RADIAL12,Operator9,FIT23,LAND12,SOLIDS12,MATERIAL_FILES]',ctx);
assert.equal(M.bill.length,443);assert.equal(new Set(M.bill.map(q=>q[0])).size,443);
assert.equal(M.rooms.length,82);assert.equal(M.mc.length,20);
assert.equal(M.rooms.filter(t=>t[13]).length,75);assert.equal(M.rooms.reduce((s,r)=>s+Number(r[9]),0),1360);
assert.equal(M.rooms.reduce((s,r)=>s+Number(r[10]),0),120);
assert.equal(M.rooms.reduce((s,r)=>s+Number(r[9])+Number(r[10]),0),1480);
assert.equal(G.parts.at(-1)[2]+G.parts.at(-1)[5]/2,C.origin[1]);
assert.equal(G.parts.at(-1)[3]+G.parts.at(-1)[6]/2,G.parts[0][3]+G.parts[0][6]/2);
assert.equal(T.scene.length,540);
const catalog={...A.parts,...T.parts};
for(const [,k]of T.scene)assert(catalog[k],k);
for(const [k,items]of Object.entries(T.parts)){
 for(const [color]of items)assert(T.colors[color]||A.colors[color],k+' '+color);
}
assert(files.length>=23);
for(const p of files)assert.equal(fs.statSync(p[0]).size,p[1],p[0]);
for(const [k,cat,name,at,n,u,sp,sum,basis,cfg,rev,src,spec]of M.bill){
 assert(cat&&name&&u&&basis&&cfg&&rev&&spec&&fs.existsSync('primary-habitat/'+src+'.csv'),k);
 if(basis!=='Open')assert(Math.abs(n+sp-sum)<1e-5,k);else assert.equal(n,'')
}
const q=k=>M.bill.find(t=>t[0]===k)[4];
assert.equal(q('PV1-M')+q('PV2-M')+q('UP-M'),10042);
assert.equal(q('I-CAM')+q('I-CAM-UP'),112);
assert.equal(q('F02'),4);assert.equal(q('PL-D')+q('PL-E'),169);
assert.equal(q('RG-RO')+q('RG-HU')+q('RG-LO'),751);
assert.equal(q('I-TV'),3);assert.equal(q('P-OG-B'),24.68084);
for(const r of M.rooms){
 const b=R.bays.find(b=>b.tag===r[0]);assert(b&&b.mid[0]===r[2]&&b.mid[1]===r[3]&&b.yaw===r[4]);
 const v=Z.multi(false,'all',r[0],false,true,true);assert(v.v.length>1000,r[0]);
 if(r[13])assert.equal(W.cam[W.byCam.get(r[13])][1],r[0])
}
const s=O.create();
for(const [id,n,x,y,z]of M.mc){
 const t=W.tags[W.byID.get(id)],pos=C.world(x,y);
 assert.equal(t[2],'MC');assert(t[3]===pos[0]&&t[4]===pos[1]&&t[5]===z,id)
}
for(const [id,station] of W.cam){
 assert.equal(O.viewCam(s,id,'Ground'),'Preview');
 assert(!['CQ-03','U-A3','U-A4','C-A3','C-A5','U-A6','U-B5'].includes(station));
}
assert(Z.siteMap('MC').includes('#control/building'));assert(Z.deckSVG({zone:'C'}).includes(M.names['C-A6']));
console.log('Checked 82 rooms, 75 cameras,',files.length,'public files and',M.bill.length,'material lines');
const demo={getContext(){return {putImageData(pic){demo.picture=pic.data}}}};
const channels=process.argv.includes('--all')?W.cam:W.cam.filter(([id,station])=>['MC','F-W01','F-E01','C-A6','U-A5','AL','RF-W','F-S01','HUB','TN-E'].includes(station));
for(const [id,stat,desc,type] of channels){
 Z.preview(demo,stat,type);
 const colors=new Set(new Uint32Array(demo.picture.buffer));
 assert(colors.size>=5,id+' has '+colors.size+' colors');
}
console.log(channels.length,'camera projections drawn and checked');
