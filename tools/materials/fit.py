"""M23 fit-out changes on P11 datums. Metres in the design, mm in the AP214 assembly."""
import json,csv,math
from pathlib import Path
def install(m,D):
    extra={};schedule=[];refs={};mounts=[]
    m.colors.update(med23='229685',bin23='bb6a4a',water23='39a6c5',steel23='7892a3',ochre23='e7a54b',fin23='375367',bed23='a7cadd',lamp23='f8db82',mask23='132f3d',indicator23='52debb',wall23='c4d2dc',stone23='d9e2e8',wood23='b68c67')
    def box(mat,x,y,b,w,d,h):m.add(mat,x,y,b+h/2-1.2192,w,d,h)
    # The service blocks are bounded envelopes. Stow seats inside the work strip.
    def pod(tag,j,s,y,kind,desc):
        x=1.19*s;w=.70;l=1.65
        a=lambda mat,u,z,dx,dy,dz,v=0:box(mat,u*s,y+v,z,dx,dy,dz)
        c={'wet':'water23','safe':'med23','reject':'bin23','power':'ochre23','gas':'med23','dry':'steel23','screen':'fin23','shelf':'wood23','counter':'wood23','clinic':'bed23','gym':'fin23','store':'steel23','work':'water23','toilet':'stone23','wash':'water23'}[kind]
        if kind in ('wet','reject'):
            a('fin23',1.19,0,.72,l,.075)
            a(c,1.19,.075,.635,1.39,1.13)
            a('stone23',1.19,1.205,.66,1.42,.07)
            a('steel23',1.19,1.275,.09,.09,.53)
            a('mask23',.86,.27,.025,.06,.72)
            for k in range(4):a('indicator23',.841,.31+.16*k,.013,.10,.02)
            a('ochre23',.84,.17,.065,.13,.062,-.49)
        elif kind in ('counter','work','screen','wash'):
            a('stone23',1.19,.815,w,l,.065)
            for t in [-1,1]:a('steel23',1.19,0,.6,.06,.815,t*.737)
            if kind=='counter':
                for t in [-1,1]:
                    a('steel23',.89,0,.095,.095,.41,t*.36);a('seat',.89,.41,.39,.42,.08,t*.36)
            elif kind=='wash':
                a('water23',1.18,.88,.45,.72,.065)
                a('steel23',1.48,.88,.04,.04,.31)
                a('steel23',1.38,1.19,.24,.04,.035)
            else:
                a('steel23',1.40,.88,.07,.09,.15)
                a('fin23',1.39,1.03,.11,1.20,.60);a(c if kind!='screen' else 'display',1.326,1.07,.018,1.11,.52)
                a('trim',1.06,.88,.19,.54,.026)
                a('seat',.941,.41,.42,.46,.08);a('steel23',.941,0,.10,.10,.41)
        elif kind in ('gym','clinic'):
            a('steel23',1.19,0,.54,1.44,.36 if kind=='clinic' else .11)
            a(c,1.19,.36 if kind=='clinic'else .11,.72,1.72,.18 if kind=='clinic'else .08)
            if kind=='clinic':a('stone23',1.19,.54,.55,.35,.115,.565)
            else:
                for s0 in [.87,1.49]:a('steel23',s0,.19,.045,.055,1.05,.62)
                a('ochre23',1.18,1.24,.68,.08,.06,.62)
        elif kind=='toilet':
            a('stone23',1.2,0,.5,.64,.46);a('fin23',1.2,.46,.54,.70,.04)
            for t in [-1,1]:a('wall23',1.16,0,.80,.032,1.92,.76*t)
            a('wall23',.77,.1,.03,1.48,1.81)
        elif kind=='shelf':
            for t in [-1,1]:a('steel23',1.2,0,.64,.04,1.82,.77*t)
            for k in range(4):
                a(c,1.2,.42*k,.64,1.48,.04)
                for t in [-1,1]:a('stone23'if k%2 else 'bed23',1.18,.42*k+.04,.5,.63,.28,t*.365)
        else:
            a('fin23',1.19,0,.66,1.56,.095);a('stone23',1.19,.095,.65,1.56,1.84)
            a(c,.848,.145,.034,1.45,1.73);a('mask23',.816,1.28,.03,.56,.31)
            a('indicator23',.791,1.39,.02,.41,.06)
            for k in range(5):a('fin23',.816,.26+.087*k,.025,.85,.038)
            a('steel23',1.19,1.935,.5,1.21,.14)
        schedule.append([tag,j+1,desc,kind,x,y,'P11 deck +1.5308 m','Planning envelope. Check accessibility, anchorage, connections and removal.'])
    ok={'C-A3':'toilet|Private dry toilet;wash|Wash station;store|Fresh linen;dry|Laundry appliance;safe|Personal care;reject|Separated collection bay',
        'C-A4':'reject|RJ-1 reject buffer;reject|RJ-2 reject buffer;reject|RJ-3 reject buffer;safe|Isolation manifold;work|Closed sampling station;dry|Service and containment',
        'C-A5':'clinic|Examination couch;safe|Medical supplies;wash|Handwash station;gym|Exercise deck;dry|Exercise stowage;safe|Private consultation',
        'C-A6':'power|Protected power B;gas|CB oxygen generator;gas|CB capture 1;gas|CB capture 2;power|Control distribution;work|Service console',
        'ECL-01':'power|Protected power A;gas|CA oxygen generator;gas|CA capture 1;gas|CA capture 2;safe|Independent removal;work|Service verification',
        'U-A6':'screen|Crew terminal;shelf|Mission supplies;shelf|Repair stock;store|Private call storage;work|Quiet study;shelf|Work kits',
        'U-B4':'counter|Dining pair 1;counter|Dining pair 2;counter|Dining pair 3;wash|Food preparation sink;work|Cooking and preparation;safe|Cold food storage',
        'U-B5':'shelf|Dry goods A;shelf|Dry goods B;shelf|Reserve rations;counter|Recreation table;counter|Shared study;store|Personal stowage',
        'WT-01':'wet|TK-W receiver;wet|TK-E receiver;wet|TK-S receiver;dry|Technical recovery;safe|Hold and divert;work|Test bench',
        'PW-01':'wet|TK-P clean service;wet|TK-U protected reserve;wet|TK-O generator feed;safe|Final barrier;dry|Clean transfer;work|Release check'}
    cams={r['Station']:r['ID'] for r in csv.DictReader(open('primary-habitat/operations/Operational-cameras.csv',encoding='utf-8-sig'))}
    for tag,v in ok.items():
        group='FIT-'+tag;m.begin(group)
        for j,pair in enumerate(v.split(';')):
            pod(tag,j,-1 if j<3 else 1,1.95*(j%3-1),*pair.split('|'))
        refs[tag]=group
    for g in ['T11','T11x3']:
        group='FIT-'+g;m.begin(group);m.groups[group]=list(m.groups[g])
        for t in [-1,1]:
            box('steel23',1.17*t,3.43,0,.63,.66,1.84)
            for i in range(6):box('fin23',.837*t,3.43,.36+.135*i,.036,.51,.048)
            box('water23',.823*t,3.43,1.28,.064,.31,.22)
            box('ochre23',1.17*t,-3.46,0,.6,.61,.68)
            box('fin23',1.17*t,-3.46,.68,.63,.64,.07)
            box('indicator23',.858*t,-3.46,.23,.024,.29,.07)
    # Bracket anchored to the inside face above the doorway. Marker and lens face +Y.
    m.begin('CAM23')
    box('steel23',0,-4.06,2.33,.28,.04,.22)
    box('steel23',0,-3.95,2.40,.05,.18,.052)
    box('mask23',0,-3.89,2.28,.164,.18,.12)
    box('display',0,-3.792,2.30,.082,.016,.062)
    box('indicator23',.05,-3.79,2.286,.018,.02,.014)
    for row in list(m.scenes['ZR7']):
        tag,g,x,y,z,a=row[:6]
        if g not in ('SERVICE','ROOM','WET12','CLEAN12','ECLSS','T11','T11x3','MY11','PACK11','PAIR','LAB11'):continue
        if tag in refs:row[1]=refs[tag]
        if g in ('T11','T11x3'):row[1]='FIT-'+g
        if tag in cams:
            m.place(tag,'CAM23',x,y,z,a)
            u=math.radians(a)
            mounts.append([cams[tag],tag,round(x+3.78*math.sin(u),4),round(y-3.78*math.cos(u),4),3.86,a])
    assert len(mounts)==75 and len(schedule)==60
    m.shape.cache_clear()
    def output(k,header,records):
        with (D/(k+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:w=csv.writer(f);w.writerow(header.split(','));w.writerows(records)
    output('Service-bays','Room,Position,Use,Envelope type,Local X m,Local Y m,Datum,Basis',schedule)
    output('Portal-cameras','ID,Station,X m,Y m,Z m,Yaw deg',mounts)
    use={k:v for k,v in m.groups.items() if k.startswith('FIT-') or k=='CAM23'}
    assert all(isinstance(b,list)for cells in use.values()for c,b in cells)
    dif=dict(parts={k:[[c,*b]for c,b in v]for k,v in use.items()},colors={k:v for k,v in m.colors.items()if k.endswith('23')},scene=m.scenes['ZR7'])
    (D/'fit.json').write_text(json.dumps(dif,separators=(',',':')))
