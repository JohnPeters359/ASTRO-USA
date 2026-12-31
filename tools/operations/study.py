from register import *
import numpy as np
def power(reg):
    q=[];daily=[]
    pre=rows('integration/Mission-cases')
    from math import sqrt
    with zipfile.ZipFile(P/'integration/Mission-traces.zip')as z:
        for c in [0,12,36]:
            for code in ('base','cloud'):
                head=next(x for x in pre if x['world']=='Earth'and x['cover_in']==str(c)and x['scenario']==code and x['days']=='90')
                a=np.loadtxt(z.open(f'Earth-{c}-{code}.csv'),delimiter=',',skiprows=1)
                for case,kw in [('Earlier P11',0),('Cameras',1.455),('24 h watch',1.455),('Watch plus 2 kW',3.455),('Watch plus 5 kW',6.455)]:
                    # Earth traces start at local midnight on Dec 1. MC01-03 were previously reduced from 22 to 06.
                    night=1.45 if case not in ('Earlier P11','Cameras') else 0
                    t=float(head['start_kWh']);limit=float(head['usable_kWh']);pcs=float(head['PCS_kW'])
                    v=[];eta=sqrt(.85)
                    for h,load,pv,*rest in a:
                        need=load+(kw+(night if (int(h)-1)%24 not in range(6,22) else 0))/.97
                        charge=min(max(0,pv-need),pcs,(limit-t)/eta);draw=min(max(0,need-pv),pcs,t*eta)
                        t+=charge*eta-draw/eta
                        v.append([need,pv,t,max(0,need-pv-draw)])
                    v=np.array(v)
                    if not kw:assert abs(v[:,3].sum()-float(head['unserved_kWh']))<.05
                    for d in [31,90]:
                        j=v[:24*d];gap=np.flatnonzero(j[:,3]>1e-5)
                        q.append([c,code,d,case,round(kw,3),round((kw*24+night*8)/.97,3),*[round(max(0,x),3)for x in [j[:,0].sum(),j[:,1].sum(),j[:,1].sum()/j[:,0].sum()*100,j[:,2].min(),j[-1,2],j[:,3].sum()]],int(gap[0]+1)if len(gap)else 0,night])
                    if c==12 and code=='base':daily.append([case,*np.round(v[23::24,2],2).tolist()])
    out('Winter-power','Cover in,Weather,Days,Case,Added continuous load kW,Added source kWh daily,Total need kWh,PV kWh,Generation pct,Low kWh,End kWh,Gap kWh,First gap hour,Extra overnight kW',q)
    print([r for r in q if r[0]==12 and r[1]=='base'and r[2]==31])
    # Check fixed source increments against the original full-load schedule.
    for row in q:
        baseline=next(r for r in q if r[:3]==row[:3] and r[3]=='Earlier P11')
        assert abs(row[6]-baseline[6]-row[2]*(row[4]*24+8*row[13])/.97)<.003
    return q
def backup():
    loads=rows('power/Circuit-schedule')
    def circuit(p,g,mode='Full'):
        return next(r for r in loads if r['World']=='Earth'and r['Cover in']=='12'and r['Mode']==mode and r['Panel']==p and r['Group']==g)
    b=[('HC','06'),('HC','07'),('MC','01'),('MC','02'),('MC','03'),('MC','04')]
    assert all(float(circuit(k,j,'Critical')['Peak load kW'])==0 for k,j in b)
    assert abs(sum(float(circuit('MC',j)['Peak load kW'])*24-float(circuit('MC',j)['Mean load kWh per day'])for j in ['01','02','03'])-8*1.45)<1e-6
    # Dedicated standby energy comparison, separate from the existing emergency banks.
    comparison=[]
    for ext in [0,2,5]:
        kw=112*.015+sum(float(circuit(k,j)['Peak load kW'])for k,j in b if j!='07')+ext
        for h in [1,4,8,24,72]:
            ac=kw/.94;eta=math.sqrt(.85);capacity=ac*h*1.15/(.80*.80*.90*eta)
            comparison.append([ext,h,round(kw,4),round(ac,4),round(ac*h,3),round(capacity,3),'Separate planning comparison only. No critical bank credit. Verify real loads and transfer.'])
    out('Watch-backup','Other continuous kW,Hours,Device kW,AC source kW,AC energy kWh,Indicative nameplate kWh,Limit',comparison)
    return comparison
