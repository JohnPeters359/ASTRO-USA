"""Cache flow solutions outside the publication directory. Reuse for scalar time refinements."""
from solver import *
import sys,os
from concurrent.futures import ProcessPoolExecutor
cache=Path(os.getenv('FLOW_TMP','../stage20/cache'))
cases=[]
def case(key,t,mode='A',world='Earth',**opts):
    cases.append((key,dict(t=t,mode=mode,world=world,**opts)))
for code,t,modes in [('bunk','U-A3',['A','B','half','off','short']),('gym','C-A5',['A','B','half','off']),('meal','U-B4',['A','off']),('hub','HUB',['A']),('wheat','F-W01',['A','B','dryer off','off']),('leaf','F-W05',['A','dryer off']),('inner','Inner',['A','off']),('outer','Outer',['A','B','off']),('door','Open',['A','bridge'])]:
    for m in modes:case(code+'-'+m.replace(' ','-'),t,m)
case('bunk-isothermal','U-A3',plume=False)
for w,tag in [('Moon A','luna-a'),('Moon B','luna-b'),('Mars','mars')]:
    case('bunk-'+tag,'U-A3',world=w)
case('outer-luna-a','Outer',world='Moon A')
case('wheat-luna-a','F-W01',world='Moon A')
core=len(cases)
for group,t in [('bunk','U-A3'),('outer','Outer'),('door','Open'),('wheat','F-W01'),('gym','C-A5')]:
    case(group+'-coarse',t,h=.28)
    case(group+'-fine',t,h=.17)
    case(group+'-dt',t,step=.5)
for group,t in [('outer','Outer'),('bunk','U-A3'),('wheat','F-W01')]:
    case(group+'-long',t,seconds=180)
    case(group+'-mix',t,nu=.008)
def job(task):
    key,kw=task
    c=run(**kw,log=True)
    d={k:v for k,v in c.items()if k not in ['ports','xyz','mom']}
    d.update({'grid'+str(i):v for i,v in enumerate(c['xyz'])})
    d['terminals']=json.dumps(c['ports'],default=float)
    np.savez(cache/(key+'.npz'),**d)
    return key
def load(key):
    with np.load(cache/(key+'.npz'),allow_pickle=False)as a:
        c={k:(v.item()if v.ndim==0 else v)for k,v in a.items()}
    c['xyz']=[c.pop('grid'+str(j))for j in range(3)]
    c['ports']=json.loads(c.pop('terminals'))
    return c
if __name__=='__main__':
    verify();cache.mkdir(parents=True,exist_ok=True)
    tasks=[r for r in cases if not sys.argv[1:]or r[0] in sys.argv[1:]]
    print('Running',len(tasks),flush=True)
    with ProcessPoolExecutor(int(os.getenv('FLOW_JOBS','4')))as pool:
        for res in pool.map(job,tasks):print('Done',res,flush=True)
