"""Export the weather, hourly thermal plant loads, sensitivity study and Stage 16 inputs."""
from model import *
labels=['Exposed','12 in','3 ft'];runs=[];cases=[];stress=[];profiles=[];events=[];winter=[];zones=[];mesh=[];handoff=[];reject=[];summary=[]
def metrics(q):
    return dict(heat=q['heat'].max(),cool=q['cool'].max(),trim=q['trim'].max(),latent=q['latent'].max(),recovery=q['recovered'].mean()*8.76,
        electric=q['electric'].max(),annual=q['electric'].mean()*8.76,source=q['supply'].max(),sink=q['reject'].max(),
        heatMWh=q['heat'].mean()*8.76,coolMWh=q['cool'].mean()*8.76,trimMWh=q['trim'].mean()*8.76,
        periodMWh=q['electric'].sum()/1000,peakHour=int(q['electric'].argmax()),heatHour=int(q['heat'].argmax()),coolHour=int(q['cool'].argmax()))
def writezip(name,indexed):
    with zipfile.ZipFile(D/(name+'.zip'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8)as z:
        for f,(labels,data) in indexed.items():
            sm=io.StringIO();sm.write(labels+'\n')
            np.savetxt(sm,np.array(data).T,delimiter=',',fmt=['%d']+['%.3f']*(len(data)-1))
            zi=zipfile.ZipInfo(f+'.csv',date_time=(2026,12,29,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(zi,sm.getvalue())
def modes(w,d):
    entries=['Weather','Lights out','Standby','Door traffic','No recovery','Low COP','Lower gains','High gains','Weak shell']
    if d:entries+=['Lower k','Higher k','Tight contact','Poor contact','Thin flank']+(['Drier soil','Wet soil']if w=='Earth'else [])
    if w!='Earth':entries+=['Dusty skin']
    return entries
for w in worlds:
    data=climate(w);h=np.arange(data['n'])
    writezip('Environment-'+w, {k:('Hour,Air C or -273.15 vacuum flag,Effective sky K,Ground surface K,Deep K,Solar W per m2,External h W per m2K,RH fraction', [h,c['air']-273.15,c['sky'],c['ground'],c['deep'],c['sun'],c['h'],c['rh']])for k in ('Annual','Weather') for c in [climate(w,k)]})
    for idx,d in enumerate(depths):
        base=wall(w,d);n=data['n']
        vals={};conditions=['Annual']+modes(w,d)
        for scenario in conditions:
            fields=wall(w,d,scenario)if scenario in ('Weather','Weak shell','Lower k','Higher k','Tight contact','Poor contact','Thin flank','Drier soil','Wet soil','Dusty skin')else base
            for design in designs:
                q=balance(design,w,fields,scenario);m=metrics(q)
                if scenario=='Annual':vals[design]=q
                if scenario=='Weather':
                    tempfields=fields
                s=dict(design=design,world=w,coverM=d,case=scenario,**m)
                stress.append(s)
        refined=wall(w,d,'Annual',20,2)
        for design,q in vals.items():
            m=metrics(q);st=[k for k in stress if k['design']==design and k['world']==w and k['coverM']==d]
            met=metrics(balance(design,w,refined))
            mesh.append([design,w,d,m['annual'],met['annual'],100*(met['annual']/m['annual']-1),m['heat'],met['heat'],m['cool'],met['cool'],m['electric'],met['electric']])
            root=[design,w,d]
            for i,z in enumerate(zlist[design]):
                zones.append([*root,z,q['raw'][i].max(),q['zoneCool'][i].max(),q['raw'][i].mean()*8.76,q['zoneCool'][i].mean()*8.76])
            # Twelve equal reporting intervals on planetary cases, calendar months for Purdue.
            bins=np.repeat(np.arange(12),mdays*24)if w=='Earth'else h*12//n
            month=[]
            for i in range(12):
                sel=bins==i
                hh=[q[k][sel].mean()for k in ('heat','cool','electric','trim')]
                month.append(hh)
                profiles.append([*root,i+1,sum(sel),*hh,q['electric'][sel].sum()/1000,q['wall'][sel].mean()])
            markers=[]
            for code in ['heat','cool','electric']:
                t=int(q[code].argmax())
                a=(t+np.arange(-12,12))%n
                markers.append(dict(hour=t,window=[[float(u)for u in q[k][a]]for k in ('heat','cool','electric','wall','latent')]))
            bylevel=[]
            for key in ('heat','cool','electric','sink'):
                b=max(st,key=lambda r:r[key])
                bylevel.append([b['case'],b[key]])
            # Cold start and one hour of no thermal control. Conservative dry thermal mass bound.
            storm=balance(design,w,tempfields)
            dry=balance(design,w,tempfields,'Standby')
            t0=int(np.argmin(np.convolve(dry['wall']+dry['vent'],np.ones(12),'valid')))
            loss=np.maximum(0,-(dry['wall']+dry['vent']+dry['gains']))[t0:t0+12]
            mass=A[design].sum()*90/3600
            startup=mass*(22-5)/12+loss.max()
            off=(q['gains']+q['wall']+q['vent'])/mass
            event=st[conditions.index('Lights out')]
            e0=np.argmin(np.convolve(q['wall'],np.ones(6),'valid'))
            dark=balance(design,w,base,'Lights out')
            sl=slice(e0,e0+6)
            events.append([*root,t0,mass,loss.max(),startup,loss.sum()+mass*17,off.min(),off.max(),int(e0),dark['trim'][sl].max(),dark['electric'][sl].sum(),q['electric'][sl].sum()])
            if w=='Earth':
                for name,a,b in [('Cold snap',13,16),('Hot spell',200,203)]:
                    s0=slice(24*a,24*b)
                    winter.append([design,d,name,*[storm[u][s0].max() for u in ['heat','trim','cool','electric','reject']],storm['electric'][s0].sum()])
            rads=[]
            if w!='Earth':
                for dirty,eps,absorb in [('Shaded',.88,.15),('Dust stress',.72,.60)]:
                    env4=.85*data['sky']**4+.15*data['ground']**4
                    usable=eps*sig*(315**4-env4)-.08*absorb*data['sun']
                    assert min(usable)>0
                    area=q['reject']*1000/usable
                    reject.append([*root,dirty,eps,absorb,usable.min(),area.max(),int(area.argmax())]);rads.append(area.max())
            dayf=0 if w!='Earth'else 1
            summary.append(dict(design=design,world=w,depth=d,hours=n,**m,innerMinC=base[1][:-1].min(),interfaceMinC=base[1][-1].min(),startupKW=startup,driftMin=off.min(),driftMax=off.max()))
            row=dict(id=design,w=w,d=d,level=labels[idx],m=m,bins=month,peaks=markers,tests=[[v['case'],v['heat'],v['cool'],v['electric'],v['annual'],v['trim'],v['sink']] for v in st],worst=bylevel,rad=rads,startup=startup,drift=[off.min(),off.max()],inside=base[1][:-1].min(),port=base[1][-1].min())
            runs.append(row)
            handoff.append([*root,n,m['annual'],m['periodMWh'],m['electric'],m['peakHour'],m['source'],q['supply'].mean()*8.76,q['fans'].mean()*8.76,*(j for pair in bylevel for j in pair),startup])
        # Current habitat and comparator. Compact CSV per design and destination, separate from the review ZIP.
        for design,q in vals.items():
            keys=['heat','cool','latent','recovered','trim','electric','reject','wall','vent','gains','fans','LED','farm','supply']
            outname=f'{design}-{w}-{[0,12,36][idx]}in'
            writezip(outname,{outname:('Hour,'+','.join(k+' kW'for k in keys),[h,*[q[k]for k in keys]])})
        print(w,d,round(vals['ZR7']['electric'].mean()*8.76,1),flush=True)
save('Thermal-cases',summary);save('Sensitivities',stress)
out('Stage16-handoff','Design,World,Hub cover m,Hours,HVAC MWh annualized,HVAC MWh period,HVAC peak kW,Peak hour,All modeled coincidence kW,All modeled annualized MWh,Fan MWh already in total,Max gross heat case,kW heat,Max cool case,kW cool,Max HVAC case,kW electric,Max sink case,kW sink,Separate cold start kW',handoff)
out('Seasons','Design,World,Hub cover m,Period,Hours,Mean gross heat kW,Mean cool kW,Mean HVAC electric kW,Mean trim heat kW,HVAC electric MWh,Mean wall in kW',profiles)
out('Zone-loads','Design,World,Hub cover m,Zone,Peak gross heat kW,Peak cool kW,Gross annual heat MWh,Cool annual MWh',zones)
out('Faults-startup','Design,World,Hub cover m,Start hour weather stress,Assumed storage kWh per K,Max 12h hold loss kW,12h startup bound kW,12h startup kWh,One hour drift min K,One hour drift max K,6h trip start,Trip peak trim heat kW,Trip HVAC kWh,Same hours nominal kWh',events)
out('Purdue-weather','Design,Hub cover m,Event,Gross heat kW,Trim heat kW,Cooling kW,Peak HVAC electric kW,Sink kW,72h HVAC kWh',winter)
out('Radiator-screen','Design,World,Hub cover m,Surface,Emissivity,Absorptance,Min flux W per m2,One sided effective area m2,Peak area hour',reject)
out('Convergence','Design,World,Hub cover m,Base MWh,Refined MWh,Change pct,Base heat kW,Refined heat kW,Base cool kW,Refined cool kW,Base electric kW,Refined electric kW',mesh)
out('Column-audit','World,Condition,Modeled soil path m,Interface,Cells in soil,Steps per h,Spin cycles,End mismatch K,Max residual W per m2,Min liner C,Min outer C,Max outer C',calcLog)
# Map the Stage 13 voids to protected boundaries. No new plant is placed across them.
exits=read('water/P07-exits');cut=read('waste/Cover-openings');guard=[]
for k,x,y,*_ in exits+[['DOCK',0,44.24]]:
    slot=next(v for v in cut if v[0]==k)
    a,b,dx,dy=map(float,slot[3:]);x=float(x);y=float(y)
    assert a<=x<=a+dx and b<=y<=b+dy
    guard.append([k,x,y,dx,dy,'Keep entire cut open. No thermal hardware allocated here.'])
for k,x,y,z,*_ in read('air/Earth-risers'):
    assert float(z)>7.0044
    guard.append([k,x,y,'','',f'Earth only. {float(z)-7.0044:.3f} m above deep cover. Preserve service strip.'])
out('Protected-access','Tag,X m,Y m,Cut width m,Cut depth m,Requirement',guard)
refs=[
('NOAA NCEI','1991–2020 monthly normals, Purdue University Airport USW00014835','https://www.ncei.noaa.gov/access/services/data/v1?dataset=normals-monthly-1991-2020&endDate=9996-12-31&format=pdf&startDate=0001-01-01&stations=USW00014835'),
('EnergyPlus 24.1','Exterior surface heat balance and longwave exchange','https://energyplus.net/assets/nrel_custom/pdfs/pdfs_v24.1.0/EngineeringReference.pdf#page=93'),
('NASA Science','Lunar day and night temperatures, shadow','https://science.nasa.gov/moon/weather-on-the-moon/'),
('NASA NTRS 20230015518','Apollo conductivity by depth, lunar soil','https://ntrs.nasa.gov/citations/20230015518'),
('NASA Science','Mars day, year, atmosphere and seasons','https://science.nasa.gov/mars/facts/'),
('Grott et al., 2021','InSight local Martian soil conductivity, DOI 10.1029/2021JE006861','https://doi.org/10.1029/2021JE006861'),
('NASA NTRS 19910057365','Mars solar input and dust','https://ntrs.nasa.gov/citations/19910057365'),
('NASA thermal systems','Radiation, optical properties and view factors','https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/'),
('Graamans et al., 2017','Crop transpiration and energy balance in a plant factory','https://doi.org/10.1016/j.agsy.2017.01.003'),
('NASA NTRS 20230007338','Dust and thermal-control surfaces','https://ntrs.nasa.gov/citations/20230007338'),
('NASA GSFC','29.53-day lunar cycle','https://starchild.gsfc.nasa.gov/docs/StarChild/questions/question3.html')]
out('Thermal-sources','Source,Use,Link',refs)
def clean(r):
    if isinstance(r,(tuple,list)):return [clean(x) for x in r]
    if isinstance(r,dict):return {k:clean(v)for k,v in r.items()}
    if isinstance(r,(np.floating,float)):return round(float(r),4)
    return render(r)
Path('website/thermal15.js').write_text('const THERMAL15='+json.dumps(clean(dict(runs=runs,weather=winter,refs=refs,areas=[A[d].sum()for d in designs])),ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n')
print('Change max',max(abs(x[5]) for x in mesh),'residual',max(x[8]for x in calcLog),'tests',len(stress))
