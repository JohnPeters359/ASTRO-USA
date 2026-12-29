"""Stage 14 ideal-gas inventory, leakage, lock events, sensible mixing and moisture."""
from cycle import *
T=295.15;Ru=8.314462618;mm=101.325/760
sat=100*10**(5.40221-1838.675/(T-31.737));vapor=.5*sat
M=[31.9988,28.0134,44.0095,18.01528]
def dens(p,j):return p*M[j]/(Ru*T)
# The geometry is a displacement proxy. Nominal ID lengths exclude bay end caps.
volumes=[]
def volume(k,z,label,r,L,f):
    volumes.append([k,z,label,r,L,f,math.pi*r*r*L,math.pi*r*r*L*f])
for b in bays:volume(b['tag'],b['z'],b['name'],2.03,8.26,.70 if b['z']=='C'else .52)
volume('HUB','C','Hub',2.03,5.49,.76)
for k,z,_,_,_,l,*_ in table('water','P07-passages'):volume(k,z,'Gallery or spine',1.78,float(l),.82)
for a in R['tunnels']:volume(a['tag'],'T','Transfer tunnel',1.78,a['length'],.82)
for l in ['Inner','Outer']:volume('AL-'+l,'N',l+' lock',1.88,(5.49-.24-.08)/2,.70)
volume('DOCK','N','Docking sleeve',1.26,3.6,.85)
V=sum(q[-1]for q in volumes);lock=volumes[-2][-1]
vol={q[0]:q[-1]for q in volumes}
zones={z:sum(q[-1]for q in volumes if q[1]==z)for z in 'CWESTN'}
write('Volume-proxy','Tag,Zone,Function,Inner radius m,Model length m,Free fraction,Gross m3,Estimated free m3',volumes)
casesP=[('Zucrow air',99.2,.2095,'Ambient proxy'),('Standard air',101.325,.2095,'Earth comparison'),('Lunar A',8.2*6.894757,.34,'Concept only'),('Lunar B',10.2*6.894757,.265,'Concept only'),('Low load',50.6625,.2095,'Structure only'),('High load',202.65,.2095,'Structure only')]
atm=[];inventory=[];losses=[]
for name,P,f,basis in casesP:
    partial=[f*(P-vapor),(1-f)*(P-vapor)-2*mm,2*mm,vapor]
    assert abs(sum(partial)-P)<1e-9
    rho=[dens(q,i)for i,q in enumerate(partial)]
    inspired=f*(P/mm-47)
    atm.append(dict(name=name,P=P,f=f,basis=basis,inspired=inspired,ppO2=partial[0],ppN2=partial[1],ppCO2=partial[2],ppWater=vapor,O2=rho[0]*V,N2=rho[1]*V,CO2=rho[2]*V,H2O=rho[3]*V))
    for z,v in zones.items():inventory.append([name,z,v,*[d*v for d in rho]])
    for leak in [.0001,.001,.005]:
        for recover in [0,.95,.99]:
            for events in [0,1,2]:
                q=V*leak;un=lock*(1-recover)*events
                losses.append([name,leak*100,recover*100,events,q,un,rho[0]*q,rho[1]*q,rho[0]*un,rho[1]*un,rho[0]*(q+un),rho[1]*(q+un),rho[0]*(q+un)*90,rho[1]*(q+un)*90,rho[2]*(q+un),rho[3]*(q+un)])
save('Atmospheres',atm)
write('Zone-inventory','Case,Zone,Free m3,O2 kg,N2 kg,CO2 kg,H2O vapor kg',inventory)
write('Gas-loss','Case,Leak pct per d,Recovery pct,Cycles per d,Leak m3 per d,Lost lock m3 per d,Leak O2 kg per d,Leak N2 kg per d,Lock O2 kg per d,Lock N2 kg per d,Total O2 kg per d,Total N2 kg per d,90d O2 kg,90d N2 kg,CO2 lost kg per d,Vapor lost kg per d',losses)
# Representative mixed control volumes. A supplied 2 mmHg is an assumed upstream condition.
# The analytical update is integrated for each 15-minute interval and for its exact mean.
# Two-person cabins plus an exercise room and dining. Reset to a periodic start using a 20-day lead-in for flowing cases.
def local(source,q,v,base=2.):
    if q==0:
        y=base+np.r_[0,np.cumsum(source*dt/(v*dens(mm,2)))]
        return max(y),max(np.convolve((y[:-1]+y[1:])/2,np.ones(4)/4,mode='valid')),y[-1]
    y=base
    for m in list(source)*20:
        eq=base+m/(q*dens(mm,2));y=eq+(y-eq)*math.exp(-q*dt/v)
    u=[];peak=y
    for m in source:
        eq=base+m/(q*dens(mm,2));a=q*dt/v;b=math.exp(-a)
        u.append(eq+(y-eq)*(1-b)/a);y=eq+(y-eq)*b;peak=max(peak,y)
    return peak,max(np.convolve(u+u[:3],np.ones(4)/4,mode='valid')),y
