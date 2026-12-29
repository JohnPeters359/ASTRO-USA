'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=k=>fs.readFileSync(k,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const world={dataset:{}},cover={};
const stub={document:{querySelectorAll:()=>[world],getElementById:()=>cover}};
const [m,app,f,z,t]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[AIR14,Air14,AIR_FILES,ZR7,Terrain13]',stub);
t.bind(()=>{});
const near=(a,b)=>assert(Math.abs(a-b)<1e-6);
for(const [p,n] of f)assert.equal(fs.statSync(p).size,n);
assert.equal(f.length,fs.readdirSync('primary-habitat/air').length);
const lines=read('primary-habitat/air/Gas-loss.csv').trim().split(/\r?\n/).slice(1);
for(const line of lines){
 const [name,leak,recovery,events,...v]=line.split(',');
 const s=m.atm.find(x=>x.name===name),r=app.loss(s,+leak,+recovery,+events);
 near(r.o,v[6]);near(r.n,v[7]);near(r.c,v[10]);
}
for(const [i,r] of m.reserves.entries()){
 assert.equal(m.atm[Math.floor(i/6)].name,r[0]);assert.equal([.01,.1,.5][Math.floor(i%6/2)],r[1]);
 assert.equal(i%2?'Core':'Whole',r[2]);
}
assert.equal(m.cases.length,12);
for(const x of m.cases)for(const r of x.rows)assert(x.traces[r.day].every(q=>q.length===96));
for(const k of ['Earth','Moon','Mars']){
 for(const d of [0,.3048,.9144]){
  world.dataset.world=k;world.onclick();cover.onchange({target:{value:String(d)}});
  assert.equal(t.world,k);near(t.depth,d);
  const svg=z.siteMap('H');
  for(const [id,x,y,h,name] of m.stacks)assert.equal(svg.includes(id+' · '+name),k==='Earth');
  const mesh=z.multi(false,'all','',false,false,false,d,k);
  assert(mesh.v.every(Number.isFinite));
  assert.equal(mesh.labels.filter(s=>s.startsWith('RISER-')).length,k==='Earth'?5:0);
  assert.equal(mesh.labels.includes('MOUND'),d>0);
 }
}
console.log('Verified '+f.length+' public downloads, all gas controls, 9 site configurations and Earth-only risers.');
