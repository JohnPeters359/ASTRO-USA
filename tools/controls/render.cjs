'use strict';
// Orthographic CAD location plates for the outside camera simulator and the review sheets.
const fs=require('node:fs'),vm=require('node:vm'),zlib=require('node:zlib');
const src=['assembly-data','zucrow-crew','zucrow-site','assembly','controls-data','mockup-data','mockup'].map(k=>fs.readFileSync('website/'+k+'.js','utf8')).join('\n');
const [e,z,d,lab]=vm.runInNewContext(src+'\n[HabitatCAD,ZUCROW_ONE,INSTRUMENTS,FitLab]',{Math});
function word(x){const b=Buffer.alloc(4);b.writeUInt32BE(x>>>0);return b}
function chunk(k,data=Buffer.alloc(0)){
 const src=Buffer.concat([Buffer.from(k),data]);
 let crc=-1;
 for(const c of src){crc^=c;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}
 return Buffer.concat([word(data.length),src,word(crc^-1)]);
}
const render=e.renderer();
function save(path,scene,cam,w=820,h=450){
 const im=render(scene,cam,w,h),ct=Buffer.from(im.image);
 const raw=Buffer.alloc(h*(w*4+1));
 for(let i=0;i<h;i++)ct.copy(raw,1+i*(4*w+1),i*w*4,(i+1)*w*4);
 fs.writeFileSync(path,Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([word(w),word(h),Buffer.from([8,6,0,0,0])])),chunk('IDAT',zlib.deflateSync(raw)),chunk('IEND')]));
}
const folder=process.argv[2]||'../cad9';
fs.mkdirSync(folder,{recursive:true});fs.mkdirSync('website/stations',{recursive:true});
const location=e.geometry('ZC01');
for(const [id,station]of d.cameras.slice(6)){
 const t=d.tags.find(r=>r[0]===id);
 const span={AL:26,Y:132,RV:215,PV1:243,PV2:243}[station]||17;
 const target=t.slice(3,6);target[2]=station[0]==='X'?2:1;
 if(station==='AL')target[0]+=2;
 if(station==='RV')target[0]=-14;
 const yaw=station.startsWith('X')?(target[0]<0?-1.12:1.12):station==='AL'?-.68:station==='PV2'?.46:-.45;
 save('website/stations/'+id+'.png',location,{target,scale:820/span,yaw,pitch:station==='AL'?.51:.69});
}
const m=lab.mesh('BAY',{angle:90,cut:true});
save(folder+'/pair.png',m,{target:[0,0,850],scale:.113,pitch:.86,yaw:-.46},1520,864);
save(folder+'/ZR1.png',e.geometry('ZR1'),{target:[2,0,2.5],scale:11.3,yaw:.96,pitch:.77},1350,880);

save(folder+'/flex.png',e.geometry('ZR1',{mode:'detail',focus:'FX-02',cut:true}),{target:[24.75,23,2.8],scale:81,yaw:-.93,pitch:.58},1000,740);
