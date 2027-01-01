'use strict';
const Training28=(()=>{
 const {roles,refs}=TRAINING28;
 let store;
 try{store=window.localStorage}catch{}
 const book=TrainingEngine28.open(store);
 const root='#training',path=(r,t)=>root+(r?'/'+r.id:'')+(t?'/'+t:'');
 const stat=(r,t)=>book.stats(book.list(r,t));
 const link=(url,label,cls='t28-link')=>`<a class="${cls}" href="${url}">${esc(label)}</a>`;
 const primary=(url,label)=>link(url,label,'primary');
 const flag=s=>`<span class="t28-flag">${esc(s)}</span>`;
 const textRef=k=>{
   const [name,url]=refs[k];
   return `<a class="t28-link" href="${url}" target="_blank" rel="noopener noreferrer">${esc(name)}${url.endsWith('.csv')?' (CSV)':''}</a>`;
 };
 const info=()=>book.local()?'Progress stays in this browser. Anyone using it shares the same record.':'Storage is unavailable. Progress lasts only until you refresh or close this page.';
 const summary=x=>x.complete?'Mastered':x.missed?x.missed+' to retry':x.done?'In progress':'Not started';
 const progress=(s,scope)=>`<div class="t28-meter"><div><strong>${s.done} / ${s.total} mastered</strong><span>${s.missed?s.missed+' to retry':s.complete?'Complete':s.left+' new'}</span></div><progress aria-label="${esc(scope)} mastery" max="${s.total}" value="${s.done}"></progress></div>`;
 const series=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('');
 const line=(d,color='#a5d9de',w=1.6)=>`<path d="${d}" stroke="${color}" stroke-width="${w}" stroke-linejoin="round" fill="none"/>`;
 function drawing(r){
   const navy='#102e43',cyan='#82d2cb',gold='#ffca59',frost='#e5f6fc';
   let art='',desc='';
   if(r.id==='crew'){
     desc='Plan of the hub and three wings, with 22 gold farm bays in each wing';
     const g=HANDOVER27;
     art=`<g transform="translate(196 74) scale(1.05 -1.05)">
       <polygon points="${g.rim.join(' ')}" fill="#255368" stroke="#588699" stroke-width=".8"/>
       ${line(g.paths.map(([x,y,a,b])=>`M${x} ${y}L${a} ${b}`).join(''),cyan,1.3)}
       ${g.bays.map(([,x,y,w,h,k])=>`<rect x="${x-w/2}" y="${y-h/2}" width="${w}" height="${h}" fill="${k==='C'?frost:gold}" rx=".6"/>`).join('')}
       ${g.lock.map(p=>`<polygon points="${p.join(' ')}" fill="#6abdbb" stroke="#e5f6fc" stroke-width=".7"/>`).join('')}</g>
       ${line('M149 82H99L83 66H33M204 64L242 26H322M215 129H278L294 113H355',cyan,1)}
       <g fill="${cyan}"><circle cx="149" cy="82" r="3"/><circle cx="204" cy="64" r="3"/><circle cx="215" cy="129" r="3"/></g>
       <g fill="${frost}" font-size="12" font-family="Mono,monospace"><text x="33" y="59">WEST</text><text x="247" y="21">CORE</text><text x="303" y="106">SOUTH</text></g>`;
   }else if(r.id==='ground'){
     desc='Two ground desks beneath the shared monitoring wall';
     art=`<rect x="72" y="19" width="248" height="75" rx="4" fill="#0b2537" stroke="${cyan}" stroke-width="1.4"/>
       <g transform="translate(80 27)">${series(6,i=>`<rect x="${i%3*79}" y="${Math.floor(i/3)*31}" width="74" height="27" rx="1" fill="#1b475f" stroke="#42748a"/>`)}
       ${line('M6 15h13l4 -6 4 13 6 -17 5 10H68M85 43l10 -6 9 14 8 -9 8 5 10 -11 8 7h6',gold)}
       ${series(8,i=>`<rect x="${84+8*i}" y="${22-[8,12,5,9,14,16,11,13][i]}" width="5" height="${[8,12,5,9,14,16,11,13][i]}" fill="${cyan}"/>`)}
       ${series(3,i=>line(`M7 ${37+i*7}h${[56,36,44][i]}M166 ${6+i*7}h${[38,53,29][i]}`,i===0?frost:cyan,2))}
       ${line('M165 46h13l5 -6 4 7h8l5 -11 7 18 4 -8h14',cyan)}</g>
       ${series(2,i=>`<g transform="translate(${51+151*i} 0)"><rect x="0" y="110" width="139" height="8" rx="1.5" fill="${cyan}"/><path d="M6 118v28m126 0v-28M39 110v-17m62 17v-17" stroke="${cyan}" stroke-width="4"/>
       ${series(2,j=>`<rect x="${12+j*62}" y="79" width="53" height="27" rx="2" fill="${navy}" stroke="${frost}" stroke-width="2"/>${line(`M${20+j*62} 88h35M${20+j*62} 96h23`,j===i?gold:cyan,2)}`)}
       <rect x="49" y="103" width="41" height="33" rx="6" fill="#254d60" stroke="${gold}" stroke-width="1.8"/>${line('M69 137v12m-16 0h32',gold,3)}</g>`)}`;
   }else{
     desc='Solar table with a single traveling brush spanning the slope';
     art=`<g stroke-linejoin="round">
        ${line('M76 89v30l69 27V82M219 70v68l87 -40V56M76 119l143 19M145 146l161 -48',cyan,2)}
        <path d="M66 72L242 18l85 48 -177 57Z" fill="#204e67" stroke="${frost}" stroke-width="2.4"/>
        ${series(7,i=>line(`M${66+22*(i+1)} ${72-6.75*(i+1)}l84 50`,'#7dbec9',1.2))}
        ${series(3,i=>line(`M${66+21*(i+1)} ${72+12.75*(i+1)}l176 -55`,'#7dbec9',1.3))}
        ${line('M61 68L242 13M150 129L332 70',frost,1.4)}
        <path d="M156 39l89 50" stroke="${navy}" stroke-width="16"/>
        <path d="M156 39l89 50" stroke="${gold}" stroke-width="11"/>
        <g fill="${navy}" stroke="${gold}" stroke-width="3"><circle cx="156" cy="39" r="5"/><circle cx="245" cy="89" r="5"/></g>
        ${line('M202 65L247 39h99',gold,1.2)}
        <text x="288" y="32" fill="${gold}" font-size="12" font-family="Mono,monospace">BRUSH</text></g>`;
   }
   return `<div class="t28-art"><svg role="img" aria-label="${desc}" viewBox="0 0 392 166">${art}</svg></div>`;
 }
 function head(crumb,title,sub,side=''){
   return `<header class="t28-head"><div>${crumb}<h1 tabindex="-1">${esc(title)}</h1><p>${esc(sub)}</p></div>${side}</header>`;
 }
 function footer(){
   return `<footer class="t28-base"><div><strong>Knowledge checks only</strong><p>Practical demonstrations, supervisor sign-offs and site approvals remain separate. Zucrow is a proposed location. The plot is unconfirmed and unsecured.</p></div><div><strong>Training record</strong><p id="t28storage">${info()}</p><button type="button" class="t28-link" data-t28="csv">Export progress (CSV)</button></div></footer>`;
 }
 function action(r){
   const next=book.next(r),s=stat(r);
   if(!next)return link(path(r),'Review track','primary');
   return primary(path(r,next),next==='retry'?'Retry missed':next==='final'?(stat(r,r.topics.at(-1)).left===4?'Start final scenario':'Continue scenario'):s.left===s.total?'Start training':'Continue training');
 }
 function home(){
   const s=stat(),done=roles.filter(r=>stat(r).complete).length;
   return head(flag('ASTRO-USA  /  Stage 28'),'Mission training','Choose a role. Complete five topics to unlock its final mission scenario.',
     `<div class="t28-totals"><strong>${done} of 3 tracks complete</strong><span>${s.done} of ${s.total} decisions mastered</span></div>`)+
     `<div class="t28-deck">${roles.map(r=>`<article class="t28-tile">${drawing(r)}<div class="t28-inner">
     <h2>${r.title}</h2><p>${r.aim}</p>${progress(stat(r),r.title)}
     <div class="t28-row">${action(r)}${stat(r).complete?'':link(path(r),'View topics')}</div></div></article>`).join('')}</div>`;
 }
 function crumb(r,quiz=false){
   return `<nav aria-label="Training navigation" class="t28-crumb">${link(root,'All tracks')}<span>/</span>${quiz?link(path(r),r.title):esc(r.title)}</nav>`;
 }
 function list(r,msg=''){
   const s=stat(r),ready=book.ready(r),final=r.topics.at(-1),f=stat(r,final);
   const start=s.complete?'':action(r);
   return head(crumb(r),r.title,r.aim)+
    `${msg?`<p role="status" class="t28-alert">${esc(msg)}</p>`:''}
    <div class="t28-split"><div class="t28-outline">
     <div class="t28-row"><h2>Training topics</h2><span>${s.done} of ${s.total} mastered</span></div>
     ${r.topics.slice(0,-1).map(t=>{const z=stat(r,t);return `<a class="t28-topic" href="${path(r,t.id)}"><div><strong>${t.name}</strong><span>${z.done} / ${z.total} mastered${z.missed?' · '+z.missed+' to retry':''}</span></div><b>${z.complete?'Practice':z.left===z.total?'Start':z.left?'Continue':'Retry'}</b></a>`}).join('')}
     <div class="t28-row t28-btns">${s.complete?flag('Knowledge track complete'):start}${s.missed&&book.next(r)!=='retry'?link(path(r,'retry'),'Retry missed ('+s.missed+')','outline'):''}</div>
    </div>
    <aside class="t28-tile">${drawing(r)}<div class="t28-inner">${flag('Final scenario')}<h2>${final.name}</h2><p>${final.brief}</p>
    ${ready?progress(f,'Final mission')+link(path(r,'final'),f.complete?'Practice the scenario':f.done||f.missed?'Continue scenario':'Start scenario','outline'):`<div class="t28-lock">Locked until all 15 topic questions are mastered. ${15-s.done} remaining.</div>`}</div></aside></div>
    <details class="t28-reset"><summary>Reset this track</summary><p>Remove only this browser’s ${esc(r.title)} answers and attempts. Other tracks stay as they are.</p><div class="t28-row"><button class="outline" data-t28="cancel">Cancel</button><button class="outline t28-danger" data-t28="reset">Clear ${esc(r.title)} progress</button></div></details>`;
 }

 function question(r,run){
   const {item,pos,order}=run.active(),{q,topic,i}=item,g=run.graded();
   const label=run.retry?'Missed questions':item.final?'Final scenario':run.practice?'Practice':'Topic '+(r.topics.indexOf(topic)+1)+' of 5';
   const step=run.retry?'Retry '+(pos+1)+' of '+run.items.length:'Question '+(i+1)+' of '+topic.questions.length;
   const s=stat(r,topic);
   return `<div class="t28-questionhead">${crumb(r,true)}${link(path(r),'Exit to topics','outline')}</div>
    <div class="t28-quiz">
      <aside class="t28-brief">${flag(label)}<h1>${esc(topic.name)}</h1>
        ${progress(s,topic.name)}
        <div class="t28-line"></div><h2>${item.final?'Mission brief':'Shift brief'}</h2><p>${esc(topic.brief)}</p>
        <div class="t28-line"></div><p class="t28-note">${run.practice?'Practice only. Your mastery record is already complete for this topic.':run.retry?'Only missed questions appear here. You can repeat them until you get each one right.':'Choose one answer. Check each answer to save it. Missed decisions can be retried.'}</p>
      </aside>
      <section class="t28-panel">
       <div class="t28-row t28-qnum">${flag(step)}<span>${stat(r).done} / 19 mastered in this track</span></div>
       <form id="t28form">
        <fieldset><legend><span id="t28ask" tabindex="-1">${esc(q.ask)}</span></legend>
        ${g?`<p tabindex="-1" id="t28result" role="status" class="t28-result ${g.ok?'yes':'no'}">${g.ok?'Correct.':run.practice?'Review the correct choice.':'Added to your retry list.'} ${g.ok?'':('The answer is '+('ABC'[g.keyIndex])+'.')}</p>`:''}
        ${order.map((j,k)=>`<label class="t28-choice ${g?j===0?'t28-correct':j===g.choice?'t28-wrong':'t28-other':''}">
          <input type="radio" name="decision" value="${k}" required ${g?'disabled':''} ${g?.index===k?'checked':''}>
          <span class="t28-letter">${'ABC'[k]}</span><span class="t28-option">${g&&(j===0||j===g.choice)?`<b>${j===0&&g.ok?'Your answer · Correct':j===0?'Correct answer':'Your answer'}</b>`:''}${esc(q.options[j][0])}${g?`<span class="t28-explain">${esc(q.options[j][1])}</span>`:''}</span>
        </label>`).join('')}</fieldset>
        ${g?`<div class="t28-sources"><strong>Review the evidence</strong><div>${q.refs.map(textRef).join('')}</div></div>`:''}
        <div class="t28-actions">${g?`<button type="button" class="primary" data-t28="next">${pos+1===run.items.length?'See results':'Next question'}</button>`:'<button type="submit" class="primary" disabled>Check answer</button>'}</div>
       </form>
      </section></div>`;
 }
 function results(r,run){
   const s=stat(r),t=run.topic,z=stat(r,t),n=run.items.length,all=run.right()===n,ready=book.ready(r);
   const target=book.next(r);
   const intro=run.practice?'Practice complete':s.complete?'Knowledge track complete':run.retry?all?'Retries complete':'Review missed decisions':z.complete?'Topic mastered':'Review missed decisions';
   let links='';
   if(!run.practice&&!all&&s.missed)links+=primary(path(r,'retry'),'Retry missed ('+s.missed+')');
   if(!s.complete&&target&&target!=='retry')links+=link(path(r,target),target==='final'?'Start final scenario':'Continue training',links?'outline':'primary');
   links+=link(path(r),'View topics',links?'outline':'primary')+link(root,'All tracks');
   return `${crumb(r,true)}
     <section class="t28-finish">${flag(run.retry?'Retry results':t.name)}
       <h1 tabindex="-1">${intro}</h1><p><strong>${run.right()} of ${n} correct</strong> in this round. ${run.practice?'Practice leaves your saved record unchanged.':s.complete?'You have mastered all 19 decisions, including the final mission. Practical sign-offs are still separate.':ready?'The final scenario is unlocked.':(15-s.done)+' topic decisions remain before the final scenario.'}</p>
       ${progress(s,r.title)}
       <div class="t28-row t28-btns">${links}</div>
       <h2>Track progress</h2>
       ${r.topics.map(u=>{const a=stat(r,u);return `<div class="t28-topic"><strong>${esc(u.name)}</strong><span>${u.id==='final'&&!ready?'Locked':a.done+' / '+a.total+' · '+summary(a)}</span></div>`}).join('')}
     </section>`;
 }
 function downloadCSV(){
    const url=URL.createObjectURL(new Blob(['\ufeff',book.csv()],{type:'text/csv;charset=utf-8'}));
    const a=document.createElement('a');
    a.href=url;a.download='ASTRO-USA_Training28_progress.csv';document.body.append(a);
    a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1500);
 }
 function show(){
   const [,id,slug]=location.hash.slice(1).split('/');
   const role=roles.find(r=>r.id===id);
   const run=role&&slug?book.round(role,slug):null;
   const host=document.createElement('div');
   host.className='sheet t28';
   main.replaceChildren(host);
   document.title='ASTRO-USA · '+(role?role.title+' training':'Mission training');
   function paint(content,target='h1'){
     host.innerHTML=content+footer();
     const h=host.querySelector(target);
     if(h)h.focus({preventScroll:true});
     if(target==='#t28result'){
       const rect=h.getBoundingClientRect();
       if(rect.top<35||rect.bottom>window.innerHeight*.54)h.scrollIntoView({block:'start'});
     }else window.scrollTo({left:0,top:0});
   }
   const refresh=()=>{
     if(!role)paint(home());
     else if(!run)paint(list(role,slug==='final'?'Complete all five topics to unlock this scenario.':slug==='retry'?'There are no missed decisions to retry.':''));
     else if(!run.active())paint(results(role,run));
     else paint(question(role,run),run.graded()?'#t28result':'#t28ask');
   };
   host.onchange=e=>{
     if(e.target.name==='decision'&&run&&!run.graded())host.querySelector('button[type=submit]').disabled=false;
   };
   host.onsubmit=e=>{
     e.preventDefault();
     if(!run||run.graded())return;
     const selected=host.querySelector('input[name="decision"]:checked');
     if(!selected)return;
     if(run.grade(Number(selected.value)))refresh();
     else show();
   };
   host.onclick=e=>{
     const a=e.target.closest('a[href]');
     if(a&&a.getAttribute('href')===location.hash){e.preventDefault();show();return}
     const act=e.target.closest('button[data-t28]')?.dataset.t28;
     if(act==='next'&&run?.advance())refresh();
     if(act==='csv')downloadCSV();
     if(act==='cancel'){
       const d=host.querySelector('.t28-reset');d.open=false;d.querySelector('summary').focus();
     }
     if(act==='reset'&&role){book.reset(role);paint(list(role,'This track has been reset.'))}
   };
   refresh();
 }
 return {show};
})();

