"""Rebuild the two original outage paths. Maximize each independently over all starts, including wrap."""
from engine import *
import sys
sys.path.insert(0,str(Path('tools/power').resolve()))
import loads
def examine(w,d):
    field=loads.th.wall(w,d*.0254 if d!=12 else .3048,'Weather')
    base=loads.th.balance('ZR7',w,field)
    def series(mode,test):return loads.network(w,d,field,base,mode,test)[0]
    critical=series('Critical','')['source']
    wet=series('Full','Whole trip')
    assert np.max(abs(critical-source(w,d)[-1]))<.001 and wet['B'].max()==0
    assert np.allclose(wet['normal']+wet['A'],wet['source'])
    six=sums(wet['normal'],6)
    core=sums(critical,72)
    ea=sums(wet['A'],6)+np.roll(sums(critical,66),-6)
    both=six+ea;n=len(core)
    item=next(r for r in rows(P/'Transition.csv') if r['World']==w and r['Cover in']==str(d))
    assert abs(max(both[:n-71])-float(item['6h wet plus 66h core kWh']))<.003
    assert abs(max(core[:n-71])-float(item['Core-only 72h kWh']))<.003
    epeak=max(critical.max(),wet['A'].max())
    kE=up(epeak*1.2,25);kN=up(wet['normal'].max()*1.2,25)
    sizeE=up(max(ea.max(),core.max())*1.15/(F*ETA),250)
    sizeN=up(six.max()*1.15/(F*ETA),250)
    traces=[]
    for scenario,a in [('Combined',both),('Normal branch',six),('Protected path',ea),('Immediate isolation',core)]:
        i=int(a.argmax())
        for h in range(72):
            j=(i+h)%n;active=scenario!='Immediate isolation' and h<6
            traces.append([w,d,scenario,i,h,j,wet['normal'][j]if active else 0,wet['A'][j]if active else critical[j]])
    return [w,d,core.max(),core.argmax(),both.max(),both.argmax(),ea.max(),ea.argmax(),six.max(),six.argmax(),epeak,wet['normal'].max(),sizeE,kE,sizeN,kN,sizeE*2+sizeN,100*max(ea.max(),core.max())/(sizeE*F*ETA),100*six.max()/(sizeN*F*ETA)],traces
if __name__=='__main__':
    r=[];t=[]
    for w in WORLDS:
        for d in COVERS:
            a,b=examine(w,d);r.append(a);t.extend(b);print(w,d,'kWh, kW per protected and transition bank',a[12:16],flush=True)
    save('Protection','World,Cover,Core kWh,Core start,Mixed kWh,Mixed start,Protected kWh,Protected start,Transition kWh,Transition start,Protected kW,Transition kW,Each protected installed kWh,Each protected PCS kW,Transition installed kWh,Transition PCS kW,Protected total installed kWh,Protected min initial pct,Transition min initial pct',r)
    save('Outage-traces','World,Cover,Binding case,Start,Elapsed,Hour,N kW,Surviving protected kW',t)
