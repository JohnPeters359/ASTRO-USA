'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=p=>fs.readFileSync(p,'utf8');
const src=['layout-data','layout-files','layout'].map(n=>read('website/'+n+'.js')).join('\n');
const nodes={},el=k=>nodes[k]??={value:'',querySelectorAll:()=>[],setAttribute(a,v){this[a]=v}};
const field=k=>el('lm'+k);
const {models,render,files}=vm.runInNewContext(src+'\n({models:LAYOUTS.cases,render:layoutStudy,files:LAYOUT_FILES})',{
    el,esc:String,missionTable:(h,r)=>JSON.stringify([h,r]),download:v=>v,outside:v=>v
});
for(const [file,size] of files)assert.equal(fs.statSync(file).size,size);
const main=read('website/main.js'),mission=read('website/mission.js');
assert.ok(Number(main.match(/const reviewed=([0-9]+);/)?.[1])>=7);
assert.match(main,/LAUNCH_FILES,LAYOUT_FILES/);
assert.match(main,/href="#mission\/layout"/);
assert.match(mission,/return layoutStudy\(host\)/);
const html=read('index.html');
for(const name of ['layout.css','layout-data.js','layout-files.js','layout.js'])assert(html.includes('website/'+name));
function choose(key,val){
 const ctrl=field(key);ctrl.value=val;ctrl.onchange();
}
for(const [k,v] of Object.entries({Pattern:'L',Shell:'R',Phase:'2',Count:'4',View:'lower'}))field(k).value=v;
const host={};
render(host);
assert.match(field('Report').innerHTML,/96.90 m/);
field('loss').onclick();
assert.match(field('Report').innerHTML,/84.40 m/);
field('extra').onclick();
assert.match(field('Report').innerHTML,/8.25 m/);
choose('Pattern','R');
assert.match(field('Edge').innerHTML,/7.40 m outside/);
let t=0;
for(const [key,s] of Object.entries(models)){
 choose('Pattern',key[0]);choose('Shell',key[1]);choose('Phase',key[2]);
 for(const lv of [1,2]){
   choose('View',lv===2?'upper':'lower');
   const bays=s.bays.filter(b=>b.level===lv);
   for(const b of bays){
     choose('Room',b.tag);
     const r=b.routes,expect={both:r.pair,a:[r.via[0]],b:[r.via[1]],loss:[r.worst]};
     if(lv===1) expect.extra=[b.four];
     for(const [mode,paths] of Object.entries(expect)){
       field(mode).onclick();t++;
       assert.equal(field(mode)['aria-pressed'],'true');
       assert.equal(field('extra').hidden,lv===2);
       const body=field('Report').innerHTML,m=field('Map').innerHTML;
       assert.equal((m.match(/data-room=/g)||[]).length,bays.length);
       assert(!/NaN|undefined/.test(m+body+field('Space').innerHTML));
       for(const i of ['A','B'])assert(body.includes(b.tag+'-'+i));
       for(const path of paths){
         assert(body.includes(path.m.toFixed(2)+' m'));
         assert(body.includes(path.door+' → '+path.to));
       }
     }
   }
   if(lv===1)for(const count of [8,0,4]){
      choose('Count',String(count));
      assert(field('Space').innerHTML.includes((s.stats.canopy+count*2.7).toFixed(1)+' m²'));
   }
 }
 choose('View','roof');
 assert(field('Test').hidden);
 assert.match(field('Report').innerHTML,/0 kW/);
 assert(!field('Map').innerHTML.includes('data-room='));
}
console.log(t+' interactive route states, 8 roof views, 24 wall farm cases and all layout download sizes passed.');
