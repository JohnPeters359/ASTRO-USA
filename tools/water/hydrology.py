"""Partial water balance for the design study. No farm water is credited to crew."""
from radial import *
farm=load('farm12')
gas={c['case']:c for c in farm['cases']}
stoich=2*18.01528/31.9988
emergency=5.658*stoich/.9*3
cases=[]
for days in (14,30,90):
    for name,k,a,b in [('Design','None',.98,.98),('Reduced capture','None',.95,.98),('High recovery','None',.995,.995),('No approved farm return','None',.98,0),('West isolated','W',.98,.98),('East isolated','E',.98,.98),('South isolated','S',.98,.98),('Farm shut down','all',.98,.98)]:
        live=[x for x in farm['groups']if k!='all'and x[0]!=k]
        q=sum(x[6]for x in live);h=sum(x[8]for x in live);v=q*a*b
        state=gas['Design'if k=='None'else 'Isolate '+k]
        feed=(5.658 if k=='all'else state['trimO2'])*stoich/.9
        total=q-v+h+17.4+feed
        cases.append(dict(case=name,offline=k,days=days,capture=a,yieldFrac=b,potential=q,collected=q*a,uncaptured=q*(1-a),rejected=q*a-v,returned=v,foodWater=h,farmMakeup=q-v+h,hydration=15.,hygiene=2.4,research=0,oxygenFeed=feed,external=total,mission=days*total,crewWaterCredit=0,calories=state['kcal'],oxygenPct=state['chamberPct']))
write('Water-cases',','.join(cases[0]),[r.values()for r in cases])
s=cases[0];streams=[];tanks=[];devices=[];lines=[];schedule=[];datums=[]
pt={b['tag']:b['mid']for b in bays}
pt.update({k:at(k,0,0)for k in arms})
def pipe(k,u,v,use,q,detail,up=0):
    a,b=pt[u],pt[v]
    n,points=path(a,[b],allrooms-{a,b});assert math.isfinite(n)
    lines.append(dict(id=k,src=u,dst=v,use=use,points=points,L=n))
    seq=[(a,2.0308)]+[(p,.3)for p in points]+[(b,2.0308)]
    datums.extend([[k,j+1,*p,h]for j,(p,h)in enumerate(seq)])
    schedule.append([k,u,v,use,q,n,3.4616,(n+3.4616)*1.15,detail,up])
    for name,tag,where in [('Isolation at source','XV1',u),('Isolation at destination','XV2',v),('Flow totalizer','FT',u),('Leak indication','LD',v)]:
        devices.append([tag+'-'+k,where,k,name,'Review separation, loss of power and isolation'])
for z,_,_,_,_,_,q,_,h in farm['groups']:
    a=q*.98;b=a*.98
    streams.append([z,q,a,q-a,a-b,b,h,q-b+h,a/24,a/16])
    tanks.append(['TK-'+z,'WT-01','Unreleased '+z+' condensate',550,a/16*6,550*16/a,'Free volume at start. Separate high-level trip.'])
    pipe('CD-'+z,z,'WT-01','Raw capture',a,'Dedicated receiver TK-'+z)
    pipe('RT-'+z,'WT-01',z,'Technical return',b,'Release to same wing only')
    devices.extend([['OK-'+z,'WT-01','RT-'+z,'Release permissive','Close return if sample is pending'],['SP-'+z,'WT-01','CD-'+z,'Sample point','Hold unverified water']])
