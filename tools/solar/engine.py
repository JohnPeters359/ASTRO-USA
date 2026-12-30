"""Hourly power at the three source inputs. All internal energy units are kWh. Time in Earth hours."""
import csv, io, math, json, zipfile
from pathlib import Path
from functools import lru_cache
import numpy as np
D=Path('primary-habitat/solar')
D.mkdir(exist_ok=True)
P=D.parent/'power'
def data(stem):return json.loads(Path('website/'+stem+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def rows(file):
    with file.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def fmt(x):return round(float(x),7)if isinstance(x,(float,np.floating))else x
def save(name,headers,records):
    with (D/(name+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f);w.writerow(headers.split(','));w.writerows([[fmt(x)for x in r] for r in records])
WORLDS={'Earth':8760,'Moon':8505,'Mars':16488}
DEPTHS=(0,12,36); MD=np.array([31,28,31,30,31,30,31,31,30,31,30,31])
YIELD={34:np.array([2.65,3.39,3.95,4.40,4.40,4.66,4.72,4.63,4.47,3.68,2.99,2.27]),
   67:np.array([3.08,3.56,3.62,3.51,3.17,3.16,3.25,3.52,3.91,4.14,3.28,2.62])}
SNOW=np.array([.055,.035,.01,0,0,0,0,0,0,0,.01,.05])
PAN=.44;LEN=1.762;WID=1.134;GAP=.02;T=.03
TAU=2*math.pi; DEG=math.pi/180; EFF=.90; ETA=math.sqrt(EFF)
INV=.96; ILR=1.20; UP=.99; NSTEP=6
span=lambda n:n*(WID+GAP)-GAP
dep=lambda a:LEN*math.cos(a*DEG)+T*math.sin(a*DEG)
@lru_cache(None)
def load(w,d,mode='Full'):
    with zipfile.ZipFile(P/f'{w}-{d}in-{mode}.zip')as arc:
        with arc.open(arc.namelist()[0])as f:
            names=f.readline().decode().strip().split(',')
            a=np.loadtxt(f,delimiter=',',usecols=[0,names.index('source kW')])
    assert len(a)==WORLDS[w]and np.all(a[:,0]==np.arange(len(a)))
    return a[:,1]
def bins(w):
    n=WORLDS[w];return np.repeat(np.arange(12),MD*24)if w=='Earth'else np.arange(n)*12//n
def agg(w,q):return np.bincount(bins(w),weights=q)
def clock(w):return (np.arange(NSTEP*WORLDS[w])+.5)/NSTEP
def avg(a):return a.reshape(-1,NSTEP).mean(axis=1)
def inv(dc):return np.minimum(dc*INV,1/ILR)*UP
@lru_cache(None)
def earth_base(angle):
    # Synthetic variability. Scale to published monthly unshaded specific DC yield.
    t=clock('Earth');day=t/24;phi=40.4*DEG;ha=TAU*(day-.5)
    dec=.409*np.sin(TAU*(day-80)/365)
    elev=np.sin(phi)*np.sin(dec)+np.cos(phi)*np.cos(dec)*np.cos(ha)
    south=np.sin(phi)*np.cos(dec)*np.cos(ha)-np.cos(phi)*np.sin(dec)
    ang=angle*DEG
    inc=elev*math.cos(ang)+south*math.sin(ang)
    m=np.repeat(bins('Earth'),NSTEP);j=np.floor(day)
    cloud=1+.3*np.sin(TAU*(j+.6)/8.1)+.19*np.cos(TAU*j/3.7)+.11*np.sin(TAU*j/23)
    direct=np.maximum(0,inc)*np.maximum(0,elev)**.35*cloud
    diffuse=np.maximum(0,elev)**.65*(.6+.4*cloud)
    def normalized(a):
        return a*(YIELD[angle]*MD*NSTEP/np.bincount(m,weights=a))[m]
    beam=normalized(direct)*.67;sky=normalized(diffuse)*.33
    assert np.max(abs(agg('Earth',avg(beam+sky))/MD-YIELD[angle]))<1.e-7
    return beam,sky,np.maximum(0,elev)/np.maximum(inc,1.e-6),m
@lru_cache(None)
def earth_pitch(a,pitch):
    b,s,ratio,m=earth_base(a)
    # Identical tilted rows on a flat plane. First row sees full beam and sky.
    f=np.minimum(1,pitch/LEN*ratio)
    ct=math.cos(a*DEG)
    sky=(pitch+LEN-math.sqrt(pitch**2+LEN**2-2*pitch*LEN*ct))/(LEN*(1+ct))
    return b+s,b*(1-f)+s*(1-sky)
def earth_dc(angle,pitch,n,wide=0,extra=1.5):
    if angle==0:
        m=np.repeat(bins('Earth'),NSTEP)
        return np.where((m<2)|(m>=10),earth_dc(67,pitch,n,wide,extra),earth_dc(34,pitch,n,wide,extra))
    top,loss=earth_pitch(angle,pitch)
    occ=loss*(n-1-wide)
    if wide:occ=occ+wide*earth_pitch(angle,pitch+extra)[1]
    return top-occ/n
def earth(angle,pitch,n,wide=0,roof=False,loss=True,extra=1.5):
    m=np.repeat(bins('Earth'),NSTEP)
    dc=earth_dc(angle,pitch,n,wide,extra)
    # Incremental allowances for panel snow and roof obstructions. DC reference already has 8% system loss.
    return avg(inv(dc*(1-SNOW[m] if loss else 1)*(.97 if roof else 1)))
def cosmic(w,tracking=False,stress=False,horizon=None):
    t=clock(w);day=t/24;moon=w=='Moon'
    h=TAU*((day/(29.5306 if moon else 1.02749))%1-.5)
    mu=np.maximum(0,np.cos(h))
    if horizon is None:horizon=10 if moon and stress else 0
    seen=mu>math.sin(horizon*DEG)
    tilt=np.minimum(60*DEG,np.maximum(0,np.abs(h)-np.arccos(np.minimum(1,4.30/LEN*mu)))) if tracking else mu*0
    incidence=np.maximum(0,np.cos(np.abs(h)-tilt))
    if moon:
        # No atmospheric scattering. Derating includes thermal and environmental allowances.
        dc=1.361*incidence*.80*(.65 if stress else .92)*.94
    else:
        sol=day/1.02749;storm=(day>300)&(day<330) if stress else mu<0
        sun=.590*(1+.18*np.cos(TAU*(day/687-.03)))*.72
        frac=np.where(storm,.90,.30)
        irr=sun*((1-frac)*incidence+frac*mu*(1+np.cos(tilt))/2)
        film=1-.005*(sol%30)
        if stress:
            film=np.where(storm,.70,np.where((day>=330)&(day<340),.50,film))
        dc=irr*np.where(storm,.12,1)*film*.90*.94
    return avg(inv(dc*seen))*(.985 if tracking else 1)
def paths(need,pv):
    return np.maximum(need-pv,0),np.maximum(pv-need,0)
def cash(need,pv,rte=EFF):
    a,b=paths(need,pv);return b*rte-a
def size(w,need,unit,lots=1):
    # Least integer block count to balance every one of twelve bins with no power or energy cap.
    def score(n):return agg(w,cash(need,unit*(n*lots*PAN))).min()
    lo,hi=0,10
    while score(hi)<0 and hi<1.e6:hi*=2
    assert hi<1.e6
    while hi-lo>1:
        mid=(lo+hi)//2
        if score(mid)>=0:hi=mid
        else:lo=mid
    return hi*lots
def interval(q,h):
    z=np.cumsum(np.r_[0.,q]);u=z[h:]-z[:-h];i=int(u.argmax());return i,u[i]
def draw(need,pv):
    # Minimum starting usable energy and maximum peak-to-trough draw, ignoring kW and standing losses.
    m=np.r_[0,np.cumsum(cash(need,pv)/ETA)]
    end=int((np.maximum.accumulate(m)-m).argmax());start=int(m[:end+1].argmax())
    return max(0,-m.min()),m[start]-m[end],start,end,m[-1]
def cyclic(need,pv):
    if cash(need,pv).sum()<0:return None
    return draw(np.tile(need,2),np.tile(pv,2))[1]
def dispatch(need,pv,cap,initial):
    assert 0<=initial<=cap
    level=initial;out=[]
    for x in pv-need:
        delta=min(cap-level,x*ETA) if x>=0 else max(-level,x/ETA)
        level+=delta
        unmet=max(0,-x+delta*ETA) if x<0 else 0
        spill=max(0,x-delta/ETA) if x>=0 else 0
        out.append([level,unmet,spill])
    return np.array(out).T
