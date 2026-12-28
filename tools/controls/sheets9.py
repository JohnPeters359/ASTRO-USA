"""The P03 review sheets. Native model space is in metres, local X goes from A to B."""
from types import SimpleNamespace
import math

def intro(context):
    d=SimpleNamespace(**context)
    ink,teal,blue,red,gray=d.ink,d.teal,d.blue,d.red,d.gray
    mint,sand,ice,tint,pink,white=d.mint,d.sand,d.ice,d.tint,d.pink,d.white
    c,title,word,rect,table,note=d.c,d.title,d.word,d.rect,d.table,d.note
    eq=d.rows('Quarters')
    def draw(name,x,y,w):
        p=str(d.art/(name+'.png'))
        r=d.ImageReader(p)
        width,height=r.getSize()
        c.drawImage(r,x,y,w,w*height/width,mask='auto')
    # Use the same component coordinates as the detail rather than scaling a render.
    parts={r[0]:[float(t)/1000 for t in r[3:9]] for r in d.rows('Cabin-components')}
    def part(i):return parts[f'BAY-{i:03}']
    title(1,'OP-600','Paired crew quarters and mission control','Zucrow   /   design review')
    d.panel()
    draw('ZR1',78,475,1540)
    d.caption(78,475,1540,'ZR1 P03    /    One deck, 40 long cylinders, central hub and airlock. See I-501 for station IDs.')
    for i,(n,t)in enumerate([('6','people'),('3','two-person cabins'),('2','unassigned bays'),('1,289','device tags')]):
        x=78+i*390
        rect(x,218,370,172,ice)
        word(x+20,306,n,55,'h',teal)
        word(x+20,249,t,24,'b',ink,320)
    d.notes([
      ('Crew assignment','U-A3 houses crew 1 and 2. U-A4 houses 3 and 4. FX-01 keeps its station ID and becomes the third cabin for 5 and 6. FX-02 and FX-03 retain their mission rails. Capacity remains six.'),
      ('Review the geometry','Q-601 and Q-602 replace the earlier three-berth concept. Open the ZR1 P03 assembly on the ZC01 P02 site datum. Use the BAY P03 detail for furnishings. Scale applies only to dimensioned views.'),
      ('Run the exercise','On the website, switch between Ground desk and Crew terminal within one tab. OP-603 to OP-605 explain control authority, timeouts and expected results. All data and pictures are simulated.'),
      ('Check the hardware list','I-501 to I-517 connect locations, privacy, cabling, bills of materials, labor and evidence. The display and gas monitor for FX-01 still need quotes. Allow for furniture and fit-out separately.'),
      ('Decision requested','Review the berth layout in a full-size mockup before procurement. Keep door swings free. Confirm privacy, noise, storage, ventilation, lighting and access to the separated control building. Physical tests remain open.')])
    c.showPage()

    title(2,'Q-601','Two-person cabin plan','U-A3   /   U-A4   /   FX-01',18)
    d.panel()
    a=d.Plate('Q-601',18)
    a.origin(839,1052)
    a.box(-4.25,-2.15,8.50,4.30,'SHELL',blue,tint)
    a.box(-4.13,-1.60,8.26,3.20,'BAY',ink,white)
    a.box(-2.88,-.58,5.76,1.16,'CLEAR',teal,mint,[8,5])
    a.tx(0,.10,'Keep both approaches clear',20,teal,3.19)
    a.tx(0,-.13,'1.16 m reference stripe',17,teal,2.75)
    for i,label,edge,fill in [(43,'Berth 1',teal,mint),(54,'Berth 2',teal,mint),(73,'Desk and lockers',blue,tint),(64,'Linen and display',d.gold,sand)]:
        x,y,z,l,w,h=part(i)
        d.cut(a,x,y,l,w,fill,edge,'CASE')
        a.tx(x,y,label,19,ink,l-.14)
    for sign,n in [(-1,'A'),(1,'B')]:
        u=4.09*sign
        d.cut(a,sign*4.19,0,.12,1.2,pink,red,'DOOR')
        # Inner leaf and nominal outer tip path. See the solid model for hardware.
        a.poly([(u,-.58),(u,.565)],'DOOR',red,weight=4)
        a.poly([(u,-.58),(u-sign*1.145,-.58)],'DOOR',red,weight=4)
        arc=[(u-sign*1.145*math.sin(math.radians(t)),-.58+1.145*math.cos(math.radians(t)))for t in range(0,91,5)]
        a.poly(arc,'DOOR',red,dash=[8,6],weight=2)
        a.tx(sign*3.64,1.05,'END '+n,18,red,.83)
    a.tx(-1.47,1.859,'SLEEP',19,ink)
    a.tx(1.47,1.859,'WORK',19,ink)
    a.tx(0,-1.87,'Local +X     /     A to B     /     site +Y',19,blue)
    a.dim(-4.25,4.25,2.15,2.57)
    a.dim(-4.13,4.13,-2.15,-2.51)
    a.dim(-1.6,1.6,4.25,4.56,True)
    a.dim(-2.15,2.15,-4.25,-4.57,True)
    draw('pair',82,203,660)
    note(785,530,831,'Model references','The cutaway shows the doors open. The STEP detail includes the leaves, handles, panels, tracks, lockers and a retained screen. See Cabin-components.csv for the centre and bounding size of each of 83 solids in millimetres.',s=21)
    table(785,356,[270,245,316],[['Fit-out','Per cabin','Three cabins'],['Berths',2,6],['Lockers',2,6],['Displays',1,3]],40,19)
    d.notes([
      ('Keep the two ends','Both door openings face galleries. The 1.20 × 2.10 m wall openings include frame allowances. The red arc traces the outer edge of the leaf about a nominal hinge. Final clear opening, release hardware and egress require review.'),
      ('Use the same insert three times','Rotate the local detail +90° about Z. Convert millimetres to metres before using these equations. X = station X − local y. Y = station Y + local x. Z = 1.5308 + local z. See Q-602 for each station.'),
      ('Sleep end','Two opposed 2.04 × 0.73 m mattresses leave the middle free. Each berth has two storage fronts, a reading rail and a track with the curtain shown stowed. Test with bedding, luggage and both occupants present.'),
      ('Work end','A 2.08 × 0.68 m shared worktop replaces the former third berth. Two lockers sit below. A recessed screen above the linen cabinet simulates an outside view. It needs no glazing or shell opening.'),
      ('Motion test','Both doors were sampled together from 0° to 90° in 5° steps. None of the 19 positions showed a tested interference above 0.1 mm³. Intermediate motion, tolerances, anchorage and human clearance still need testing.')])
    a.finish((-4.6,-2.84))


    title(3,'Q-602','Berth and workstation sections','Cabin   /   local Y and Z',14)
    # Both sections look toward A. Local +Y is to the right.
    a=d.Plate('Q-602',14)
    for j,(offset,station,items) in enumerate([
        (660,-1.967,[42,43,45,46,47,50,51,53,54,56,57,58,61,62]),
        (1912,1.47,[64,65,66,67,68,70,72,73,80,81,82,83])]):
        before=len(a.m)
        a.origin(offset,983-1.2192*a.k)
        word(offset,1468,['SLEEP    /    X = −1.967','WORK    /    X = +1.470'][j],24,'h',teal,1000,'c')
        a.circ(0,1.2192,2.15,'SHELL',blue,tint)
        a.circ(0,1.2192,2.03,'SHELL',blue,white)
        a.box(-1.6,-.112,3.2,.112,'BAY',ink,gray)
        for i in items:
            x,y,z,l,w,h=part(i)
            if abs(x-station)>l/2:continue
            fill=mint if i in (43,54) else d.gold if i in (83,51,62) else blue if i in (68,82) else ice if i in (42,53,64) else tint
            d.cut(a,y,z,w,h,fill,teal if not j else ink,'CASE')
        for lo,hi in ((-.20,-.12),(0,.24),(2.11,2.55),(3.02,3.24)):
            a.poly([(0,lo),(0,hi)],'AXIS',d.line,dash=[9,7],weight=1.2)
        a.tx(0,-.38,'Deck 0.000',18,ink)
        a.tx(0,2.85,['Tracks at 1.750','No glazing'][j],20,blue)
        a.dim(-1.6,1.6,-.112,-.682)
        if not j:
            a.dim(-.78,.78,.30,.86)
            a.tx(0,.57,'At pulls',16,gray)
            a.tx(0,1.91,'Stowed curtains',17,gray)
            a.tx(0,1.23,'Mattress top +0.590',17,ink)
            a.dim(-.9308,3.3692,-.05,-2.478,True)
        else:
            a.tx(-1.195,.49,'Knee',16,gray)
            a.tx(-1.195,.35,'space',16,gray)
            a.tx(1.2,.35,'Linen',16,gray)
            a.tx(0,1.72,'TV centre +1.485',18,ink)
            a.tx(0,1.18,'Controls +1.200',18,ink)
            a.dim(0,.754,-1.53,-2.39,True,3)
            a.dim(1.06,1.91,1.44,2.39,True)
        if j:
            # Separate sections by 6.2 m in model space. Local Z and scale stay unchanged.
            for entity in list(a.m)[before:]:
                entity.translate(6.2,0,0)
    table(78,491,[257,224,256,235,202,245,284,340,382],
       [['Station','Crew','Hub X (m)','Hub Y (m)','A via','B via','Nearest (m)','1 loss, max (m)','Local display']]+
        [[r[0],r[1],float(r[2])/1000,float(r[3])/1000,*r[6:11]]for r in eq],60,21)
    word(80,201,'Both views face end A. Distances follow gallery centre lines from the station centre to landing thresholds. The loss case removes one route segment. Discharge to grade is unresolved.',20,'r',gray,2414)
    a.finish((-2.65,-1.24))

    title(4,'OP-603','What each operator can change','Control authority   /   mockup')
    for i,(t,body) in enumerate([
      ('01    Field station','The demo uses scheduled instrument IDs. Each sample carries a value, unit, timestamp and quality. Channel origins appear on I-507.'),
      ('02    Local service','C-A6 is the proposed data service. The simulation uses one shared state in this browser tab. It has no physical drivers.'),
      ('03    Crew terminal','Use the terminal at U-A6 for cabin functions. The crew decides which synthetic views are available and can override room lights.'),
      ('04    Ground desk','The detached building receives a copy. Operators can propose changes and acknowledge alarms. Only the local side applies a request.')]):
        x=79+i*612
        rect(x,1184,586,300,[ice,mint,tint,d.lav][i])
        word(x+21,1422,t,29,'h',ink,544)
        d.para(x+21,1370,535,body,22)
    table(78,1143,[385,653,634,752],[
       ['Function','Crew terminal','Ground desk','Exercise rule'],
       ['12 sensor channels','Read current data and inspect trends','Read the mirrored sample and age','A failed device removes all its outputs'],
       ['Alarms','Acknowledge locally','Acknowledge while linked','Close only after acknowledgment and recovery'],
       ['Three cabin lights','Override or restore Auto','Request 10–100% in whole steps','One pending request per zone, 120 s expiry'],
       ['Commons lights','Override or restore Auto','Same request and approval process','A manual setting expires after 15 min'],
       ['Recessed displays','Select Moon, Mars or Off per cabin','Observe status only','Blank from 22:00 to 06:00 and stay off at wake'],
       ['15 camera previews','Allow each view or inhibit all','View approved images only','No cabin camera, recording, audio or live stream'],
       ['Network interruption','Keep local readings and control','Held sample with age, no video or writes','Drop pending requests. Resync without replay'],
       ['Scenario clock','Pause, advance or jump to sleep','Same shared exercise clock','Drill triggers are separate from operator commands']
       ],74,22)
    d.heads(3,[
       ('Normal schedule','Cabins and commons use 45% from 06:00, 80% from 07:00 and 35% from 19:00. At 22:00 the cabins use 10% and commons 25%. These settings exercise the dimmer logic. They do not specify illuminance.'),
       ('Physical interfaces','Three framed screens need retention, cable routing, heat rejection and a local blanking control. Validate the three-output player at U-A6 before purchase. Keep all emergency equipment independent.'),
       ('Deployment boundary','The two views share a browser session. Switching roles simulates a handover. A physical installation needs independent local operation, real access control, clock checks, testing and an approved privacy process.')],411)
    c.showPage()


    title(5,'OP-604','Run a handover and fault exercise','Training example   /   one tab')
    for i,(head,body)in enumerate([
        ('Set up the handover','Open Mission Control. Start a fresh exercise by reloading the page. The clock begins at 08:00 on day 1. Keep the same tab when switching roles. The desk selector changes perspective. A second browser starts a separate exercise.'),
        ('Assign the cabin','On the ground desk select Lighting & windows, then FX-01. Confirm crew 5 and 6. Request 45%. Check that the displayed value stays at the scheduled level. Open the crew terminal and accept within two simulated minutes.'),
        ('Observe the override','Check the new level and its end time. Advance 15 min. Verify that the current schedule resumes. Try a second request and let it expire. Fail the FX-01 dimmer feedback. Record the unknown status, restore it and confirm Auto.'),
        ('Disconnect the ground desk','Drop the ground link. The crew still sees current samples. Try a crew override. Return to the ground desk. Look for an aging timestamp, held readings, blocked requests and blank video. Restore the link. Verify the latest local setting.'),
        ('Debrief the handover','Review the time, station, action, outcome and origin in the event log. Export the log before reloading. It holds the latest 500 events in this tab. Note any missed alarm, incorrect expiry, stale indication or unintended change.')]):
        x=78;y=1483-248*i
        rect(x,y-222,1178,222,ice if i%2==0 else mint)
        word(x+26,y-51,f'{i+1:02}',25,'m',teal)
        word(x+92,y-51,head,29,'h',ink,1050)
        d.para(x+26,y-100,1120,body,22)
    for i,(h,b)in enumerate([
        ('Fail a shared sensor','Select AIR-U-B4 and choose Fail. Both commons CO₂ and relative humidity become unavailable. Confirm other devices keep reporting. Acknowledge the event on one desk. Restore the sensor and check that the trend retains a gap. Repeat in reverse order.'),
        ('Distinguish an excursion from a missing value','The CO₂ drill adds 300 ppm to the synthetic reading and raises a labeled exercise alarm. Use the scenario control again to end the excursion. No health threshold or automatic ventilation response is implied.'),
        ('Test a video interruption','At the crew terminal, allow one preview. Observe that view on the ground desk. Fail its camera, then restore it. The image stays inhibited until the crew opts in again. Test Inhibit all. Inspect opened doors for sightlines in a later physical trial.'),
        ('Check the three false windows','Select a scene in one room and leave another room off. Check that only the intended room changes. Jump to sleep and verify all three stay blank. At wake, confirm manual selection is needed. The virtual window does not provide outside visibility.'),
        ('Record physical work separately','OP-605 records software behavior. Plan witnessed tests with temporary loads and unoccupied mockups before field use. Review power interruption, independent alarms, local releases, camera inhibit, ventilation and both routes to grade before occupancy.')]):
        x=1306;y=1483-248*i
        rect(x,y-222,1202,222,tint if i%2==0 else ice)
        word(x+26,y-51,chr(65+i),25,'m',blue)
        word(x+89,y-51,h,29,'h',ink,1080)
        d.para(x+26,y-100,1149,b,22)
    c.showPage()

    title(6,'OP-605','Exercise results and release status','Verification   /   software')
    tests=d.rows('Exercise-checks')
    assert len(tests)==17 and all(t[-2:]==['PASS','Pending'] for t in tests)
    table(78,1480,[220,511,1151,265,277],[['Case','Exercise','Expected result','Software','Physical check']]+tests,61,22)
    word(80,306,'17 software exercises passed. All 17 physical checks remain open.',30,'h',teal)
    d.para(80,256,2390,'The automated suite uses simulated signals and geometry. It does not measure actual equipment, network reliability or crew performance. Add the witness, hardware version, actual result and supporting record before closing any field test.',22)
    c.showPage()
