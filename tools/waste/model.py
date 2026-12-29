"""Resource boundaries, ZR7 P07. All cases are estimates for six crew."""
import csv, json, heapq, math
from pathlib import Path
from collections import defaultdict
D=Path('primary-habitat/waste');D.mkdir(exist_ok=True)
def load(n):return json.loads(Path('website/'+n+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def table(k):return list(csv.reader(Path('primary-habitat/water/'+k+'.csv').open(encoding='utf-8-sig')))[1:]
def write(k,head,rows):
    with (D/(k+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f);w.writerow(head.split(',')if isinstance(head,str)else head)
        for r in rows:w.writerow([round(i,8) if isinstance(i,float) else i for i in r])
def save(k,rows):write(k,list(rows[0]),[i.values()for i in rows])
H=load('farm12');R=load('radial12');W=load('water12')
t=H['t'];crops=H['rows'];prior=load('food-data')['prior']
dry=.234;solid=dry*.4189*44/12
crew=6.24;breath=4.92;liq=t['carbon']-crew;ox=t['oxygen']-breath
def calc(name='P07',ret=.96,sol=.9,stock=0,loss=0,off='',liquid=True,extra=True,oxy=1):
    share=[1-sum(b['n']for b in R['bays']if b['crop']==i and off in ('all',b['z'],b['tag']))/r['tray']for i,r in enumerate(crops)]
    source=crew+liq*liquid+solid*sol
    def flow(rate):
        uptake=used=held=rejected=kcal=short=food=holdkg=lostkg=0.
        for f,r in zip(share,crops):
            f*=rate;a=f*r['kg'];q=.006*r['g'];unit=r['h']/q
            lost=a*loss;kept=a-lost;meal=min(q,kept);spare=(kept-meal)*stock
            kcal+=r['kcal']*kept/r['kg'];short+=q-meal;food+=meal
            used+=unit*meal;held+=unit*spare;rejected+=unit*lost
            holdkg+=spare;lostkg+=lost;uptake+=r['c']*f
        available=uptake-used-held-rejected
        back=ret*available
        delta=uptake-source-back
        return delta,uptake,available,back,used,held,rejected,kcal,short,food,holdkg,lostkg
    factor=1.;full=flow(1)[0]
    if not extra and full>0:
        lo=0.;hi=1.
        for _ in range(60):
            mid=(lo+hi)/2
            if flow(mid)[0]>0:hi=mid
            else:lo=mid
        factor=lo
    delta,U,A,B,E,Held,L,K,S,F,holdkg,lostkg=flow(factor)
    O=U*prior*32/44;process=(B*oxy+solid*sol)*32/44+ox*liquid;net=O-process
    assert abs(U-E-Held-L-(A-B)-B)<1e-7 and abs(U-source-B-delta)<1e-7
    return dict(case=name,off=off or 'none',cropFraction=ret,solidsFraction=sol,stockFraction=stock,storageLoss=loss,liquidOnline=int(liquid),oxygenFactor=oxy,makeupEnabled=int(extra),yieldScale=factor,
        uptake=U,menuEq=E,foodHeldEq=Held,foodLostEq=L,available=A,cropReturned=B,unreturned=A-B,crewCO2=crew,liquidCO2=liq*liquid,solidsCO2=solid*sol,makeupCO2=max(0,delta),removeCO2=max(0,-delta),fullRateGap=max(0,full),
        grossO2=O,processO2=process,netO2=net,netPct=max(0,min(100,net/breath*100)),addO2=max(0,breath-net),excessO2=max(0,net-breath),usableKcal=K,menuKg=F,replaceKg=S,heldKg=holdkg,lostKg=lostkg)
cases=[calc(),calc('95% crop',ret=.95),calc('99% crop',ret=.99),calc('No solids credit',sol=0),calc('All solids',sol=1),calc('All crop',ret=1),calc('Theoretical ceiling',1,1),calc('Store all surplus',stock=1),calc('Store half',stock=.5),calc('5% storage loss',loss=.05),calc('10% storage loss',loss=.10),calc('Store remaining after 5% loss',loss=.05,stock=1),calc('No makeup',extra=False),calc('10% more oxidation',oxy=1.1),calc('No process returns',0,0,liquid=False),calc('No process or makeup',0,0,liquid=False,extra=False),calc('No crew waste gas',sol=0,liquid=False),calc('Full biological outage',0,0,off='all',liquid=False)]+[calc('Isolate '+z,off=z)for z in 'WES']
save('Daily-balances',cases)
missions=[]
for row in cases:
    for d in (14,30,90,365):
        missions.append(dict(case=row['case'],days=d,**{k:row[k]*d for k in ['makeupCO2','removeCO2','addO2','excessO2','heldKg','lostKg','replaceKg']},externalC=row['makeupCO2']*d*12/44))
save('Mission-stocks',missions)
res=[]
for rr in (0,.85,.9,.95,.96,.97,.98,.99,1):
    for ss in (0,.5,.9,1):
        for store,loss in [(0,0),(1,0),(0,.05),(0,.1)]:
            a=calc('Sensitivity',rr,ss,store,loss)
            res.append({k:a[k]for k in ['cropFraction','solidsFraction','stockFraction','storageLoss','makeupCO2','addO2','excessO2','netPct','replaceKg']})
save('Recovery-grid',res)
# The mass not eaten includes all biomass except the menu. Do not read P07 "wet" as a wet mass.
ledger=[];wings=[]
for r in crops:
    q=.006*r['g'];e=q/r['kg'];ed=r['kg']*(1-r['wetFrac'])
    ledger.append([r['name'],r['dm'],r['dm']-ed,ed,e*ed,(1-e)*ed,r['c'],r['h'],r['h']*(1/e-1),r['c']-r['h']/e]+[u*r[k]for k in 'npk'for u in (1,e,1-e)])
ledger.append(['Total',*map(sum,zip(*(r[1:]for r in ledger)))])
write('Crop-exports','Crop,Total dry kg,Field and handling dry kg,Edible dry kg,Menu dry kg,Surplus dry kg,Uptake CO2 eq kg,Menu CO2 eq kg,Surplus CO2 eq kg,Field and handling CO2 eq kg,'+','.join(k+' '+j+' g'for k in 'NPK'for j in ['edible','menu','surplus']),ledger)
lots=table('Full-lots')
for z in 'WES':
    for i,r in enumerate(crops):
        d=r['days'];trays=[0]*d
        for tag,c,_,phase,*_ in lots:
            if tag.startswith('F-'+z)and c==r['name']:trays[int(phase)]+=1
        unit=ledger[i][2]*d/r['tray']
        # Independent maximum for each cultivar, summed as an upper bound.
        q=max(sum((trays*2)[j:j+3])for j in range(d))
        wings.append([z,r['name'],sum(trays),unit,unit*sum(trays)/d,q,unit*q,unit*q*1.15])
write('Harvest-holds','Wing,Crop,Trays,Dry residue kg per tray,Daily dry kg,Maximum trays in 3 days,Max dry kg in 3 days,With 15 percent kg',wings)
fullpeak=0.;surpluspeak=0.
for r in crops:
    d=r['days'];qty=[0]*d
    for _,n,_,j,*_ in lots:
        if n==r['name']:qty[int(j)]+=r['kg']*d/r['tray']
    peak=max(sum((qty*2)[j:j+3])for j in range(d))
    fullpeak+=peak;surpluspeak+=max(0,peak-r['g']*.018)
reject=W['cases'][0]['rejected'];allwater=W['cases'][0]['collected']
# Two independent sets at C-A3 plus separate technical receivers at C-A4. Capacities are usable after freeboard.
holds=[
['UR','Urine','C-A3','L',9,2,40,'1.50 kg per seat-day at 1 kg/L. No flush water.'],
['HY','Hygiene','C-A3','L',2.4,2,12,'Full minimum use collected. Local fallback for WW-H.'],
['FS','Separate solids','C-A3','kg wet',1.17,2,6,'0.234 kg dry at 20% dry fraction. Liners excluded.'],
['RJ','Technical reject','C-A4','L',reject,3,150,'Only at 98% capture and 98% technical yield.'],
['PK','Edible rejects','PK-01','kg',sum(r['kg']-.006*r['g']for r in crops),2,math.ceil(1.15*surpluspeak),'Three days pooled by food with existing timing stocks. Test total quarantine separately.',surpluspeak]]
for z,n in zip('WES',['West','East','South']):
    peak=sum(r[6] for r in wings if r[0]==z)
    holds.append(['CR-'+z,n+' residues','Wing '+z,'kg dry',sum(r[4] for r in wings if r[0]==z),2,math.ceil(peak*1.15),'Sum of crop maxima over a rolling 3-day window. Wet mass and space open.',peak])
for h in holds:
    if len(h)==8:h.append(3*h[4])
write('Collection','ID,Stream,At,Unit,Mean per day,Independent sets,Usable each,Limit,Three day design quantity,Required with margin,Usable after one failed,Spare after one failed',[[*h,h[8]*1.15,(h[5]-1)*h[6],(h[5]-1)*h[6]-h[8]*1.15]for h in holds])
trials=[]
for test,fail,fill,holdall,quarantine,shutdown in [('All available',0,0,0,0,0),('One set out per stream',1,0,0,0,0),('One out and 20% occupied',1,.2,0,0,0),('All condensate rejected',1,0,1,0,0),('Hold full harvest',1,0,0,1,0),('All biology off',1,0,0,0,1)]:
    for k,label,at,u,q,n,v,_,base in holds:
        if shutdown and k not in ['UR','HY','FS']:q=base=0
        if k=='RJ'and holdall:q=allwater;base=q*3
        if k=='PK'and quarantine:q=t['kg'];base=fullpeak
        free=(n-fail)*v*(1-fill);req=base*1.15
        trials.append([test,k,u,q,free,req,free-req,'No new flow'if not q else 'HOLD'if req>free else 'Fits mass or volume',free*24/q if q else ''])
write('Outage-tests','Case,Stream,Unit,Mean per day,Starting free,72h need with 15 percent,Spare,Screen,Raw hours at mean rate',trials)
# Centreline paths with all unrelated rooms removed. Actual pipe or cart clearances are unverified.
rooms={r['tag']:tuple(r['mid'])for r in R['bays']};centers=set(rooms.values());graph=defaultdict(dict)
for x,y,X,Y in R['links']:
    u=(x,y);v=(X,Y);graph[u][v]=graph[v][u]=math.dist(u,v)
def path(k):
    start=rooms[k];end=rooms['C-A4'];q=[(0,[start])];seen=set()
    while q:
        d,p=heapq.heappop(q);u=p[-1]
        if u==end:return p
        if u in seen:continue
        seen.add(u)
        for v,m in graph[u].items():
            if v==end or v not in centers:heapq.heappush(q,(d+m,p+[v]))
    raise ValueError(k)
routes=[]
def add(k,src,description,kind,pts,note):
    pts=list(map(tuple,pts))
    assert pts[0]==rooms[src]and pts[-1]==rooms['C-A4'] and not centers.intersection(pts[1:-1])
    length=sum(graph[a][b]for a,b in zip(pts,pts[1:]))
    routes.append(dict(tag=k,source=src,name=description,service=kind,points=pts,length=length,note=note))
for l in W['lines']:
    if l['id']in ['RJ-T','WW-H','RJ-L']:add(l['id'],l['src'],l['use'],'Isolated line',l['points'],next(a[8] for a in W['runs'] if a[0]==l['id']))
for k,src,n,b in [('FS','C-A3','Separate crew solids','Dedicated sealed receiver. No mixing with urine.'),('UR','C-A3','Urine','Dedicated receiver independent of hygiene drains.'),('PK','PK-01','Held food','Hold rejected lots separately by allergen and lot.'),('GL','U-B4','Galley rejects','Weigh leftovers separately. Stop if no secure space remains.')]:
    add(k,src,n,'Contained transfer',path(src),b)
for b in R['bays']:
    if b['z']!='C':add(b['tag'],b['tag'],b['name'],'Contained transfer',path(b['tag']),'Close the lot at source. Hold locally if the tunnel is isolated. Keep food and crew movement separate.')
write('Transfer-routes','ID,From,To,Service,Type,Distance m,Restriction,XY centerline m',[[r['tag'],r['source'],'C-A4',r['name'],r['service'],r['length'],r['note'],json.dumps(r['points'])]for r in routes])
if __name__=='__main__':
    for v in cases:print(v['case'],*(round(v[k],4)for k in ['makeupCO2','removeCO2','netPct','addO2','replaceKg','usableKcal']))
    print(ledger[-1],[(h[0],h[6]) for h in holds])
