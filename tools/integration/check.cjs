'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=p=>fs.readFileSync(p,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [app,data,files]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[Sim21,MISSION21,SIM_FILES]');
assert.equal(files.length,fs.readdirSync('primary-habitat/integration').length);
for(const [p,n] of files)assert.equal(fs.statSync(p).size,n);
const fmt=(n,d=1)=>Number(n).toFixed(d);
assert.equal(data.runs.length,459);
for(const a of data.runs){
 const r=app.get(...a.slice(0,4)),base=app.get(r.world,r.cover_in,'base',r.days);
 const t=app.trace(r);
 assert.equal(t.length,r.days);
 for(let i=0;i<10;i++)assert(Math.abs(t.at(-1)[i]-r[data.traces[i]])<.051);
 const text=app.finding(r,fmt);
 assert(text.length&&!/NaN|undefined/.test(text));
 for(const k of Object.keys(app.charts)){
   const svg=app.pathplot(r,base,k,r.days,fmt);
   assert(svg.includes('polyline')&&!/NaN|undefined|Infinity/.test(svg));
 }
}
assert.equal(data.nutrients.length,42);
console.log('Verified 459 interface cases, 3,213 chart views and '+files.length+' downloads.');
