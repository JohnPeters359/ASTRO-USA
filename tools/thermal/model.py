"""Stage 15 thermal study. Run from repository root. No flight or test authorization."""
import numpy as np, math, json,csv,subprocess,ctypes as ct,tempfile,itertools,io,zipfile
from pathlib import Path
from functools import lru_cache
P=Path('tools/thermal');D=Path('primary-habitat/thermal');D.mkdir(exist_ok=True)
def read(f):return list(csv.reader(Path('primary-habitat',f+'.csv').open(encoding='utf-8-sig')))[1:]
def render(x):
    if isinstance(x,(np.integer,int)):return int(x)
    if isinstance(x,(np.floating,float)):return round(float(x),6)
    return x
def out(name,head,values):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        c=csv.writer(f);c.writerow(head.split(',')if isinstance(head,str)else head)
        c.writerows([[render(x) for x in row] for row in values])
def save(name,values):out(name,list(values[0]),[v.values()for v in values])
tau=2*math.pi;sig=5.670374419e-8
temp=tempfile.TemporaryDirectory();lib=temp.name+'/heat.so'
subprocess.run(['g++','-O3','-fPIC','-shared',str(P/'column.cpp'),'-o',lib],check=True)
run=ct.CDLL(lib).column
vec=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
run.argtypes=[ct.c_int]*3+[ct.c_double]+[vec]*5+[ct.c_double]+[vec]*4
def col(r,cap,Ti,h,F,e,dt=3600,iterations=180):
    n=len(Ti);u=lambda a:np.ascontiguousarray(a,dtype=float)
    q,s,p=[np.zeros(n)for _ in range(3)];info=np.zeros(2)
    assert len(r)==len(cap)+1 and len(h)==len(F)==n and min(r)>0
    k=run(n,len(cap),iterations,dt,u(r),u(cap),u(Ti),u(h),u(F),e,q,s,p,info)
    assert k>0 and info[1]<1e-5 and min(s)>0,(k,info,r)
    return q,s,p,k,*info
worlds=['Earth','Moon','Mars'];designs=['ZR7','ZR1'];depths=[0,.3048,.9144]
normal=np.array([[33.4,18.2],[38,21.4],[49.5,30.4],[61.9,40.3],[72.5,50.7],[81.2,60.1],[83.8,63.4],[82.7,61.7],[77.2,53.9],[64.5,43],[50,32.6],[38.2,23.8]])
mdays=np.array([31,28,31,30,31,30,31,31,30,31,30,31])
out('Purdue-normals','Month,Mean high F,Mean low F,Days',[[i+1,*v,mdays[i]] for i,v in enumerate(normal)])
# k, volumetric heat capacity, soil solar absorptance, horizontal projection, soil reservoir K
properties={'Earth':(1.3,2.0e6,.75,.78,284.15),'Moon':(.019,1.03e6,.87,.78,250.),'Mars':(.039,1.10e6,.78,.78,211.)}
areas=[];types=['Bays','Links','Hub','Airlock','Openings']
zlist={'ZR7':'CWES','ZR1':'CF'}
p7=read('water/P07-rooms');p5=read('food/ZR1-P05-Placement-register')
links=read('water/P07-passages');old=read('food/ZR1-P05-Link-modules')
assert len(p7)==82 and sum(v[2]=='R'for v in p5)==40
crown=np.array([4.9,1.5308+1.324+1.9,6.09,4.75,0.])
A={}
for design in designs:
    modern=design=='ZR7';A[design]=[]
    for z in zlist[design]:
        N=sum(v[1]==z for v in p7) if modern else (14 if z=='C'else 26)
        L=sum(float(v[5])for v in links if v[1]==z)+sum(float(v[5])for v in read('water/P07-crossings')if v[0][-1]==(z if z!='C'else 'N')) if modern else sum(float(v[9])for v in old)*N/40
        exits=4 if modern or z=='C'else 0
        # Ideal cylinders, two aperture cutouts per bay, allowance for gallery ports.
        ncore=int(z=='C')
        bay=N*(tau*2.15*8.5+tau*2.15**2-2*2.52)
        link=tau*1.9*L-(2*N+3*ncore)*2.52
        hub=ncore*(tau*2.15*(5.49+2.15)-2*2.52)
        lock=ncore*(tau*2*(5.49+2)-2*2.52)
        opened=2.52*exits+tau*1.51*3.6*ncore+5*.40*ncore
        A[design].append([bay,link,hub,lock,opened])
        areas.append([design,z,N,L,exits,bay,link,hub,lock,opened,sum(A[design][-1])])
    A[design]=np.array(A[design])
