"""Overlay 12 lunar day/night cycles and tabulate night demand. No fission input."""
from common import *
import sys
sys.path.insert(0,'tools/battery')
import engine as bat
from study import record,get,count
def compare(d):
    q,p,bad,stress,crit=bat.source('Moon',d)
    k,name,pc,rating=get('Moon',d);n=count('Moon',d)
    b=name*bat.F;per=record('Moon',d);fields=data('battery-data18')['Moon'][str(d)]
    paths={};nights=[]
    for label,ref in fields['cases'].items():
        load,pv=bat.supply('Moon',d,label)
        if label.startswith('Extra'):pv=(p if label=='Extra rows'else bad)*k/n
        if label=='Stage 17 severe':load=stress;pv=p*0
        s,out=bat.recurring(load,pv,b,pc)
        assert abs(out[5].sum()-ref['gap'])<.01 and abs(ref['start']-s)<.01
        z=out[0];segments=[]
        for period in range(1,13):
            j=np.flatnonzero(per==period);a=j[0];r=j[-1]+1
            # Keep the extrema, sunlight transitions and empty hours even between samples.
            take=np.unique(np.r_[j[::8],j[-1],j[z[j].argmin()],j[z[j].argmax()],j[1:][np.diff(pv[j]>0)],j[1:][np.diff(z[j]>.001)]])
            path=[[int(i-a+1),round(float(z[i]),1),int(pv[i]>0)]for i in take]
            empty=int(sum(z[j]<.001))
            segments.append([int(r-a),round(float(s if not a else z[a-1]),1),round(float(z[j].max()),1),empty,round(float(out[2,j].sum()),1),path])
            cycles.append([d,label,period,a,r-a,z[j].min(),z[j].max(),z[j[-1]],empty,out[1,j].sum(),out[2,j].sum(),out[5,j].sum()])
        paths[label]=segments
        # Preserve original PV and battery dispatch. No alternate source is injected here.
        if label not in ('Base','Adverse'): continue
        mask=pv<.001
        start=np.flatnonzero(mask & ~np.roll(mask,1))
        for j in start:
            size=int(np.flatnonzero(~np.roll(mask,-j))[0])
            ii=(j+np.arange(size))%len(pv)
            stats=[int(j),size,load[ii].sum(),load[ii].mean(),load[ii].max(),stress[ii].max(),crit[ii].sum(),crit[ii].max()]
            rows.append([d,label,*stats])
            if label=='Base':nights.append([round(float(x),4)for x in stats])
    return dict(trace=paths,nights=nights)
cycles=[];rows=[]
if __name__=='__main__':
    result={d:compare(d)for d in covers}
    js('lunar19','LUNAR19',result)
    save('Lunar-night','Cover,Case,Period,Start,Hours,Min kWh,Max kWh,End kWh,Empty hours,Charge AC kWh,Discharge AC kWh,Gap kWh',cycles)
    save('Night-demand','Cover,Case,Start hour,Dark hours,Full AC kWh,Mean kW,Peak kW,Stress peak kW,Core kWh,Core peak kW',rows)
