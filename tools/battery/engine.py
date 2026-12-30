"""Stage 18. Hourly energy storage at the Stage 16 AC source boundary. kWh and kW."""
import csv,io,zipfile,math,json,hashlib
from pathlib import Path
from functools import lru_cache
import numpy as np
D=Path('primary-habitat/battery'); D.mkdir(exist_ok=True)
S=D.parent/'solar'; P=D.parent/'power'
WORLDS={'Earth':8760,'Moon':8505,'Mars':16488}
COVERS=(0,12,36)
RTE=.85
ETA=math.sqrt(RTE)
F=.80*.80*.90  # access window, retained state of health, temperature multiplier
def up(a,q):return math.ceil(a/q-1e-10)*q
def rows(path):
    with path.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def save(k,h,values):
    with (D/(k+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        x=csv.writer(f);x.writerow(h.split(','))
        for row in values:
            assert len(h.split(','))==len(row),(k,len(row),row)
            x.writerow([round(float(a),6)if isinstance(a,(float,np.floating))else a for a in row])
@lru_cache(None)
def source(w,d):
    with zipfile.ZipFile(S/f'{w}-{d}in-PV17.zip')as z:
        a=np.loadtxt(z.open(z.namelist()[0]),delimiter=',',skiprows=1)
    assert len(a)==WORLDS[w] and (a[:,0]==np.arange(len(a))).all()
    return a[:,2],a[:,3],a[:,4],a[:,9],a[:,10]
def sums(a,h):
    p=np.cumsum(np.r_[0.,a,a[:h-1]])
    return p[h:]-p[:-h]
def curve(q,p,pcs,rte=RTE):
    # Compute the maximum circular fall in stored energy, with the AC charging bottleneck included.
    # A repeating solution needs nonnegative net energy and enough AC discharge power.
    e=math.sqrt(rte);x=p-q;step=np.minimum(x.clip(min=0),pcs)*e-(-x).clip(min=0)/e
    net=step.sum()*e;bad=max(0,-x.min()-pcs)
    if net<-.001 or bad>.00001:return net,bad,None,None,None
    path=np.cumsum(np.r_[0.,step,step])
    drop=np.maximum.accumulate(path)-path
    b=int(np.argmax(drop));a=int(np.argmax(path[:b+1]))
    return net,bad,float(drop[b]),a%len(q),b-a
def run(q,p,cap,pcs,rte=RTE,initial=None,backup=0.):
    """PV first, symmetric PCS then backup to load only. Return endpoint SOC, input, output, spill, backup, gap."""
    e=math.sqrt(rte);s=cap if initial is None else initial
    assert 0<=s<=cap and 0<rte<=1
    out=[]
    for x in (p-q).tolist():
        c=min(x,pcs,max(0.,cap-s)/e)if x>0 else 0.
        b=min(-x,pcs,s*e)if x<0 else 0.
        s=max(0.,min(cap,s+c*e-b/e))
        spill=max(0,x-c);need=max(0,-x-b);a=min(need,backup)
        out.append((s,c,b,spill,a,need-a))
    return np.array(out).T
def recurring(q,p,cap,pcs,rte=RTE,backup=0.):
    # Exact fixed point of the bounded one-record storage map.
    e=math.sqrt(rte);x=p-q
    delta=np.minimum(x.clip(min=0),pcs)*e-np.minimum((-x).clip(min=0),pcs)/e
    s=cap if sum(delta)>=0 else 0.
    for dx in delta.tolist():s=min(cap,max(0,s+dx))
    out=run(q,p,cap,pcs,rte,s,backup)
    assert abs(s-out[0,-1])<.001,(s,out[0,-1])
    return s,out
def supply(w,d,label):
    q,p,bad,stress,crit=source(w,d)
    if label=='Adverse':p=bad
    if label=='Snow':
        assert w=='Earth';p=p.copy();p[-336:-264]=0
    if label=='One field':
        assert w=='Earth';p=p-.5*source('Earth',0)[1]
    if label=='No upper PV':p=source('Earth',0)[1]
    if label=='Stress':q=stress
    if label=='Stress + adverse':q=stress;p=bad
    if label=='Core only':q=crit;p=p*0
    if label=='No PV':p=p*0
    return q,p
