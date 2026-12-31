"""Supplement the baseline sensitivity sweep with targeted failure checks."""
from transport import *
def run_one(args):
    key,kw=args
    c=run(log=True,**kw)
    return record(key,c,transport(c))
if __name__=='__main__':
    tasks=[]
    for name in ['gym-off','wheat-dryer-off']:
        for suffix,change in [('coarse',dict(h=.28)),('fine',dict(h=.17)),('mix',dict(nu=.008))]:
            tasks.append((name+'-'+suffix,{**dict(cases)[name],**change}))
    with ProcessPoolExecutor(int(os.getenv('FLOW_JOBS','3')))as pool:save('Failure-sensitivity',list(pool.map(run_one,tasks)))
