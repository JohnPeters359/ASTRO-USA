"""Rebuild the P05 food and atmosphere planning case. Python stdlib only."""
from itertools import combinations
from pathlib import Path
import csv,json,math
D=Path("primary-habitat/food")
def load(f):
    return json.loads(Path(f).read_text().split("=",1)[1].strip().rstrip(";"))
def write(f,h,rows):
    with (D/(f+'.csv')).open('w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp); w.writerow(h.split(','))
        for r in rows:w.writerow([round(v,8) if isinstance(v,float) else v for v in r])

# Table 1 totals over the full BPC envelope. Table 2 light levels are a separate fixture sizing comparison.
fields='name days dry carbon water dli hours factor ndb kcal protein moisture cycle density day night recovery'.split()
raw=[
 ('Wheat',417,70.7,363.2,33427,67,20,1.07,'20080',340,13.21,10.74,86,1600,24,20,.72),
 ('Soybean',374,27.9,132.3,27013,36.5,12,1.16,'16108',446,36.49,8.54,97,16,26,20,1),
 ('Potato',823,275.7,720.5,63085,42.2,16,1.02,'11352',77,2.05,79.25,105,6.4,20,16,1),
 ('Lettuce',114,12.9,20.5,4048,16.8,16,1.08,'11253',15,1.36,94.98,30,19.2,23,23,1),
 ('Tomato',171,22.2,67.5,16125,38.6,12,1.09,'11529',18,.88,94.52,91,6.4,26,20,1)]
area=2*.72*1.10*10
crewO=4.92
crewC=6.24
def crop(row):
    d=dict(zip(fields,row))
    c=d['carbon']/(20*d['days'])
    mass=d['dry']/(20*d['days'])*(d['recovery']/(1-d['moisture']/100))
    return dict(**d,C=c,O=c*d['factor']*32/44,kg=mass,K=mass*10*d['kcal'],P=mass*10*d['protein'],
        condensate=d['water']/(20*d['days']),ppfd=d['dli']*1e6/(3600*d['hours']),led=d['dli']/7.2)
crops=list(map(crop,raw))
def calc(bays,avail=.9,op=None,otherO=0,otherC=0):
    a=[n*area*avail for n in bays]
    def total(k):return sum(m*c[k] for m,c in zip(a,crops))
    co=total('C')
    ox=total('O') if op is None else co*op*32/44
    # First two bounds give potential. Third limits net plant output to the oxygen sink.
    supply=crewC+otherC
    demand=crewO+otherO
    can=min(1,supply/co) if co else 0
    f=min(can,demand/ox) if ox else 0
    # A commissioning target, never immediate compensation. Solve the two seasonal planted shares.
    # S is soybean CO2, B is the remainder of the portfolio at a fixed internal ratio.
    sc=a[1]*crops[1]['C']
    bc=co-sc
    qS=crops[1]['factor']
    qB=(ox*44/32-sc*qS)/bc if bc else qS
    so=(demand*44/32-supply*qB)/(qS-qB) if abs(qS-qB)>1e-9 else -1
    feasible=op is None and sc>0 and bc>0 and 0<=so<=sc and 0<=supply-so<=bc
    fs=so/sc if feasible else f
    fb=(supply-so)/bc if feasible else f
    active=[x*(fs if i==1 else fb) for i,x in enumerate(a)]
    def dispatch(k):return sum(m*c[k] for m,c in zip(active,crops))
    plantC=dispatch("C")
    plantO=dispatch("O") if op is None else plantC*op*32/44
    return dict(m2=sum(a),capC=co,capO=ox,q=(ox*44/(co*32) if co else 0),potential=ox*can,
        target=demand,feed=supply,frac=f,used=sum(active),plantO=plantO,plantC=plantC,
        trimO=max(0,demand-plantO),trimC=max(0,supply-plantC),calories=dispatch('K'),protein=dispatch('P'),
        fullKcal=total('K'),led=dispatch('led'),lit=total('led'),water=dispatch('condensate'),
        fullWater=total('condensate'),extraForAll=max(0,co-supply),balanced=feasible,soy=fs,base=fb,active=active)
def lost(b,i):
    return [v-int(j==i) for j,v in enumerate(b)]
def search():
    # Two or more independent bays per crop. Cap perishable salad and tomato at two each.
    rows=[]
    for x,y in combinations(range(2,21),2):
        b=[x,y-x,22-y,2,2]
        if min(b)<2:continue
        cases=[calc(lost(b,i)) for i in range(-1,5)]
        n=cases[0]
        wo,wc,p=[min(r[k] for r in cases)for k in ('capO','capC','potential')]
        ok=wo>=1.20*crewO and wc>=1.20*crewC and p>=1.005*crewO and all(r['balanced'] and max(r['soy'],r['base'])<=.95 for r in cases)
        rows.append((ok,n['calories'],b,wo,wc,p))
    return sorted(rows,reverse=True)
rows=search()
best=rows[0][2]
normal=calc(best)
if __name__=='__main__':print(len(rows),sum(x[0] for x in rows),rows[:2],normal)


from itertools import product
tray=area/20
def lattice():
    targets=[round(x/tray) for x in normal['active']]
    trials=[]
    for b in product(*[range(n-2,n+3)for n in targets]):
        c,o=[sum(k*tray*y[j] for k,y in zip(b,crops)) for j in ('C','O')]
        if c<=crewC and o>=crewO:trials.append((crewC-c+o-crewO,b))
    return min(trials)[1]
trays=lattice()
prior=540/739*44/32
def schedules():
    cfg=load("website/zucrow-food.js")
    positions=sorted([b['tag'] for b in cfg['layout']['bays'] if b['tag'].startswith('F-')])
    assert len(positions)==26
    assign={};light=[];lots=[];cohorts=[];sums=[]
    # Disperse crops between rows with a stride coprime to 26.
    order=[positions[i*9%26] for i in range(26)]
    for i,(n,c,t) in enumerate(zip(best,crops,trays)):
        group=order[:n];del order[:n]
        for j,tag in enumerate(group):
            start=(j*24//n+i*5)%24
            active=t//n+(j<t%n)
            assign[tag]=dict(i=i,start=start,active=active)
            light.append([tag,c['name'],active,20-active,start,c['hours'],c['dli'],c['ppfd'],active*tray*c['led']/c['hours'],active*tray*c['led']])
            # Alternate walls and levels. Use up to 18 active trays per module in this candidate.
            for h in range(20):
                k=(h//2)%2
                unit=tag+'-'+('L' if h%2==0 else 'R')+str(1+h//4)
                lot=unit+'-'+('B' if k==0 else 'T')
                ison=h<active
                ix=h*n+j
                if ison:
                    assert ix<t
                    off=math.floor(c['cycle']*ix/t)
                    lots.append([lot,tag,c['name'],c['cycle'],off-c['cycle'],off,c['cycle']+off,round(c['density']*tray),c['kg']*tray*c['cycle']])
                for u in [-.24,0,.24]:
                    for v in [-.3667,0,.3667]:
                        cohorts.append([lot,c['name'],int(ison),round(1.19*(-1 if h%2==0 else 1)+u,4),round((h//4-2)*1.18+v,4),1.01+1.15*k,c['ppfd'],'','','',''])
        a=t*tray
        sums.append([c['name'],n,t,a,normal['active'][i],a*c['C'],a*c['O'],a*c['kg'],a*c['K'],a*c['P'],a*c['led'],a*c['condensate'],a*7/c['cycle']])
    assert not order and len(lots)==sum(trays) and max(z['active'] for z in assign.values())<=18
    # Hourly provisioning, no synthesis of hourly plant gas measurements.
    hourly=[]
    for h in range(24):
        lit=[r for r in light if (h-r[4])%24<r[5]]
        lamps=sum(r[8] for r in lit)
        allLED=sum(r[8]*20/r[2] for r in lit)
        hourly.append([h,len(lit),sum(r[2]for r in lit),lamps,9.62,lamps+9.62,allLED+9.62])
    write('Bay-plan','Bay,Crop,Active trays,Idle trays,Local on h,Hours,DLI,PPFD target,LED on kW,kWh per day',sorted(light))
    write('Canopy-survey','Tray,Planned crop,Active,Local X m,Local Y m,Deck height m,Target micromol per m2 per s,Actual,Date,Meter,Review',cohorts)
    write('Rolling-harvest','Tray,Bay,Crop,Cycle days,Start relative to arrival d,First lot d,Next lot d,Nominal starts or seeds,Comparable edible kg per lot',sorted(lots,key=lambda r:r[5]))
    write('Hourly-power','Local hour,Bays lit,Trays lit,LED kW,Pump and controls kW,Candidate kW,All 520 lit by schedule kW',hourly)
    write('Output','Crop,Bays,Whole trays,Planted m2,Exact solve m2,CO2 fixed kg per d,O2 released kg per d,Food kg per d,kcal per d,Protein g per d,LED kWh per d,Condensate L per d,Start m2 per week',sums)
    write('Trials','Crop,BPC operating days,Edible DM kg,CO2 fixed kg,Condensate L,DLI comparison,Hours design,OPF mol per mol,NDB,kcal per 100g,Protein g per 100g,Moisture percent,Cycle d,Plants or seeds per m2,Day C,Night C,Milling fraction,C kg CO2 m-2 d-1,O kg O2 m-2 d-1,Equivalent kg m-2 d-1,kcal m-2 d-1,Protein g m-2 d-1,Condensate L m-2 d-1,PPFD target,kWh m-2 d-1',[c.values()for c in crops])
    write('Allocation-search','Pass,kcal per d continuous,Wheat,Soybean,Potato,Lettuce,Tomato,Minimum O2 capacity kg per d,Minimum CO2 capacity kg per d,Minimum O2 at equal shares with crew carbon kg per d',[[ok,k,*b,wo,wc,p] for ok,k,b,wo,wc,p in rows])
    return assign,sums,hourly

mushC=53.5*86400/1e9
mushO=mushC*32/44
nox=65.88*4.57/1000
cod=8.52*(4.4-.55)/1000
def cases():
    results={'Crew only':normal}
    for j,c in enumerate(crops):results['One '+c['name'].lower()+' bay down']=calc(lost(best,j))
    results.update({'Historical ratio':calc(best,op=prior),'One to one':calc(best,op=1),
            '20 kg fungal proxy isolated':calc(best,otherO=20*mushO),
            '20 kg proxy with qualified CO2 return':calc(best,otherO=20*mushO,otherC=20*mushC),
            'Oxidation loads and isolated fungi':calc(best,otherO=20*mushO+nox+cod,otherC=cod*44/32),
            'No crops':calc(best,0)})
    write('Air-cases','Case,'+','.join(list(normal)[:-1]+[c['name']+' m2' for c in crops]),[[k,*list(r.values())[:-1],*r['active']] for k,r in results.items()])
    return results
def cost(energy):
    # Exposed profile geometry plus horizontal support allowance. Price references from Stage 10.
    priced=[['Posts',8*1.15*260/.0254,'in',.45,'C1'],['Tier support allowance',8*(1.10+.72)*260/.0254,'in',.45,'C1'],
        ['Cut ends',24*260,'cuts',3,'C1'],['Circulation including spares',273,'pump',51.02,'C4'],
        ['Dimmable lighting allowance',260*800/160,'160 W equivalent',266.67,'C6']]
    labor=[['Frame and shelf preparation',260*6,'student eligible h',31.87,'C9'],['Tag and inventory',260*2,'student eligible h',31.87,'C9'],
           ['Power and wet service review',260*4,'qualified h',46.08,'C9']]
    hold=[['Removable root tray and liner',520],['Separate reservoir and spill containment',260],['Frame joint, restraint and support kit',260],['Drain and isolation kit',260],
      ['Protected driver and local disconnect',260],['Flow, low, leak, return and light interface kit (cross-reference RACK)',260],
      ['Bay collector (cross-reference BUS)',26],['Paired gas and airflow metering package',26],['Isolated M-B8 casework',6],['U-A5 service or work station',6],['PK-01 handling or hold station',6],
      ['Independent air and drain zone',3],['ECLSS backup and power allocation',1]]
    def subtotal(L):return sum(n*p for _,n,_,p,_ in L)
    parts=subtotal(priced)
    write('Rack-costs','Item,Quantity,Unit,Unit USD,Partial extended USD,Reference',
        [[a,n,u,p,n*p,r] for a,n,u,p,r in priced+labor]+[[a,n,'each','','','Open / quote or reconcile separately'] for a,n in hold])
    return dict(material=parts,student=parts+subtotal(labor[-1:]),paid=parts+subtotal(labor),annual=energy*.137*365)
def build():
    assign,sums,hourly=schedules()
    energy=sum(r[-2]for r in hourly)
    totals=dict(zip(['bays','count','area','continuous','C','O','kg','kcal','protein','led','condensate','weekly'],map(sum,list(zip(*sums))[1:])))
    totals.update(kwh=energy,peak=max(r[-2]for r in hourly),full=sum(r[-1]for r in hourly),fullPeak=max(r[-1]for r in hourly))
    print(totals,cost(energy))
    doc=dict(crops=crops,bays=best,assign=assign,selected=trays,totals=totals,hours=hourly,cases=cases(),summary=sums,prior=prior,expenses=cost(energy))
    Path('website/food-data.js').write_text('const FOOD11='+json.dumps(doc,separators=(',',':'))+';\n')
if __name__=='__main__':build()
