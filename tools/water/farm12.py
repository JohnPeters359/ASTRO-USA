"""Keep the seven P06 crop quantities. Reassign to three complete wings."""
from radial import *
old=load('outage11')
t=m11['t'];rows=m11['rows']
food=load('food-data')
program={};plan=[];racks=[];lots=[];surveys=[];buffers=[]
water=list(csv.reader(open('tools/food/nutrient-inputs.csv',encoding='utf-8-sig')))[8]
for i,r in enumerate(rows):
    r['wetFrac']=float(water[[2,3,4,9,6,7,8][i]])/100
    subset=[b for b in bays if b['crop']==i]
    r['bays']=len(subset)
    d=r['days'];one=r['kg']*d/r['tray'];total=0;daily=r['g']*.006
    target=r['light']*1e6/3600/r['hours']
    for j,b in enumerate(subset):
        k=b['tag'];n=b['n'];tier=b['tiers'];z=b['z'];X,Y=b['mid']
        program[k]=[i,tier,z]
        plan.append([k,r['name'],tier,n,10*tier-n,(j*24//len(subset)+3*i)%24,r['hours'],r['light'],target,n*.792*r['light']/7.2/r['hours']])
        for s,side in [(-1,'L'),(1,'R')]:
            for m in range(5):
                tag=k+'-'+side+str(m+1);u=s*1.19;v=(m-2)*1.18
                a,c={'W':(-v,u),'E':(v,-u),'S':(-u,-v)}[z]
                racks.append([tag,z,tier,X+a,Y+c,1.5308,*[tag+'-'+p for p in ['LOW','WET','HI','Q','L']],'BUS-'+k])
        for p in range(n):
            loc=k+'-'+('L' if p%2==0 else 'R')+str(1+p//(2*tier))+'-'+str(1+p//2%tier)
            # Distribute harvest dates within the cycle. Every occupied tray gets one phase.
            phase=math.floor(d*total/r['tray']);total+=1
            lots.append([loc,r['name'],phase-d,phase,phase+d,one])
            for x in (-.24,0,.24):
                for y in (-.3667,0,.3667):surveys.append([loc,r['name'],x,y,(1.15*(p//2%tier)+1.01) if tier==2 else (.766*(p//2%tier)+.635),target,'','',''])
    assert total==r['tray']
    def stock(off):
        a=[daily]*d
        for tag,name,_,day,_,qty in lots:
            if name==r['name'] and not tag.startswith(off):a[day]-=qty
        run=worst=0
        for n in a*2:run=max(0,run+n);worst=max(run,worst)
        return worst
    worst,key=max((stock(b['tag']),b['tag'])for b in subset)
    buffers.append([r['name'],d,daily,one,r['minimum'],total,total-max(b['n']for b in subset),stock('None'),worst,key])
def hourly():
    for j in range(24):
        on=[p for p in plan if (j-p[5])%24<p[6]]
        v=sum(p[-1]for p in on)
        yield [j,len(on),sum(p[3] for p in on),v,24.42,24.42+v]
hours=list(hourly())
t.update(peak=max(h[-1] for h in hours),energy=sum(h[-1]for h in hours),canopy=1480*.792)
def totals(off):
    frac=[1-sum(b['n']for b in bays if b['crop']==i and off in (b['tag'],b['z'],'all'))/r['tray']for i,r in enumerate(rows)]
    val=lambda key:sum(f*r[key] for r,f in zip(rows,frac))
    share=[f*r['kg']/.006/r['g'] for r,f in zip(rows,frac)]
    uptake=val('c');sc=old['solids']
    ret=.96*(uptake-sum(r['h']*min(1,s)for r,s in zip(rows,share)))
    co2=uptake-ret-t['carbon']-sc
    plant=(uptake*food['prior']-ret)*32/44
    net=plant-sc*32/44-(t['oxygen']-4.92)
    return dict(kcal=val('kcal'),share=min(share),passAll=int(min(share)>=1),factor=1.,plantCO2=uptake,residueCO2=ret,makeupCO2=max(0,co2),scrubCO2=max(0,-co2),cropNetO2=val("o")-ret*32/44-sc*32/44-(t["oxygen"]-4.92),chamberNetO2=net,chamberPct=max(0,min(100,net/4.92*100)),trimO2=max(0,4.92-net),powerKWh=val('led')+586.08)
cases=[a for a in old['cases'] if not a['case'].startswith('Isolate')]+[dict(case='Isolate '+z,**totals(z)) for z in ['W','E','S','all']]
out=[dict(off=b['tag'],crop=b['name'],traysDown=b['n'],**totals(b['tag']))for b in bays if b['z']!='C']
groups=[]
for z in 'WES':
    a=[b for b in bays if b['z']==z];trays=sum(b['n']for b in a)
    val=lambda key:sum(r[key]*n/r['tray']for n,r in zip(arms[z][1],rows))
    harvest=sum(r['kg']*r['wetFrac']*n/r['tray']for n,r in zip(arms[z][1],rows))
    groups.append([z,len(a),sum(b['tiers']*10 for b in a),trays,trays*.792,val('kcal'),val('water'),val('led')+586.08/3,harvest])
write('Wing-totals','Zone,Bays,Tray positions,Active trays,Area m2,kcal per day,Potential L per day,kWh per day,Harvest water L per day',groups)
for name,a in [('Full-crops',rows),('Bay-outages',out),('Farm-sensitivity',cases)]:write(name,','.join(a[0]),[r.values()for r in a])
def oldrows(k):return list(csv.reader(open('primary-habitat/food/'+k+'.csv',encoding='utf-8-sig')))
for name,a in [('Full-bays',plan),('Full-racks',racks),('Full-lots',sorted(lots,key=lambda l:l[3])),('Full-survey',surveys),('Full-power',hours),('Harvest-buffer',buffers)]:write(name,','.join(oldrows(name)[0]),a)
# Keep unit prices from Stage 11. Correct the number of LED and stock allowances.
cost=oldrows('Full-partial-cost')
for j,n in [(1,(660*4*2.3+1480*4*(1.1+.72))/.0254),(2,1480*12),(4,660*800/160)]:
    # Quantities below are explicit pricing allowances, not cut lists.
    cost[j][1]=n;cost[j][5]=float(cost[j][2])*n
write('Full-partial-cost',','.join(cost[0]),cost[1:])
q=[float(a[5])for a in cost[1:]];parts=[sum(q[:4]),sum(q[:4])+q[5],sum(q)]
js('farm12','HARVEST12',dict(t=t,rows=rows,groups=groups,plan=plan,program=program,hours=hours,cases=cases,out=dict(worst=min(a['kcal']for a in out)),parts=parts))
print('Peak',t['peak'],'energy',t['energy'],'harvest',sum(a[-1]for a in groups),'min oxygen',min(a['chamberPct']for a in out))
