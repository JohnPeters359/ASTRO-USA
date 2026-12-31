"""Multi-rate mission balances. Separate service requirements from deliverability."""
from model import *
cases['hold']=('Retain half the surplus','Divert half the mean edible surplus from process return to reserve inventory. Storage and quality remain unverified.')
cases['carbon']=('No supplemental CO₂','Solve for yield with crew and process carbon only. Use a reversible CO₂ buffer and keep full light and vapor loads.')
crew=np.array([list(map(float,r.values()))for r in rows('air/Crew-profile')])
phase={b[0]:[]for b in farm['plan']}
for l in rows('water/Full-lots'):phase[l['Tray'][:5]].append(int(l['First harvest day']))
residue={(l['Wing'],l['Crop']):float(l['Dry residue kg per tray'])for l in rows('waste/Harvest-holds')}
N=90;hour=np.arange(24);day=np.arange(N);clock=crew[:,0]
galley=np.array([float(g['Total L before washing'])for g in rows('galley/Galley-days')])
motor=rows('reinforce/Brush-cycle')
def cum(x):return np.cumsum(x,axis=0)
def date(x):
    z=np.flatnonzero(x>1e-6)
    return int(z[0]+1) if len(z) else 0
def delta(x):return float(np.ptp(np.r_[0,cum(x.ravel()-x.mean())*.25]))
def pos(x):return np.maximum(0,x)
def max3(x):return np.max(np.convolve(x,np.ones(3),'valid'))
def roundday(x):return x.reshape(-1,24).sum(axis=1)
def sweep(w,d):
    # Integrate motor slots across each clock hour. Roof only on covered Earth.
    q=np.zeros(24)
    if w=='Earth':
        for r in motor:
            if not d and not r['Table'].startswith('PV'):continue
            a,b=[float(r[k])/3600+9 for k in ['Start s','Finish s']]
            q+=float(r['Energy Wh'])/1000*pos(np.minimum(hour+1,b)-np.maximum(hour,a))/(b-a)
    return q
@lru_cache(None)
def produce(code,scale_y=1.):
    fallback=code in ('off','bank','both','trip')
    bi=waste[17 if fallback else {'west':18,'process':13,'hold':8}.get(code,0)]
    pick=np.zeros((N,7));take=np.zeros((N,96));vapor=np.zeros((3,24));dry=np.zeros((N,3))
    led=np.zeros(24);active=np.zeros(7)
    for tag,name,t,n,_,start,h,*rest in farm['plan']:
        i=names.index(name);z='WES'.index(tag[2]);r=crops[i];p=np.array(phase[tag])
        assert len(p)==n and n<=10*t
        if fallback or code=='west'and z==0 or code=='bay'and tag=='F-W01':continue
        active[i]+=n;cycle=r['days']
        batch=(((day[:,None]-p)%cycle)==0).sum(axis=1)
        pick[:,i]+=batch*(kg[i]*cycle)
        dry[:,z]+=batch*residue[tag[2],name]
        age=((day[:,None]-p-1)%cycle+.5)/cycle
        scale=(1-.6*np.cos(np.pi*age)).mean(axis=1)*unitC[i]*n
        on=(clock-start)%24<h
        take+=scale[:,None]*np.where(on,1.1/h,-.1/(24-h))
        if code=='dark':
            take[0,on&(clock>=12)&(clock<18)]-=scale[0]*(1.1/h+.1/(24-h))
        light=(hour-start)%24<h
        vapor[z]+=r['water']*n/tr[i]*np.where(light,.8/h,.2/(24-h))
        led+=rest[-1]*light
    dropped=np.zeros(N)
    if code=='batch':
        dropped[:7]=pick[:7,-1];pick[:7,-1]=0
    pick*=scale_y;dry*=scale_y;take*=scale_y
    food=pick
    # Charge pantry with each day's usable harvest before service. Do not borrow from future days.
    ledger=opening+cum(food-menu)
    top=np.maximum.accumulate(pos(-ledger),axis=0)
    stock=ledger+top
    assert stock.min()>-1e-8
    # Withdrawn menu stock never doubles as emergency rations or carbon return.
    process=bi['processO2'];back=bi['cropReturned']+bi['liquidCO2']+bi['solidsCO2']
    if code in ('bay','carbon'):
        ret=.96*(scale_y*active@unitC-np.minimum(menu,scale_y*active*kg)@(v('h')/menu))
        process+=(ret-bi['cropReturned'])*32/44;back+=ret-bi['cropReturned']
    if code=='batch':
        # Hold contaminated harvest outside of the loop. Keep the scheduled process load as a stress bound.
        assert np.all(dropped[7:]==0)
    ox=take*prior*(.99 if code=='delivery'else 1)-process/24
    carbon=take-back/24
    u,g=crew[:,4:6].T if code=='pair'else crew[:,2:4].T
    if fallback:u=u*1.15;g=g*1.15
    humid=np.tile(vapor,(1,N))
    col=humid*.98
    if code=='dryer':col[0,12:18]=0
    held=np.zeros(3);spill=np.zeros_like(col);pending=np.zeros(N*24)
    if code=='drain':
        for h in range(12,20):
            held+=col[:,h]
            spill[:,h]=pos(held-550);held=np.minimum(held,550)
            pending[h]=held.sum()
        # Count only the overflow as a loss. Restored treatment has to clear the backlog.
    captured=roundday(col.sum(0));lost=roundday(spill.sum(0))
    returned=(captured-lost)*.98;reject=(captured-lost)*.02
    foodwater=active@((v('kg')*v('wetFrac'))/tr)
    water=humid.sum(0).reshape(N,24).sum(1)-returned+foodwater
    # Independent maximum initial clean-buffer requirement during the treatment interruption.
    extra=float(col[:,12:20].sum()*.98)if code=='drain'else 0.
    return dict(fallback=fallback,bi=bi,active=active*scale_y,process=process,pick=pick,take=take,ox=ox,carbon=carbon,u=u,g=g,led=led,
        dropped=dropped,top=top,stock=stock,water=water,returned=returned,reject=reject,lost=lost,pending=pending,extra=extra,vapor=vapor,captured=captured,dry=dry)
