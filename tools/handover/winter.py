"""Independent cross-check of Stage 25 and a cyclic storage sensitivity. kWh per one-hour slot."""
from pathlib import Path
import numpy as np
import math, json, csv
from zipfile import ZipFile
P=Path('primary-habitat')
def rows(name):
    return list(csv.DictReader((P/(name+'.csv')).open(encoding='utf-8-sig')))
def table(name,data):
    with (P/'handover'/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader()
        w.writerows(data)
def js(k):
    return json.loads(Path('website/'+k+'.js').read_text().split('=',1)[1].strip()[:-1])
def data(k):
    with ZipFile(P/(k+'.zip'))as z:
        a=np.loadtxt(z.open(z.namelist()[0]),skiprows=1,delimiter=',')
        assert np.array_equal(a[:,0],np.arange(8760))
        return np.vstack([a[8016:],a[:8016]])
def run():
    op=js('operating-data')
    h=np.arange(8760)
    hour=h%24
    day=h//24
    banks={int(r['Cover']):r for r in rows('battery/Bank-options') if r['World']=='Earth'}
    out=[];days=[]
    for d in (0,12,36):
        b=banks[d]
        a=data(f'battery/Earth-{d}in-B18');z=data(f'power/Earth-{d}in-Full')
        e=math.sqrt(.85)
        cap=float(b['Accessible kWh']);pcs=float(b['Working PCS kW'])
        frac=cap/float(b['Working nameplate kWh'])
        assert abs(frac-.576)<1e-9 and np.allclose(a[:,1],z[:,15])
        assert np.allclose(a[:744,2]*.71,a[:744,3]) and np.allclose(a[744:,2],a[744:,3])
        # Independent integration of each pass across clock hours, one sweep per week.
        cycle=np.zeros(24)
        for r in rows('reinforce/Brush-cycle'):
            if not d and not r['Table'].startswith('PV'):continue
            t=9+float(r['Start s'])/3600;end=9+float(r['Finish s'])/3600
            for k in range(int(t),math.ceil(end)):
                cycle[k]+=float(r['Energy Wh'])*.001*(min(end,k+1)-max(t,k))/(end-t)
        weekly=cycle[hour]*(day%7==0)
        assert abs(weekly.sum()-op['banks'][str(d)]['brush'])<1e-5
        mission=day<90
        extra=op['resources'][str(d)+'/90']['gas_delta_kWh']
        unoccupied=(z[:,16]+2.5*np.isin(hour,[6,17,18])+3.6*np.isin(hour,[17,18,19,20])+.35*(hour==12))
        change=((112 if d else 107)-15)*.015 + 1.45*mission*((hour<6)|(hour>=22))-unoccupied*(~mission)
        q=z[:,15]+change/.97+weekly/.94+mission*extra/2160
        for dim in (0,1):
            v=a[:,2+dim]
            net=v-q
            increments=np.minimum(pcs,np.maximum(0,net))*e-np.minimum(pcs,np.maximum(0,-net))/e
            # With net-positive annual increments, longest accumulated draw from a full bank over a circular year.
            assert increments.sum()>0 and min(net)>-pcs
            cum=np.cumsum(np.r_[0,increments,increments])
            deficit=(np.maximum.accumulate(cum)-cum)[8760:]
            floor=float(deficit.max())
            def route(capacity):
                s=capacity
                for x in increments:s=max(0,min(capacity,s+x))
                soc=[s]
                for x in increments:soc.append(max(0,min(capacity,soc[-1]+x)))
                assert abs(soc[-1]-soc[0])<1e-5
                ds=np.diff(soc)
                missing=(-net+np.minimum(ds,0)*e).clip(min=0)
                spill=(net-np.maximum(ds,0)/e).clip(min=0)
                loss=np.maximum(ds,0).sum()*(1/e-e)
                assert abs(v.sum()+missing.sum()-q.sum()-loss-spill.sum())<1e-4
                return np.array(soc),missing,spill,loss
            soc,buy,spill,loss=route(cap)
            vals=[q.sum(),v.sum(),buy.sum(),spill.sum(),loss,buy.max(),int(sum(buy>1e-6)),soc[0],soc.min(),buy[:744].sum()]
            assert np.allclose(vals,op['power'][f'{d}/90/1/0/{dim}'],rtol=0,atol=.0001)
            assert route(floor)[1].sum()<1e-4 and route(floor-1)[1].sum()>.90
            key='Dim' if dim else 'Reference'
            for j in range(90):
                i=j*24;l=i+24
                days.append(dict(cover_in=d,solar=key,day=j+1,demand_kWh=round(q[i:l].sum(),4),pv_kWh=round(v[i:l].sum(),4),
                    open_kWh=round(soc[i],4),low_kWh=round(soc[i:l+1].min(),4),close_kWh=round(soc[l],4),
                    short_kWh=round(buy[i:l].sum(),4),peak_short_kW=round(buy[i:l].max(),4)))
            dec=buy[:744];miss=np.where(buy>1e-6)[0]
            rec=dict(depth=d,solar=key,panels=int(b['Issued modules']),working=float(b['Working nameplate kWh']),accessible=cap,
                allBanks=float(b['All banks kWh']),converter=pcs,decLoad=q[:744].sum(),decPV=v[:744].sum(),pct=100*v[:744].sum()/q[:744].sum(),
                start=soc[0],low=soc[1:745].min(),end=soc[744],short=dec.sum(),shortHours=int(sum(dec>1e-6)),firstHour=int(miss[0]+1) if len(miss) else 0,
                missionShort=buy[:2160].sum(),yearLoad=q.sum(),yearPV=v.sum(),yearShort=buy.sum(),peakShort=buy.max(),yearHours=len(miss),
                floor=floor,nameplateFloor=floor/frac,addWorking=max(0,(floor-cap)/frac))
            out.append({k:round(float(x),5) if isinstance(x,(float,np.floating)) else x for k,x in rec.items()})
    table('Winter-check',out);table('Winter-days',days)
    return out
if __name__=='__main__':
    for r in run():print(*[r[k]for k in 'depth solar decLoad decPV pct start low end short shortHours firstHour yearShort peakShort nameplateFloor addWorking'.split()])
