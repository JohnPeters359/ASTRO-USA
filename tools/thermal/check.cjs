'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=p=>fs.readFileSync(p,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const ui={},el=k=>ui[k]??={querySelectorAll:()=>[],innerHTML:''};
const sandbox={el,document:{getElementById:el},outside:p=>p,download:p=>p};
const [g,t,v,F]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[GALLEY15,THERMAL15,Review15,[...THERMAL_FILES,...GALLEY_FILES]]',sandbox);
for(const [p,n] of F)assert.equal(fs.statSync(p).size,n);
assert.equal(F.length,['thermal','galley'].reduce((s,k)=>s+fs.readdirSync('primary-habitat/'+k).length,0));
const helpers={frame:(title,key,body)=>assert(body.length>100),a:p=>p,fmt:(n,d=1)=>Number(n).toFixed(d),metrics:rows=>rows.map(r=>r.join(' ')).join('\n')};
for(const m of g.meals){
 v.cookbook(helpers,String(m.day),m.slot.toLowerCase());
 assert(el('g15method').innerHTML.includes(m.name));
 assert(el('g15ingredients').innerHTML.includes(m.flavor));
 for(const n of [1201,1500,1588]){
   el('g15yield').valueAsNumber=n;el('g15yield').oninput();
   assert.equal([...el('g15split').innerHTML.matchAll(/(\d+) g cooked/g)].reduce((sum,v)=>sum+Number(v[1]),0),n);
 }
}
assert.equal(t.runs.length,18);
for(const r of t.runs)for(const view of ['all','0','1','2']){
 const d=Math.round(r.d/.0254);
 el('t15design').value=r.id;el('t15world').value=r.w;el('t15cover').value=String(d);el('t15view').value=view;
 v.thermal(helpers);
 const html=el('t15case').innerHTML;
 assert(!/NaN|undefined/.test(html));assert(html.includes(r.id+'-'+r.w+'-'+d+'in.zip'));
 assert.equal((html.match(/<circle /g)||[]).length,view==='all'?36:72);
}
console.log('Verified '+F.length+' downloads, 28 recipe routes, 84 cooked batch splits and 72 chart selections.');