air=[]
outdoor=99.2*.000420/mm
for lps in (5,10,15):
    for desc,emission in [('Staggered',cc),('Paired',pc)]:
        q=lps*6*3.6
        peak,mean,_=local(emission,q,zones['C'],outdoor)
        air.append([desc,lps,q,q*24,q/zones['C'],420,peak,mean,mean*mm/99.2*1e6])
write('Earth-outside-air','Activity,L per s per crew,Supply m3 per h,Supply m3 per d,Core ACH,Intake ppm,Peak ppCO2 mmHg,Max 1h ppCO2 mmHg,Max 1h ppm',air)
mix=[];flows={}
def masking(source,windows):
    active=np.zeros(steps,bool)
    for start,end in windows:active|=(time>=start)&(time<end)
    return source*active
for tag in ('U-A3','U-A4','CQ-03','U-B4','C-A5'):
    v=vol[tag]
    if tag=='C-A5':
        normal=masking(crew[:2,1].sum(axis=0),[(10,11),(13,14),(15,16)])
        paired=masking(crowd[:2,1].sum(axis=0),[(10,11),(13,14),(15,16)])
        # Each two-person slot repeats the first pair's exercise and recovery profile.
        for s in [13,15]:
            normal[4*s:4*s+4]=normal[40:44];paired[4*s:4*s+4]=paired[40:44]
        q=420
    elif tag=='U-B4':
        normal=paired=masking(cc,[(7,8),(12,13),(18,19)]);q=260
    else:normal=paired=masking(crew[:2,1].sum(axis=0),[(0,6),(22,24)]);q=100
    flows[tag]=q
    for case,data,frac in [('One full path',normal,1),('Pair peak',paired,1),('Restricted path',normal,.5),('No flow for a day',normal,0)]:
        peak,h,_=local(data,q*frac,v)
        mix.append([tag,case,v,q*frac,2,peak,h,'Review' if h>3 else 'Below comparator'])
write('Room-mixing','Room,Case,Free m3,Clean supply m3 per h,Supply CO2 mmHg,Peak CO2 mmHg,Max 1h CO2 mmHg,3 mmHg screen',mix)
# Daily mean moisture estimates, peak transfer and projected fan work.
wet=[];wetprofiles=[]
for z in 'WESC':
    a=sum(v for k,v in moist.items() if k[2]==z) if z!='C'else co*13.68/4.92
    flow=a.max()/.004
    peak=max(a);total=sum(a)*dt
    wet.append(dict(zone=z,kgDay=total,peakKgH=peak,maxLatentKW=peak*2450/3600,avgLatentKW=total*2450/86400,
        effectiveM3H=flow,fanKW=flow/3600*.45/.60,minutesTo60=60*.1*dens(sat,3)*zones[z]/peak))
    wetprofiles.append(a)
assert abs(sum(v['kgDay']for v in wet[:3])-t['water'])<1e-5
write('Moisture-profile','Clock h,West kg per h,East kg per h,South kg per h,Crew kg per h,Coincident latent kW',zip(time,*wetprofiles,sum(wetprofiles)*2450/3600))
# Trace comparison uses a hypothetical normalized source. Exposure review requires actual substances and SMAC applicability.
trace=[]
for k in ('U-A3','U-B4','C-A5'):
    for eff in [.0,.5,.9]:
        Q=flows[k];clean=Q*eff
        trace.append([k,Q,eff,clean,math.log(2)*vol[k]*60/clean if clean else '',1/clean if clean else '','No substance-specific credit'])
write('Trace-cleanup','Room,Recirculation m3 per h,Assumed efficiency,Equivalent clean flow m3 per h,Decay half time min,Steady mg per m3 at 1 mg per h,Limit',trace)
if __name__=='__main__':
    print('Volume',V,zones,lock)
    for x in atm:print(x['name'],*[round(x[k],3)for k in ['P','inspired','ppO2','O2','N2']])
    print('Base loss',next(a for a in losses if a[:4]==['Lunar A',.1,95,1]))
    print('Earth',air[2])
    for q in mix[-8:]:print(*q[:2],round(q[6],3))
    for q in wet:print(q['zone'],*[round(v,2)for v in list(q.values())[1:]])
    print('Peak kg/h',sum(wetprofiles).max())
