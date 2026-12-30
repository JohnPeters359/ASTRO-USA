'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [fea,model,info,files,sweep,units,z,t,walk]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[Reinforce,P11_MODEL,P11_INFO,P11_FILES,Brush11,BRUSH11,ZR7,Terrain13,Walk17]',{outside:href=>href,download:href=>href});
const near=(a,b,t=.0001)=>assert.ok(Math.abs(a-b)<t,a+' vs '+b);
assert.equal(files.length,fs.readdirSync('primary-habitat/reinforce').length);
for(const [path,size]of files)assert.equal(fs.statSync(path).size,size);
let ids=new Set(),flag=0;
for(const [k,b] of Object.entries(model)){
 for(const row of b.rows){
   const [e,d,p,i,rid]=row;
   assert.equal(fea.lookup(k,e,d,p,i),row);
   assert.ok(fea.paths(k,e,d).includes(p));
   assert.ok(!ids.has(rid));ids.add(rid);
   assert.ok(!fea.diagram(k,row).match(/NaN|undefined/));
   assert.equal(Buffer.from(b.maps[rid],'base64').length,64*42);
   near(row[13]+row[17],row[22]+row[23],.001);
   if(row.at(-1)==='Uplift'){flag++;assert.ok(info.tilt[rid].every(x=>x>0))}
 }
}
assert.equal(ids.size,1452);assert.equal(flag,78);
near(fea.lookup('Room','Earth',36,'Mapped',1)[17],1741.24486,.001);
for(const k in model)for(const i of [1,4,5])near(fea.lookup(k,'Vacuum',0,'Open',i)[5],[0,50.6625,0,0,101.325,202.65][i]);
assert.equal(units.tables.length,412);
let mass=0,energy=0,count=0;
for(const a of units.tables){
 const s=sweep.spec(a);count+=a[6];energy+=s.wh;
 if(!a[0].startsWith('PV'))mass+=s.kg;
 near(sweep.cycle(a,0).x,-.12);near(sweep.cycle(a,.5).x,s.L+.12);near(sweep.cycle(a,1).x,-.12);
 near(sweep.cycle(a,.25).covered,.5);near(sweep.cycle(a,.9).covered,1);
 assert.equal(units.forms[s.L].length,12);
}
near(mass,8034.66);near(energy,7786.072);assert.equal(count,10042);
near(sweep.batch(12)[0],19587.36);near(sweep.batch(12)[1],1.44);near(sweep.batch(412)[1],49.44);
for(const depth of [0,.3048,.9144]){
 t.set('Earth',depth);
 const map=z.siteMap('PV1');
 assert.equal((map.match(/data-brush=/g)||[]).length,depth?412:304);
 const scene=[],parts={},pal={};
 sweep.overlay(parts,pal,scene,true,depth?6.09+depth:0);
 assert.equal(scene.length,depth?412:304);
 assert.equal(new Set(scene.map(r=>r[0])).size,scene.length);
 for(const [name,g]of scene)assert.ok(parts[g].every(([m,v])=>pal[m]&&v.length===24&&v.every(Number.isFinite)),name);
 if(depth)for(const [k,i,j,x,y,L]of units.tables.filter(r=>!r[0].startsWith('PV'))){
    assert.ok(!walk.free(x-.55,y+.25,t.skin(depth),true,'Moon'));
    assert.ok(!walk.free(x+L+.55,y+.25,t.skin(depth),true,'Moon'));
 }
}
console.log('Verified '+ids.size+' pressure maps, '+flag+' uplift cases, '+files.length+' downloads and 412 single-axis cycles with both upper overlays.');
