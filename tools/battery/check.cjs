'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [app,data,files,M]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[Battery18,B18,BATTERY_FILES,MISSION]');
assert.equal(files.length,fs.readdirSync('primary-habitat/battery').length);
for(const [file,n]of files)assert.equal(fs.statSync(file).size,n);
const near=(a,b,t=.005)=>assert.ok(Math.abs(a-b)<t,a+' vs '+b);
let n=0;
for(const [w,list]of Object.entries(data))for(const [d,b]of Object.entries(list)){
 near(.576*b.name,b.use);assert.equal(b.sens.length,8);
 for(const [k,v]of Object.entries(b.cases))for(const g of [0,150,b.rated])for(const span of (w==='Earth'?['all','dec']:['all'])){
   const z=app.summary(b,k,span,g);
   near(z.draw+z.gap,z.need);
   if(span==='all'){near(z.start,z.end);near(z.need,v.gap);near(z.min,v.trough);near(z.peak,v.peak)}
   assert.equal(z.pts.length,span==='all'?12:31);
   near(z.pts.reduce((a,p)=>a+p[2],0),z.need);
   near(z.pts.reduce((a,p)=>a+p[3],0),z.draw);
   if(g===b.rated)near(z.gap,0);
   if(g===0)near(z.draw,0);
   assert.ok(z.pts.every(([m,b,u,r])=>m>=0&&m<=b+.001&&u>=r-.001));n++;
 }
}
const b=data.Earth[12];near(b.use,16128);near(b.floor,13499.738);near(b.ref,12053.73);
near(app.summary(b,'Adverse','dec',0).need,55171.613);
near(app.summary(b,'Adverse','all',150).gap,28377.42);
near(app.summary(data.Moon[12],'Base','all',0).gap,28166.314);
near(app.summary(data.Moon[12],'Extra rows','all',0).gap,0);
near(app.summary(data.Mars[12],'Adverse','all',0).gap,227794.587);
const s=read('website/main.js'),q=read('REVIEW_QUEUE.md').trim().split('\n').slice(6);
assert.ok(/const reviewed=(19|2[0-9]|30);/.test(s)&&s.indexOf('Structural study (FEA)')<s.indexOf('Airflow study (CFD)'));
const count=+s.match(/const reviewed=(\d+);/)[1];assert.equal(q.length,30-count);
for(let i=0;i<q.length;i++)assert.ok(q[i].startsWith('| '+(i+1)+' | '+(i+count+1)+' | '));
if(count===19)assert.ok(q[0].includes('(CFD)'));
for(const [id,...r]of M.Mission_requirements){
 if(['R07','R25','R26','R35'].includes(id))assert.ok(r.at(-1).split(' ').includes('19'));
 if(['R13','R14'].includes(id))assert.ok(r.at(-1).split(' ').includes('20'));
}
console.log('Passed '+n+' combinations, '+files.length+' downloads, mission references and the Stage 19 → 20 order.');