out('Envelope','Design,Zone,Bays,Link length m,Side exits,Opaque bays m2,Links m2,Hub m2,Lock m2,Open interfaces m2,Total m2',areas)
# Insulated panel allowance, no transmission through windows. External environment inputs.
def sv(t):return .61078*np.exp(17.2694*t/(237.29+t))
def climate(w,condition='Annual'):
    n={'Earth':8760,'Moon':8505,'Mars':16488}[w]
    x=np.arange(n)+.5;day=x/24;z=np.zeros(n);solar=lambda p:np.maximum(0,np.cos(p*tau))
    rh=z.copy();deep=z+properties[w][4];air=z.copy()
    if w=='Earth':
        interp=lambda v:np.interp(day,np.cumsum(mdays)-mdays/2,v,period=365)
        hi,lo=(interp((v-32)*5/9)for v in normal.T)
        air=(hi+lo)/2+(hi-lo)/2*np.cos(tau*(day-15/24))
        summer=-np.cos(tau*(day-17)/365)
        phi=math.radians(40.4);dec=.409*np.sin(tau*(day-80)/365)
        sun=820*np.maximum(0,np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.cos(tau*(day-.5)))
        h=z+14;rh=.66-.15*np.cos(tau*(day-15/24));deep+=3*np.sin(tau*(day-145)/365)
        if condition=='Weather':
            cold=(day>=13)&(day<16);hot=(day>=200)&(day<203)
            air[cold]=-28.889+4*(1+np.cos(tau*(day[cold]-15/24)));sun[cold]*=.18;h[cold]=24
            air[hot]=41+7.89*np.cos(tau*(day[hot]-15/24));sun[hot]*=1.16;rh[hot]=.43
        air+=273.15;sky=air-10;ground=air+.016*sun
    elif w=='Moon':
        light=solar(x/(29.5306*24)-.5)
        if condition=='Weather':light[:]=0.
        sun=1361*light;sky=z+3;ground=(100**4+(390**4-100**4)*light)**.25
        h=z;deep=deep if condition!='Weather' else z+105
    else:
        sol=day/1.02749;season=np.cos(tau*(day/687-.03));light=solar(sol-.5)
        sun=590*(1+.18*season)*.72*light
        air=211+16*season+29*np.cos(tau*(sol-.62));h=z+1.4
        sky=air-34;ground=air+light*35-9
        deep+=5*np.cos(tau*(day/687-.19))
        if condition=='Weather':
            dust=(day>300)&(day<330)
            sun[dust]*=.12;ground[dust]=air[dust]-6;sky[dust]+=12;h[dust]*=1.5
    return dict(n=n,air=air,sky=sky,ground=ground,h=h,deep=deep,sun=sun,rh=rh)
