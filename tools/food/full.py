"""P06 food-first case. Run from repository root. All area and crop values are projections."""
from pathlib import Path
from design import D,write,crops,load,prior,nox,cod,mushC,mushO
import csv,json,math
P=Path('tools/food')
basis=json.loads((P/'diet-basis.json').read_text())
plan=load('website/food-campus.js')
program=plan['program']
rows=list(csv.reader((P/'nutrient-inputs.csv').open()))[1:]
# Replace lettuce with turnip leaves. Missing data get no credit.
raw=[[float(r[j] or 0) for j in [2,3,4,9,6,7,8]]for r in rows]
grams=[80,102,510,283,150,109]
grams.append((3035*100-sum(x*y for x,y in zip(grams,raw[0])))/365)
names=['White flour','Dry soybeans','Potatoes','Turnip greens','Tomatoes','Peanuts','White rice']
rates=[70.7/417/20,27.9/374/20,275.7/823/20,.060*(1-raw[7][3]/100),22.2/171/20,.350/110,.01287]
HI=[70.7/235.9,27.9/79.9,275.7/479.6,12.9/13.9,22.2/44.9,.35,.50]
recover=[.72,1,1,1,1,1,.65]
opf=[1.07,1.16,1.02,1.08,1.09,1.19,1.08]
dli=[67,36.5,42.2,16.8,38.6,21.6,21.6]
days=[86,97,105,30,91,110,76]
photo=[20,12,16,16,12,12,12]
tiers=[2,2,2,3,2,2,3]
BCF=[.44,.46,.41,.40,.42,.50,.44]
nfac=[5.83,6.25,6.25,6.25,6.25,6.25,6.25]
has=[sum(p[0]==i for p in program.values())for i in range(7)]
report=[]
lots=[];schedule=[];locations=[];panels=[];nledger=[]
def sums(a):return {key:sum(r[key]for r in a) for key in ['tray','area','two','need','c','o','h','r','dm','wet','kcal','kg','water','led','protein','n','p','k']}
for i,name in enumerate(names):
    units=sorted(k for k,v in program.items() if v[0]==i)
    n=len(units)
    yield0=rates[i]*recover[i]/(1-raw[7][i]/100)
    goal=grams[i]*6/1000
    minimum=math.ceil(goal/(yield0*.8*.9*.792))
    # Every individual bay can be isolated. Equal distribution minimizes worst loss.
    trays=minimum+math.ceil(minimum/(n-1))
    assert trays-math.ceil(trays/n)>=minimum and trays<=n*10*tiers[i]
    assert trays-1-math.ceil((trays-1)/n)<minimum
    a=trays*.792
    dm=a*rates[i]*.8/HI[i]
    kg=a*yield0*.8*.9
    # Use published carbon estimates for corresponding BPC crops. Analogues use carbon fractions.
    C=a*.8*crops[i]['C'] if i in [0,1,2,4] else dm*BCF[i]*44/12
    O=C*opf[i]*32/44
    p=kg*raw[1][i]*10
    # All unconsumed material stays in the residue account. Harvest fraction is a C proxy.
    foodDM=goal*(1-raw[7][i]/100)
    h=C*foodDM/dm
    water=a*crops[i]['condensate'] if i in [0,1,2,3,4] else dm/.80*94700/481
    r=dict(name=name,g=grams[i],kg=kg,tray=trays,area=a,bays=n,tiers=tiers[i],minimum=minimum,two=1+math.ceil(minimum/20),need=1+math.ceil(minimum/(10*tiers[i])),
         days=days[i],light=dli[i],hours=photo[i],rate=yield0*1000,hi=HI[i],mill=recover[i],dryRate=rates[i]*1000,opf=opf[i],c=C,o=O,h=h,r=C-h,dm=dm,wet=dm-foodDM,
         kcal=kg*raw[0][i]*10,protein=p,water=water,led=a*dli[i]/7.2,n=p/nfac[i],p=kg*raw[24][i]*.01,k=kg*raw[25][i]*.01)
    report.append(r)
    for j,key in enumerate(units):
        active=trays//n+(j<trays%n); start=(j*24//n+3*i)%24
        schedule.append([key,name,tiers[i],active,tiers[i]*10-active,start,photo[i],dli[i],dli[i]*1e6/3600/photo[i],active*.792*dli[i]/7.2/photo[i]])
        for k in range(active):
            loc=key+'-'+('L'if k%2==0 else 'R')+str(1+k//(2*tiers[i]))+'-'+str(1+k//2%tiers[i])
            off=math.floor(days[i]*(k*n+j)/trays)
            lots.append([loc,name,off-days[i],off,off+days[i],kg*days[i]/trays])
    assert len(units)>=r['need'],(name,trays,n,r['need'])
for key,(i,n,site) in program.items():
    if i>=7:schedule.append([key,'Replant reserve',n,0,n*10,0,0,0,0,0])
    x,y=plan['centers'][key]
    sign=-1 if site=='Core' and y<0 else 1
    for s,l in [(-1,'L'),(1,'R')]:
        for j in range(5):
            tag=key+'-'+l+str(j+1)
            locations.append([tag,site,n,x+s*sign*1.19,y+sign*(j-2)*1.18,1.5308,tag+'-LOW',tag+'-WET',tag+'-HI',tag+'-Q',tag+'-L','BUS-'+key])
hrs=[]
for hour in range(24):
    lit=[z for z in schedule if (hour-z[5])%24<z[6]]
    hrs.append([hour,len(lit),sum(z[3] for z in lit),sum(z[-1] for z in lit),660*.037,sum(z[-1] for z in lit)+660*.037])
tot=sums(report)
tot.update(peak=max(z[-1] for z in hrs),energy=sum(z[-1]for z in hrs),canopy=sum(v[1]*10*.792 for v in program.values()))
tot.update(usd=tot['energy']*365*.137,oxygen=4.92+nox+cod,carbon=6.24+cod*44/32)
def gas(t,ret=.95,oxRatio=1,q=None):
    recycle=t['r']*ret
    service=recycle*32/44*oxRatio
    gross=t['o'] if q is None else t['c']*q*32/44
    # Treat any shortfall as a requirement on recovered or supplied carbon, never as a free source.
    return dict(returnC=recycle,processO=service,plantO=gross,netO=gross-service-nox-cod,
        margin=gross-service-nox-cod-4.92,needC=t['c']-recycle-6.24-cod*44/32,
        heldC=t['r']*(1-ret)*12/44,threshold=(service+nox+cod+4.92)*44/32/t['c'])
test=[(name,gas(tot,ret,ox,q))for name,ret,ox,q in [
    ('Crop-specific at 95% residue return',.95,1,None),('All residue returned',1,1,None),('90% returned',.9,1,None),('Historical chamber quotient',.95,1,prior),('Unity plant quotient',.95,1,1),
    ('Residues require 10% more oxygen',.95,1.1,None),('Historical quotient and high demand',.95,1.1,prior)]]
def diet(k):
    vals=[]
    for j,idx in enumerate(basis['idx']):
        value=sum(grams[i]*(raw[idx][i]+(raw[idx+1][i] if j in (37,38) else 0)) for i in range(7))/100
        vals.append(value*(.001 if j==7 else 1000 if j>=33 else 1))
    return vals
tot['menu']=diet(0)
nut=[]
for j,(v,m,f)in enumerate(zip(tot['menu'],*basis['tar'])):
    u=basis['units'][j];name=basis['nm'][j]
    mark='Screen only'
    if j==22:mark='Above the JSC-67378 8 mg flight ceiling. 18 mg applies only to the specified exception. Reformulation required.'
    if j in [31,32]:mark='No crop credit. Verify salt and iodine.'
    if j==7:mark='Intrinsic water only. Separate potable service.'
    if j==29:mark='Check 11 mg upper bound after processing and fortification.'
    if j in (10,19):mark='Qualified external nutrient supply required.'
    # Only milled rice changes with individual energy references, not to be interpreted as prescriptions.
    idx=basis['idx'][j]
    rice=(raw[idx][-1]+(raw[idx+1][-1] if j in (37,38) else 0))*(.001 if j==7 else 1000 if j>=33 else 1)
    male=v+rice*(3041-3035)/365;female=v+rice*(2344-3035)/365
    nut.append([name,u,v,v*6,male,m,100*male/m,female,f,100*female/f,3*(male+female),3*(m+f),mark])
def save(name,z):write(name,','.join(z[0].keys()),[r.values()for r in z])
save('Full-crops',report)
save('Full-gases',[{'Case':name,**z}for name,z in test])
write('Full-lots','Tray,Crop,First start day,First harvest day,Next harvest day,Planning usable kg per cycle',sorted(lots,key=lambda z:z[3]))
write('Full-bays','Bay,Product,Tiers,Active trays,Other trays,Local start hr,Hours,DLI mol m-2 d-1,Target PPFD,LED on kW',sorted(schedule))
write('Full-racks','Rack,Zone,Tiers,X m,Y m,Z m,Low,Wet,High,Flow,Light,Collector',sorted(locations))
write('Full-power','Hour,Bays on,Trays on,LED kW,Continuous kW,Total kW',hrs)
write('Full-nutrition','Nutrient,Unit,At 3035 kcal,Total at 18210 kcal,Male 3041,M reference,M percent,Female 2344,F reference,F percent,Mixed total,Mixed target,Notes',nut)
print('Total',tot)
print('Cases',[(k,round(z['margin'],3),round(z['needC'],3))for k,z in test])
print('Diet gaps',[(r[0],round(r[6]),round(r[9])) for r in nut if min(r[6],r[9])<100])
Path('website/settlement11.js').write_text('const HARVEST11='+json.dumps(dict(t=tot,rows=report,test=test,nut=nut,hours=hrs,plan=schedule),separators=(',',':'))+';\n')