tanks+=[['TK-P','PW-01','Clean service buffer',550,17.4,None,'One day minimum. Protect emergency reserve.'],['TK-U','PW-01','Independent drinking and hygiene',550,60.03,None,'Usable 72-hour charge including 15% margin'],['TK-O','PW-01','Electrolysis only',550,emergency,None,'Separate high-purity supply and independent power'],['MED','C-A5','Protected medical bottles',5,5,None,'One event allowance']]
pipe('PW-G','PW-01','U-B4','Hydration and galley',15.,'No additional cooking volume')
pipe('PW-H','PW-01','C-A3','Minimum hygiene',2.4,'No laundry allowance')
pipe('WW-H','C-A3','C-A4','Hygiene collection',2.4,'Upper estimate if fully collected')
pipe('OG-A','PW-01','ECL-01','Electrolysis supply',s['oxygenFeed'],'Full-loss rate in last column',emergency/3)
pipe('RW-L','WT-01','U-A5','Isolated laboratory service',0,'Separate technical source. Volume TBD')
pipe('RJ-L','U-A5','C-A4','Segregated lab returns',0,'Dedicated closed hold. Volume TBD')
pipe('RJ-T','WT-01','C-A4','Treatment reject',s['rejected'],'Separate hold. No direct discharge or mixing')
for key,station,*_ in tanks[:-1]:
    for tag,signal in [('LT','Level indication'),('LS','Independent limit')]:devices.append([tag+'-'+key,station,key,signal,'Verify usable inventory and independent alarm'])
devices.extend([['QI-P','PW-01','TK-P','Potable acceptance','Qualified release only'],['QI-O','PW-01','TK-O','Feed acceptance','Verify generator quality spec']])
write('Water-storage','Tank,Location,Service,Proposed working L,Required usable L,Hours if fully available,Basis',tanks)
write('Water-devices','Tag,Station,Service,Role,Check',devices)
write('Water-branches','Wing,Potential Ld,Captured Ld,Uncaptured Ld,Reject Ld,Returned Ld,Harvest debit Ld,Makeup Ld,Mean captured Lh,Peak captured Lh',streams)
write('Service-runs','Run,From,To,Use,Reference Ld,Plan m,Two risers m,Length with 15 percent m,Basis,Contingency Ld',schedule)
write('Pipe-datums','Line,Sequence,Hub X m,Hub Y m,Z above grade m',datums)
write('Water-references','ID,Source,Application,Link',[
['W1','NASA-STD-3001 Vol. 2','Hydration 2.5 L and personal hygiene 0.4 L per seat-day. Medical 5 L per event. Additional loads depend on the mission.','https://www.nasa.gov/wp-content/uploads/2025/05/nasa-std-3001-vol-2.pdf#page=71'],
['W2','NASA ISS water recovery milestone','Historical benchmark only. Both project recovery fractions are assumptions.','https://www.nasa.gov/missions/station/iss-research/nasa-achieves-water-recovery-milestone-on-international-space-station/'],
['W3','NASA Environmental Control and Life Support System','Separate oxygen generation and water processing functions. Feed ratio from electrolysis stoichiometry.','https://www.nasa.gov/reference/environmental-control-and-life-support-systems-eclss/'],
['W4','NASA Biomass Production Chamber','Heritage chamber results. Actual yield requires trials.','https://ntrs.nasa.gov/citations/20040089951'],
['P1','SEARCH mission basis','Crew cases and R17 segregation','../mission/Mission_requirements.csv'],
['P2','Stage 10 independent ECLSS','15% margin. 72 h emergency case. 5.658 kg O2/day and 7.176 kg CO2/day capacity targets.','../farm/Backup-allocation.csv'],
['P3','Stage 11 food basis','Yield, water and lamp proxies. Dietary limits remain.','../food/Full-crops.csv'],
['P4','Purdue Zucrow local trace','Digitized study. No surveyed bearing or land approval.','../site/drawings/Zucrow-tract.csv'],
['P5','Stage 12 assumptions','98% capture, 98% technical acceptance, 1.5 peak factor, 6 h hold, 550 L working volumes, 90% feed utilization.','Water-cases.csv']])
js('water12','WATER12',dict(baseline=s,cases=cases,streams=streams,tanks=tanks,devices=devices,lines=lines,runs=schedule,stoich=stoich,emergency=emergency))
print('Water',s['external'],len(devices),emergency)