climate=lru_cache(None)(climate)
calcLog=[]
def section(w,case,thick,exposed,aperture,mesh=10,steps=1):
    path=climate(w,'Weather' if case=='Weather'else 'Annual')
    k,cvol,ab,proj,_=properties[w];gap=.12;rw=3.1
    if case=='Lower k':k*=.5
    if case=='Higher k':k*=2
    if case=='Drier soil':k=.55;cvol=1.35e6
    if case=='Wet soil':k=2.25;cvol=2.75e6
    if case=='Poor contact':gap=.65
    if case=='Tight contact':gap=.01
    if case=='Weak shell':rw=1.5
    if case=='Thin flank':thick*=.35
    if exposed:ab=.32;proj=.32
    if case=='Dusty skin' and exposed:ab=.65
    eps=.87 if exposed else .94
    sky=.55 if exposed else .88
    h=path['h']
    F=ab*proj*path['sun']+eps*sig*(sky*path['sky']**4+(1-sky)*path['ground']**4)+h*path['air']
    # Inside film and lumped lining. Net panel R excludes inside and outside films.
    R=[.12];cap=[28000.]
    if aperture:rw=.72
    if exposed:R.append(rw)
    else:
        dx=thick/mesh;R+=[rw+gap+dx/(2*k)]+[dx/k]*(mesh-1)+[dx/(2*k)]
        cap+=[cvol*dx]*mesh
    ti=np.full(len(F)*steps,295.15)
    v,s,p,k0,delta,err=col(R,cap,ti,np.repeat(h,steps),np.repeat(F,steps),eps,3600/steps)
    calcLog.append([w,case,thick,aperture,mesh if not exposed else 0,steps,k0,delta,err,min(p)-273.15,min(s)-273.15,max(s)-273.15])
    avg=lambda ar:ar.reshape(-1,steps).mean(axis=1)
    if not exposed:
        # 20% buried underside to deep soil through a one-metre effective path.
        v=.8*v+.2*(np.repeat(path['deep'],steps)-295.15)/(.12+rw+gap+1/k)
    return avg(v),avg(p)-273.15
def wall(w,depth,case='Annual',mesh=10,steps=1):
    dp=[round(6.09+depth-h,6)if depth and j<4 else 0 for j,h in enumerate(crown)]
    q={};flux=[];Ti=[]
    for j,thick in enumerate(dp):
        key=(thick,j==4)
        if key not in q:q[key]=section(w,case,thick,not thick,j==4,mesh,steps)
        flux.append(q[key][0]);Ti.append(q[key][1])
    c=climate(w,'Weather'if case=='Weather'else 'Annual')
    # Linear bridge screen using local terrain or outdoor air. No lunar convection.
    sink=(c['deep'] if depth else c['air'] if w=='Earth' else c['ground'])
    return np.array(flux)+.025*(sink-295.15),np.array(Ti),c
# Stage 12 and 11 timed lighting, plus Stage 14 vapor. Each power is a one-hour mean.
galley=read('galley/Galley-hours')
loads={}
for design in designs:
    modern=design=='ZR7';nz=len(zlist[design]);bays=read('water/Full-bays' if modern else 'food/Bay-plan')
    led,aux,vap,other,gains=[np.zeros((nz,24))for _ in range(5)]
    hours=np.arange(24)
    if not modern:
        oldprod={v[0]:(float(v[11]),int(v[2]))for v in read('food/Output')}
    for b in bays:
        z=zlist[design].index(b[0][2]) if modern else 1
        start,H,p=[float(b[j])for j in ((5,6,9)if modern else (4,5,8))]
        on=(hours-start)%24<H;led[z]+=on*p;aux[z]+=.37
        if not modern:
            kg,n=oldprod[b[1]];vap[1]+=kg*int(b[2])/n*(on*.8/H+(~on)*.2/(24-H))
    ref=np.array(read('water/Full-power'if modern else 'food/Hourly-power'),float)
    assert np.allclose(led.sum(axis=0),ref[:,3]) and np.allclose(aux.sum(axis=0),ref[:,4])
    wet=np.array(read('air/Moisture-profile'),float).reshape(24,4,6).mean(axis=1)
    if modern:vap[1:]=wet[:,1:4].T
    vap[0]=wet[:,4]
    # Air fans: one bank operating, duty proportional to vapor. ZR1 has smaller farm served by scaled routes.
    fans=vap/.004/3600*.45/.60
    fans[0]+=2740/3600
    fans[1:]+=2640/3600 if modern else (26*120)/3600
    crew=np.array(read('air/Crew-profile'),float)[:,2].reshape(24,4).mean(axis=1)
    gains[0]=crew/crew.mean()*.80
    # Core allowance 2.5 kW air, 1.2 water, 1.8 other, plus occupied lighting and consoles.
    other[0]=5.5+2.1*((hours>=6)&(hours<22))+.40
    for row,st in zip(read('waste/Utility-budget'),[0,7,0,10,0,13]):
        other[0]+=float(row[1])/1000*((hours-st)%24<float(row[2]))
    # Daily charging and energy release in the same system are not added twice.
    loads[design]=[np.tile(x,7) for x in (led,aux,vap,other,gains,fans)]
    loads[design][3][0]+=np.array([float(g[2])for g in galley])
    loads[design][2][0]+=np.array([float(g[3])for g in galley])
