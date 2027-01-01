'use strict';
// The renderer and the headless mission replay use these same training rules.
const TrainingEngine28=(()=>{
 const {roles}=TRAINING28;
 const prefix='astro-usa.training.v1.';
 const entries=roles.flatMap(role=>role.topics.flatMap(topic=>topic.questions.map((q,i)=>({
    q,role,topic,i,key:role.id+'.'+q.id,final:topic.id==='final'
 }))));
 function open(storage){
   const state=new Map();
   let local=!!storage;
   function get(e){
     if(local)try{
       const raw=storage.getItem(prefix+e.key);
       if(raw===null)state.delete(e.key);
       else{
         let v;
         try{v=JSON.parse(raw)}catch{}
         if(Array.isArray(v)&&v.length===2&&Number.isSafeInteger(v[0])&&v[0]>0&&typeof v[1]==='boolean')state.set(e.key,v);
         else state.delete(e.key);
       }
     }catch{local=false}
     const [tries=0,ok=false]=state.get(e.key)||[];
     return {tries,ok,missed:!!tries&&!ok};
   }
   function put(e,x){
     if(local)try{
       x?storage.setItem(prefix+e.key,JSON.stringify(x)):storage.removeItem(prefix+e.key);
     }catch{local=false}
     if(x)state.set(e.key,x);else state.delete(e.key);
   }
   for(const e of entries)get(e);
   function list(role,topic){
     return entries.filter(e=>(!role||role===e.role)&&(!topic||topic===e.topic));
   }
   function stats(items){
     const a=items.map(get),done=a.filter(x=>x.ok).length,missed=a.filter(x=>x.missed).length;
     return {total:a.length,done,missed,left:a.length-done-missed,complete:a.length>0&&done===a.length};
   }
   const ready=role=>list(role).filter(e=>!e.final).every(e=>get(e).ok);
   function next(role){
     const all=list(role).filter(e=>!e.final||ready(role));
     return all.find(e=>!get(e).tries)?.topic.id || (all.some(e=>get(e).missed)?'retry':'');
   }
   function round(role,slug){
     if(!role)return null;
     const topic=role.topics.find(t=>t.id===slug);
     const retry=slug==='retry';
     if(!retry&&!topic||topic?.id==='final'&&!ready(role))return null;
     const pool=list(role,topic).filter(e=>!e.final||ready(role));
     const remaining=pool.filter(e=>retry?get(e).missed:!get(e).ok);
     if(retry&&!remaining.length)return null;
     const practice=!remaining.length;
     const items=practice?pool:remaining;
     let pos=0,graded=null,right=0;
     function current(){
       const item=items[pos];
       if(!item)return null;
       const n=entries.indexOf(item);
       // Adjacent concepts vary in both key position and distractor order. Retries rotate.
       const slot=([1,2,0,2,1,0,0,2,1,2,0,1,1,0,2,0,2,1,0][n%19]+Math.floor(n/19)+get(item).tries)%3;
       const order=(n%2?[2,1]:[1,2]);order.splice(slot,0,0);
       return {item,pos,order};
     }
     let active=current();
     function grade(index){
       if(!active||graded||!Number.isInteger(index)||index<0||index>=3)return null;
       const {item,order}=active;
       if(item.final&&!ready(role))return null;
       const choice=order[index],ok=choice===0,old=get(item);
       if(!practice&&!old.ok)put(item,[old.tries+1,ok]);
       right+=Number(ok);
       graded={ok,choice,index,keyIndex:order.indexOf(0)};
       return graded;
     }
     function advance(){
       if(!graded)return false;
       graded=null;pos++;active=current();return true;
     }
     return {grade,advance,topic,practice,retry,items,active:()=>active,graded:()=>graded,right:()=>right};
   }
   function reset(role){
     if(roles.includes(role))list(role).forEach(e=>put(e,null));
   }
   function csv(){
     const quote=v=>'"'+String(v).replaceAll('"','""')+'"';
     const data=[['Track','Topic','Concept','Decision','Scored attempts','Knowledge status','Practical sign-off']];
     for(const e of entries){
       const v=get(e);
       data.push([e.role.title,e.topic.name,e.q.id,e.q.ask,v.tries,v.ok?'Mastered':v.missed?'Retry':(e.final&&!ready(e.role))?'Locked':'Not started','Separate review required']);
     }
     return data.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
   }
   return {list,get,stats,next,ready,round,reset,csv,local:()=>local};
 }
 return {open};
})();
