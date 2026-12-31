"""Create the public review tables and compact browser data."""
from study import *
from collections import defaultdict
import io
def add(z,k,data):
    entry=zipfile.ZipInfo(k,(2026,12,30,0,0,0))
    z.writestr(entry,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
def dump(rows):
    o=io.StringIO();csv.writer(o).writerows(rows);return o.getvalue()
def anchors():
    rooms=rows('solar/P09-rooms');routes={r['Bay']:r for r in rows('solar/P09-routes')}
    zones={r['Tag']for r in rows('flow/Volumes')}
    assert len(zones)==269 and len(rooms)==82 and len(routes)==82 and len(rows('solar/P09-exits'))==14
    assert len([r for r in rooms if r['Function'].startswith('Crew quarters')])==3
    assert all(r['Tag']in zones and r['Tag']in routes for r in rooms)
    assert set(phase)=={r['Tag']for r in rooms if r['Zone']!='C'}
    assert all(routes[q]['Exit A']!=routes[q]['Exit B']for q in routes)
    assert all(len([r for r in phase if r[2]==z])==22 for z in 'WES')
    assert all({b[1]for b in farm['plan']if b[0][2]==z}==set(names)for z in 'WES')
    for mode in ['FEA','CFD']:
        sets=defaultdict(set)
        for r in rows('flow/Assembly-zone-'+mode):sets[r['Key']].add(r['Tag'])
        assert len(sets)==(73 if mode=='FEA'else 8)and all(s==zones for s in sets.values())
    cad=rows('reinforce/P11-register')[0];pad=only('solar/ZC01-P05-use',Zone='H')
    a,b=[float(cad['Max '+x+' m'])-float(cad['Min '+x+' m'])for x in 'XY']
    assert a<=float(pad['Width m'])and b<=float(pad['Depth m'])
    west=only('flow/Assembly-FEA',Key='Wet-36-1')
    assert west['Movement tag']=='TN-W'and abs(float(west['Peak displacement mm'])-29.7173)<.001
    assert float(only('flow/Assembly-CFD',Key='West')['First saturation min'])==6
    roles={'U-A6':'Bookable quiet room at the crew terminal. Schedule supply access outside quiet use. Check acoustic separation.',
      'U-B5':'Shared lounge and dry storage. Keep exit and inspection paths clear.',
      'U-A5':'Science and maintenance on separate schedules. Check replacement space and contamination controls.',
      'C-A5':'Medical priority. Suspend exercise for privacy, treatment or lost airflow.',
      'ECL-01':'Independent air equipment. Verify isolation, cooling, air monitoring and power.',
      'M-B8':'Research only. Zero additional nutrition and gas credit.'}
    roomdata=[dict(tag=r['Tag'],zone=r['Zone'],use=r['Function'],closest_m=routes[r['Tag']]['Closest m'],blocked_m=routes[r['Tag']]['Worst single edge loss m'],exit_a=routes[r['Tag']]['Exit A'],exit_b=routes[r['Tag']]['Exit B'],review=roles.get(r['Tag'],'Retain existing function and route. Verify clearances.'))for r in rooms]
    save('Room-review',roomdata)
    hardware=rows('food/Full-partial-cost');c1=rows('food/Rack-costs')
    def cost(a,k,n):return sum(float(r[k]or 0)for r in a[:n])
    shell=sum(float(r['Total all kg'])for r in rows('reinforce/P11-masses'))
    mix=[dict(design='ZR1 P05',rooms=42,farm_bays=26,active_trays=312,active_m2=247.104,kcal_d=old['totals']['kcal'],protein_g_d=old['totals']['protein'],farm_kWh_d=old['totals']['kwh'],partial_USD=cost(c1,'Partial extended USD',5),with_labor_USD=cost(c1,'Partial extended USD',8),shell_subset_kg='',width_m=80.29,depth_m=62.396),
      dict(design='ZR7 P11',rooms=82,farm_bays=66,active_trays=1360,active_m2=farm['t']['area'],kcal_d=farm['t']['kcal'],protein_g_d=farm['t']['protein'],farm_kWh_d=farm['t']['energy'],partial_USD=cost(hardware,'USD',4),with_labor_USD=cost(hardware,'USD',6),shell_subset_kg=shell,width_m=a,depth_m=b)]
    save('Six-person-layouts',mix)
    return mix
def reserve_grid():
    # Apply the actual 1,360 lot starts, withdrawing every possible single bay in turn.
    base=produce('base')['pick'];results=[];stocks=[]
    for days in spans:
        minimum=pos(-cum(base[:days]-menu).min(0));maxima=minimum.copy()
        for tag,name,tiers,n,*_ in farm['plan']:
            i=names.index(name);c=crops[i]['days']
            missed=(((day[:days,None]-phase[tag])%c)==0).sum(1)*kg[i]*c
            need=pos(-cum(base[:days,i]-missed-menu[i]).min())
            maxima[i]=max(maxima[i],need)
            live=(tr[i]-n)*kg[i];assert live>=menu[i]-1e-7
            results.append(dict(days=days,removed=tag,crop=name,remaining_kg_day=live,menu_kg_day=menu[i],opening_kg=need,planning_kg=opening[i],gap_kg=pos(need-opening[i])))
        for j,name in enumerate(names):
            stocks.append(dict(days=days,crop=name,menu_kg_day=menu[j],base_day1_kg=minimum[j],worst_day1_kg=maxima[j],all_phase_kg=opening[j],full_loss_kg=menu[j]*days,with_10pct_loss_kg=menu[j]*days/.9))
    save('Bay-loss',results);save('Reserve-sizing',stocks)
    assert max(r['gap_kg']for r in results)<1e-6
    return stocks
def build():
    frontier,plans,nutrients=size();layouts=anchors();stocks=reserve_grid()
    traces={};allrows=[];pantry=[];heat=[];daily=io.StringIO();wri=csv.writer(daily)
    fields='food_kcal extra_kcal O2_need_kg CO2_feed_kg water_L load_kWh PV_kWh unserved_kWh end_kWh CO2_remove_kg reject_L residue_kg O2_unmet_kg CO2_unmet_kg N2_need_kg'.split()
    wri.writerow(['world','cover_in','scenario','day',*fields])
    with zipfile.ZipFile(D/'Mission-traces.zip','w')as z:
        for w,d in itertools.product(worlds,covers):
            env=environment(w,d)
            heat.append(dict(world=w,cover_in=d,weather_start_h=env['start'],ZR1_mean_HVAC_kW=env['hvac1'],ZR7_mean_HVAC_kW=env['hvac7'],ZR1_mean_thermal_study_kW=env['input1'],ZR7_mean_thermal_study_kW=env['input7']))
            for code in cases:
                for days in spans:
                    s,t,detail,hr=sim(w,d,code,days);allrows.append(s)
                    if w=='Earth'and d==12:pantry.extend(detail)
                    key=f'{w}-{d}-{code}'
                    if days==90:
                        for j,r in enumerate(t):wri.writerow([w,d,code,j+1,*np.round(r,5)])
                        if code in ('base','cloud','trip'):
                            add(z,key+'.csv',dump([['hour','source_kW','PV_kW','stored_kWh','charge_kW','discharge_kW','spill_kW','unserved_kW','brush_kW','extra_process_kW','extra_exchange_kW']]+[[i+1,*np.round(r,5)]for i,r in enumerate(hr)]))
                    if days==90 or code=='carbon':
                        # A shorter carbon-limited run solves its own interval constraint.
                        traces[key+('-'+str(days)if days<90 else '')]=np.rint(t[:,[0,1,2,3,4,5,6,7,8,9]]*10).astype(int).tolist()
        add(z,'Cumulative-days.csv',daily.getvalue())
    save('Mission-cases',allrows);save('Pantry',pantry);save('Thermal-bridge',heat)
    save('Scenario-key',[dict(code=k,event=v[0],assumption=v[1])for k,v in cases.items()])
    # Use the same outputs in the explorer. Prefix-shared series are verified in check.py.
    keys=list(allrows[0])
    data=dict(keys=keys,runs=[[r[k]for k in keys]for r in allrows],paths=traces,cases=cases,plans=plans[:3],layout=layouts,heat=heat,frontier=frontier,
        stocks=stocks,nutrients=nutrients,menu_kg=menu.sum(),opening_kg=opening.sum(),traces=fields[:10])
    Path('website/sim-data.js').write_text('const MISSION21='+json.dumps(pack(data),ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n')
    print('Runs',len(allrows),'Paths',len(traces),'Layouts',layouts)
if __name__=='__main__':build()
