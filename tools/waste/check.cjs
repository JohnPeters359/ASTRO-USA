'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=k=>fs.readFileSync(k,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [z,v,w,p,f,r,s,c,t]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[ZR7,Review13,WASTE13,PRESSURE13,REVIEW_FILES,RADIAL12,Settlement11,COVER13,Terrain13]');
const near=(a,b)=>assert.ok(Math.abs(a-b)<.000001,a+' vs '+b);
for(const [name,n]of f)assert.equal(fs.statSync(name).size,n);
for(const x of w.cases){
 const b=v.gas({ret:x.cropFraction,sol:x.solidsFraction,stock:x.stockFraction,loss:x.storageLoss,off:x.off,liquid:x.liquidOnline,extra:x.makeupEnabled,oxy:x.oxygenFactor});
 for(const key of Object.keys(b))if(key in x)near(b[key],x[key]);
 near(b.uptake+b.removeCO2,b.source+b.cropReturned+b.makeupCO2);
}
for(const {tag}of r.bays.filter(b=>b.z!=='C')){
 const x=v.gas({off:tag}),q=s.run({current:true,fail:tag});
 near(x.netO2,q.net);near(x.usableKcal,q.kcal);near(x.makeupCO2,q.unmet);
}
assert.equal(w.routes.length,73);
assert(v.bins(0,0).every(b=>b.spare>=0));
assert(v.bins(1,0).find(b=>b.tag==='RJ').spare < -12000);
assert(v.bins(2,0).find(b=>b.tag==='PK').spare < -31);
near(v.loadCase(50.6625,0).d,50.6625);near(v.loadCase(101.325,0).d,101.325);
near(v.loadCase(50.6625,101.325).d,-50.6625);near(v.loadCase(202.65,101.325).d,101.325);
const rows=read('primary-habitat/waste/Pressure-cases.csv').trim().split(/\r?\n/).slice(1);
assert.equal(rows.length,75);
for(const l of rows){
 const a=l.split(','),u=v.loadCase(+a[3],+a[4]);
 for(const [k,i]of [['d',7],['hoop',9],['axial',10],['end',11],['hatch',12]])near(u[k],+a[i]);
}
for(const [i,surface]of c.entries()){
 const top=surface.parts.find(x=>x[0]==='top');
 near(surface.z,6.09+[.3048,.9144][i]);assert(top);
 for(let j=2;j<top[1].length;j+=3)near(top[1][j],surface.z);
 const ring=surface.foot[0];near(Math.max(...ring.map(a=>a[0])),73.5);near(Math.min(...ring.map(a=>a[1])),-72.5);
}
const sceneColors=[];
for(const k of ['Earth','Moon','Mars']){
 const mesh=z.multi(true,'land','',false,false,false,.9144,k);
 assert(mesh.v.every(Number.isFinite));assert(mesh.labels.includes('MOUND'));
 const id=mesh.labels.indexOf('MOUND');sceneColors.push(mesh.sh[mesh.ids.indexOf(id)]);
}
assert.equal(new Set(sceneColors).size,3);
assert(!z.multi(false,'all','',false,false,true,.9144).labels.includes('MOUND'));
console.log('Pass. 75 pressure cases, 2 level surfaces, 3 materials, 21 daily balances, 66 bay failures, 73 collection paths and '+f.length+' downloads.');
