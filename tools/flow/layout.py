"""Stage 20. P11 air domains, in local metres with z measured up from the deck."""
from pathlib import Path
import math,csv,hashlib,io,json,zipfile
import numpy as np
from scipy.ndimage import label
P=Path('primary-habitat')
D=P/'flow';D.mkdir(exist_ok=True)
def read(path):
    with (P/(path+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def save(name,rows):
    assert len(rows)
    with (D/(name+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader()
        for r in rows:w.writerow({k:round(float(v),9)if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def arcwrite(z,name,b):
    z.writestr(zipfile.ZipInfo(name,(2026,12,30,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
def sha(b):return hashlib.sha256(b).hexdigest()
def verify():
    for a in read('reinforce/P11-CFD'):
        b=(P/a['Path relative to primary-habitat']).read_bytes()
        assert len(b)==int(a['Bytes'])and sha(b)==a['SHA256'],a
    k=read('reinforce/P11-register')[0]
    with zipfile.ZipFile(P/'reinforce'/k['Archive'])as z:
        assert sha(z.read(next(a for a in z.namelist()if a.endswith('.step'))))==k['STEP SHA256']
    assert int(k['Solids'])==19626 and int(k['Groups'])==465
    assert all(abs(float(r['P11 m'])-.17)<1e-8 for r in read('reinforce/P11-closures'))
    assert len(read('reinforce/P11-zones'))==269
    assert len(cad['scene'])==465
    for r,(tag,k,x,y,z,yaw,*_)in zip(read('solar/P09-placements'),cad['scene']):
        assert tag==r['Tag']and k==r['Group']and np.allclose([x,y,z,yaw],[float(r[j])for j in ['X m','Y m','Z m','Yaw deg']],atol=.0001)
cad=json.loads(Path('website/cad12.js').read_text().split('=',1)[1].strip(';\n'))
rooms={a['Tag']:a for a in read('solar/P09-rooms')}
items={t:next(q[1]for q in cad['scene']if q[0]==t and q[1]not in ['RC','RW','RE','RS','SUPPORT']) for t in rooms}
empty={t:float(a['Occupied m3'])for t,a in zip(['Inner','Outer'],read('reinforce/P11-air'))}
paths=read('air/Paths')
local={r['ID']:float(r['Capacity per item'])for r in read('air/Equipment')if r['Item']=='Local sealed loop'}
cycles={r['Bay']:r for r in read('air/Bay-cycles')}
lighting={r['Bay']:r for r in read('water/Full-bays')}
def bounds(t):
    return {'Inner':(-2.575,-.085),'Outer':(.085,2.575),'Open':(-2.575,2.575),'HUB':(-2.03,2.03)}.get(t,(-4.08,4.08))
def coord(t):
    if t in rooms:
        a=rooms[t];return tuple(float(a[k])for k in ['X m','Y m','Shell yaw deg'])
    return (0,41.495,0)if t in ['Inner','Outer','Open']else (0.,0.,0.)
def global_pos(t,v):
    x,y,a=coord(t);c=math.cos(math.radians(a));s=math.sin(math.radians(a))
    return np.array([x+c*v[0]-s*v[1],y+s*v[0]+c*v[1],v[2]+1.5308])
def fixtures(t):
    shell='AL' if t in empty or t=='Open'else 'HUB'if t=='HUB'else 'RC'
    types=[shell]+([items[t]]if t in rooms else [])
    for k in types:
        for row in cad['parts'][k]:
            mat=row[0]
            if k in ['RC','AL','HUB'] and mat not in ('duct','light','band','case'):continue
            if len(row)==7:
                p=np.array(row[1:4],float);w=np.array(row[4:])
            else:
                a=np.reshape(row[1],(-1,3));p=(a.max(0)+a.min(0))/2;w=a.max(0)-a.min(0)
            p[2]+=1.2192 if t!='HUB'else -.9308
            yield mat,p,w
def mesh(t,h):
    lo,hi=bounds(t);lock=t in empty or t=='Open';hub=t=='HUB'
    R=1.88 if lock else 2.03
    def steps(a,b):return max(1,round((b-a)/h))
    # Symmetric grid avoids sampling exactly on the center divider of the lock.
    nx=2*math.ceil((2.10 if lock else R)/h)
    ny=steps(lo,hi);ny=2*round((hi-lo)/(2*h)-.5)+1 if t=="Open" else ny
    nz=steps(0,4.3842 if hub else R+1.2192)
    y0=(lo+hi)/2
    axes=[h*(np.arange(nx)+.5-nx/2),h*(np.arange(ny)+.5-ny/2)+y0,h*(np.arange(nz)+.5)]
    x,y,z=np.meshgrid(*axes,indexing='ij')
    ok=x*x+(y if hub else z-1.2192)**2<R*R
    if lock and t!='Inner':ok|=(x>1.2)&(x<2.10)&(abs(y-1.365)<.60)&(z<2.10)
    if t=='Open':
        # Represent the 170 mm partition as one blocked layer at the midplane outside its 1.2 x 2.1 m hatch.
        ok &= (abs(y)>=max(.085,.501*h))|((abs(x)<.60)&(z<2.10))
    crop=np.zeros_like(ok)
    for mat,p,w in fixtures(t):
        if p[1]+w[1]/2<lo or p[1]-w[1]/2>hi:continue
        inside=(abs(x-p[0])<w[0]/2)&(abs(y-p[1])<w[1]/2)&(abs(z-p[2])<w[2]/2)
        if mat=='leaf':crop|=inside
        else:ok&=~inside
    masks,n=label(ok);before=ok.sum()
    if n>1:ok=masks==(1+np.argmax(np.bincount(masks.ravel())[1:]))
    return axes,ok,crop[ok],int(before-ok.sum())
def port(t,train='A',kind='main',short=False):
    lo,hi=bounds(t)
    if t in empty:
        # Keep independent grilles on each side of the divider.
        a=lo+.46;b=hi-.46;offset=.46
        sg=-1 if train=='A'else 1
        q=local['AL-'+t+train]
    else:
        row=next(r for r in paths if r['Room']==t and r['Loop'][-1]==train)
        x,y,a0=coord(t);angle=math.radians(a0)
        loc=-(float(row['Terminal X'])-x)*math.sin(angle)+(float(row['Terminal Y'])-y)*math.cos(angle)
        sg=1 if loc>0 else -1
        q=float(row['Supply m3 per h'])
        a=lo+.58;b=hi-.58;offset=.42
        if kind=='dry':
            q=float(row['Local drying m3 per h']);a=-2.65;b=2.65
    low,high=(a,b) if sg<0 else (b,a)
    if kind=='dry':
        return q,[sg*.49,low,.59],[-sg*.49,high,2.08],.55,.45
    if short:high=low
    return q,[sg*offset,low,2.26],[-sg*offset,high,.49 if not short else 2.05],.42,.32
def gas(a,j):
    return float(a[j])/sum(float(r['Estimated free m3']) for r in read('air/Volume-proxy'))
