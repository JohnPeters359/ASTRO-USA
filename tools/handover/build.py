"""Generate the shared Stage 27 schedule set and site data."""
from analyze import *
from evidence import register,refs,groups
def structure():
    raw=rows('reinforce/P11-combined')
    assert len(raw)==1452
    loads=[]
    for r in rows('reinforce/Top-force'):
        if r['World']!='Earth':continue
        d=int(r['Cover in'])
        a,t,rho=fields(r,'Flat projection m2|Uniform depth m|Density kg per m3')
        soil=a*t*rho*9.81/1000
        near(soil,float(r['Soil kN']));near(t,d*.0254)
        panel,wind,lateral,pond,snow,deck=fields(r,'Upper PV dead kN|Wind vertical kN|Wind lateral kN|Ponding kN|Snow kN|Deck kN')
        total=soil+panel+wind+pond+snow+deck
        near(total,float(r['Total down kN']));near(total/a,float(r['Mean down kPa']))
        near(a*.18*9.81,deck)
        loads.append(dict(depth=d,case=r['Case'],cap_m2=a,prism_m3=round(a*t,6),density=rho,soil_kN=round(soil,3),
            pv_dead_kN=panel,wind_down_kN=wind,pond_kN=pond,snow_kN=snow,deck_kN=deck,total_kN=round(total,3),
            mean_kPa=round(total/a,5),lateral_separate_kN=lateral))
    table('Deck-check',loads)
    allp=[];checks=[]
    for env in ('Earth','Site','Vacuum'):
        for d in (0,12,36):
            group=[r for r in raw if r['Environment']==env and int(r['Cover in'])==d]
            if not group:continue
            for p in sorted({float(r['Inside kPa']) for r in group}):
                z=[r for r in group if float(r['Inside kPa'])==p]
                outer=float(z[0]['Outside kPa'])
                for r in z:near(float(r['Gas difference kPa']),p-outer)
                worst=max(z,key=lambda r:float(r['Peak MPa']))
                moves=max(z,key=lambda r:float(r['Motion mm']))
                cols=[int(r['ID']) for r in z if min(fields(r,'First kN|Second kN'))<0]
                assert cols==[int(r['ID'])for r in z if r['Flags']=='Uplift']
                checks.append(dict(env=env,depth=d,inside_kPa=p,outside_kPa=outer,delta_kPa=round(p-outer,6),
                    cases=len(z),peak_MPa=float(worst['Peak MPa']),stress_case=int(worst['ID']),motion_mm=float(moves['Motion mm']),
                    travel_case=int(moves['ID']),uplift=len(cols),review_ids=' '.join(map(str,cols))))
    assert sum(a['uplift']for a in checks if a['env']!='Vacuum')==60
    for r in rows('solar/EVA-door-loads'):
        i,o,dp,ar,f=map(float,r.values());near(101.325*(i-o),dp);near(ar*dp,f)
        assert any(x['env']==('Vacuum'if o==0 else 'Earth') and abs(x['inside_kPa']-i*101.325)<.0001 for x in checks)
        allp.append(dict(inside_atm=i,outside_atm=o,difference_kPa=dp,opening_m2=ar,outward_kN=f))
    assert len(allp)==6
    table('Shell-screen',checks);table('Pressure-pairs',allp)
    return loads,checks,allp
def resources():
    rec=[]
    for r in rows('integration/Mission-cases'):
        if r['world']!='Earth' or r['days']!='90' or r['scenario'] not in ('base','west'):continue
        k='food_kcal menu_kcal kcal_pct O2_net_pct O2_after_losses_pct O2_need_kg N2_need_kg CO2_feed_kg water_L reject_L'
        rec.append(dict(depth=int(r['cover_in']),mission=r['scenario'],**{i:float(r[i]) for i in k.split()}))
    assert len(rec)==6
    table('Resource-check',rec)
    return rec
