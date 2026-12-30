"""Independent accounting of released data, cyclic windows and critical bus selections."""
from engine import *
def table(n):return rows(D/(n+'.csv'))
def near(a,b,t=.001):assert abs(float(a)-float(b))<=t,(a,b,t)
def n(r,k):return float(r[k])
ds=table('Dispatch');banks=table('Bank-options');pr=table('Protection')
def key(r):return (r['World'],r['Cover'],r.get('Case','Base'))
memo={key(r):r for r in ds};assert len(memo)==len(ds)
per=table('Periods');alt=table('Alternate');rs=table('Restart')
assert len(banks)==9 and len(pr)==9 and len(per)==12*len(ds)
for r in ds:
    k=key(r);pp=[x for x in per if key(x)==k];gg=[x for x in alt if key(x)==k];ii=[x for x in rs if key(x)==k]
    assert (len(pp),len(gg),len(ii))==(12,3,4)
    near(n(r,'Start kWh'),n(r,'End kWh'))
    for a,b in zip(pp,pp[1:]+pp[:1]):near(a['End kWh'],b['Start kWh'])
    for col in ['Load kWh','PV kWh','Charge kWh','Discharge kWh','Backup need kWh','Spill kWh']:
        near(sum(n(x,col)for x in pp),r[col])
    for t in pp:
        near(n(t,'PV kWh')+n(t,'Discharge kWh')+n(t,'Backup need kWh'),n(t,'Load kWh')+n(t,'Spill kWh')+n(t,'Charge kWh'))
        near(n(t,'End kWh')-n(t,'Start kWh'),ETA*n(t,'Charge kWh')-n(t,'Discharge kWh')/ETA)
    for x in gg:near(n(x,'Energy kWh')+n(x,'Unserved kWh'),r['Backup need kWh'])
    near(gg[-1]['Unserved kWh'],0)
    near(ii[-1]['Total gap kWh'],r['Backup need kWh'])
    assert n(ii[0],'Total gap kWh')+.001>=n(ii[1],'Total gap kWh')>=n(ii[2],'Total gap kWh')-.001
    near(n(r,'Charge kWh')*.85,r['Discharge kWh'])
tr=table('Outage-traces');assert len(tr)==9*4*72
for r,bank in zip(pr,banks):
    w,d,k=key(r);assert key(bank)==key(r)
    size=n(bank,'Working nameplate kWh');pc=n(bank,'Working PCS kW')
    cap=size*F;near(n(bank,'Accessible kWh'),cap);near(n(bank,'All banks kWh'),size+n(r,'Protected total installed kWh'))
    floor=n(bank,'Trial floor kWh');assert cap>1.15*floor-.1
    data=next(x for x in rows(S/'Stage18-windows.csv')if x['World']==w and x['Hub in']==d and x['Case']=='Proposed')
    near(n(data,'Repeating trace usable floor MWh')*1000,n(bank,'Stage17 floor kWh'),.08)
    for branch,peak in [('Each protected','Protected'),('Transition','Transition')]:
        assert n(r,branch+' installed kWh')*F*ETA>1.15*n(r,peak+' kWh')-.001
        assert n(r,branch+' PCS kW')>=1.2*n(r,peak+' kW')-.001
    for case,tag in [('Combined','Mixed'),('Immediate isolation','Core'),('Normal branch','Transition'),('Protected path','Protected')]:
        t=[x for x in tr if key(x)==key(r) and x['Binding case']==case];assert len(t)==72
        a=sum(n(x,'Surviving protected kW')for x in t);b=sum(n(x,'N kW')for x in t)
        assert all(n(x,'N kW')==0 for x in t[6:])
        near(b if tag=='Transition'else a if tag=='Protected'else a+b,r[tag+' kWh'])
    with zipfile.ZipFile(D/f'{w}-{d}in-B18.zip')as z:
        a=np.loadtxt(z.open(z.namelist()[0]),delimiter=',',skiprows=1)
    assert a.shape==(WORLDS[w],20)
    for j in range(3):
        q=a[:,1];p=a[:,2+j];b,c,t,h,g=a[:,5+5*j:10+5*j].T
        assert np.min(a)>-.0001 and max(b)<cap+.0001 and max(max(c),max(t))<=pc+.0001
        assert max(abs(p+g+t-c-q-h))<.0001
        assert max(abs(b-np.roll(b,1)-c*ETA+t/ETA))<.0001
        assert max(np.minimum(c,t))==0
        near(g.sum(),memo[w,d,['Base','Adverse','Extra rows'if w=='Moon'else 'Base'][j]]['Backup need kWh'],.08)
    # Validate the sizing trial against a separate two-cycle integration from full.
    def short(usable):
        b=usable
        for x in np.tile(a[:,4]-q,2):
            b=min(usable,b+min(x,pc)*ETA if x>=0 else b+x/ETA)
            if b<-.02:return True
        return False
    assert not short(floor+.1)and short(floor-1)
    if w=='Moon':
        prev=a[:,4]*(1-104/n(bank,'Trial modules'))-q
        assert sum(np.maximum(prev,0))*.85<sum(np.maximum(-prev,0))
print('Passed',len(ds),'recurring scenarios,',len(per),'periods,',len(rs),'starts,',len(alt),'backup cases and',len(tr),'emergency hourly rows.')
print('Passed 9 independent floor brackets and',3*sum(WORLDS.values()),'hourly rows across 27 dispatch series.')
