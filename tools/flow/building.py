"""Full P11 flow solves and transport. Run from the repository root."""
from campus import *
import sys,pickle
runs={'Duty':(.5,'A','Earth'),'West':(.5,'west','Earth'),'Backup':(.5,'B','Earth'),'Off':(.5,'off','Earth'),'Moon':(.5,'A','Moon A'),'Coarse':(.6,'A','Earth'),'Fine':(.4,'A','Earth'),'WestFine':(.4,'west','Earth')}
def execute(name):
    h,mode,world=runs[name]
    start=perf_counter()
    a=configure(h,mode,world)
    print('startup',name,len(a['own']),flush=True)
    a=run('P11',mode,world,h=h,geometry=a,log=True,seconds=45.)
    assert all(a['counts'][key]>0 for key in a['openings'])
    for k in ['interface','mom','coord','xyz','mask']:a.pop(k)
    a['key']=name
    with (cache/('Global-'+name+'.pkl')).open('wb')as f:pickle.dump(a,f,protocol=5)
    print('wrote',name,perf_counter()-start,flush=True)
if __name__=='__main__':
    verify()
    for n in (sys.argv[1:]or runs):execute(n)
