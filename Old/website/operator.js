'use strict';
// A browser-only exercise model. Every command terminates here. No network or hardware functions.
const Operator9=(()=>{
 const rooms=Object.keys(ZUCROW_ONE.cabin.crew), scenes=['Off','Moon','Mars'];
 const zones=[...rooms,'U-B4'], base=8*3600;
 const clock=t=>[Math.floor(t/3600)%24,Math.floor(t/60)%60,t%60].map(x=>String(x).padStart(2,'0')).join(':');
 const instant=t=>'D'+(1+Math.floor(t/86400))+' '+clock(t);
 const copy=o=>JSON.parse(JSON.stringify(o));
 const allCams=()=>INSTRUMENTS.cameras.map(r=>r[0]);
 function auto(k,t){
    const h=Math.floor(t/3600)%24;
    return h<6||h>=22?(k==='U-B4'?25:10):h<7?45:h<19?80:35;
 }
 function create(){
    const devices=Object.fromEntries(zones.map(k=>[k,{scene:'Off',manual:null,request:null,lost:false}]));
    return {t:base,devices,active:{},events:[],privacy:{},lost:{},fail:{},gaps:{},excursions:[],frozen:null,high:false,seq:0};
 }
 function note(s,by,what,target,result,reason=''){
    s.events.unshift({seq:++s.seq,t:s.t,by,what,target,result,reason});
    if(s.events.length>500)s.events.pop();
 }
 function alarm(s,key,on,desc){
    const old=s.active[key];
    if(on){
       if(old?.present)return;
       s.active[key]={key,desc,present:true,ack:null,t:s.t};
       note(s,'System','Alarm',key,'Active',desc);
    }else if(old?.present){
       old.present=false;
       note(s,'System','Condition ended',key,old.ack?'Closed':'Awaiting acknowledgement',desc);
       if(old.ack)delete s.active[key];
    }
 }
 function advance(s,delta){
    if(!Number.isSafeInteger(delta)||delta<0||!delta)return;
    const end=s.t+delta,queue=[];
    for(const [key,d]of Object.entries(s.devices)){
       for(const name of ['manual','request'])if(d[name]&&d[name].until<=end)queue.push([d[name].until,key,name]);
       if(d.scene!=='Off'){
          const bedtime=(Math.floor(s.t/86400)+(s.t%86400>=79200?1:0))*86400+79200;
          if(bedtime<=end)queue.push([bedtime,key,'scene']);
       }
    }
    for(const [t,k,n]of queue.sort((a,b)=>a[0]-b[0])){
       s.t=t;const d=s.devices[k];d[n]=n==='scene'?'Off':null;
       note(s,'System',n==='scene'?'Sleep schedule':n==='manual'?'Override ended':'Request expired',k,n==='scene'?'Blank':n==='manual'?'Auto':'Cancelled');
    }
    s.t=end;
 }
 function state(s,who){return who==='Ground'&&s.frozen?s.frozen:s}
 function light(s,k){
    const d=s.devices[k],cmd=d.manual?.level??auto(k,s.t);
    return {cmd,mode:d.manual?'Manual':'Auto',feedback:d.lost?null:cmd,scene:d.scene,request:d.request,until:d.manual?.until};
 }
 function viewCam(s,id,who){
    if(who==='Ground'&&s.frozen)return 'No link';
    if(s.lost[id])return 'Signal lost';
    return s.privacy[id]?'Preview':'Inhibited';
 }
 function sample(s,i,t=s.t){
    const key=INSTRUMENTS.channel[i][4];
    if((s.fail[key]!==undefined&&t>=s.fail[key])||s.gaps[key]?.some(([a,b])=>a<=t&&t<b))return null;
    return Field.values(t-t%Field.dt)[i]+(i===2&&((s.high!==false&&t>=s.high)||s.excursions.some(([a,b])=>a<=t&&t<b))?300:0);
 }
 function command(s,who,op,key='',value=null){
    let invalid=reason=>({ok:false,reason});
    if(!['Crew','Ground'].includes(who))return invalid('Unknown desk');
    // Never queue ground actions or expose new local events through a broken link.
    if(who==='Ground'&&s.frozen)return invalid('Ground disconnected. No command queued.');
    const reject=reason=>{note(s,who,op,key,'Rejected',reason);return invalid(reason)};
    const done=(status,detail='')=>{note(s,who,op,key,status,detail);return {ok:true,reason:status+(detail?' · '+detail:'')}};
    if(op==='Acknowledge'){
       const a=s.active[key];if(!a||a.ack)return invalid('Alarm is no longer awaiting acknowledgement.');
       a.ack=who;
       if(!a.present)delete s.active[key];
       return done(a.present?'Acknowledged':'Closed',a.desc);
    }
    if(op==='Camera'){
       if(who!=='Crew'||!allCams().includes(key)||typeof value!=='boolean')return reject('Only the crew can change a preview.');
       if(value&&s.lost[key])return reject('Restore the signal first.');
       s.privacy[key]=value;return done(value?'Preview allowed':'Inhibited');
    }
    if(!Object.hasOwn(s.devices,key))return reject('Use a listed room.');
    const d=s.devices[key];
    if(op==='Request'||op==='Override'){
       if(!Number.isInteger(value)||value<10||value>100)return reject('Choose 10–100% in whole steps.');
       if(d.lost)return reject('Feedback unavailable. Restore it first.');
       if(op==='Request'){
          if(who!=='Ground'||d.request)return reject('One ground request at a time.');
          d.request={level:value,until:s.t+120};return done('Awaiting crew',value+'%');
       }
    }
    if(who!=='Crew')return reject('Local crew authority required.');
    if(op==='Scene'){
       if(!rooms.includes(key)||!scenes.includes(value))return reject('Invalid cabin or scene.');
       if(value!=='Off'&&(s.t%86400>=79200||s.t%86400<21600))return reject('Display blanked for sleep.');
       d.scene=value;return done(value);
    }
    if(op==='Accept'||op==='Decline'){
       if(!d.request)return invalid('No current request.');
       value=d.request.level;d.request=null;
       if(op==='Decline')return done('Declined',value+'%');
    }
    if(op==='Auto'){
       d.request=null;d.manual=null;return done('Auto',d.lost?'Feedback unknown':'Schedule resumed');
    }
    if(op==='Accept'||op==='Override'){
       if(d.lost)return reject('Feedback unavailable.');
       d.manual={level:value,until:s.t+900};d.request=null;
       return done('Manual',value+'% through '+instant(d.manual.until));
    }
    return reject('Unsupported exercise command.');
 }
 // Drill inputs are separate from operator authority. They change scenario conditions only.
 function drill(s,kind,k=''){
    if(kind==='Link'){
       const off=!s.frozen;
       if(off){
          for(const [key,d]of Object.entries(s.devices))if(d.request){
              d.request=null;note(s,'System','Request cancelled',key,'Link lost');
          }
          alarm(s,'LINK',true,'Ground link lost');
          s.frozen=copy(s);
       }else{
          s.frozen=null;alarm(s,'LINK',false,'Ground reconnected');
          note(s,'System','Resync','All stations','Current snapshot','No commands replayed');
       }
    }else if(kind==='Sensor'&&INSTRUMENTS.channel.some(r=>r[4]===k)){
       const failed=s.fail[k]===undefined;
       if(failed)s.fail[k]=s.t;
       else{(s.gaps[k]??=[]).push([s.fail[k],s.t]);delete s.fail[k]}
       alarm(s,k,failed,'Measurement unavailable');
    }else if(kind==='Camera'&&allCams().includes(k)){
       const failed=s.lost[k]=!s.lost[k];
       if(failed)s.privacy[k]=false;
       alarm(s,k,failed,'Camera signal lost');
    }else if(kind==='Feedback'&&Object.hasOwn(s.devices,k)){
       const d=s.devices[k];d.lost=!d.lost;
       if(d.lost){
          if(d.request||d.manual)note(s,'System','Demand cancelled',k,'Auto','No trusted readback');
          d.request=null;d.manual=null;
       }
       alarm(s,'DIM-'+k,d.lost,'Light feedback missing');
    }else if(kind==='Excursion'){
       if(s.high!==false)s.excursions.push([s.high,s.t]);
       s.high=s.high===false?s.t:false;
       alarm(s,'TEST-CO2',s.high!==false,'Commons CO₂ drill flag');
    }else return false;
    return true;
 }
 const exportLog=s=>[['Sequence','Day and time','Desk','Action','Tag or zone','Result','Details'],...s.events.map(e=>[e.seq,instant(e.t),e.by,e.what,e.target,e.result,e.reason])].map(r=>r.map(a=>'"'+String(a).replaceAll('"','""')+'"').join(',')).join('\r\n');
 return {create,advance,instant,clock,command,drill,state,light,auto,viewCam,sample,rooms,zones,scenes,exportLog};
})();

