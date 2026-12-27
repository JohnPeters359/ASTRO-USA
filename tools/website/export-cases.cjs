const fs=require('node:fs'),vm=require('node:vm');
const F=vm.runInNewContext(fs.readFileSync('website/simulation.js','utf8')+'; Field');
const out=(name,rows)=>fs.writeFileSync('primary-habitat/mission/'+name+'.csv','\ufeff'+rows.map(r=>r.map(v=>typeof v==='number'?+v.toFixed(6):'"'+v.replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n');
const rows=[['Case','Area m2','Crop m2','Daily lights kWh','Module decks','Rack tiers','Permitted wall bays','Allow wet stack','Roof fraction','Reserve m2','Core','Food','Myco','Ground cylinders','Floor projection with hub and lock m2','Wall crop m2','Installed crop m2','PV kWp','Roof panels m2','Ground PV m2','Additional land m2','Primary deficit m2','Percent of PV capacity','Required m2']];
for(const [name,scenario] of [['One acre',{}],['Measured rectangle',{site:1977.64}],['Grass trace',{site:F.gross}],['Single level and tier',{decks:1,tiers:1}],['Single level',{decks:1}],['Wet stacking and 4 tiers',{wet:true,tiers:4}],['Half roof test',{roof:50}],['No wall bays',{bays:0}],['Partial',{case:0}],['Partial and half roof',{case:0,roof:50}]]){
 const a=F.estimate(scenario),s=a.s;
 rows.push([name,s.site,a.canopy,a.lights,s.decks,s.tiers,s.bays,String(s.wet),s.roof/100,s.reserve,a.core,a.farm,1,a.ground,a.footprint,a.wall,a.capacity,a.gen,a.roofArea,a.need,a.short,a.buildingGap,a.covered,a.area]);
}
out('Site_scenarios',rows);
out('Boundary_points',[['Vertex','Viewport x px','Viewport y px','Scale m per px','Origin'],...F.plots.map(([x,y],i)=>[i+1,x,y,80/187,'Upper left of 1363 x 936 map capture. Close last to first.'])]);
out('Crew_totals',[['Days','Crew-days','Planning kcal','3 + 3 kcal','O2 kg','CO2 kg','Hydration L','Hygiene L','Continuous two-seat hours'],...[14,30,90].map(d=>[d,...F.demand(d)])]);