@lru_cache(None)
def environment(w,d):
    a=f'{w}-{d}in'
    bank=only('battery/Bank-options',World=w,Cover=d)
    protect=only('battery/Protection',World=w,Cover=d)
    hourly=zread('battery/'+a+'-B18')
    full=zread('power/'+a+'-Full');em=zread('power/'+a+'-Critical')
    oldth=zread('thermal/ZR1-'+a);newth=zread('thermal/ZR7-'+a)
    assert np.allclose(full[:,15],hourly[:,1],atol=.002)
    # Day aligned starts, 90 d within a single planetary weather record. Earth crosses year-end.
    if w=='Earth':start=8016
    else:
        h=14*24 if w=='Moon'else 90*24
        c=np.r_[0,cum(hourly[:,2]-hourly[:,1])]
        options=np.arange(0,len(hourly)-N*24+1,24)
        start=int(options[(c[options+h]-c[options]).argmin()])
    idx=(start+np.arange(N*24))%len(hourly);first=float(hourly[start-1,5])
    # Magnitude of the change only. Thermal correction is conservatively priced as resistance trim.
    extra=np.abs(newth[idx,9])*(24.835336634/20.092-1) if w!='Earth'else np.zeros(N*24)
    return dict(full=full[idx],em=em[idx],start=start,first=first,bank=bank,prot=protect,pv=hourly[idx,2],low=hourly[idx,3],extra=extra,
        hvac1=float(oldth[idx,6].mean()),hvac7=float(newth[idx,6].mean()),input1=float(oldth[idx,14].mean()),input7=float(newth[idx,14].mean()))
def dispatch(load,pv,initial,limit,pcs):
    eta=.85**.5
    out=np.zeros((len(load),5))
    soc=initial
    for i,x in enumerate(pv-load):
        charge=min(max(0,x),pcs,(limit-soc)/eta)
        draw=min(max(0,-x),pcs,soc*eta)
        soc+=charge*eta-draw/eta
        out[i]=soc,charge,draw,max(0,x-charge),max(0,-x-draw)
    s,q,p,e,g=out.T
    assert min(s)>=-1e-6 and max(s)<limit+1e-6 and np.allclose(pv+p+g,load+e+q)
    assert abs(initial+q.sum()*eta-p.sum()/eta-s[-1])<1e-6
    return out.T
