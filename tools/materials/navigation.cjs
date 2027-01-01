'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync('website/'+f+'.js','utf8');
const [c,g,H]=vm.runInNewContext(['assembly','ground23','mc23'].map(read).join('\n')+'\n;[Control23,GROUND23,HabitatCAD]');
assert.equal(g.boxes.length,130);assert.equal(g.parts.length,131);
assert.equal(c.entries.length,3);
g.boxes.forEach(([n,k,x,y,z,w,d,h],i)=>{
 const [u,v]=c.world(x+w/2,y+d/2);
 const box=g.parts[i];
 assert.equal(box[0],k);assert.match(g.colors[k],/^[0-9a-f]{6}$/i);
 [u,v,z+h/2,w,d,h].forEach((q,j)=>assert(Math.abs(q-box[j+1])<1e-6,n));
});
const todo=[[33,-34]],seen=new Set(['33,-34']);
for(const [a,b]of todo){
 for(const [x,y] of [[a,b+1],[a,b-1],[a-1,b],[a+1,b]]){
   const key=x+','+y;if(seen.has(key)||!c.allowed(x/20,y/20))continue;
   todo.push([x,y]);seen.add(key);
 }
}
const draw=H.renderer();
for(const [k,[x,y,yaw,pitch]] of Object.entries(c.stops)){
 assert(c.allowed(x,y)&&seen.has(Math.round(x*20)+','+Math.round(y*20)),k+' unreachable');
 const pic=draw(c.mesh('walk'),{walk:true,target:[x,y,1.65],yaw,pitch,scale:340},520,360);
 const parts=new Set();
 for(let j=0;j<360;j+=5)for(let i=0;i<520;i+=5)parts.add(pic.hit(i,j));
 console.log(k,parts.size,pic.hit(260,180));assert(parts.size>=4);
}
for(const point of [[.8,0],[2,3.65],[7.9,2.3],[5.35,3],[4.7,.7]])assert(!c.allowed(...point));
for(const [x,y] of [[1.65,0],[5.35,1.31],[5.35,4.58]])assert(c.allowed(x,y));
for(const k of ['cut','plan','outside'])assert(c.mesh(k).v.length>1000);
console.log('All stops reachable from south apron at 50 mm resolution. Nodes',seen.size);
