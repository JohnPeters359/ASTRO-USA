'use strict';
// Run with Node from the repository root. The browser and this script share the grading implementation.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8'),js=f=>read('website/'+f+'.js');
const sources=['handover-data','training-content','training-engine','training28'];
const src=sources.map(js).join('\n');
const ctx={window:{},esc:s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;')};
const {roles,refs,engine,g,ui}=vm.runInNewContext(src.replace('return {show};','return {show,home,list,results,question,book};')+
  ';({...TRAINING28,engine:TrainingEngine28,g:HANDOVER27,ui:Training28})',ctx);
const markup=read('index.html'),main=js('main');
let at=0;
for(const s of [...sources,'main']){
 const here=markup.indexOf('src="website/'+s+'.js"');assert(here>at,s);at=here;
}
assert(markup.includes('href="#training">Training</a>')&&markup.includes('website/training28.css'));
assert(main.includes('training:Training28.show')&&main.includes('i===27?')&&main.includes('href="#training/build"'));
const stage=+main.match(/const reviewed=(\d+)/)[1];assert(stage>=28);
if(stage===28)assert(read('REVIEW_QUEUE.md').includes('| 1 | 29 |'));
const memory=new Map([['unrelated','leave alone']]);
const disk={getItem:k=>memory.get(k)??null,setItem:(k,v)=>memory.set(k,v),removeItem:k=>memory.delete(k)};
const first=engine.open(disk),all=first.list();
assert.equal(roles.length,3);assert.equal(all.length,57);
assert.equal(new Set(all.map(e=>e.key)).size,57);assert.equal(new Set(all.map(e=>e.q.ask)).size,57);
const routes=Object.values(refs).map(a=>a[1]);
const used=new Set();
for(const {q}of all){
 assert(q.refs.length>0&&q.ask.length>26);
 assert.equal(q.options.length,3);
 assert.equal(new Set(q.options.map(a=>a[0])).size,3);
 for(const [answer,explanation]of q.options)assert(answer.length>4&&explanation.length>28,q.id+' '+answer);
 for(const key of q.refs){
   used.add(key);assert(refs[key],key);
   const [,url]=refs[key];
   if(url.startsWith('#'))assert(/^#(habitat|control|site)\//.test(url)&&markup.includes('href="'+url.split('/')[0]+'"'),url);
   else if(url.startsWith('https://'))assert(/^https:\/\/www\.(purdue\.edu|osha\.gov)\//.test(url));
   else assert(url.startsWith('primary-habitat/')&&fs.statSync(url).size>20,url);
 }
}
assert.equal(used.size,Object.keys(refs).length,'Unused references: '+Object.keys(refs).filter(k=>!used.has(k)));
function rendered(html){
 assert(html.length>550&&!/undefined|NaN|Infinity|Old\/|type="text"/.test(html));
 for(const [,p]of html.matchAll(/href="([^"]+)"/g))assert(routes.includes(p)||/^#training(\/[a-z]+){0,2}$/.test(p),p);
}
rendered(ui.home());
function answer(run,choice){
 const {order}=run.active();
 assert.equal(run.advance(),false);
 for(const v of [-1,3,0.5,null,undefined,''])assert.equal(run.grade(v),null);
 const out=run.grade(order.indexOf(choice));
 assert(out);assert.equal(out.ok,choice===0);assert.equal(out.choice,choice);
 assert.equal(run.grade(0),null);assert.equal(out.keyIndex,order.indexOf(0));
 assert(run.advance());
}
let checked=0;
for(const r of roles){
 const topics=r.topics.slice(0,-1);assert.equal(topics.length,5);
 assert.equal(r.topics.at(-1).id,'final');assert.equal(r.topics.at(-1).questions.length,4);
 assert(topics.every(t=>t.questions.length===3));
 assert.equal(first.next(r),topics[0].id);assert.equal(first.round(r,'final'),null);
 assert.equal(first.round(r,'retry'),null);assert.equal(first.round(r,'invalid'),null);
 assert(!first.ready(r));assert(ui.list(r).includes('Locked until'));
 const positions=[0,0,0],before=new Map();
 for(const topic of topics){
   let run=first.round(r,topic.id);
   while(run.active()){
      const {item,order}=run.active();
      positions[order.indexOf(0)]++;before.set(item.key,order.indexOf(0));
      answer(run,1);
   }
   assert.equal(first.stats(first.list(r,topic)).missed,3);
 }
 assert(positions.every(n=>n===5));assert(!first.ready(r));assert.equal(first.next(r),'retry');
 let b=engine.open(disk),again=b.round(r,'retry');
 assert.equal(again.items.length,15);assert.equal(b.round(r,'final'),null);
 while(again.active()){
   const {item,order}=again.active();
   assert.notEqual(order.indexOf(0),before.get(item.key));answer(again,2);
 }
 // Reload halfway through retries. Passed questions must disappear, even after a second miss.
 again=b.round(r,'retry');for(let i=0;i<7;i++)answer(again,0);
 b=engine.open(disk);again=b.round(r,'retry');assert.equal(again.items.length,8);
 while(again.active())answer(again,0);
 assert.equal(b.next(r),'final');assert(b.ready(r));assert.equal(b.round(r,'retry'),null);
 const final=b.round(r,'final');assert.equal(final.items.length,4);
 while(final.active())answer(final,1);
 const fail2=b.round(r,'retry');assert.equal(fail2.items.length,4);
 while(fail2.active())answer(fail2,2);
 const finish=b.round(r,'retry');
 while(finish.active())answer(finish,0);
 assert.equal(b.next(r),'');assert.equal(b.stats(b.list(r)).done,19);
 assert(b.list(r).every(e=>b.get(e).tries===3));
 const previous=b.csv();
 for(const t of r.topics){
   const practice=b.round(r,t.id);assert(practice.practice);
   while(practice.active())answer(practice,1);
 }
 assert.equal(b.csv(),previous);
 // Render each question and the complete feedback for its three choices with current project links.
 for(const t of r.topics){
   const run=ui.book.round(r,t.id);
   while(run.active()){
     const active=run.active();const question=ui.question(r,run);rendered(question);
     assert.equal((question.match(/type="radio"/g)||[]).length,3);
     assert(!question.includes('t28-explain'));
     run.grade(active.order.indexOf(0));
     const evaluated=ui.question(r,run);rendered(evaluated);
     assert.equal((evaluated.match(/class="t28-explain"/g)||[]).length,3);
     for(const k of active.item.q.refs)assert(evaluated.includes('href="'+refs[k][1]+'"'));
     run.advance();checked++;
   }
   const result=ui.results(r,run);rendered(result);
   if(t.id==='final')assert(result.includes('Knowledge track complete'));
 }
 rendered(ui.list(r));
}
assert.equal(checked,57);assert.equal(first.stats(all).done,57);
assert.equal(first.csv().trim().split('\r\n').length,58);
first.reset(roles[1]);assert.equal(engine.open(disk).stats(all).done,38);assert.equal(memory.get('unrelated'),'leave alone');
assert(!first.ready(roles[1]));assert(first.ready(roles[0])&&first.ready(roles[2]));
const memoryOnly=engine.open({getItem:()=>{throw Error('denied')}});
assert(!memoryOnly.local());answer(memoryOnly.round(roles[0],'mission'),1);assert.equal(memoryOnly.stats(all).missed,1);
const quota=engine.open({getItem:()=>null,setItem:()=>{throw Error('quota')}});
answer(quota.round(roles[0],'mission'),0);assert.equal(quota.stats(all).done,1);assert(!quota.local());
const corrupt=engine.open({getItem:()=>'{broken'});assert.equal(corrupt.stats(all).done,0);
const missing=engine.open(null);assert(!missing.local());assert.equal(missing.stats(all).left,57);
// Revalidate the project details that the answer key depends on.
assert.equal(g.bays.length,82);assert.equal(g.conflicts.length,2);
for(const wing of 'WES')assert.equal(g.bays.filter(v=>v[5]===wing).length,22);
for(const c of g.conflicts)assert.equal(c.m2,19.36);
assert.equal(g.reviews.length,24);assert.equal(g.open.length,31);
const nominal=g.resources.find(a=>a.depth===12&&a.mission==='base');
const lost=g.resources.find(a=>a.depth===12&&a.mission==='west');
assert.equal(nominal.kcal_pct.toFixed(1),'113.0');assert.equal(nominal.O2_after_losses_pct.toFixed(2),'91.86');
assert.equal(Math.round(nominal.O2_need_kg),39);assert.equal(lost.kcal_pct.toFixed(1),'83.2');assert.equal(lost.O2_after_losses_pct.toFixed(1),'66.3');
const dec=g.winter.find(v=>v.depth===12&&v.solar==='Reference');
assert.equal(Math.round(dec.pct),109);assert.equal((dec.low/1000).toFixed(2),'3.18');assert.equal(dec.short,0);
assert.equal(g.extent.at(-1).deckSensitivity.toFixed(2),'10.34');assert.equal(g.minSweep.Rim.toFixed(2),'2.01');
const op=p=>read('primary-habitat/operations/'+p+'.csv');
assert.equal(op('Operational-cameras').trim().split('\n').length,113);
assert(op('Operational-cameras').includes('CAM-106,MA,Control apron'));
assert(op('Watch-register').includes('AIR-MC,AIR,MC,'));
assert(op('Staffing').includes('1,2,3,6,48,1.5,49.5,6,'));
assert(op('Video-budget').includes('448,896,560.0'));
console.log('Passed 3 tracks, 57 decisions, 171 answer branches, final locks, retries, shared source checks, exports and isolated resets.');