def schedule():
    duty=rows('mission/Crew_day');assert sum(float(r['Hours'])for r in duty)==24
    day=[]
    for t in duty:
        window=t['Local time'];h=int(window.split('–')[0])
        lights='10% cabins / 25% common'if h==22 else '45%'if h==6 else '35%'if h>=19 else '80%'
        event={6:'Confirm backup voice and local alarm health. Check air and drains before entry.',7:'Ground handover. Account for six. Review failed paths and work permits.',8:'Check work zones, tool clearances and humidity. Keep both room hatches usable.',10:'Pair 1 sequential. Verify C-A5 airflow before exercise. Medical care takes priority.',12:'Check six seats and aisle clearance. Review camera masks and active alarms.',13:'Pair 2 sequential. Confirm field check-in, vehicle lockout and rescue coverage.',15:'Pair 3 sequential. Move supplies outside occupied escape routes.',17:'Review thermal peaks and water release status. No simultaneous wet maintenance.',18:'Review the inventory and following shift staffing.',19:'Reserve U-A6 for private quiet work. No camera. Dim scenes and log local blanking.',22:'Blank cabin displays. Maintain ground watch and independent local emergency annunciation.'}[h]
        day.append([*t.values(),lights,event])
    out('Crew-watch','Local hours,Duration h,Pair one,Pair two,Pair three,Shared check,Research lights,Console check',day)
    brief=[
      ('Control room','Ground watch','Two occupied roles per shift are a planning assumption. One operator tracks life support and alarms. The other handles communication, headcounts and external response. Use trained relief for breaks.','Prove overnight coverage, independent voice, readback and fallback before each run.'),
      ('Handover','Outgoing and incoming leads','Use three eight-hour watches starting at 06, 14 and 22. Allow 15 minutes of paid overlap for each seat handover. Review six crew, visitors, failed instruments, work permits, vehicle status and overdue contacts.','Both operators sign the log. Confirm who can summon responders and who meets them at the gate.'),
      ('Video loss','Ground operator','A lost feed blanks immediately. Use independent voice and an on-site observer. Suspend a task that depends on the missing view. Reconnect to current status without crew approval.','Confirm fresh tag, field of view and time. A picture alone cannot clear a movement or verify welfare.'),
      ('Data loss','Systems operator','Show the last received time and stale status. Use local readback and the independent communication path. Never replay queued commands.','Reconcile clocks, local alarms and the roster before resuming coordinated work.'),
      ('Alarm','Crew lead','Use independent local warning and the approved incident plan. Acknowledge only to document receipt. Preserve local stop authority.','Verify alarm light, sound, emergency illumination and communication on loss of normal power and network.'),
      ('Egress','Safety lead','Keep both doors and service paths clear. Account for crew, visitors and responders at an approved muster location. Report missing people and last known location to responders.','Check door swing, latch effort and hardware under loss of power. Establish smoke separation, signed exit paths and a continuous accessible discharge before occupancy.'),
      ('Pressure','Test authority','Separate ordinary unpressurized analog use from pressure tests. No human differential-pressure test or opening under differential is proposed.','Review pressure state indication, independent local protection and rescue provisions with qualified personnel.'),
      ('Lighting','Crew lead','Use the 24-hour schedule for a windowless prototype. Measure light and spectrum at eye level before using it as a circadian intervention. Separate emergency lights from TV scenes and dimmer commands.','Test independent escape lighting and markings with every screen blank, lights off and one supply lost.'),
      ('Window research','Human factors lead','Use separate matched Moon, Mars and blank periods with balanced order. Keep a visible simulation label and a local blank control. No TV substitutes for operational visibility.','Log scene, eye-level light, work block, sleep, workload, discomfort and voluntary withdrawal. Require appropriate review and participant consent before research.'),
      ('Privacy','Site lead','Use fixed visible indicators and physical framing. No view into sleeping, hygiene, changing, medical or private-call areas. No microphone, personal tracking or recording. Ground sees the operational views without a crew permission step.','Verify physical masks with doors open and closed. Restrict real feeds to authenticated staff on a separate service. Never connect them to the public simulator.'),
      ('Mock suit','Field lead','Use unpressurized mobility mock-ups only. Check head clearance, reach, glove dexterity, thermal burden and range of motion with a buddy.','Demonstrate a two-person assisted return and a litter turn using inert fixtures before any participant trial. Nominal 1.2 m openings do not prove clearance.'),
      ('Rover transfer','Vehicle lead','Authorize one route at a time. Secure the parked mock vehicle against movement and verify alignment before a transfer. The ramp and sleeve share an outer lock.','Witness the approach, bridge gap, occupant assistance, loss of communication and independent recovery. Keep the 0.05 m lane-edge clearance open for redesign.'),
      ('Gravity yard','Yard supervisor','Keep the 15 × 10 m test cell inside the 50 × 60 m yard restricted to inert loads. Assign a separate field lead, operator, spotter and qualified rescue team. Do not count the two ground operators as the rescue team.','Approve a specialist retrieval plan and independent load protection. Exercise power loss, loss of tracking, disabled primary lift and injury reporting with inert fixtures.'),
      ('Yard alarm','Field lead','Stop the exercise. Invoke the local emergency plan and summon the designated response team. Keep bystanders clear. Maintain two-way contact where available. No untrained entry beneath a load.','Account for crew, isolate the area, preserve access for medical responders and prohibit restart pending inspection and release.'),
      ('Cover','Facilities lead','Inspect after heavy rain, freezing, thaw, settlement or disturbance. Map depth and erosion at the crest, edges, portals and vent collars. Keep drains, inspection paths, access cuts and the rover lane unobstructed.','Hold affected work for erosion, pooling, rockfall, exposed structure, unstable cover or blocked vents. A competent review must set tolerances and access controls.'),
      ('Radiation','Radiation protection lead','Prioritize sightlines through the sleeve, ramp, EVA door, exit cuts and penetrations. Keep radiation survey data distinct from the geometric cover screen.','Require validated particle transport, material composition, dose monitoring and a protected relocation plan before off-world use.'),
      ('Expansion','Design authority','No expansion credit from another wing. Before connecting another module, demonstrate independent alternate routes and replacement access with the connecting segment unavailable.','Review door operation, smoke, structural loads and foundation changes. Repeat FEA before CFD and update emergency access and utility budgets.')]
    out('Operations-checks','Event,Lead,Action,Release evidence',brief)
    watches=[]
    for d in [1,7,14,30,90]:
        watches.append([d,2,3,6*d,48*d,1.5*d,49.5*d,6*d,'Additional field staff, incident response, rest relief and training excluded'])
    out('Staffing','Days,Seats,Shifts per day,Seat shifts,Staffed h,Overlap h,Total person h,Handovers by seat,Limit',watches)
    return dict(day=day,brief=brief,watches=watches)
def refs():
    ref=[
      ('OSHA 1910.36','Exit arrangements, door release and discharge','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.36'),
      ('OSHA 1910.37','Exit access, signs, light and safeguards','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.37'),
      ('OSHA 1910.38','Emergency action plans and accounting','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.38'),
      ('US Access Board','Ramp planning comparison, chapter 4','https://www.access-board.gov/ada/guides/chapter-4-ramps-and-curb-ramps/'),
      ('OSHA Subpart I App C','Rescue planning analogy only. Independent rig review required.','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910SubpartIAppC'),
      ('Purdue Emergency Preparedness','Campus alerts and emergency communication','https://www.purdue.edu/operations/emergency-preparedness/purdue-alert/'),
      ('NASA STD 3001 Vol 2','Human factors, lighting and operational visibility reference','https://www.nasa.gov/wp-content/uploads/2025/05/nasa-std-3001-vol-2.pdf'),
      ('NASA TM 101597','Lunar shielding context. No dose qualification.','https://ntrs.nasa.gov/citations/19890016576')]
    out('Operations-sources','Reference,Review use,URL',ref)
if __name__=='__main__':
    p=build();p.update(schedule());p['power']=power(p);p['backup']=backup();refs();js('watch-data','WATCH22',p)
