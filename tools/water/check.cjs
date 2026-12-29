'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=k=>fs.readFileSync(k,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
const [z,s,f,w,cad,st,files,r]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[ZR7,Settlement11,HARVEST12,WATER12,HabitatCAD,STATIONS12,WATER_FILES,RADIAL12]');
const near=(a,b)=>assert.ok(Math.abs(a-b)<.00001,a+' vs '+b);
for(const row of w.cases){
    const {offline,capture,yieldFrac,days}=row;
    const b=z.balance(offline==='None'?'':offline,capture,yieldFrac,0,days);
    for(const [i,k] of [['back','returned'],['total','external'],['mission','mission'],['farm','farmMakeup'],['feed','oxygenFeed']])near(b[i],row[k]);
    const test=s.run({current:true,fail:offline});
    near(test.o*100,row.oxygenPct);near(test.kcal,row.calories);
}
const outages=read('primary-habitat/water/Bay-outages.csv').trim().split(/\r?\n/).slice(1);
assert.equal(outages.length,66);
for(const record of outages){
   let a=record.split(','),t=s.run({current:true,fail:a[0]});
   near(t.kcal,+a[3]);near(t.o*100,+a[13]);near(t.energy,+a[15]);
   assert(t.ok&&t.o>.99&&t.kcal>=18210);
}
for(const [p,n]of files)assert.equal(fs.statSync(p).size,n);
for(const [,k]of st.cameras)assert(st.centers[k]);
for(const row of st.channel)assert(st.tags.some(t=>t[0]===row[4]));
for(const b of r.bays)assert(z.deckSVG({zone:b.z,active:b.tag}).includes('data-bay="'+b.tag+'"'));
const render=cad.renderer();
for(const [site,zone,focus,eye,detail,cut]of [[false,'all'],[true,'land'],[false,'N'],[false,'all','F-E01',false,true,true],[false,'all','HUB',true]]){
  const mesh=z.multi(site,zone,focus,eye,detail,cut);
  assert(mesh.v.every(Number.isFinite));
  const pic=render(mesh,{yaw:.1,pitch:eye?.1:1,target:detail?[...st.centers[focus],2.6]:zone==='N'?[0,42,2]:[0,0,eye?3.18:2],scale:eye?270:detail?40:zone==='N'?15:site?.83:3,walk:!!eye},600,520);
  assert(pic.image.some(x=>x>0));
}
console.log('P07 checks passed for 66 bay losses, 24 water conditions, 82 map targets, 5 CAD views and '+files.length+' downloads.');
