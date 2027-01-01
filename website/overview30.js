'use strict';
const Overview30=(()=>{
 function show(){
   main.innerHTML=`<div class="intro30">
    <section class="feature30">
     <div class="introcopy30"><div class="eyebrow30">Purdue SEARCH &nbsp; / &nbsp; ASTRO-USA</div>
       <h1>A habitat <br>for six</h1>
       <p>Explore a proposed Moon and Mars analog at Purdue. Follow a crew’s food, air, water and power through three farm wings and a shared central habitat.</p>
       <div class="cta30"><button class="primary" id="begin30">Start guided tour</button><a class="outline" href="#game">Walk the site <span aria-hidden="true">↗</span></a></div>
     </div>
     <figure class="drawing30">
       <div class="fighead30"><span>ZR7 &nbsp;/&nbsp; M23</span><span>Single deck</span></div>
       <canvas id="diagram30" aria-label="Three wings of 22 farm bays connect to the central habitat. The rover and EVA lock occupy the fourth side."></canvas>
       <figcaption><div><button id="turn30" aria-label="Rotate habitat 90 degrees">↻ Rotate</button><button id="deck30" aria-pressed="false">Cutaway</button></div><a href="#habitat">Open 3D model ↗</a></figcaption>
     </figure>
    </section>
    <section class="key30" aria-label="Habitat figures">${[['16','Central rooms','mission/layout'],['3 × 22','Farm bays','habitat/food/campus'],['4','Connector tunnels','habitat/assembly/rover'],['90 days','Longest crew study','habitat/sim']].map(([n,l,path])=>`<a href="#${path}"><b>${n}</b><span>${l}</span></a>`).join('')}</section>
    <section class="location30"><div><h2>The proposed Zucrow site</h2><p>This is the plot we hope to secure and build on. The location is hypothetical, unconfirmed and unsecured. The model uses an unsurveyed boundary.</p></div><a class="outline" href="#site">View site plan ↗</a></section>
    <section class="directory30"><h2>Explore the project</h2><div>${[['mission','Mission design','Crew demand, expansion and launch packaging'],['systems','Life support','Trace each resource between systems'],['habitat/structure','Engineering','Shell loads, airflow and solar power'],['control','Mission Control','Simulated instruments and cameras'],['costs','Budgets','Purchases, labor and operating costs'],['training','Training','Crew, ground and student exercises'],['library','Documents','CAD assemblies, reports and data'],['plan','Work plan','Design reviews and team actions']].map(([p,n,t])=>`<a href="#${p}"><b>${n} ↗</b><span>${t}</span></a>`).join('')}</div></section>
    <footer>ASTRO-USA &nbsp; / &nbsp; Analog Simulation Training and Research Outpost Utilizing Self-sustaining Architecture</footer>
   </div>`;
   el('begin30').onclick=Tour30.start;
   const canvas=el('diagram30'), render=HabitatCAD.renderer();
   let mesh,cut=false,yaw=.59,frame;
   function paint(){
     const ratio=Math.min(2,window.devicePixelRatio||1);
     const w=canvas.width=Math.round(canvas.clientWidth*ratio),h=canvas.height=Math.round(canvas.clientHeight*ratio);
     if(!w||!h)return;
     mesh??=ZR7.multi(false,'all','',false,false,cut);
     const pitch=.93,u=Math.cos(yaw),t=Math.sin(yaw),a=Math.cos(pitch),b=Math.sin(pitch);
     let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity;
     const v=mesh.v;
     for(let i=0;i<v.length;i+=3){
       const r=u*v[i]+t*v[i+1],k=(-t*v[i]+u*v[i+1])*b+a*v[i+2];
       x0=Math.min(x0,r);y0=Math.min(y0,k);x1=Math.max(x1,r);y1=Math.max(y1,k);
     }
     const cx=(x1+x0)/2,cy=(y1+y0)/2/b;
     const pic=render(mesh,{walk:false,target:[u*cx-t*cy,t*cx+u*cy,0],yaw,pitch,scale:Math.min(w*.94/(x1-x0),h*.96/(y1-y0))},w,h);
     canvas.getContext('2d').putImageData(new ImageData(pic.image,w,h),0,0);
   }
   function enqueue(){cancelAnimationFrame(frame);frame=requestAnimationFrame(paint)}
   el('turn30').onclick=()=>{yaw+=Math.PI/2;enqueue()};
   el('deck30').onclick=()=>{cut=!cut;mesh=null;el('deck30').setAttribute('aria-pressed',String(cut));enqueue()};
   const ro=new ResizeObserver(enqueue);ro.observe(canvas);enqueue();
   clean=()=>{ro.disconnect();cancelAnimationFrame(frame);mesh=null};
 }
 return {show};
})();
