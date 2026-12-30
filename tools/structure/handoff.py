from common import *
import hashlib
def build():
    v={r['Tag']:r for r in read('air/Volume-proxy')}
    a={r['Tag']:r for r in read('solar/P09-rooms')}
    path=[]
    for t in read('air/Paths'):
        k=t['Room'];r=a.get(k)
        if not r:assert k=='HUB'
        x,y,deck=[r[j]for j in ('X m','Y m','Deck m')]if r else [0,0,1.5308]
        path.append([k,v[k]['Zone'],t['Loop'],t['Boundary'],x,y,deck,t['Terminal X'],t['Terminal Y'],t['Branch ID mm'],t['Supply m3 per h'],v[k]['Estimated free m3'],'Route anchor only. Resolve elevation, diffuser plane, return and wall flux.'])
    save('CFD-ports','Room,Zone,Train,Service,Center X,Center Y,Deck z,Terminal X,Terminal Y,Branch mm,Trial m3 per h,Stage14 proxy m3,Limit',path)
    occ=read('structure/P10-air')
    flow=[]
    for k,r in v.items():
        lock=k.startswith('AL-')
        x=next(t for t in occ if t['Zone']==k[3:])if lock else None
        ref=r['Estimated free m3']
        flow.append([k,r['Zone'],r['Function'],ref,x['Occupied m3']if x else '',(float(x['Occupied m3'])/float(ref)-1)*100 if x else '',('Split at divider. Establish new local ventilation on each side.'if lock else 'Rebuild occupied volume and subtract obstacles before solving.')])
    save('CFD-zones','Tag,Zone,Use,Proxy m3,New reference void m3,Delta pct,Action',flow)
    issues=[
    ('AL-01','Change','Full disk at Y 41.495 m, 80 mm axial envelope. Ideal flush 1.20 x 2.10 m closure.','Use distinct inner and outer fluid regions. Model sealed, leaking and open states.','Seals, penetrations, divider plate, actuators and support loads.'),
    ('AL-02','Change','Floor, ducts, paths and lights terminate at each face of the center divider.','No open duct through the divider. Specify local terminals and isolated returns before resolving jets.','Independent ventilation, underfloor isolation and loss of one train.'),
    ('AL-03','Change','External neck frame reserve 1.60 m by 2.50 m at Y 42.86 m. Clear opening unchanged.','Use east and north doors on one outer lock. Resolve transfer and plume transients separately.','Local mesh sensitivity, radius, frame stiffness, welds, leak paths and cyclic fatigue.'),
    ('AL-04','Reference','Two occupied voids in Airlock-P10.zip. Only the east throat extends past the nominal end cuts.','Retain mm to m scaling. Neglect hardware only in the starting grid. Update Stage 14 exchange volumes separately.','Cabinets, lights, suits, underfloor service plenum, trim, seals, vent planes and duct penetrations.'),
    ('RO-01','Hold','Keep all P09 room, landing, tunnel and ramp datums.','Retain wall and hatch boundaries. Mesh doors independently from deck detail.','14 landings, 50 mm nominal vehicle lane gap, support under last ramp run and unimpeded egress.'),
    ('SH-01','Hold','The 120 mm radial CAD space has no assigned structural thickness.','Use rigid interior surfaces only for first airflow cases. No deformed mesh transfer.','Shell collapse, nonlinear response, cutouts, ends, joins, proof loads, imperfections and property curves.'),
    ('CV-01','Alternative','An independently supported deck raises trial crest 0.92 m above P08. No support locations issued.','Keep original P08 and raised crest studies separate. Recheck riser clearance, intake recirculation and cover heat paths.','Support grid, settlement, waterproofing, drainage, snow, wind, slope and perimeter cuts.'),
    ('PV-01','Hold','Carry the 108 upper tables only on an independent support path.','Reserve central air services and inspect thermal wakes.','Anchors, uplift, foundations, lightning, loading during service and removal.'),
    ('EE-01','Hold','All Stage 18 battery banks need independent placement. No surface reactor credited.','Do not add assumed battery or reactor heat to cabin. Bound equipment waste heat once locations are selected.','Station auxiliaries, controls, heat rejection, separation, transfer, backup duration and fire isolation.'),
    ('CF-01','Required','Revise supply and return elevations. Define nominal, isolation, wet shutdown, lock and ventilation failure runs.','Use measured curves when available. Check mass, moisture, CO2, temperatures, velocities and mesh sensitivity.','Return changes to holes, restraints, penetrations or attached equipment for structural recheck.'),
    ('YR-01','Separate','50 x 60 m crew yard and 110 x 120 m rover course stay independent.','No crew suspension or pressurized operation.','Professional XY and vertical systems, secondary protection, rescue, surrogate tests and independent review.')]
    save('Design-changes','ID,Status,Geometry,CFD instruction,Open before release',issues)
    ledger=[]
    for file in ['solar/P09-rooms.csv','solar/P09-passages.csv','solar/P09-crossings.csv','solar/P09-hatches.csv','solar/P09-exits.csv','solar/P09-placements.csv','solar/P09-routes.csv','solar/EVA-interfaces.csv','solar/EVA-profile.csv','solar/Rack-layout.csv','air/Paths.csv','air/Volume-proxy.csv','air/Duct-segments.csv','air/Earth-risers.csv','thermal/Zone-loads.csv','air/Moisture-profile.csv','structure/ASTRO-USA_ZR7_P10.zip','structure/Airlock-P10.zip','structure/CFD-ports.csv','structure/CFD-zones.csv','structure/Design-changes.csv']:
        raw=(P/file).read_bytes()
        ledger.append([file,len(raw),hashlib.sha256(raw).hexdigest()])
    save('CFD-inputs','Path relative to primary-habitat,Bytes,SHA256',ledger)
    sources=[
    ('Pressure and units','NIST','https://www.nist.gov/pml/owm/metric-si/unit-conversion/pressure-and-gas-flow-unit-conversions'),
    ('Lunar atmosphere concepts','NASA','https://ntrs.nasa.gov/citations/20220013669'),
    ('Human occupancy review','ASME','https://www.asme.org/codes-standards/find-codes-standards/safety-standard-for-pressure-vessels-for-human-occupancy'),
    ('Ground pressure systems context','NASA','https://standards.nasa.gov/standard/NASA/NASA-STD-871917'),
    ('Buckling and imperfection sensitivity','NASA SP-8007 Rev 2','https://ntrs.nasa.gov/citations/20205011530'),
    ('Aluminum property curves','NIST','https://trc.nist.gov/cryogenics/materials/6061%20Aluminum/6061_T6Aluminum_rev.htm'),
    ('Offload concept only','NASA JSC','https://www.nasa.gov/reference/jsc-eva-systems/'),
    ('Silica interaction parameters','PDG','https://pdg.lbl.gov/2020/AtomicNuclearProperties/HTML/silicon_dioxide_fused_quartz.html'),
    ('Charged particle energy loss','PDG','https://pdg.lbl.gov/2020/reviews/rpp2020-rev-passage-particles-matter.pdf'),
    ('CSDA interpretation','NIST','https://pml.nist.gov/PhysRefData/Star/Text/programs.html'),
    ('Lunar secondaries','NASA','https://www.nasa.gov/wp-content/uploads/2019/04/radiation_shielding.pdf'),
    ('Mars secondary neutrons','JGR Planets','https://doi.org/10.1029/2021JE007157'),
    ('KRUSTY ground test','NASA','https://ntrs.nasa.gov/citations/20180007748'),
    ('Proposed Lunar Reactor-1','NASA','https://www.nasa.gov/technology/nasa-seeks-partners-to-design-first-nuclear-reactor-for-the-moon/')]
    save('References','Use,Source,URL',sources)
    s={}
    for key in ['Cover-FE','Layouts','Pressure','Stability','Bridge','Mesh','Sightlines']:
        with (D/(key+'.csv')).open(encoding='utf-8-sig')as f:
            r=csv.reader(f);next(r);s[key]=list(r)
    js('structure-data19','S19',s)
if __name__=='__main__':build()
