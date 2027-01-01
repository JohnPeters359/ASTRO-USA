'use strict';
// Shared by the live funding plan, reference tables and sponsor registers.
const FundingModel=(()=>{
 const sum=(r,k)=>r.reduce((n,x)=>n+x[k],0);
 const defaults={depth:12,student:0,flex:0,cash:{},goods:{},delay:{},runs:1,days:90};
 const asNumber=(x,max=1e10,int=false)=>{
   if(!Number.isFinite(x)||x<0||x>max||int&&!Number.isInteger(x))throw RangeError('Funding input');
   return x;
 };
 function packageOf(r){
   if(r.group==='Startup stores')return 'V';
   if(['Upper solar','Cover monitoring'].includes(r.group))return r.quote==='Q33'?'I':'R';
   if(r.quote==='Q24')return ['SUB','PA'].includes(r.id)?'C':'R';
   if(r.id==='F20'||r.id==='MC19')return 'I';
   const key={Q23:'C',Q25:'H',Q26:'L',Q27:'F',Q28:'F',Q29:'U',Q30:'U',Q31:'U',Q32:'E',Q33:'I',Q34:'U',Q35:'F',Q36:'F',Q37:'B',Q38:'V'}[r.quote];
   if(!key)throw Error('Unassigned '+r.id);
   return key;
 }
 // [package, hours, shared scope]. Split original hours rather than adding another professional fee.
 const splits={
   'SP-2':[['S',120,'Q01'],['S',60,'Q02'],['D',13820]],
   'SP-6':[['S',40,'Q01'],['D',3760]],
   'SP-4':[['S',40,'Q02'],['D',2060]],
   'SP-1':[['S',40,'Q02'],['D',4960],['H',4500],['V',2500]],
   PM:[['S',40,'Q02'],['P',15960]]
 };
 function price(cap,ops){
   const lines=[];
   for(const r of cap.lines){
      const alloc=splits[r.id]||[[packageOf(r),r.n]];
      if(Math.abs(alloc.reduce((n,u)=>n+u[1],0)-r.n)>.00001)throw Error(r.id);
      for(const [pkg,qty,study='']of alloc){
        const f=qty/r.n;
        lines.push({pkg,from:'C24',id:r.id,name:r.name,quote:r.quote,study,qty,unit:r.unit,rate:r.rate,
          prep:r.prepH*f,trade:r.tradeH*f,pro:r.proH*f,labor:(r.proCost+r.tradeCost+r.prepCost)*f,
          direct:r.direct*f,hold:(r.reserve+r.uplift)*f,renewal:0,saving:r.saved*f,giftMax:r.eligible*f,
          source:r.source,basis:CAPITAL24.asof,note:r.note});
      }
   }
   const a=CAPITAL24.defaults;
   for(const [id,name,qty,unit,rate,note,role]of FUNDING26.trial){
      const direct=qty*rate,p=role==='prep'?qty:0;
      lines.push({pkg:'M',from:'F26',id,name,quote:'Q03',study:'',qty,unit,rate,
       prep:p,trade:role==='trade'?qty:0,pro:role==='pro'?qty:0,labor:role?direct:0,direct,
       hold:direct*CAPITAL24.reserves.Open,renewal:0,saving:p*(rate-a.trade*a.supervise/100),giftMax:0,
       source:id==='P01'||id==='P02'?'Stage 07':'F26 allowance',basis:FUNDING26.date,note});
   }
   for(const [j,r]of ops.lines.entries()){
     const reserve=r.q==='Q52';
     lines.push({pkg:'Y',from:'O25',id:'O'+String(j+1).padStart(2,'0'),name:r.name,quote:r.q,study:'',qty:r.qty,unit:r.unit,rate:r.price,
       prep:r.role==='prep'?r.paidHours:0,trade:r.role==='trade'?r.paidHours:0,pro:r.role==='pro'?r.paidHours:0,operator:r.role==='operator'?r.paidHours:0,
       labor:r.role?r.paid:0,direct:reserve?0:r.paid,hold:0,renewal:reserve?r.paid:0,saving:r.paid-r.student,giftMax:0,
       source:'O25 · '+r.q,basis:OPERATING25.asof,note:r.note});
   }
   return lines.map(r=>({...r,operator:r.operator||0,paid:r.direct+r.hold+r.renewal,withStudents:r.direct+r.hold+r.renewal-r.saving}));
 }
 function network(a){
   const lookup={},packs=[];
   for(const [id,name,len,lead,preds,owner,partner,scope,gate,stop,tasks] of FUNDING26.packages){
     if(id==='R'&&!a.depth)continue;
     const before=preds?preds.split(' ').filter(k=>a.depth||k!=='R'):[];
     const wait=a.delay[id]??0;
     if(!len&&wait)throw RangeError('Management dates follow project');
     const start=id==='P'?lookup.D.start:Math.max(0,...before.map(k=>lookup[k].end))+wait;
     const end=id==='P'?lookup.V.end:start+len;
     const p={id,name,len:end-start,lead,before,owner,partner,scope,gate,stop,tasks,wait,start,end};
     lookup[id]=p;packs.push(p);
   }
   // Half-open months. Wait belongs to the receiving task. Coordination is a concurrent allowance.
   for(const p of [...packs].reverse()){
     const successors=packs.filter(s=>s.before.includes(p.id));
     const latest=successors.length?Math.min(...successors.map(s=>s.latest-s.wait)):p.end;
     p.latest=latest-p.len;p.float=p.id==='P'?null:p.latest-p.start;
     p.critical=p.float===0&&p.id!=='Y';
   }
   return packs.sort((p,q)=>p.start-q.start||FUNDING26.packages.findIndex(s=>s[0]===p.id)-FUNDING26.packages.findIndex(s=>s[0]===q.id));
 }
 function run(X={}){
   const a={...defaults,...X};
   if(![0,12,36].includes(a.depth)||![0,1].includes(a.student))throw RangeError('Case');
   asNumber(a.flex);
   for(const key of ['cash','goods','delay']){
     if(!a[key]||typeof a[key]!=='object')throw RangeError(key);
     for(const [id,v]of Object.entries(a[key])){
       if(!FUNDING26.packages.some(p=>p[0]===id))throw RangeError('Unknown package');
       asNumber(v,key==='delay'?24:1e10,key==='delay');
     }
   }
   const cap=CapitalModel.run(CAPITAL24).find(c=>c.depth===a.depth);
   const ops=OperatingModel.run(OPERATING25,cap,{days:a.days,runs:a.runs});
   const lines=price(cap,ops),packs=network(a),select=a.student?'withStudents':'paid';
   const key=Object.fromEntries(packs.map(r=>[r.id,r])),handover=key.V.end;
   for(const r of lines)if(!key[r.pkg])throw Error('Invalid scope '+r.id);
   const months=Array.from({length:key.Y.end},(_,i)=>({month:i+1,release:0,assigned:0,gap:0,expenses:0,hold:0,renewal:0,total:0}));
   let flex=a.flex;
   for(const p of packs){
      const m=lines.filter(x=>x.pkg===p.id);
      if(!m.length)throw Error(p.id);
      for(const k of ['direct','hold','renewal','saving','giftMax','paid','withStudents','prep','trade','pro','operator','labor'])p[k]=sum(m,k);
      p.quotes=[...new Set(m.flatMap(r=>[r.study,r.quote]).filter(Boolean))].sort();
      p.requestedGoods=a.goods[p.id]??0;
      p.gift=Math.min(p.giftMax,p.requestedGoods);
      p.need=p[select]-p.gift;
      p.requestedCash=a.cash[p.id]??0;
      p.restricted=Math.min(p.need,p.requestedCash);
      p.flex=p.id==='Y'?0:Math.min(flex,p.need-p.restricted);
      flex-=p.flex;p.assigned=p.restricted+p.flex;p.gap=Math.max(0,p.need-p.assigned);
      // Capital approval target is the entire package at release. This is not a payment invoice.
      const release=months[p.start];
      release.release+=p.need;release.assigned+=p.assigned;release.gap+=p.gap;release.hold+=p.hold;
      const phased=['C','H','E','B','L','R','U','F','I'].includes(p.id);
      p.profile=phased?'20% start + 70% spread + 10% close':'Even';
      p.expenses=p.direct-a.student*p.saving-p.gift;
      for(let i=p.start;i<p.end;i++){
        const factor=phased?.7/p.len+.2*(i===p.start)+.1*(i===p.end-1):1/p.len;
        months[i].expenses+=p.expenses*factor;
        months[i].renewal+=p.renewal/p.len;
      }
   }
   const fields=['release','assigned','gap','expenses','hold','renewal','total'];
   let cumulative=0;
   for(const m of months){m.total=m.expenses+m.hold+m.renewal;cumulative+=m.total;m.cumulative=cumulative}
   const quarters=[];
   for(let t=0;t<months.length;t+=3){
      const seg=months.slice(t,t+3),q={quarter:quarters.length+1,first:t+1,last:t+seg.length};
      for(const k of fields)q[k]=sum(seg,k);
      q.cumulative=seg.at(-1).cumulative;
      quarters.push(q);
   }
   const peak=k=>quarters.reduce((x,y)=>y[k]>x[k]?y:x);
   const scope=rows=>Object.fromEntries(['direct','hold','renewal','saving','giftMax','paid','withStudents','gift','need','assigned','gap','restricted','flex','expenses'].map(k=>[k,sum(rows,k)]));
   const total=scope(packs),build=scope(packs.filter(p=>p.id!=='Y')),first=scope([key.S,key.M]);
   const base=scope(packs.filter(p=>!['M','Y'].includes(p.id)));
   const unallocated=flex+Object.values(a.cash).reduce((s,n)=>s+n,0)-total.restricted;
   const rejected=Object.values(a.goods).reduce((s,n)=>s+n,0)-total.gift;
   const quotes=ASTRO.quotes.filter(r=>r[1]!=='Indoor installation').map(([id,,period,name,owner,ask,status])=>{
     const alias=['Q01','Q02'].includes(id),risk=id==='Q39';
     const rows=lines.filter(r=>alias?r.study===id:risk?r.hold>0:r.quote===id);
     const amount=risk?sum(rows,'hold'):sum(rows,'direct')+sum(rows,'renewal')-a.student*sum(rows,'saving');
     const packages=packs.filter(p=>rows.some(r=>r.pkg===p.id));
     return {id,name,owner,ask,period,status,amount,kind:alias?'Included in capital':risk?'Internal reserve':id==='Q52'?'Annual provision':'Direct',counted:!alias,
       ids:packages.map(p=>p.id).join(' '),by:1+Math.min(...packages.map(p=>p.start)),lead:risk||id==='Q52'?0:Math.max(...packages.map(p=>p.lead))};
   });
   return {a,packs,key,lines,first,base,build,total,months,quarters,quotes,handover,peak:peak('total'),peakCash:peak('expenses'),peakGap:peak('gap'),unallocated,rejected,critical:packs.filter(p=>p.critical).map(p=>p.id)};
 }
 return {run,defaults};
})();
