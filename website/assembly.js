'use strict';
// Perspective and orthographic rendering for the issued catalogs.
const HabitatCAD=(()=>{
 const boxFaces=[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7];
 const signs=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];
 const outer=new Set('skin rib hub cap jacket neck sleeve join riser bulkhead'.split(' '));
 const mix=(v,f)=>0xff000000|Math.min(255,(v&255)*f)<<16|Math.min(255,((v>>8)&255)*f)<<8|Math.min(255,(v>>16)*f);
 function geometry(key,{catalog=null,mode='orbit',level=0,focus='',lv=1,cut=false,stroke=1,lunar=false,cover=0,material='Earth'}={}){
  const site=key==='ZC01',walk=mode==='walk',solo=mode==='detail',v=[],idx=[],sh=[],ids=[],labels=[''];
  const rows=catalog.scene;
  for(const [id,g,x,y,Z,yaw,f,roll] of rows){
   const landscape=g.startsWith('Z-'),tray=g.startsWith('TRAY'),slide=g.startsWith('SLIDE');
   const tag=tray?id.split('-').slice(0,3).join('-'):id;
   if(solo&&focus!==tag||walk&&f!==lv||!walk&&!solo&&level&&level!==f)continue;
   if(walk&&['SUPPORT','STACK','BASE','APRON','SHORT','TUNNEL','EXIT'].includes(g))continue;
   if(solo&&stroke<1&&tray)continue;
   const n=labels.push(site&&!landscape?'H':tag)-1,lib=catalog;
   const z=Z+(mode==='split'&&f===2?6.5:0);
   for(const [m,a,b,c,w,d,h] of lib.parts[g]){
    if(solo&&slide&&stroke<1&&!['jacket','sleeve','join','trim'].includes(m))continue;
    if(cut&&!walk&&(outer.has(m)||g==='RFLEX'&&m==='rack'||['duct','light','door'].includes(m)||slide&&m==='trim'))continue;
    if(walk&&m==='door'&&(catalog||g==='R'||g==='RFLEX'||g==='AL'&&b<2.5||g==='HUB'&&Math.abs(b)>1))continue;
    const delta=solo&&slide&&m==='sleeve'?(1-stroke)*(g==='SLIDE720'?3.4:.95):0;
    const at=v.length,tri=h===undefined?b:boxFaces;
    function vertex(i,j,k){
      if(roll)[j,k]=[-k,j];i-=delta;
      if(yaw===180){i=-i;j=-j}
      if(yaw===-90||yaw===270)[i,j]=[j,-i];
      if(yaw===90||yaw===-270)[i,j]=[-j,i];
      v.push(i+x,j+y,k+z);
    }
    if(h===undefined){for(let i=0;i<a.length;i+=3)vertex(a[i],a[i+1],a[i+2])}
    else for(const [i,j,k]of signs)vertex(a+i*w/2,b+j*d/2,c+k*h/2);
    let rgb=parseInt(lib.colors[m],16);
    if(!walk&&!site&&!solo&&focus===tag&&['skin','jacket','hub','sleeve','cap'].includes(m))rgb=0xffbd4b;
    if(!walk&&m==='rib')rgb=tag.startsWith('F-')?0x318b79:tag.startsWith('U')?0x7b79b7:0x497696;
    if(g==='R'&&!walk&&key==='ZC01'&&Object.hasOwn(quarters9,tag)){
       if(m==='skin'&&(site||focus!==tag))rgb=0x9bd7dc;
       if(['rib','band'].includes(m))rgb=0x247785;
    }
    if(tag==='ECL-01'&&!walk&&m==='rib')rgb=0xd69443;
    if(catalog&&!walk){
       if(g.length===2&&g[0]==='R'&&m==='skin')rgb=({RW:0xaddfce,RE:0xaccfe8,RS:0xf0cf92,RC:0xc3ccd6})[g];
       if(g.length===2&&g[0]==='R'&&m==='rib')rgb=parseInt(catalog.colors['rim'+g[1]],16);
       if(m==='jacket'||m==='sleeve')rgb=id.startsWith('TN-')?0xe2a651:0xa6b7c7;
       if((g==='AL'||g==='TUNNEL')&&m==='skin')rgb=0xe69a78;
       if(focus===tag&&!solo&&['skin','jacket','cap','hub'].includes(m))rgb=0xffb83c;
    }
    if(g==='RFLEX'&&!walk){
       if(m==='skin'&&(site||focus!==tag))rgb=0xd6cced;
       if(['rib','rack'].includes(m))rgb=0x7c5daa;
    }
    for(let i=0;i<tri.length;i+=3){
      const l=3*tri[i]+at,o=3*tri[i+1]+at,p=3*tri[i+2]+at;
      const ax=v[o]-v[l],ay=v[o+1]-v[l+1],az=v[o+2]-v[l+2],bx=v[p]-v[l],by=v[p+1]-v[l+1],bz=v[p+2]-v[l+2];
      const nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx,len=Math.sqrt(nx*nx+ny*ny+nz*nz);
      if(len<1e-10)continue;
      let brightness=walk?.85+.16*(nz-.45*nx-.3*ny)/len:.67+.38*(.83*nz-.37*nx-.4*ny)/len;
      if(m==='light'||m==='display')brightness=1.09;
      idx.push(l,o,p);sh.push(mix(rgb,brightness));ids.push(n);
    }
   }
  }
  return {v:new Float32Array(v),idx:new Uint32Array(idx),sh:new Uint32Array(sh),ids:new Uint16Array(ids),labels};
 }
 function renderer(){
  let depth,pick,image,buf,proj,W,H,X,Y,scale;
  const near=.045;
  function fill(a,b,c,d,e,f,g,h,i,col,id){
   if((a<0&&d<0&&g<0)||(b<0&&e<0&&h<0)||(a>=W&&d>=W&&g>=W)||(b>=H&&e>=H&&h>=H))return;
   const x0=Math.max(0,Math.ceil(Math.min(a,d,g))),x1=Math.min(W-1,Math.floor(Math.max(a,d,g)));
   const y0=Math.max(0,Math.ceil(Math.min(b,e,h))),y1=Math.min(H-1,Math.floor(Math.max(b,e,h)));
   if(x1<x0||y1<y0)return;
   const det=(d-a)*(h-b)-(g-a)*(e-b);
   if(Math.abs(det)<.00001)return;
   const ux=(h-b)/det,uy=(a-g)/det,vx=(b-e)/det,vy=(d-a)/det;
   for(let y=y0;y<=y1;y++){
     let u=ux*(x0-a)+uy*(y-b),v=vx*(x0-a)+vy*(y-b);
     for(let x=x0,t=y*W+x0;x<=x1;x++,t++,u+=ux,v+=vx)if(u>=-.000001&&v>=-.000001&&u+v<=1.000001){
        const z=c+u*(f-c)+v*(i-c);
        if(z>depth[t]){depth[t]=z;buf[t]=col;pick[t]=id}
     }
   }
  }
  function clip(a,b,c,r,n){
    const p=proj,t=[a,b,c],poly=[];
    for(let j=0;j<3;j++){
      const u=t[j],v=t[(j+1)%3],l=p[u+2],z=p[v+2];
      if(l>=near)poly.push([X+p[u]*scale/l,Y+p[u+1]*scale/l,1/l]);
      if((l>=near)!==(z>=near)){
         const f=(near-l)/(z-l);
         poly.push([X+(p[u]+f*(p[v]-p[u]))*scale/near,Y+(p[u+1]+f*(p[v+1]-p[u+1]))*scale/near,1/near]);
      }
    }
    for(let j=1;j<poly.length-1;j++)fill(...poly[0],...poly[j],...poly[j+1],r,n);
  }
  return (scene,cam,w,h)=>{
    if(W!==w||H!==h){
      W=w;H=h;X=w/2;Y=h/2;image=new Uint8ClampedArray(w*h*4);buf=new Uint32Array(image.buffer);
      pick=new Uint16Array(w*h);depth=new Float32Array(w*h);
    }
    buf.fill(0);depth.fill(-1e7);pick.fill(0);
    const {v,idx,sh,ids}=scene,[cx,cy,cz]=cam.target;
    scale=cam.scale;
    const t=Math.sin(cam.yaw),u=Math.cos(cam.yaw),a=Math.cos(cam.pitch),b=Math.sin(cam.pitch),eye=cam.walk;
    if(!proj||proj.length<v.length)proj=new Float32Array(v.length);
    const p=proj;
    for(let j=0;j<v.length;j+=3){
       const x=v[j]-cx,y=v[j+1]-cy,z=v[j+2]-cz,r=x*u+y*t,f=y*u-x*t,k=-f*b-z*a,q=f*a-z*b;
       p[j]=eye?r:X+r*scale;p[j+1]=eye?k:Y+k*scale;p[j+2]=eye?q:-q;
    }
    for(let i=0,j=0;i<sh.length;i++,j+=3){
       const l=idx[j],m=idx[j+1],n=idx[j+2],d=p[l+2],e=p[m+2],f=p[n+2];
       if(!eye)fill(p[l],p[l+1],d,p[m],p[m+1],e,p[n],p[n+1],f,sh[i],ids[i]);
       else if(d>=near&&e>=near&&f>=near){
          if(d>(cam.far||48)&&e>(cam.far||48)&&f>(cam.far||48))continue;
          fill(X+p[l]*scale/d,Y+p[l+1]*scale/d,1/d,X+p[m]*scale/e,Y+p[m+1]*scale/e,1/e,X+p[n]*scale/f,Y+p[n+1]*scale/f,1/f,sh[i],ids[i]);
       }else if(d>=near||e>=near||f>=near)clip(l,m,n,sh[i],ids[i]);
    }
    if(!cam.fast){
      const r=Math.max(2,Math.round(W*.005)),dir=[-1,1,-W,W],shad=[-r,r,-r*W,r*W,-r*(W+1),r*(W+1),r*(W-1),r*(1-W)];
      for(let i=W;i<buf.length-W;i++)if(pick[i]){
         const z=depth[i],eps=eye?Math.max(.0004,z*z*.075):Math.max(.04,2.1/scale);
         let f=1;
         for(let j=0;j<4;j++)if(depth[i+dir[j]]<z-eps){f=.80;break}
         for(let j=0;j<8;j++)if(depth[i+shad[j]]>z+eps*r*.5)f-=.04;
         if(f<1){const c=buf[i];buf[i]=0xff000000|((c&255)*f)|(((c>>8&255)*f)<<8)|(((c>>16&255)*f)<<16)}
      }
    }
    return {image,depth:cam.game?depth:undefined,hit:(x,y)=>scene.labels[pick[Math.floor(y)*W+Math.floor(x)]],
        xy:(x,y,z=0)=>[X+scale*((x-cx)*u+(y-cy)*t),Y-scale*(((y-cy)*u-(x-cx)*t)*b+(z-cz)*a)]};
  };
 }
 return {geometry,renderer};
})();
const quarters9={"U-A3":[1,2],"U-A4":[3,4],"CQ-03":[5,6]};