out('Internal-loads','Design,Zone,Week hour,LED kW,Farm auxiliaries kW,Total vapor kg per h,Other and galley kW,Crew kW,Fans kW',([d,z,h,*[a[j,h]for a in loads[d]]] for d in designs for j,z in enumerate(zlist[d]) for h in range(168)))
def balance(d,w,fields,case='Annual'):
    flux,surface,c=fields;n=c['n'];t=np.arange(n);base=loads[d];h=t%168
    led,aux,vap,equip,crew,fans=[x[:,h] for x in base]
    env=A[d]@flux/1000
    if case=='Lights out':
        # Six-hour lights-only trip on the coldest six-hour envelope, full vapor retained as an upper stress.
        start=np.argmin(np.convolve(env.sum(axis=0),np.ones(6),'valid'))
        led[:,start:start+6]=0
    if case=='Standby':
        led*=0;aux*=0;vap[1:]*=0;fans[1:]*=0
        equip[0]=6.5;vap[0]=base[4][0,h]*13.68/(24*.8)
    if case=='Lower gains':led*=.85
    if case=='High gains':equip[0]+=8
    # Zucrow core ventilation at 60 L/s, 65% sensible recovery, no enthalpy recovery.
    vent=np.zeros_like(env);hum=np.zeros_like(env)
    if w=='Earth':
        air=c['air']-273.15;outv=sv(air)*c['rh'];inv=sv(22)*.5
        flow=.06+(.60 if case=='Door traffic'else .06)*(t%24==12)
        vent[0]=1.19*1.006*(flow-.06*.65)*(air-22)
        hum[0]=1.19*flow*2450*.622*(outv/(99.2-outv)-inv/(99.2-inv))
    elif case=='Door traffic':
        # One recovered outer lock plus deliberate cold supply makeup sensitivity.
        vent[0]=20.092*.8*1.02*(c['ground']-295.15)/3600*(t%24==12)
    else:vent[0]=20.092*.05*.8*1.02*(c['ground']-295.15)/3600*(t%24==12)
    internal=led+aux+equip+crew+fans
    latent=vap*2450/3600
    sensible=internal-latent+env+vent
    coil=latent+hum
    pos=lambda x:np.maximum(0,x)
    heat=pos(-sensible)+pos(-coil);cool=pos(sensible)+pos(coil)
    warm=heat.sum(0);chill=cool.sum(0)
    recovered=np.minimum(warm,chill*(0 if case=='No recovery'else .75))
    electrical=warm-recovered+chill/(2 if case=='Low COP'else 3)
    reject=chill-recovered+chill/(2 if case=='Low COP'else 3)
    assert np.allclose(chill-warm,(internal+env+vent+hum).sum(0))
    assert np.allclose(reject,electrical+chill-warm)
    return dict(heat=warm,cool=chill,latent=pos(coil).sum(0),recovered=recovered,trim=warm-recovered,electric=electrical,reject=reject,wall=env.sum(0),vent=(vent+hum).sum(0),gains=internal.sum(0),fans=fans.sum(0),LED=led.sum(0),farm=aux.sum(0)+led.sum(0),supply=(internal-crew).sum(0)+electrical,raw=heat,zoneCool=cool,net=sensible,skin=surface)
if __name__=='__main__':
    for w in worlds:
        for d in depths:
            f=wall(w,d)
            q=balance('ZR7',w,f)
            print(w,d,*[round(q[k].max(),2)for k in ['heat','cool','latent','trim','electric','reject']],q['electric'].mean()*8.76)
    print('Areas',[(d,A[d].sum())for d in designs],'cycles',max(v[6]for v in calcLog))