def package():
    g=analyze()
    g['winter']=run()
    g['daily']=[[int(r['cover_in']),r['solar'],int(r['day']),round(float(r['close_kWh']),2),round(float(r['short_kWh']),2),round(float(r['low_kWh']),2)]for r in rows('handover/Winter-days')]
    g['loads'],g['shell'],g['pairs']=structure()
    g['risers']=[[r['Tag'],*fields(r,'X|Y|Opening Z m'),r['Air service']]for r in rows('air/Earth-risers')]
    assert len(g['risers'])==5
    same([v[1:3] for v in g['risers']],[[float(e.dxf.center.x),float(e.dxf.center.y)]for e in dx('solar/C-1701') if e.dxf.layer=='SERVICE'])
    frame=rows('flow/Assembly-FEA');flow=rows('flow/Assembly-CFD')
    assert len(frame)==73 and len(flow)==8
    g['frame']=[[r['Key'],*fields(r,'Total down MN|Equivalent stress MPa|Peak displacement mm|Tension seats'),r['Stress tag']]for r in frame if r['Key'] in ('Earth-0-1','Earth-12-1','Earth-36-1','Wet-12-1','Wet-36-1','Pier-36','Pier-12','Settle')]
    g['air']=[[r['Key'],int(r['Zones crossing saturation']),float(r['First saturation min'] or 0),r['Moisture tag']]for r in flow if r['Key']in ('Duty','West','Backup','Off','WestFine')]
    g['resources']=resources()
    g['pantry']=sum(float(r['opening_kg']) for r in rows('integration/Pantry') if r['scenario']=='base' and r['days']=='90')
    g['nutrients']=[r['nutrient'] for r in rows('integration/Nutrient-screen') if float(r['floor_gap'])>0]
    g['reviews']=register();g['refs']=refs;g['stages']=groups
    funding=json.loads((P/'funding/Funding-cases.json').read_text())['cases'][1]
    pkgs={r['id']:r['name'] for r in funding['packs']}
    for r in g['reviews']:
        assert all(k in pkgs for k in r['packages'].split())and all(k in dict((k,v)for k,v,url in refs)for k in r['refs'].split())
    table('Evidence-register',[{**r,'assigned_to':'','due':'','file_or_drawing':'','revision':'','reviewer':'','decision':'','review_date':'','retest':''}for r in g['reviews']])
    table('Review-references',[dict(key=k,title=t,url=u)for k,t,u in refs])
    mat=[r for r in rows('materials/Materials')if r['Basis']=='Open']
    byID={a['id']:a for a in g['reviews']}
    lookup={'SH-X1':11,'SH-X2':12,'SH-X3':10,'SH-X4':10,'F-X':22,'AX-1':18,'AX-2':23,'AX-3':18,'AX-4':12,'P-BX':17,'W-X':18,
        'SITE-1':16,'SITE-2':8,'SITE-3':2,'SITE-4':6,'MC-X':7,'CAP-X':10,'ELEC-1':13,'ELEC-2':13,'ELEC-3':13,'ELEC-4':17,
        'ELEC-5':13,'FOOD-X':22,'SP-1':11,'SP-2':2,'SP-3':18,'SP-4':12,'SP-5':18,'SP-6':13,'SP-7':21,'SP-8':8}
    assert set(lookup)=={r['Line'] for r in mat}
    mt=[]
    for r in mat:
        v=byID['Z%02d'%lookup[r['Line']]]
        mt.append(dict(ref=r['Line'],item=r['Item'],basis=r['Specification'],issue=v['id'],lead=v['lead'],status='Open',assigned_to='',response='',reference=''))
    table('Open-materials',mt)
    g['open']=[[r['ref'],r['item'],r['issue']]for r in mt]
    # The lane is the M23 oval, with its approach in plot coordinates translated by (-91,-231).
    # The inherited terrain generator first shifted the loop by (-9,+29) from (71,323).
    g['track']={'x':-29,'y':121,'r':34,'width':8,'straight':27,'length':54+68*math.pi,'approach':[-2.75,61,5.50,30]}
    oval,approach=[v for v in js('site12')['parts']['Z-RV']if v[0]=='lane']
    t=g['track'];x=t['x'];y=t['y'];radius=t['r']+t['width']/2;offset=t['straight']/2
    same([bounds(list(zip(oval[1][::3],oval[1][1::3])))],[[x-radius,y-radius-offset,x+radius,y+radius+offset]])
    same([t['approach']],[[approach[1]-approach[4]/2,approach[2]-approach[5]/2,*approach[4:6]]])
    assert 30<=math.hypot(x,y-offset-91)<=38
    assert len(g['reviews'])==24
    d=json.dumps(g,ensure_ascii=False,allow_nan=False,separators=(',',':'))
    Path('website/handover-data.js').write_text('const HANDOVER27='+d+';\n')
    print('Data',len(d),'bytes,',len(g['shell']),'load groups')
    print('Shell',[(d,sum(x['uplift']for x in g['shell'] if x['depth']==d and x['env']!='Vacuum'))for d in [0,12,36]])
    print('Links',g['track'],g['nutrients'])
if __name__=='__main__':package()
