'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [F,D,V,A,app,files,whole,all]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[Flow20,FIELDS20,INVENT20,AIR14,Air14,FLOW_FILES,Whole20,ASSEMBLY20]',{outside:href=>href,download:href=>href,atob:s=>Buffer.from(s,'base64').toString('latin1')});
const near=(a,b,t=.0001)=>assert.ok(Math.abs(a-b)<t,a+' vs '+b);
assert.equal(files.length,fs.readdirSync('primary-habitat/flow').length);
for(const [path,size]of files)assert.equal(fs.statSync(path).size,size);
assert.equal(Object.keys(D).length,31);
for(const [key,o]of Object.entries(D)){
 const q=F.unpack(o);assert.equal(q.v.length,q.dims.reduce((a,b)=>a*b,9));assert(q.v.every(Number.isFinite));
 let cells=0,maxC=-1,maxH=-1;
 for(let i=0;i<q.raw.length;i+=9)if(q.raw.charCodeAt(i)){cells++;maxC=Math.max(q.v[i+4],maxC);maxH=Math.max(q.v[i+5],maxH)}
 assert.equal(cells,+o.r.Cells);near(maxC,o.r['Peak cell 1h mmHg']);near(maxH,o.r['Peak RH22 pct']);
}
assert.equal(V.reserves.length,24);
for(const line of read('primary-habitat/flow/Loss.csv').trim().split(/\r?\n/).slice(1)){
 const [name,leak,rec,n,,,o,nit,carb]=line.split(',');
 const res=app.p11loss(A.atm.find(q=>q.name===name),+leak,+rec,+n);
 near(res.o,o);near(res.n,nit);near(res.c,carb);
}
assert.equal(all.tags.length,269);
for(const [mode,k]of [['FEA',73],['CFD',8]]){
 const items=Object.entries(all[mode]);assert.equal(items.length,k);
 for(const [key,{r,z}]of items){
   const label=whole.title(key,r);assert(label&&!/NaN|undefined/.test(label));
   assert.equal(z.length,269);
   near(Math.max(...z.map(a=>a[mode==='FEA'?0:1])),r[mode==='FEA'?'Peak displacement mm':'Peak 1h CO2 mmHg']);
 }
}
console.log('All 31 viewer fields, 162 gas losses, 81 assembly maps and '+files.length+' downloads verified.');