def sim(w,d,code,days):
    a=produce(code);b=environment(w,d);f=a['fallback'];n=days*24
    case='Zucrow air'if w=='Earth'else 'Lunar A'
    scope='Core' if f else 'Whole'
    inv=only('flow/Inventory',Case=case,Zone='C' if f else 'All')
    reserve=only('flow/Reserve',Case=case,Scope=scope,**{'Leak pct per day':.01})
    losses=only('flow/Loss',Case=case,Events=int(w!='Earth'),**{'Leak pct per day':.01,'Recovery pct':95})
    def gasloss(gas):
        if f:return np.full(96,float(inv[gas+' kg'])*.0001/24)
        total=float(losses[gas+' kg day'])
        leak=float(inv[gas+' kg'])*.0001
        x=np.full(96,leak/24);x[48]+=4*(total-leak);return x
    scale_y=1.
    if code=='carbon':
        # Uniform mature crop response. Solve total carbon over this interval, including physical gas losses.
        lo,hi=0.,1.
        source=6.24+w0['solidsCO2']+w0['liquidCO2']-gasloss('CO2').sum()*.25
        nominal=a['take'][:days].sum()*.25/days
        for _ in range(55):
            y=(lo+hi)/2
            ret=.96*(y*w0['uptake']-np.minimum(menu,y*v('kg'))@(v('h')/menu))
            if y*nominal>source+ret:hi=y
            else:lo=y
        scale_y=lo;a=produce(code,scale_y)
    o,c,t=[a[k][:days]for k in ('ox','carbon','take')]
    do=a['u']+gasloss('O2')-o;dc=a['g']-gasloss('CO2')-c
    oo=do.sum(1)*.25;cc=dc.sum(1)*.25
    # Daily trim and reversible storage. Intraday capacity and single failures are separate checks.
    need=pos(oo);remove=pos(cc);feed=pos(-cc)
    if code=='carbon':
        assert abs(cc.sum())<1e-4
        remove*=0;feed*=0
    gen=np.minimum(need,0 if code=='both'else 9.2)
    scrub=np.minimum(remove,0 if code=='both'else 3.7 if code=='bank'else 7.4)
    makeup=np.full(days,gasloss('N2').sum()*.25)
    base=b['em'if f else 'full'][:n]
    motorload=(np.tile(sweep(w,d),days)*(np.arange(n)//24%7==0))if not f else np.zeros(n)
    shed=np.zeros(n)
    if code=='dark':shed[12:18]=a['led'][12:18]
    extra=np.zeros(n)if f else b['extra'][:n]
    # Retain original process and HVAC allowances. Only ADD incremental generator / removal duty.
    # No credit for power saved by failed gas equipment or a full crop loss within a live shell.
    inc=pos(gen.repeat(24)*7.5/24-base[:,19])+pos(scrub.repeat(24)*2.4/7.4-base[:,20])
    load=base[:,15]+(motorload+extra+inc)/.94-shed/.97
    pv=b['low' if code=='cloud'else 'pv'][:n];bank=b['bank'];ab=b['prot']
    first=b['first'];limit=float(bank['Accessible kWh']);pcs=float(bank['Working PCS kW'])
    if code=='trip':
        first=limit=.576*float(ab['Each protected installed kWh'])
        pcs=float(ab['Each protected PCS kW']);pv=np.zeros(n)
    soc,ch,draw,spill,gap=dispatch(load,pv,first,limit,pcs)
    if code=='trip'and date(gap):
        # Complete outage from the first unsupported hour onward. Partial service gets zero air credit.
        live=np.arange(n)<date(gap)-1
        gen*=live.reshape(-1,24).mean(1);scrub*=live.reshape(-1,24).mean(1)
    ro=float(reserve['72h O2 usable kg']);rc=float(reserve['72h CO2 capacity kg'])
    oshort=pos(cum(need-gen)-ro);cshort=pos(cum(remove-scrub)-rc)
    gal=np.zeros(days)if f else galley[(b['start']//24+np.arange(days))%7]
    h2o=17.4+gal+gen*1.25+a['water'][:days]
    daily=lambda key:a[key][:days]
    pick=daily('pick');prod=pick@kcal
    consume=daily('top');pantry=daily('stock')
    importK=consume@kcal
    gross=prod.sum();receipt=prod.cumsum()+opening@kcal+importK
    assert np.allclose(receipt-18210*np.arange(1,days+1),pantry@kcal)
    # Average conditional flow to process/hold. Report the explicit discrepancy with actual harvest.
    nominal=np.maximum(0,a['active']*kg-menu)
    routed=nominal*(1-a['bi']['stockFraction'])
    pool=pantry-cum(np.tile(routed,(days,1)))
    # Credit only a preloaded, unproven working pool to close deficits. No negative stores.
    bridge=pos(-pool.min(0))
    pool+=bridge
    assert pool.min()>-1e-5
    residue=daily('dry')
    peak=max(max3(x)for x in residue.T)
    req=np.maximum(0,-cum(pick-menu).min(0))
    served=opening+consume[-1]+pick.sum(0)-pantry[-1]
    assert np.allclose(served,menu*days)
    co2load=days*a['g'].sum()*.25;o2load=days*a['u'].sum()*.25
    s=dict(world=w,cover_in=d,scenario=code,days=days,start_h=b['start'],scope=scope,yield_scale=scale_y,
        O2_crew_kg=o2load,CO2_crew_kg=co2load,O2_gross_kg=prior*t.sum()*.25,O2_process_kg=a['process']*days,O2_net_pct=100*o.sum()*.25/o2load,CO2_net_pct=100*c.sum()*.25/co2load,
        O2_after_losses_pct=100*o.sum()*.25/(o2load+days*gasloss('O2').sum()*.25),
        O2_need_kg=need.sum(),O2_surplus_kg=pos(-oo).sum(),N2_need_kg=makeup.sum(),CO2_feed_kg=feed.sum(),CO2_remove_kg=remove.sum(),O2_generator_kg=gen.sum(),
        O2_swing_kg=max(delta(q)for q in do),CO2_swing_kg=delta(dc)if code=='carbon'else max(delta(q)for q in dc),CO2_peak_crew_kg_h=a['g'].max(),O2_peak_crew_kg_h=a['u'].max(),
        O2_opening_kg=float(inv['O2 kg']),N2_opening_kg=float(inv['N2 kg']),O2_72h_kg=ro,CO2_72h_kg=rc,N2_72h_kg=float(reserve['72h N2 usable kg']),
        O2_unmet_kg=oshort[-1],CO2_unmet_kg=cshort[-1],first_air_gap_day=date(oshort+cshort),
        food_kcal=gross,kcal_pct=100*gross/18210/days,protein_g=pick.sum(0)@protein,menu_kcal=18210*days,
        opening_kg=opening.sum(),opening_min_kg=req.sum(),extra_kg=consume[-1].sum(),extra_kcal=importK[-1],first_extra_day=date(importK),
        held_target_kg=days*a['bi']['heldKg'],process_stock_kg=bridge.sum(),closing_kg=pool[-1].sum(),discarded_kg=daily('dropped').sum(),
        crew_L=17.4*days,galley_L=gal.sum(),generator_L=gen.sum()*1.25,farm_L=daily('water').sum(),water_L=h2o.sum(),return_L=daily('returned').sum(),
        reject_L=daily('reject').sum(),overflow_L=daily('lost').sum(),hold_L=a['pending'].max(),delay_buffer_L=a['extra'],uncaught_L=days*a['vapor'].sum()-daily('captured').sum(),
        urine_L=9*days,hygiene_L=2.4*days,solids_kg=1.17*days,residue_kg=residue.sum(),wing_peak72_kg=peak,wing_over37_kg=pos(peak*1.15-37),
        issued_PV=int(bank['Issued modules']),start_kWh=first,usable_kWh=limit,PCS_kW=pcs,load_kWh=load.sum(),PV_kWh=pv.sum(),motor_kWh=motorload.sum(),gas_delta_kWh=inc.sum()/.94,
        lock_delta_kWh=extra.sum()/.94,HVAC_peak_kW=base[:,7:10].sum(1).max(),sink_peak_kW=base[:,22].max(),peak_kW=load.max(),low_kWh=soc.min(),end_kWh=soc[-1],spilled_kWh=spill.sum(),
        loss_kWh=ch.sum()*(1-.85**.5)+draw.sum()*(1/.85**.5-1),unserved_kWh=gap.sum(),gap_hours=int((gap>1e-6).sum()),first_gap_hour=date(gap),backup_peak_kW=gap.max(),restore_kWh=float(pos(first-soc[-1])/.85**.5))
    traces=np.array([cum(prod),importK,cum(need),cum(feed),cum(h2o),cum(roundday(load)),cum(roundday(pv)),cum(roundday(gap)),soc[23::24],cum(remove),cum(daily('reject')),cum(residue.sum(1)),oshort,cshort,cum(makeup)]).T
    detail=[dict(scenario=code,crop=name,days=days,opening_kg=opening[i],minimum_kg=req[i],harvest_kg=pick[:,i].sum(),served_kg=served[i],extra_kg=consume[-1,i],process_pool_kg=bridge[i],routed_kg=routed[i]*days,closing_kg=pool[-1,i])for i,name in enumerate(names)]
    return s,traces,detail,np.column_stack((load,pv,soc,ch,draw,spill,gap,motorload,inc,extra))
if __name__=='__main__':
    for k in cases:
        s,t,r,h=sim('Earth',12,k,90)
        print(k,*[round(float(s[q]),3)for q in ['O2_net_pct','CO2_net_pct','kcal_pct','extra_kg','process_stock_kg','water_L','unserved_kWh','first_air_gap_day','first_gap_hour','wing_peak72_kg']])
