"""Build the P11 operator register without changing the source CAD and its historical takeoffs."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,json,math,io,zipfile
P=Path('primary-habitat');D=P/'operations';D.mkdir(exist_ok=True)
def rows(k):
    with (P/(k+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def data(k):return json.loads(Path('website/'+k+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def enc(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def js(k,name,obj):Path('website/'+k+'.js').write_text('const '+name+'='+enc(obj)+';\n')
def out(file,header,values):
    with (D/(file+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);h=header.split(',');w.writerow(h)
        for r in values:assert len(r)==len(h),(h,r);w.writerow(r)
def add(z,k,b):z.writestr(zipfile.ZipInfo(k,(2026,12,30,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
S=data('stations12');R=data('radial12');F=data('farm12')
def build():
    tags=[r[:]for r in S['tags']];src=rows('solar/P09-instruments');xy=dict(S['centers'])
    assert len(tags)==len(src)==2958
    for t,r in zip(tags,src):
        assert all((float(y or 0)==float(x or 0)if 3<=i<=5 else x==y)for i,(x,y)in enumerate(zip(t,r.values())))
    names={b['tag']:b['name']for b in R['bays']}
    names.update({'AL':'Rover and EVA lock','HUB':'Central junction','DOCK':'Rover sleeve','MC':'Mission Control','MA':'Control apron','L':'Response lane','N':'Rover lane','Y':'Gravity yard','RV':'Rover track','PV1':'West solar field','PV2':'East solar field','H':'Habitat pad','T':'Transfer corridor'})
    names.update({k:'Perimeter landing'for k in R['exits']})
    names.update({'TN-'+k:v+' tunnel'for k,v in zip('WESN',['West','East','South','North'])})
    for tag,point,name in [('AL-Inner',[0,40.165],'Inner lock'),('AL-Outer',[0,42.865],'Outer lock'),('EVA',[2.14,42.86],'EVA door'),('RAMP',[31.65,52.5],'Ramp toe')]:
        xy[tag]=point;names[tag]=name
    brush=rows('reinforce/Brush-tables')
    for z in ['W','E','S','IW','IE']:
        items=[q for q in brush if q['Area']==z];tag='RF-'+z
        rect=[[float(q[k+' envelope m'])for q in items]for k in ['West','East','South','North']]
        xy[tag]=[round((min(rect[j])+max(rect[j+1]))/2,3)for j in (0,2)];names[tag]='Roof PV '+z
    kinds={r['SKU']:r['Line']for r in rows('food/Instrumentation-BOM')}
    kinds.update(WATER='Water interface',BRUSH='Cleaner position and drive',BOUND='Process gas boundary',FLOW='Ventilation flow check',FIREZ='Local fire panel status',BEACON='Emergency lighting feedback',SIG='Link heartbeat',METER='Array inverter meter',YARD='Yard status',ROVER='Rover telemetry',SUIT='Analog suit pack',RAD='Survey dosimeter',COVER='Cover inspection',BATT='Battery bank status',DOOR='Lock position',DRAIN='Condensate high contact',WIND='Exterior conditions')
    cams=[q[:]for q in S['cameras']]
    cams[1][4]='Fixed on galley equipment only';cams[5][4]='Outer threshold only. Mask the changing area.'
    cams[3][2]='West farm · F-W01'
    group=['Core','Core','Core','West farm','Core','Lock and rover']+['Landings']*4+['Lock and rover','Yard and control','Lock and rover','Solar','Solar']
    def entry(id,ty,at,desc,p=None,z=None):
        x,y=p or xy[at];tags.append([id,ty,at,round(x,4),round(y,4),z,desc,'Proposed · Stage 22'])
    def cam(at,title,scope,category,inside=False):
        key='CAM-'+str(1+len(cams)).zfill(2)
        entry(key,'CAM',at,title);group.append(category)
        cams.append([key,at,title,'Inside' if inside else 'Outside',scope])
    for w,label in zip('WES',['West farm','East farm','South farm']):
        for b in R['bays']:
            if b['z']==w and b['tag']!='F-W01':cam(b['tag'],b['tag']+' · '+b['name'],'Rack face and spill tray only',label,True)
    for k in R['exits']:
        if k not in [x[1]for x in cams]:cam(k,'Exit '+k,'Landing and outward approach','Landings')
    for k in 'WESN':cam('TN-'+k,names['TN-'+k],'Travel lane only. Mask door interiors.','Tunnels',True)
    for tag in ('ECL-01','PW-01','WT-01','C-A4','PK-01','M-B8'):cam(tag,names[tag],'Equipment only. No displays, labels or adjacent doorways.','Core',True)
    for k,title,scope,area in [('EVA','EVA portal','Exterior landing looking away from the chamber','Lock and rover'),('RAMP','EVA ramp toe','Last flight and lower landing','Lock and rover'),('N','Rover approach','Dock alignment lane only','Lock and rover'),('L','Response lane','Emergency access strip','Yard and control'),('MC','Mission Control','Exterior entrance only','Yard and control'),('MA','Control apron','Response staging only','Yard and control'),('T','Transfer corridor','PV access lane','Solar')]:
        cam(k,title,scope,area)
    for k in ('RF-W','RF-E','RF-S','RF-IW','RF-IE'):cam(k,names[k],'Panel field and cleaner travel. Covered option only.','Solar')
    for i,q in enumerate(cams):
        # The schedule governs simulation access only. Equipment and sightlines still require commissioning.
        cams[i]=q[:5]+[group[i],'P09' if i<15 else 'Stage 22']
    for q in brush:
        z=q['Area'];station=z if z.startswith('PV')else 'RF-'+z
        entry('BR-'+q['Table'],'BRUSH',station,q['Table']+' · carriage travel and fault',[float(q['West home X m']),float(q['South m'])])
    boundaries=['TN-W','TN-E','TN-S','PK-01','U-B4','C-A4','C-A4','C-A3','WT-01','C-A4','U-A5','M-B8','C-A4','HUB','ECL-01','ECL-01','H','WT-01']
    assert len(boundaries)==len(rows('waste/Gas-points'))
    for r,sta in zip(rows('waste/Gas-points'),boundaries):entry('GP-'+r['ID'],'BOUND',sta,r['Boundary']+' · assay pending')
    for t in rows('flow/Terminals'):
        key='AF-'+t['Room']+'-'+t['Train']+'-'+t['Circuit'].replace(' ','-')
        entry(key,'FLOW',t['Room'],t['Train']+' · '+t['Circuit']+' · design '+t['Flow m3h']+' m³/h',[float(t['Supply X']),float(t['Supply Y'])],float(t['Supply Z']))
    for z in 'WES':
        for r in R['bays']:
            if r['z']==z:entry('DR-'+r['tag'],'DRAIN',r['tag'],'Dryer drain high level')
    for k in [*R['exits'],'EVA','RAMP','DOCK','TN-N','TN-E','TN-W','TN-S','HUB','MC']:
        entry('EL-'+k,'BEACON',k,'Independent egress light test contact')
    for k in ('AL','HUB','MC','TN-W','TN-E','TN-S','TN-N'):
        entry('FZ-'+k,'FIREZ',k,'Local annunciator mirror')
    for k in ('AIR','LUX','OXY','BAR','PM','WET','PWR','BMS','UPS','VOICE','CALL','ALM','SIG','FIRE','WALLIO','EDGE','SW8'):
        entry(k+'-MC',k,'MC',kinds[k]+' · ground building')
    for k in ('HUB','Y','RV','AL','TN-W','TN-E','TN-S','PV1','PV2'):entry('SIG-'+k,'SIG',k,'Data path status')
    for k in ('PV1','PV2','RF-W','RF-E','RF-IW','RF-IE','RF-S'):entry('AC-'+k,'METER',k,'PV meter · output')
    for k in ('Work','A','B','N'):entry('SOC-'+k,'BATT','C-A6',k+' bank')
    for k in ('Trolley-X','Trolley-Y','Offload','Backup','Stop','Voice'):entry('YD-'+k,'YARD','Y',k+' · inert test only')
    for k in ('Power','Brake','Position','Voice','Stop'):entry('RV-'+k,'ROVER','RV',k+' · platform')
    for k in ('A','B'):entry('PACK-'+k,'SUIT','AL','Training pack '+k+' · power and radio')
    for k in ('EVA','DOCK','AL'):entry('CONTACT-'+k,'DOOR',k,{'AL':'Inner divider','DOCK':'Rover mating door','EVA':'Separate EVA door'}[k])
    for k in ['EVA','DOCK','RAMP','HUB','F-E01',*R['exits']]:
        entry('RAD-'+k,'RAD',k,'Dose survey point · unmeasured')
        if k!='RAMP':entry('COVER-'+k,'COVER',k,'Depth check · field survey pending')
    for k in ('PV1','PV2','Y','RV'):entry('WIND-'+k,'WIND',k,'Weather reference')
    assert len(tags)==len(set(t[0]for t in tags)),[k for k,c in Counter(r[0]for r in tags).items()if c>1]
    assert all(r[2]in xy and r[1]in kinds for r in tags),{(r[1],r[2])for r in tags if r[2]not in xy or r[1] not in kinds}
    assert not set(q[1]for q in cams)&{'CQ-03','U-A3','U-A4','U-A6','C-A3','C-A5'}
    assert set(R['exits'])<={q[1]for q in cams} and len({q[1]for q in cams if q[1].startswith('F-')})==66
    for r in tags[:2958]:
        if r[1]=='CAM':r[6]=cams[int(r[0][4:])-1][2]
    sensors='AIR BAR OXY PM LUX DP FAN PH EC WT DO ORP QF LT WET PAR POS PWR MET EXT DRAIN FLOW WIND DOOR'.split()
    kit='RACK GAS BRUSH METER BATT YARD ROVER SUIT ECL BOUND RAD WATER COVER POT CHEM MOB LOCK'.split()
    status='FIREZ BEACON SIG CALL ALM FIELD FIRE BMS VOICE REL UPS DIM TV LED'.split()
    kinds={k:v for k,v in kinds.items()if any(r[1]==k for r in tags)}
    cat={k:('Sensors'if k in sensors else 'Monitor packages'if k in kit else 'Status'if k in status else 'Cameras'if k=='CAM'else 'Equipment')for k in kinds}
    # Separately label actual water sensor points rather than counting isolation valves as sensors.
    def classify(r):
        return 'Sensors'if r[1]=='WATER'and r[0].split('-')[0]in ('FT','LT','LS','LD')else cat[r[1]]
    category=[classify(r)for r in tags]
    out('Watch-register','ID,Family,Station,Hub X m,Hub Y m,Reference Z m,Scope,Review,Class,Description,Origin',[[*r,category[j],kinds[r[1]],'P09'if j<2958 else 'Stage 22']for j,r in enumerate(tags)])
    out('Operational-cameras','ID,Station,Subject,View,Target,Group,Origin,Ground,Audio,Recording,Condition',[[*q,'Read-only on link','Disabled','Disabled','Simulated only. Verify fixed masks and visibility with doors open and closed.']for q in cams])
    out('Coverage','Station,Description,X m,Y m,P09 tags,New tags,Camera IDs,Sensors,Monitor packages,Status,Equipment',[[k,names.get(k,k),*xy[k],sum(t[2]==k for t in tags[:2958]),sum(t[2]==k for t in tags[2958:]),' '.join(q[0]for q in cams if q[1]==k),*[sum(t[2]==k and cat==g for t,cat in zip(tags,category))for g in ['Sensors','Monitor packages','Status','Equipment']]]for k in xy])
    sizing=[]
    for desc,n in [('Original channels',15),('Added channels',len(cams)-15),('All planned cameras',len(cams)),('Four previews',4)]:
        sizing.append([desc,n,n*15,n*15*24/1000,round(n*15*24/1000/.97,3),n*2,n*4,n*8,n*4*1.25])
    out('Video-budget','Group,Count,Load W,Load kWh per day,Source kWh per day at 97 pct,At 2 Mbps,At 4 Mbps,At 8 Mbps,4 Mbps with 25 pct overhead',sizing)
    print(len(tags),Counter(category),len(cams),len(set(r[2]for r in tags)),Counter(group),len(brush),len(rows('flow/Terminals')))
    return dict(extra=tags[2958:],cams=cams,kinds=kinds,cat=cat,category=category,centers={k:v for k,v in xy.items()if k not in S['centers']},names=names,budget=sizing)
if __name__=='__main__':build()
