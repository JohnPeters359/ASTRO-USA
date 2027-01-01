'use strict';
// Exact CAD projections from the shared triangle renderer, no browser or network dependency.
const fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib');
const read=f=>fs.readFileSync('website/'+f+'.js','utf8');
const [MC,H]=vm.runInNewContext(['assembly','ground23','mc23'].map(read).join('\n')+'\n;[Control23,HabitatCAD]');
function uint(n){const b=Buffer.alloc(4);b.writeUInt32BE(n>>>0);return b}
function chunk(k,data=Buffer.alloc(0)){
 const block=Buffer.concat([Buffer.from(k),data]);
 return Buffer.concat([uint(data.length),block,uint(zlib.crc32(block))])
}
function project(key,w,h,cam,mode,background){
 const v=H.renderer()(MC.mesh(mode),cam,w,h).image;
 const pixels=Buffer.alloc(h*(w*3+1));
 for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i+=4){
   const u=y*(w*3+1)+1+x*3;
   for(let n=0;n<3;n++)pixels[u+n]=v[i+3]?v[i+n]:background[n];
 }
 const header=Buffer.concat([uint(w),uint(h),Buffer.from([8,2,0,0,0])]);
 const png=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),chunk('IDAT',zlib.deflateSync(pixels)),chunk('IEND')]);
 fs.writeFileSync('primary-habitat/materials/'+key+'.png',png)
}
project('Mission-Control-Cutaway',1440,1110,{target:[4,3,1.24],yaw:-.31,pitch:.87,scale:128},'cut',[227,238,242]);
project('Mission-Control-Interior',1440,825,{walk:true,target:[2.67,1.18,1.65],yaw:-.02,pitch:.115,scale:870},'walk',[181,209,225]);
