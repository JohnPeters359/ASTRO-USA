'use strict';
// Shared calculation for the report, downloadable ledgers and live scenarios.
// Round only when displaying results. Each quote and group rolls up the same items.
const CapitalModel=(()=>{
 const sum=(rows,key)=>rows.reduce((s,r)=>s+r[key],0);
 const applies=(s,d)=>s==='All'||s==='Covered'&&d>0||s===String(d);
 const limits={metal:[1,60],shop:[1,550],cell:[1,2000],pcs:[1,5000],ground:[.1,15],upper:[.1,15],deck12:[1,6000],deck36:[1,6000],soil:[1,1000],prep:[1,300],trade:[1,500],pro:[1,800],share:[0,100],supervise:[0,100],gift:[0,1e9],escalation:[0,100],risk:[0,250],kwh:[0,3]};
 const fields=['purchases','vendor','tradeH','proH','prepH','tradeCost','proCost','prepCost','direct','reserve','uplift','gross','eligible','donatedH','credit','mentorH','mentor','saved'];
 function subtotal(lines){
   return Object.fromEntries(fields.map(k=>[k,sum(lines,k)]));
 }
 function collect(lines,k){
   const totals={};
   for(const key of new Set(lines.map(x=>x[k])))totals[key]=subtotal(lines.filter(x=>x[k]===key));
   return totals;
 }
 function run(D,X=D.defaults){
  const a={...D.defaults,...X};
  for(const [key,[min,max]] of Object.entries(limits)){
    if(!Number.isFinite(a[key])||a[key]<min||a[key]>max)throw new RangeError(key);
  }
  const free=D.covers.find(v=>v.depth===0);
  return D.covers.map(c=>{
    const lines=D.ledger.filter(r=>applies(r.scope,c.depth)).map(r=>{
       const rate=r.knob==='metal'?1.15*a.metal+1.5:r.knob?a[r.knob]:r.rate;
       const purchases=r.n*rate,tradeH=r.n*(r.knob==='metal'?a.shop/1000:r.trade),proH=r.n*r.pro,prepH=r.n*r.prep;
       const tradeCost=tradeH*a.trade,proCost=proH*a.pro,prepCost=prepH*a.prep;
       const direct=purchases+tradeCost+proCost+prepCost;
       const reserve=direct*D.reserves[r.risk]*a.risk/100;
       const uplift=(direct+reserve)*a.escalation/100;
       const gross=direct+reserve+uplift;
       const eligible=r.gift?r.n*(r.giftRate??rate):0;
       const donatedH=prepH*a.share/100,credit=donatedH*a.prep,mentorH=donatedH*a.supervise/100;
       const mentor=mentorH*a.trade,saved=credit-mentor;
       return {...r,rate,purchases,vendor:r.bundle?purchases:0,tradeH,proH,prepH,tradeCost,proCost,prepCost,direct,reserve,uplift,gross,eligible,donatedH,credit,mentorH,mentor,saved};
    });
    const sums=subtotal(lines),groups=collect(lines,'group'),quotes=collect(lines,'quote'),risks=collect(lines,'risk');
    const gift=Math.min(a.gift,sums.eligible);
    const paid=sums.gross-gift,student=paid-sums.saved;
    const works=['Earthwork','Drainage','Deck & retention','Cover monitoring'].reduce((n,k)=>n+(groups[k]?.direct||0),0);
    const power=groups.Storage.direct+groups['Ground solar'].direct+(groups['Upper solar']?.direct||0);
    const hvacDelta=c.hvac-free.hvac,annualInspection=c.annualH*a.pro;
    const annualDelta=hvacDelta*1000*a.kwh+(c.annualH-free.annualH)*a.pro;
    return {...c,...sums,gift,paid,student,works,power,annualInspection,hvacDelta,annualDelta,groups,quotes,risks,lines};
  });
 }
 // This sensitivity includes all reserves on the purchased system, but no annual or avoided operating costs.
 function crossing(D,X,from,to){
    const test=cell=>{const v=run(D,{...X,cell});return v[from].paid-v[to].paid};
    const y=test(1),slope=test(2)-y;
    return Math.abs(slope)>1e-8?1-y/slope:null;
 }
 return {run,applies,crossing,limits};
})();
