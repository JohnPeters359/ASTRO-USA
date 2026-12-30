"""Independent checks for the P09 deck, P05 lots, PV data and finite-battery accounting."""
from plan import *
import hashlib,itertools
def ring(x,y,w,h):return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def seg(r):return list(zip(r,r[1:]+r[:1]))
def inside(p,q):
    x,y=p
    return sum((b>y)!=(d>y) and x<a+(y-b)*(c-a)/(d-b)for (a,b),(c,d)in seg(q))%2
def point(p,ab):
    (x,y),(a,b)=ab;u=p[0]-x;v=p[1]-y;a-=x;b-=y
    t=max(0,min(1,(a*u+b*v)/max(1.e-14,a*a+b*b)))
    return math.hypot(u-t*a,v-t*b)
def distance(r,q):
    def line(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    for a,b in seg(r):
        for c,d in seg(q):
            if line(a,b,c)*line(a,b,d)<0 and line(c,d,a)*line(c,d,b)<0:return 0
    return min(point(p,edge)for u,v in [(r,q),(q,r)]for p in u for edge in seg(v))
def main():
    t=rows17();L=data('site12');R=data('radial12');S=data('cad12')
    rect=[ring(x,y,w,h) for k,_,_,x,y,w,h,*_ in t]
    assert len(t)==412 and sum(r[7]for r in t)==10042
    assert len(R['bays'])==82 and len(R['exits'])==14
    assert len([b for b in R['bays']if b['z']=='C'])==16
    for k in 'WES':assert sum(b['z']==k for b in R['bays'])==22
    assert [4.05,52.5,32.65,52.5]in R['links']
    assert {'EVA','AL','RAMP','DOCK','APRON'}<={s[0]for s in S['scene']}
    assert len(S['scene'])==465
    for f in ['PV1','PV2']:
        group=[j for j,r in enumerate(t) if r[0]==f]
        assert len(group)==152 and sum(t[j][7]for j in group)==4256
        row=next(r for r in L['records'] if r[0]==f)
        plot=ring(*row[8:10],*row[4:6])
        assert all(inside(p,plot)for j in group for p in rect[j])
        edge=min(distance(rect[j],plot)for j in group)
        print(f,'border',edge);assert edge>=2.99
    roofs=[i for i,r in enumerate(t)if not r[0].startswith('PV')]
    for a,b in itertools.combinations(rect,2):
        assert max(a[0][0],b[0][0])>min(a[2][0],b[2][0])or max(a[0][1],b[0][1])>min(a[2][1],b[2][1])
    checks=[]
    for c in data('cover13'):
        rim=c['rim'][0];foot=c['foot'][0]
        assert all(inside(p,rim)for i in roofs for p in rect[i])
        rimdist=min(distance(rect[i],rim) for i in roofs)
        stacks=min(point((x,y),k)for _,x,y,*_ in data('air14')['stacks']for i in roofs for k in seg(rect[i]))
        print('rim',rimdist,'nearest stack axis',stacks);assert rimdist>2 and stacks>.94/math.sqrt(2)+2  # 2 m screen beyond each 0.94 m square service cap
        walk=ring(3.05,44.240001,2,53.5-44.240001)
        rampbox=ring(5.05,51.5,27.60,2.)
        assert all(not inside(p,foot)for p in rampbox+walk)
        assert distance(rampbox,foot)>1.39 and distance(walk,foot)>0
        for f,v in [('Racks to rim',rimdist),('Racks to nearest air outlet or inlet axis',stacks),('East ramp to mound toe',distance(rampbox,foot)),('Walk to east edge of notch',5.5-5.05),('Walk to nominal vehicle lane edge',3.05-3)]:
            checks.append([round(c['depth']/.0254),f,v])
    save('Clearances','Cover in,Plan dimension,Distance m',checks)
    assert abs(sum(u-v for _,a,b,u,v in ramp())-F)<1e-9
    assert all((u-v)/(b-a)<=1/12 for _,a,b,u,v in ramp())
    for item in rows(D/'Trace-register.csv'):
        assert hashlib.sha256((P/item['Stage 16 ZIP']).read_bytes()).hexdigest()==item['SHA256']
    for w,n in WORLDS.items():
        for d in DEPTHS:
            with zipfile.ZipFile(D/f'{w}-{d}in-PV17.zip')as arc:
                with arc.open(arc.namelist()[0])as f:v=np.loadtxt(f,skiprows=1,delimiter=',')
            assert len(v)==n and np.max(abs(v[:,2]-v[:,5]-v[:,7]))<.0002
            assert np.max(abs(v[:,3]-v[:,5]-v[:,6]))<.0002
            assert np.allclose(load(w,d),v[:,2],atol=.0001)
            assert np.max(abs(v[:,8]-v[:,6]*ETA+v[:,7]/ETA))<.0002
    for k in ['P05','Dim December','Dec 18 to 20 snow']:
        with zipfile.ZipFile(D/'Earth-12in-PV17.zip') as arc:
            with arc.open(arc.namelist()[0]) as f:v=np.loadtxt(f,skiprows=1,delimiter=',')[-744:]
        q=v[:,2];p=v[:,4 if k=='Dim December' else 3]
        if 'snow'in k:p[408:480]=0
        record=next(r for r in rows(D/'December.csv') if r['Hub in']=='12'and r['Case']==k)
        u=p-q;delta=np.where(u>0,u*.9,u)
        assert abs(sum(delta)-1000*float(record['After shift balance MWh']))<.1
        inc=np.r_[0.,np.cumsum(delta/ETA)]
        assert abs(min(inc)+1000*float(record['Minimum initial usable MWh']))<.1
        assert abs(max(max(inc[:i+1])-x for i,x in enumerate(inc))-1000*float(record['Peak draw MWh']))<.1
        for case in rows(D/'December-dispatch.csv'):
            if case['Hub in']!='12' or case['Case']!=k:continue
            cap=float(case['Usable MWh'])*1000
            z=cap*float(case['Initial SOC pct'])/100;miss=spill=0
            for change in delta:
                z+=change/ETA;miss+=max(-z,0)*ETA;spill+=max(z-cap,0)/ETA;z=np.clip(z,0,cap)
            assert max(abs(1000*float(case[t])-value)for t,value in zip(['End usable MWh','Unserved MWh','Spill MWh'],[z,miss,spill]))<.1
    print('Passed geometry, quantities, interfaces, source and dispatch checks.')
if __name__=='__main__':main()
