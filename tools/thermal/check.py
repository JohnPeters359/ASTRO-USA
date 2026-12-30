"""Independent checks on the released tables, hourly ZIPs, reports and galley."""
from pathlib import Path
from zipfile import ZipFile
from itertools import product
import csv,fitz,numpy as np,json
H=Path('primary-habitat/thermal');K=H.parent/'galley'
def rows(n,d=H):return list(csv.reader((d/(n+'.csv')).open(encoding='utf-8-sig')))[1:]
def near(a,b,t=.00001):np.testing.assert_allclose(a,b,atol=t,rtol=0)
def pdf(root,name,pages):
    f=fitz.open(root/('ASTRO-USA_'+name+'.pdf'));assert len(f)==pages
    for p in f:
        assert len(p.get_text())>=240,p.number
        for x0,y0,x1,y1,*rest in p.get_text('blocks'):
            assert min(x0,y0)>=-1 and x1<=p.rect.width+1 and y1<=p.rect.height+1,p.number
    return f
doc=pdf(K,'Crew_Cookbook',36);pdf(H,'Thermal15',6)
rec=rows('Recipes',K);day=rows('Galley-days',K);hr=rows('Galley-hours',K)
food=rows('Per-serving',K);stock=rows('Weekly-pull',K)
assert len(set(t[2]for t in rec))==len(rec)==28 and len(day)==len(stock)==7 and len(hr)==168
for i,r in enumerate(rec):
    assert len(r)==21 and all(r[-4:]) and r[0]==food[i][0] and r[1]==['Breakfast','Lunch','Dinner','Snack'][i%4]
    assert ''.join(r[2].lower().split()) in ''.join(doc[i+5].get_text().lower().split()),r[2]
    near(float(r[10]),int(r[9])*1.75)
    for j,k in [(3,'Wheat'),(4,'Soy'),(8,'Peanut')]:assert (int(r[j])>0)==(k in r[15]),r[0]
for i,r in enumerate(day):
    meal=rec[i*4:i*4+4];loads=np.array(hr[i*24:i*24+24],float)
    near(np.sum(np.array([m[3:10]for m in meal],float),0),[480,612,3060,1698,900,654,1872])
    near(float(r[11]),sum(float(m[10])+float(m[11])for m in meal)/1000+4.9)
    near(sum(float(m[14])for m in meal)+2.,float(r[12]));near(loads[:,2].sum(),float(r[12]))
    near(loads[:,2],loads[:,4]+loads[:,3]*2450/3600)
    near(np.array([v[2:]for v in food[i*4:i*4+4]],float).sum(0),[3035.01,110.2909,78.9194,479.6405,46.424,28.8172],.0002)
for i,r in enumerate(stock):
    near(sum(float(m[i+3])for m in rec)*.001,float(r[2]))
    near(float(r[3])-float(r[2]),float(r[4]));assert float(r[4])>0
summary=rows('Thermal-cases');handoff=rows('Stage16-handoff')
assert len(summary)==len(handoff)==18 and len(rows('Sensitivities'))==260 and len(rows('Protected-access'))==22
assert max(abs(float(v[5]))for v in rows('Convergence'))<.29
assert all(float(v[7])<.0051 and abs(float(v[8]))<1e-5 for v in rows('Column-audit'))
hours=0
for r,b in zip(summary,handoff):
    design,world,depth=r[:3];assert r[:4]==b[:4]
    n=int(r[3]);hours+=n;fname=f'{design}-{world}-{round(float(depth)/.0254)}in'
    with ZipFile(H/(fname+'.zip'))as z:
        with z.open(fname+'.csv')as f:t=np.loadtxt(f,delimiter=',',skiprows=1).T
    h,heat,cool,latent,recov,trim,elec,reject,wall,vent,gain,fans,led,farm,bus=t
    near(h,np.arange(n));near(heat-trim,recov,.002);near(trim+cool/3,elec,.002)
    near(cool-heat,wall+vent+gain,.003);near(cool-heat+elec,reject,.003)
    near(np.minimum(.75*cool,heat),recov,.002);assert np.all(latent<=cool+.001)
    near([heat.max(),cool.max(),trim.max(),latent.max(),recov.mean()*8.76,elec.max(),elec.mean()*8.76,bus.max(),reject.max()],list(map(float,r[4:13])),.005)
    near(elec.sum()/1000,float(r[16]),.01);near(bus.mean()*8.76,float(b[9]),.005)
    if design=='ZR7':near(farm[:24].sum(),5183.541,.014)
    near(bus,gain+elec-np.resize(gain[:24]+elec[:24]-bus[:24],n),.004)
for w,n in [('Earth',8760),('Moon',8505),('Mars',16488)]:
    with ZipFile(H/('Environment-'+w+'.zip'))as z:
        for k in ('Annual','Weather'):assert len(z.read(k+'.csv').splitlines())==n+1
with ZipFile(H/'Stage15-Review.zip')as z:
    assert z.testzip()is None
    for d,pre in [(K,'Galley/'),(H,'')]:
        for f in d.iterdir():
            if f.suffix in ['.csv','.pdf']:assert z.read(pre+f.name)==f.read_bytes()
with ZipFile(K/'Galley-worksheets.zip')as z:
    for f in K.glob('*.csv'):assert z.read(f.name)==f.read_bytes()
print(f'Checked {hours:,} hours, 18 designs, 260 cases, 42 PDF pages, 28 recipes, stock and both packages.')
