from pathlib import Path
from collections import Counter,defaultdict
import csv,json,math,io,zipfile
P=Path('primary-habitat');D=P/'materials';D.mkdir(exist_ok=True)
def rows(k):
    with (P/(k+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def data(k):return json.loads(Path('website/'+k+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def enc(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def js(k,name,obj):Path('website/'+k+'.js').write_text('const '+name+'='+enc(obj)+';\n')
def out(file,header,values):
    with (D/(file+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);h=header.split(',');w.writerow(h)
        for r in values:assert len(r)==len(h),(h,r);w.writerow(r)
def add(z,k,b):z.writestr(zipfile.ZipInfo(k,(2026,12,31,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
"""M23 design quantities. Run at project root. No currency or procurement release."""
R=data('radial12');fit=data('fit23');old=data('cad12');building=data('ground23')
def val(x):return round(float(x),6)
def idx(k,key):return {q[key]:q for q in rows(k)}
def total(rr,col):return sum(float(v[col])for v in rr)
def lockdoors():
    doors=[q for q in rows('solar/EVA-interfaces') if q['Element'] in {'South boundary','Inner divider','Rover port','East EVA port'}]
    assert len(doors)==4
    return doors
def material():
    book=[];room=[];stations=[];termcheck=[];use=idx('water/Full-bays','Bay')
    routes=idx('operations/Room-egress','Room')
    ports=idx('materials/Portal-cameras','Station')
    optical={k:[float(q[i])for i in ('X m','Y m','Z m','Yaw deg')]for k,q in ports.items()}
    roles={'U-A6':'Crew terminal, quiet study and supplies','C-A6':'Air train B, power and controls','ECL-01':'Air train A and independent removal','C-A4':'Reject storage and wastewater collection','WT-01':'Condensate recovery and isolation','PW-01':'Clean water, reserves and generator feed','M-B8':'Culinary mushroom research','PK-01':'Harvest inspection and packing'}
    subjects={'White flour':'Wheat for milling','Dry soybeans':'Soybeans for drying','White rice':'Rice for milling'}
    terminals=rows('flow/Terminals')
    for b in R['bays']:
        k=b['tag'];g=b['part'];u=use.get(k,{});n=roles.get(k,subjects.get(b['name'],b['name']))
        cg=next(t[1]for t in fit['scene'] if t[0]==k and t[1] in ('FIT-'+k,'FIT-'+g,g))
        x,y=b['mid'];a=math.radians(b['yaw']);co=round(math.cos(a));si=round(math.sin(a))
        v0=old['parts'][g];v1=fit['parts'].get(cg,v0)+(fit['parts']['CAM23']if k in ports else [])
        vol=lambda v:sum(w*d*h for _,i,j,z,w,d,h in v)
        for t in terminals:
            if t['Room']!=k:continue
            for edge in ('Supply','Return'):
                X,Y,Z=[float(t[edge+' '+h])for h in 'XYZ'];i=(X-x)*co+(Y-y)*si;j=(Y-y)*co-(X-x)*si
                hit=[m for m,p,q,z,w,d,h in v1 if abs(i-p)<w/2+float(t['Width m'])/2 and abs(j-q)<=d/2+.001 and abs(Z-2.75-z)<h/2+float(t['Height m'])/2]
                termcheck.append([k,t['Train'],t['Circuit'],edge,X,Y,Z,'Review' if hit else 'Clear plane',','.join(sorted(set(hit)))])
        room.append([k,n,x,y,b['yaw'],cg,26.112,val(vol(v1)),val(vol(v1)-vol(v0)),u.get('Active trays',''),u.get('Other trays',''),routes[k]['Base m'],routes[k]['Blocked m'],ports.get(k,{}).get('ID','')])
    for t in terminals:
        if t['Room']not in routes:
            for edge in ('Supply','Return'):
                termcheck.append([t['Room'],t['Train'],t['Circuit'],edge,*[t[edge+' '+h]for h in 'XYZ'],'Outside room check',t['Box check']])
    assert len(termcheck)==len(terminals)*2
    out('Room-index','Room,Use,X m,Y m,Yaw deg,Fit group,Nominal rectangle m2,Furniture boxes m3,Change vs P11 m3,Active trays,Idle trays,Local path m,Blocked m,Header camera',room)
    out('Terminal-check','Room,Train,Circuit,Face,X m,Y m,Z m,M23 fit plane,Intersecting materials',termcheck)
    lines='materials/M23-placements';site='solar/ZC01-P05-use';reg='operations/Watch-register';control='materials/Control-building';br='reinforce/Brush-tables';svc='materials/Service-bays'
    cat='Structure';drawing='ZR7 M23 / P11'
    def line(key,item,at,q,unit,src,spec,kind='Counted',cfg='All',sp=0,rev=None):
        assert (P/(src+'.csv')).is_file(),src
        assert key not in [v[0]for v in book],key
        if q is None:kind='Open'
        book.append([key,cat,item,at,val(q)if q!=None else '',unit,sp if q!=None else '',val(float(q)+sp)if q!=None else '',kind,cfg,rev or drawing,src,spec])
    def gap(key,item,at,src,spec,cfg='All'):line(key,item,at,None,'TBD',src,spec,cfg=cfg)
    for b in rows('reinforce/P11-masses'):
        n=b['Part'];ct=int(b['Count']);u=n[:2].upper()
        line('SH-'+u,n+' barrel',n,ct,'shells','reinforce/P11-masses',f"80 mm wall, {b['Inside m']} m inner radius. Separate hoops and closures below.")
        line('RG-'+u,'Full reinforcement hoops',n,ct*int(b['Full rings']),'rings','reinforce/P11-rings','40 mm radial build. Width and station per ring schedule.')
    line('RG-PC','Interrupted courses','Hub, lock',sum(int(v['Instances']) for v in rows('reinforce/P11-rings')if v['Type']=='Port course'),'courses','reinforce/P11-rings','Interrupted at openings. Include local reinforcement review.')
    closures=rows('reinforce/P11-closures')
    for c in ['Divider','End']:
        group=[b for b in closures if (b['Closure'].lower().startswith('div'))==(c=='Divider')]
        line('PL-'+c[0],c+' plates','Barrel ends' if c=='End'else'AL',total(group,'Count'),'plates','reinforce/P11-closures','170 mm with scheduled cutouts. Check attachments and penetrations.')
    mass=total(rows('reinforce/P11-masses'),'Total all kg')+sum(float(b['Count'])*float(b['P11 kg'])for b in closures)
    line('MASS','Barrels, rings and plates','84 barrels',mass,'kg','reinforce/P11-closures','Add P11 mass schedule to count × each closure. Excludes passages, supports and fit-out.','Reference')
    tube='solar/P09-passages';p=rows(tube);groups=Counter(q['Group']for q in rows(lines))
    line('GAL','Passage spools','All wings and core',len(p),'spools',tube,f"{total(p,'Length m'):.2f} m centerline total. Fit {int(total(p,'Ports'))} scheduled openings. Recheck local wall and weld details.")
    for q in rows('solar/P09-crossings'):
        line(q['ID'],'Telescoping connection',q['ID'],q['Clear span m'],'m','solar/P09-crossings','Clear length only. Slide groups below describe these same spans.','Reference')
    for k,n in sorted(groups.items()):
        if k.startswith('SLIDE'):line(k,'Sliding section',k,n,'sets',lines,'Verify overlap, flexible connections, locks and seals across stroke.')
    line('PA','Room support pads','82 rooms',4*groups['SUPPORT'],'pads',lines,'Four per room. Other foundations excluded. Confirm reactions.','Allowance')
    line('DECK','Nominal deck rectangle','82 rooms',sum(t[6]for t in room),'m²','materials/Room-index','3.20 × 8.16 m per room before edge clipping and equipment. Excludes corridors and hub.','Reference')
    line('HA','Room end hatches','Gallery',len(rows('solar/P09-hatches')),'sets','solar/P09-hatches','Two per room including jamb, actuator, interlock and seal.')
    line('HH','Hub interfaces','Hub',4,'sets',lines,'Two end and two side openings. Define closures and isolation hardware.','Allowance')
    line('HX','Exit thresholds','Perimeter',groups['EXIT'],'sets','solar/P09-exits','Perimeter only. Neither the rover nor the EVA port counts as a second exit.')
    line('HE','EVA ramp and landing','AL east',1,'assembly','solar/EVA-interfaces','Three runs to grade in M23. Confirm supports, guarding and link to track.')
    for i,(item,spec) in enumerate([('Spool fittings, joints and seals','Flanges, seals, restraints, insulation, weld prep, inspection and maintenance stock.'),('Egress to grade','14 discharges unresolved. Resolve both south conflicts, accessible grades and responder reach.'),('Foundations and floor','Check soil data, bearing at nodes and locks, anchorage, removable flooring, edges and drains.'),('Environmental protection','Confirm coatings, vapor barrier, insulation, water stops, cladding and cyclic durability.')]):gap('SH-X'+str(i+1),item,'ZR7',lines,spec)
    cat='Farms';drawing='ZR7 M23 / W12'
    farm='water/Full-bays';rack='water/Full-racks';part='water/Full-partial-cost';allow=rows(part)
    for k in 'WES':
        group=[r for r in use.values()if r['Bay'][2]==k]
        for t in (2,3):
            num=sum(10 for r in group if int(r['Tiers'])==t)
            line('RK-'+k+str(t),str(t)+'-tier rack frames','F-'+k,num,'frames',rack,'10 frames per room. Use the profile estimate as a fabrication cross-check.')
        a=int(total(group,'Active trays'));idle=int(total(group,'Other trays'))
        line('TR-'+k,'Crop trays','F-'+k,a+idle,'positions',farm,f'{a} active and {idle} idle, each 0.792 m². Idle positions stay installed.')
        line('LT-'+k,'LED planes','F-'+k,a+idle,'planes',farm,f"{total(group,'LED on kW'):.3f} kW active connected basis. Verify driver selection, dimming and duty.")
    for i,(name,u)in enumerate([('Frame stock','m'),('Profile cuts','cuts'),('Pump with 5% stock','each'),('160 W lamp equivalents','equiv.'),('Assembly preparation','h'),('Qualified review','h')]):
        v=float(allow[i]['Quantity'])*(.0254 if i==0 else 1)
        line('FP-'+str(i+1),name,'66 farm rooms',660 if i==2 else v,u,part,['Converted from inches. Included with frames.','Included with frames.','One working pump per rack, stock stored dry.','Early comparison. Do not add to LED planes.','Compare labor in Stage 24.','Separate specialist allowance.'][i],'Allowance'if i==2 else 'Reference',sp=33 if i==2 else 0)
    for i,n in enumerate(['Catch basin and drain','Rack restraint','Isolation and feed kit']):
        line('FK-'+str(i+1),n,'F-W / E / S',660,'sets',rack,'One per rack. Include branch monitoring. Check access, spill retention and compatible fittings.','Allowance')
    gap('F-X','Seed, substrate, nutrient and sanitation supplies','66 rooms',farm,'Obtain crop-specific inputs, shelf life and replacement schedules. No yield credit from research.')
    cat='Air and reserves';drawing='ZR7 M23 / A14 + F20'
    eq='air/Equipment';units=rows(eq);res='flow/Reserve'
    for j,r in enumerate(units):
        if r['Item'].startswith('Local')or r['ID'].startswith('R-'):continue
        line('AIR-'+str(j+1).zfill(2),r['Item'],r['ID'],r['Count'],'units',eq,r['Capacity per item']+' '+r['Unit']+' each. '+r['Basis or gap'].replace(';',','))
    for k in 'WES':
        q=[v for v in units if v['ID'].startswith('F-'+k)]
        line('DR-'+k,'Local drying sets','F-'+k,total(q,'Count'),'units',eq,f"A and B per room, {max(float(e['Capacity per item'])for e in q):.3f} kg/h largest individual basis. Confirm heat rejection.")
    line('SEAL','Sealed ventilation loops','Tunnels, AL, dock',total([r for r in units if r['Item']=='Local sealed loop'],'Count'),'units',eq,'One A and one B at each of seven locations.')
    routes14=defaultdict(float)
    for q in rows('air/Duct-segments'):routes14[q['Pair ID each mm']]+=2*float(q['Length m'])
    for k,n in sorted(routes14.items()):line('DUCT-'+k,'Supply and return ducts','All loops',n,'m','air/Duct-segments',k+' mm inside diameter, two ducts per segment. Fittings and insulation separate.','Allowance')
    line('VENT','Supply / return pairs','82 rooms and 8 links / nodes',len(terminals),'pairs','flow/Terminals','Equivalent internal planes. Check M23 interference register before routing.','Allowance')
    line('RIS','Earth riser points','Site',len(rows('air/Earth-risers')),'locations','air/Earth-risers','Include soil vent. Verify separation, filter and weather protection.')
    cases=[r for r in rows(res)if r['Case']=='Zucrow air' and r['Scope']=='Whole']
    base=next(d for d in cases if d['Leak pct per day']=='0.01')
    for i,(s,n,u)in enumerate([('72h O2 usable kg','Independent oxygen','kg'),('72h N2 usable kg','Independent nitrogen','kg'),('72h CO2 capacity kg','CO₂ removal capacity','kg'),('72h alternative generator feed L','Alternative generator feed','L')]):
        line('RS-'+str(i+1),n,'Whole habitat',base[s],u,res,'72 h, 0.01% daily leak, one daily cycle at 95% recovery. Usable quantity. Validate delivery and protected storage.','Allowance'if i<3 else 'Reference')
    for i,n in enumerate(['Air fittings, filters, isolation and controls','Independent gas storage and distribution','Heat rejection, cooling loops and condensate traps','Fire separation, detection and protection']):
        gap('AX-'+str(i+1),n,'All zones',eq,'Size for actual duty and common failures. Verify routing, protection, safety review and service access.')
    cat='Water and waste';drawing='ZR7 M23 / W12 + W13'
    w='water/Service-runs';tk='water/Water-storage';col='waste/Collection';pipe=rows(w)
    for r in rows(tk):
        tank=r['Tank']!='MED'
        line(r['Tank'],r['Service'],r['Location'],1 if tank else 5,'tank' if tank else 'L',tk,r['Proposed working L']+' L working quantity. Provide isolation, hold and independent sampling.')
    for t in pipe:
        line('P-'+t['Run'],t['Use'],t['Run']+' · '+t['From']+' to '+t['To'],t['Length with 15 percent m'],'m',w,'Includes two risers and 15% routing allowance. Verify fitting count, line class and penetration.','Allowance')
    xy=[[2.75,-23],[2.75,-16.75],[-2.75,-16.75],[-2.75,-10.5]]
    assert all(a+b in R['links'] or b+a in R['links']for a,b in zip(xy,xy[1:]))
    feed=(sum(math.dist(a,b)for a,b in zip(xy,xy[1:]))+3.4616)*1.15
    out('Feed-B','Run,From,To,XY m,Plan m,Risers m,Length m,Status',[['OG-B','PW-01','C-A6',enc(xy),18,3.4616,val(feed),'Proposed branch only. Source separation unresolved.']])
    line('P-OG-B','Second generator feed','PW-01 to C-A6',feed,'m','materials/Feed-B','18 m route plus risers and 15%. Shares PW-01 until physically separated. No independence credit.','Allowance')
    line('P-GB','Feed B monitoring and isolation','OG-B',1,'kit','materials/Feed-B','Two isolation points plus flow, leak and quality interlock. Proposed outside the issued 3,987 tags.','Allowance')
    gap('P-BX','Independent feed B storage and supply','C-A6','materials/Feed-B','Size and locate a separate qualified feed, physical route, drain and power path before counting redundancy.')
    for r in rows(col):line('W-'+r['ID'],r['Stream'],r['At'],r['Independent sets'],'sets',col,'Each holds '+r['Usable each']+' '+r['Unit']+'. '+r['Limit'].replace(';',','))
    line('W-RT','Sealed transfers','Rooms to collection',sum(r['Type']=='Contained transfer' for r in rows('waste/Transfer-routes')),'routes','waste/Transfer-routes','Operational routes only. WW-H, RJ-L and RJ-T already in line list.','Reference')
    gap('W-X','Treatment hardware and replacement media','WT-01, PW-01',tk,'Separate barriers, drain diversion, sanitizing, sampling and test equipment. Qualify water quality before use.')
    cat='Interior';drawing='ZR7 M23 / A-2301'
    for r in rows(svc):
        k=r['Room'];u=r['Use']
        overlap=u.startswith(('CA ','CB ','TK-','RJ-','Independent removal','Crew terminal','Protected power','Separated collection','Private dry toilet'))
        line('IN-'+k+'-'+r['Position'],u,k,1,'position',svc,('Same equipment as the utility or controls line. 'if overlap else '')+'Check envelope, restraints, utility connections and pullout clearance.','Reference'if overlap else 'Allowance')
    for k,n,name,spec in [('CQ',6,'Crew berths','Two bunks and personal lockers per paired cabin. Screens under TV.'),('LAB',1,'Repair and research bench set','U-A5 general work area. Controlled research equipment separate.'),('PK',1,'Harvest check bench','PK-01 washable work surface and segregated hold.'),('MY',1,'Mushroom study furnishings','M-B8 research furniture only. No production credit.')]:
        line('IN-'+k,name,{'CQ':'U-A3 / U-A4 / CQ-03','LAB':'U-A5','PK':'PK-01','MY':'M-B8'}[k],n,'sets',lines,spec,'Allowance')
    cat='Field systems';drawing='ZC01 M23 / P05 + P09'
    for r in rows('mission/Field_equipment'):
        k=r['ID'];idxno=int(k[1:])
        if idxno>22:continue
        if k=='F02':
            line(k,'Lock access interfaces','AL',len(lockdoors()),'sets','solar/EVA-interfaces','South, inner divider, rover and east EVA with position feedback. Replaces three-interface estimate.')
            continue
        note={'F01':'Internal separation and storage only. Barrel, plates and four doors listed separately.','F04':'Watch points are in the register. Include only local interfaces once.','F09':'Includes SUIT tags.','F13':'Includes ROVER tags.','F15':'Include terrain, barriers and service route within Y once.'}.get(k,'')
        line(k,r['Item'],r['Package'],r['Quantity'],r['Unit'],'mission/Field_equipment',(note+' '+r['Position and scope']).strip().replace(';',','),'Reference'if r['Period']=='Annual' else 'Allowance')
    for r in rows(site):
        k=r['Zone']
        line('LAND-'+k,r['Use'],k,r['Area m2'],'m²',site,r['Width m']+' × '+r['Depth m']+' m planning footprint. Verify clearances by survey.','Reference')
    bound='solar/ZC01-P05-boundary'
    xy=[[float(i[q])for q in ['X m','Y m']]for i in rows(bound)]
    perimeter=sum(math.dist(a,b)for a,b in zip(xy,xy[1:]+xy[:1]))
    line('FENCE','Perimeter fence','Plot outline',perimeter,'m',bound,'One closed trace around hypothetical site only, before gates. Confirm property limits, grades and access.','Allowance')
    for i,(at,n)in enumerate([('RV','Course surface, barriers and recovery access'),('L / T / N / MA','Paved links and control apron'),('Boundary','Access gates, survey and easements'),('ZC01','Site drainage, service trenches, grading and permits')]):gap('SITE-'+str(i+1),n,at,site,'Confirm by survey, ground testing and campus review. Plot unconfirmed and unsecured.')
    cat='Mission Control';drawing='MC M23 / A-2302'
    for r in rows('mission/Control_equipment'):
        k=r['ID'];alias=k in ['MC01','MC02','MC09'] or r['Period']!='Build'
        note={'MC01':'Counted under I-CAM.','MC02':'Included in I-CAM spare.','MC09':'Use three I-TV assemblies.','MC16':'One wall with four tiles.','MC08':'Located at U-A6.'}.get(k,'')
        line(k,r['Item'],'MC / habitat',r['Quantity'],r['Unit'],'mission/Control_equipment',(note+' '+r['Location and specification']).strip().replace(';',','),'Reference' if alias else 'Allowance')
    mc=Counter(q[0]for q in building['boxes'])
    for i,(n,desc) in enumerate([('Slab','8 × 6 m footprint. Verify structural slab, embedments and subgrade.'),('Roof','8.6 × 6.6 m overhang envelope. Verify drainage and snow loads.'),('Entrance','1.30 m concept opening to south apron.'),('Privacy leaf','1.10 m opening each. Confirm hardware and swings.'),('West window','Exterior glazing panels along operations wall.'),('Ceiling light','Lighting locations. Confirm illuminance and emergency source.'),('Restroom WC','Provide shutoff, ventilation and sanitary connection.'),('Restroom basin','Accessible fixture and supply.'),('Break counter','2.42 m run, cabinetry and supplies.'),('Break sink','Separate from WC basin.'),('Chiller','Compact cold storage.'),('Break seat','Loose seat. Verify circulation.')]):
        line('MC-B'+str(i+1),n,'MC',mc[n],'each',control,desc)
    line('MC-W','Wall and partition assembly','MC',1,'lot',control,'Exterior envelope, west framing, acoustic restroom divider, insulation and finishes. Door leaves and glazing separate.','Allowance')
    gap('MC-X','Campus utilities and HVAC','MC',control,'Power, fire protection, voice, data, potable, sanitary, ventilation, access review and commissioning. Separate from habitat loops.')
    line('MC-H','Two staffed seats for 90 days','MC',idx('operations/Staffing','Days')['90']['Total person h'],'person h','operations/Staffing','Seat hours and handovers only. Relief, drills and incident staffing remain open.','Reference')
    line('MC-P','24 h dedicated watch backup','MC',next(v['Indicative nameplate kWh']for v in rows('operations/Watch-backup')if v['Hours']=='24'and v['Other continuous kW']=='0'),'kWh','operations/Watch-backup','Planning option. Excludes room HVAC and the main banks. Check transfer with MC13.','Option')
    cat='Solar and power';drawing='ZC01 M23 / P05 + P11'
    tables=rows(br)
    for group,at in [('PV1','PV1'),('PV2','PV2'),('UP','Five upper fields')]:
        qq=[q for q in tables if (q['Area']==group or group=='UP' and q['Area'] not in ['PV1','PV2'])]
        cfg='Covered' if group=='UP'else 'All'
        for k,n,qty,u,spec in [
          ('M','PV modules',total(qq,'Modules'),'panels','440 W DC each, confirm module dimensions and electrical ratings.'),
          ('T','Array tables',len(qq),'tables','Verify tilt, array spacing, mounting and wind load for each bank.'),
          ('B','Full-width cleaning carriage',len(qq),'sets','Single-axis drive and 1.762 m brush, including interlocks and end stops.'),
          ('R','Paired guide stock',2*total(qq,'Each rail m'),'m','Two rails per table, including park allowance.'),
          ('P','Post positions',len(rows('reinforce/Rack-posts')) if group=='UP'else 3*len(qq),'posts','Upper posts require independent supports. Ground estimate uses three per table.')]:
            line(group+'-'+k,n,at,qty,u,'reinforce/Rack-posts'if group=='UP' and k=='P'else br,spec,'Allowance' if k=='P'else 'Counted',cfg)
    covers=[]
    for d in data('cover13'):
        code=str(round(d['depth']/.0254));v=d['area']*d['depth']
        covers.append([code,d['depth'],d['area'],val(v)])
        out('Cap-volume','Depth in,Depth m,Plateau m2,Prism m3',covers)
        line('CAP-'+code,'Level cap only','Over habitat',v,'m³','materials/Cap-volume','Top area × depth only. Excludes shoulder fill and voids under the flat cap. One depth per design.','Allowance',code)
    gap('CAP-X','Cover support, backfill, drainage and retention','Upper fields',br,'Keep separate from pressure shell. Check height, clearances, foundations and survey before installation.','Covered')
    bat='battery/Bank-options'
    for r in rows(bat):
        if r['World']!='Earth':continue
        cfg=r['Cover']
        for k,colname,label in [('W','Working nameplate kWh','Working storage'),('A','Each A or B kWh','Protected train A'),('B','Each A or B kWh','Protected train B'),('N','N kWh','Normal bus reserve'),('PC','Working PCS kW','Working conversion')]:
            line('B'+cfg+'-'+k,label,'Earth',r[colname],'kW' if k=='PC'else 'kWh',bat,'Stage 18 capacity basis. Confirm recent control loads, location, enclosure, isolation, losses and replacement.','Allowance',cfg)
    for src,k,n,key in [('power/Panel-schedule','PD','Distribution panels','Panel'),('power/Feeder-map','PF','Feeder interfaces',None)]:
        rr=rows(src)
        line(k,n,'All zones',len({v[key]for v in rr}) if key else len(rr),'groups',src,'Functional groups. Obtain engineered line diagram, routing and protective-device schedules.','Allowance')
    for i,n in enumerate(['PV inverters, strings and disconnects','Cable, grounding and overcurrent protection','Battery housing, ventilation and fire protection','Grid service, metering and independent standby power','Replacement brush heads and drive spares']):
        gap('ELEC-'+str(i+1),n,'ZC01','power/Feeder-map','Confirm one-line design, duty, campus connection and supplier scope.')
    cat='Instrumentation';drawing='M23 / Watch 22'
    watch=rows(reg);cameras=idx('operations/Operational-cameras','ID')
    racks=idx(rack,'Rack');groups=defaultdict(list)
    for r in watch:
        fam=r['Family'];key=fam if fam!='WATER'else fam+'-'+r['ID'].split('-')[0]
        if r['Station'].startswith('RF-'):key+='-UP'
        elif fam=='COVER':key+='-CAP'
        groups[key].append(r)
    alias={'BRUSH':'Included with drive carriage','ECL':'Air equipment','BATT':'Battery schedules','VOICE':'MC18','WALLIO':'MC16','SUIT':'F09','YARD':'F15–F20','ROVER':'F13','FLOW':'Vent pairs','DOOR':'F02','LED':'LED plane group','SW8':'Include in MC06 design','UPS':'Coordinate with MC13 and power design','RACK':'Included with rack isolation kits','LOCK':'F04','SIG':'Ground link status','BMS':'Battery controls','BOUND':'Air plant boundaries','POS':'Access contact','REL':'Independent release interface','METER':'PV inverter equipment','CAB':'Confirm service cabinets against MC12','FIREZ':'Fire zone feedback','BEACON':'Emergency lighting feedback'}
    controller={'XV1':'Upstream isolation','XV2':'Downstream isolation','FT':'Water flow','LD':'Line leak detection','LS':'Tank switch','LT':'Tank level check','SP':'Water sampling','QI':'Quality hold','OK':'Release indication'}
    mcpoint={
      'BEACON':(1.65,.3,2.55,'Entry emergency light'),'FIREZ':(.6,.24,1.48,'Entry fire zone panel'),
      'AIR':(2.71,3.12,1.51,'Operator air sample'),'LUX':(3.85,3.94,.82,'Desk work plane'),
      'OXY':(.32,3.22,1.54,'Breathing zone reference'),'BAR':(4.69,.29,1.84,'Cabinet pressure node'),
      'PM':(1.87,2.2,1.48,'Operator particle sample'),'WET':(7.21,5.11,.08,'Under break sink'),
      'PWR':(4.66,.55,.96,'Cabinet branch monitor'),'BMS':(3.83,.47,.56,'Backup supervision'),
      'UPS':(3.83,.47,.32,'Backup supply'),'VOICE':(1.18,3.72,.86,'Radio interface'),
      'CALL':(2.56,.22,1.15,'Entry call point'),'ALM':(3.1,.19,2.45,'Entry alarm'),
      'SIG':(4.63,.9,1.77,'Rack link monitor'),'FIRE':(4.96,1.13,1.12,'Fire panel interface'),
      'WALLIO':(2.79,5.64,.82,'Wall decoder'),'EDGE':(4.66,.7,1.45,'Cabinet processor'),
      'SW8':(4.66,.71,1.15,'Network switch'),'CAM':(1.64,-.46,2.73,'Exterior only, looking south')}
    mcwatch=[];alltags=[];coverage=[]
    for key,rr in sorted(groups.items()):
        fam=rr[0]['Family'];kind=rr[0]['Class'];nm=rr[0]['Description'];up=key.endswith(('-UP','-CAP'))
        if fam=='WATER':nm=controller[key.split('-')[1]]
        spec=alias.get(fam,kind)+'. Verify channel, termination and included hardware before pricing.'
        if fam=='CAM':spec='Matched spare shared across ground and upper fields. MC01 and MC02 are references. Fixed visible cameras only.'
        if fam=='TV':spec='One per cabin, no inward-facing camera. Replaces MC09.'
        line('I-'+key,nm,'Upper fields'if up else 'Watch register',len(rr),'cameras'if fam=='CAM'else'assemblies'if fam=='TV'else'tags',reg,spec,'Reference'if fam in alias or (kind=='Status' and fam!='TV')else 'Allowance','Covered' if up else 'All',int(key=='CAM'))
        for r in rr:
            k=r['ID'];at=r['Station'];x,y,z=[r[v]for v in ('Hub X m','Hub Y m','Reference Z m')]
            ref='Station reference';rule='Locate at accessible service point. Confirm cable, identifier and maintenance reach.'
            if at in routes:rule='Keep aisle and both doors clear. Confirm bracket, cable and removal path against fit group.'
            if fam in ('AIR','OXY','BAR','PM','GAS'):rule='Review sample height, mixing, dead zones, drift and calibration access.'
            if fam in ('PH','EC','LT','DO','QF','WT','ORP','WET','WATER'):rule='Match wet service to sampling point or tray. Verify compatibility and protected routing.'
            if fam in ('POS','REL','DOOR'):rule='Door frame interface. Confirm local release, state indication and escape clearance.'
            if fam=='RACK':
                t=racks[k[5:]];x,y,z=[t[a+' m']for a in 'XYZ'];ref='Rack base';rule='Local branch and wet points. Check isolation and cable clearance.'
            if at=='MC':
                a,b,z,rule=mcpoint[fam];x,y=val(a+147),val(b-46);ref='Proposed location'
                mcwatch.append([k,nm,a,b,z,rule])
            if fam=='CAM':
                t=cameras[k];angle=''
                if at in optical:
                    x,y,z,angle=optical[at];ref='CAD header';rule='Visible end bracket. Check lens mask with both doors open and closed.'
                elif at=='MC':
                    angle=180;optical[at]=[x,y,z,angle];rule='Outside, facing the apron. Mask entry glazing and neighboring property.'
                elif at in ('TN-E','TN-W','TN-S','TN-N','HUB'):
                    a={'TN-E':-90,'TN-W':90,'TN-S':180,'TN-N':0,'HUB':0}[at]
                    u=math.radians(a);dist=1.36 if at=='HUB' else 2.5
                    x=val(float(x)+dist*math.sin(u));y=val(float(y)-dist*math.cos(u));z=3.18;angle=a
                    optical[at]=[x,y,z,angle];ref='Proposed viewpoint';rule='Fixed approach view. Check head clearance, masks and sight line.'
                else:
                    z='';rule='Exterior bracket or mast study. Limit to assigned sector. Elevation and lens unresolved.'
                    if at=='AL':rule='Outer threshold only. Hide changing area. Use plan preview until fixed masking is verified.'
                coverage.append([k,at,t['Subject'],x,y,z,angle,ref,rule,t['Target'],'Read-only while linked','Off','Off','Prove mask and coverage before use'])
            alltags.append([k,at,'I-'+key,x,y,z,ref,rule])
    assert len(mcwatch)==20 and len(alltags)==3987 and len(coverage)==112
    out('Watch-mounts','ID,Station,Line,Hub X m,Hub Y m,Reference Z m,Position basis,Mount review',sorted(alltags))
    out('Camera-coverage','ID,Station,Subject,Hub X m,Hub Y m,Reference Z m,Yaw deg,Position basis,Mount,Limit,Ground,Audio,Recording,Acceptance',sorted(coverage))
    out('Control-points','ID,Signal,Local X m,Local Y m,Z m,Location',sorted(mcwatch))
    cat='Mission stores';drawing='ZR7 M23 / SIM21'
    sim='integration/Mission-cases';stock='integration/Reserve-sizing'
    daily=next(r for r in rows(sim)if (r['world'],r['cover_in'],r['scenario'],r['days'])==('Earth','12','base','90'))
    for key,n in [('crew_L','Crew water'),('galley_L','Galley water'),('farm_L','Farm water makeup'),('generator_L','Oxygen generator water'),('water_L','Total makeup water'),('reject_L','Reject handling'),('N2_need_kg','Nitrogen makeup'),('O2_need_kg','Oxygen need'),('O2_generator_kg','Generator output'),('CO2_feed_kg','CO₂ process supply'),('solids_kg','Crew solids handling'),('residue_kg','Crop residues')]:
        line('90-'+key,n,'90 days',daily[key],'L' if key.endswith('_L')else 'kg',sim,'Six crew, Earth sealed exercise with 12 in cover. Stock, generator and waste flows are distinct. Verify storage and resupply.','Allowance' if key in ('water_L','CO2_feed_kg','N2_need_kg')else 'Reference','12')
    st=[r for r in rows(stock)if r['days']=='90']
    for i,r in enumerate(st):
        line('FOOD-'+str(i+1),r['crop']+' buffer','Galley / reserve',r['all_phase_kg'],'kg',stock,'All-phase opening stock for 90-day run. Separate from process stock, spoilage and emergency food.','Allowance')
    line('FOOD-L','Complete harvest loss','90 days',total(st,'full_loss_kg'),'kg',stock,'Replacement menu alternative before spoilage. Do not add to the opening buffer.','Option')
    gap('FOOD-X','Packaged supplements and pantry items','Galley','food/Annual-supplies','Reference mass study only. Request dietitian review of menus, shelf life and package sizes.')
    for i,name in enumerate(['Service tools and torque control','Electrical test and personal protection','Calibration standards and reference meters','Seal, hose and fitting stock','Replacement air filters and fan service kits','Crop tools, cleaning agents and PPE','Medical and hygiene supplies','Shelf-stable food packaging and mill parts','Replacement LED drivers and sensors','Spare power modules and cable terminations','Waste liners, seals and transfer carts']):
        line('KIT-'+str(i+1),name,'Stores / maintenance',1,'lot',svc,'Planning package only. Obtain service intervals, equipment list, storage and supplier kit quantities.','Allowance')
    cat='Specialist services';drawing='M23 review'
    for i,name in enumerate(['Pressure boundary review and independent inspection','Site survey, civil and structural design','HVAC balancing, utilities and ventilation validation','Egress, fire and accessible route review','Water quality and sanitary commissioning','Electrical protection and interconnection study','Human factors, masks and access acceptance','Rigging, transport and installation']):
        gap('SP-'+str(i+1),name,'ZC01 / ZR7',lines,'Request a separate scope, hours and deliverables. Reconcile overlaps with MC19, field review and supplier quotes.')
    out('Materials','Line,Category,Item,Location,Quantity,Unit,Spare,Total,Basis,Configuration,Drawing,Source,Specification',book)
    js('materials-data','MATERIAL23',dict(bill=book,rooms=room,eyes=optical,mc=sorted(mcwatch),names={r[0]:r[1]for r in room},summary=dict(mass=val(mass),perimeter=val(perimeter),food=val(total(st,'all_phase_kg')),water=val(daily['water_L']),delta=val(sum(r[8]for r in room)))))
    print(len(book),Counter(q[8] for q in book),mass,perimeter)
if __name__=='__main__':material()
