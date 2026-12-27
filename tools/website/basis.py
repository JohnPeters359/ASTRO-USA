"""Build the six-page stage 2 meeting brief from repository-root data (reportlab)."""
from pathlib import Path
import csv, os
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit, ImageReader
p=Path('primary-habitat/mission')
for n,path in [('T','space-grotesk/SpaceGrotesk_700Bold'),('R','inter/Inter_400Regular'),('B','inter/Inter_700Bold'),('M','dm-mono/DMMono_400Regular')]:
    fm.registerFont(TTFont(n,os.environ.get('TYPE_ROOT','/usr/share/fonts/truetype/artifacts')+'/'+path+'.ttf'))
c=canvas.Canvas(str(p/'ASTRO-USA_Mission_Basis.pdf'),pagesize=(612,792),invariant=1)
c.setTitle('ASTRO-USA | Mission basis and site comparison')
c.setAuthor('ASTRO-USA design study')
ink='#172b36';teal='#116d66';amber='#ffc341';gray='#475c65';light='#f0f4f5'
url='https://astro-usa-purdue-search.resilientgull10.chatgpt.site/'
def box(x,t,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,792-t-h,w,h,fill=1,stroke=0)
def text(x,t,s,face='R',size=10,color=ink):
    c.setFillColor(HexColor(color));c.setFont(face,size);c.drawString(x,792-t-size,s)
def link(x,t,s,uri,size=9.5):
    text(x,t,s,'B',size,teal)
    w=fm.stringWidth(s,'B',size);box(x,t+size+2,w,.45,teal)
    c.linkURL(uri,(x,792-t-size-5,x+w,792-t+1),relative=0)
def page(n,label,title,sub):
    global y
    box(0,0,612,6,amber);c.drawImage(ImageReader('website/astro-usa.webp'),38,741,width=40,height=36.51,mask='auto')
    c.drawImage(ImageReader('website/search.webp'),80,737,width=45,height=45,mask='auto')
    text(135,28,'ASTRO-USA    /    PURDUE SEARCH','M',10,ink)
    text(426,28,'02    /    '+label,'M',9,teal)
    text(40,55,title,'T',26);y=99
    pgraph(sub,11.2,'R',gray,7)
    box(40,748,532,1,'#d3dfe1')
    text(40,759,'TEAM REVIEW   /   27 DEC 2026     •     CONCEPT ONLY','M',8.5,gray)
    link(373,758,'Interactive study',url+'#mission',8.6);text(530,759,str(n).zfill(2)+' / 06','M',9)
def pgraph(s,size=10,face='R',col=gray,gap=8):
    global y
    for line in simpleSplit(s,face,size,530):
        text(40,y,line,face,size,col);y+=size*1.42
    y+=gap
def title(s):
    global y
    y+=7;text(40,y,s,'T',15);y+=25
def tbl(widths,rows,size=9.4):
    global y
    assert sum(widths)==532
    for j,row in enumerate(rows):
        sets=[simpleSplit(str(v),'B' if not j or not i else 'R',size,w-16) for i,(v,w) in enumerate(zip(row,widths))]
        h=max(map(len,sets))*size*1.35+13
        box(40,y,532,h,ink if not j else light if j%2 else '#fafbfc')
        x=40
        for i,lines in enumerate(sets):
            for k,line in enumerate(lines):
                face='B' if not j or not i else 'R'
                assert fm.stringWidth(line,face,size)<widths[i]-8,(line,widths[i])
                text(x+8,y+6+k*size*1.35,line,face,size,'#ffffff' if not j else ink)
            x+=widths[i]
        y+=h
    y+=10
def call(s):
    global y
    a=simpleSplit(s,'B',10,496)
    box(40,y,532,20+14*len(a),'#fff3ce');box(40,y,4,20+14*len(a),amber)
    for i,line in enumerate(a):text(55,y+9+i*14,line,'B',10)
    y+=30+14*len(a)
def end():
    print('Last y',round(y))
    assert y<747,y
    c.showPage()
def csvdata(name):
    with (p/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
page(1,'DECISION','A six-person analog at Purdue','Keep the one-acre ADM option in the study. Start with independent campus services and a contained crop pilot. Reserve a second parcel for power or compare a larger serviced site before committing to the expanded farm.')
call('A two-level concept can reduce the habitat footprint. For the expanded food case, ground solar for the lamps alone still needs about 3.35 acres before other loads.')
title('What the team can decide now')
tbl([88,147,297],[['Task','Lead to confirm','Action and release condition'],['T01','Project lead','Name sponsor, facility owner, technical leads and backups. Record approval authority, available funds and a spending ceiling. No appointments assumed.'],['T02','Crew Operations','Rehearse the daily schedule on page 2. Test meal overlap, quiet time, relief staffing, medical access and a missed delivery.'],['T04','Life Support','Walk down all 12 asset entries. Confirm ownership, condition, location, photos and retest records. No donated value or service credit yet.'],['T10','Review chair','Advance site comparison only. After the T08 physical trial and T09 budget, sign a dated decision with issue owners and due dates.']])
title('Three operating cases')
tbl([89,443],[['Setting','Separate evidence required'],['Purdue','Ambient pressure. Confirm utility capacity, winter heating, conventional backup, access, fire review and written facility approval before work.'],['Moon','Near vacuum, about one-sixth gravity, local shadow, radiation, dust and stored gas. Resolve pressure boundaries, heat rejection and missed delivery cases.'],['Mars','Thin atmosphere, 0.38 g, dust, seasonal generation and long response delays. Check local autonomy, gravity effects and spares independently.']])
pgraph('Use a removable interior lining with two inset displays at Purdue. The exterior stays opaque. For flight, resolve direct operational views and camera failure against NASA-STD-3001 Vol. 2 Rev. F §8.6.1 before freezing the envelope. [1–4]',9.6)
end()
page(2,'CREW BASIS','Six crew, three mission lengths','Count Earth days for comparison. Maintain full food, water, air and emergency provisions for first occupancy. Treat biological production as experimental until the team verifies quality and sustained delivery.')
tbl([78,67,102,99,93,93],[['Duration','Crew-days','Food kcal','O2 used kg','CO2 out kg','Water L*']]+[[r[0]+' d',r[1],f'{int(r[2]):,}',r[4],r[5],r[6]+' / '+r[7]] for r in csvdata('Crew_totals')])
pgraph('* Hydration / hygiene floors. Multiply six crew by 3,035 kcal, 0.82 kg O2, 1.04 kg CO2, 2.5 L and 0.4 L daily, then multiply by duration. At 14 days, 84 × 0.82 = 68.88 kg O2. Exclude EVA, emergency, process, food preparation allowances beyond the selected basis and other water uses. Crew metabolism is distinct from tank demand. [2, 4, 5]',9.5)
pgraph('The original three-woman, three-man menu example uses 16,155 kcal/day. Its 14-day total is 226,170 kcal. The planning case uses 18,210 kcal/day until the roster, activity and medical requirements are known. [2]',9.5)
title('A proposed day in the habitat')
tbl([101,431],[['Local time','Activities and conflicts to check'],['06–08','Rotate hygiene, breakfast setup and equipment checks. All six gather for handover.'],['08–12','Run crop inspection, bench work and maintenance in parallel. Rotate exercise and the crew terminal.'],['12–17','Share lunch. Stagger exercise, simulated surface work, delivery and utility inspection. Keep the stretcher path clear.'],['17–22','Prepare dinner, clean up and rotate private calls. Dim study displays before quiet hours.'],['22–06','Eight hours of quiet time. Independent alarms and a staffed ground watch cover the night.']])
title('What would establish closure?')
pgraph('For each stream, reconcile opening stock + inputs + generation − consumption − exports − losses − closing stock. Record meter uncertainty and reject any unexplained residual outside it. Track O2, CO2, N2, water, food energy, elemental N/P/K, waste and imported energy separately. Record leakage, pump-back, off-spec batches and drawdown. Credit recovered transfers once. A high annual calorie fraction leaves other balances open.',9.6)
end()
page(3,'SITE STUDY','Stacking and vertical farms','Compare equivalent canopy under a local December lighting stress case. Higher tiers save land only if the crop fits, crews can reach it and lighting, cooling and water systems support it. No biological output is guaranteed.')
rows=csvdata('Site_scenarios')
tbl([152,66,88,76,80,70],[['One usable acre','Crop bays','Footprint m²','PV fit','Extra PV m²','Total ac']]+[[name,r[11],f'{float(r[14]):,.0f}',f'{float(r[22]):.1f}%',f'{float(r[20]):,.0f}',f'{float(r[23])/4046.8564:.2f}'] for name,r in [('Partial • 3 tiers',rows[8]),('Expanded • 3 tiers',rows[0]),('4 tiers + wet upper',rows[5]),('3 tiers + roof test',rows[6])]],9)
title('Calculation appendix A   /   plan area')
pgraph('1. A 16-point trace on July 14, 2023 Google Earth imagery encloses 29,004 pixel². Scale by (80 m / 187 pixels)² to get about 5,308 m² gross. Keep 1 acre = 4,046.86 m² usable as the team assumption. The original 1,977.64 m² polygon is a smaller interior patch. The rail line, access, grade, drainage, setbacks and site rights require survey. [3, 6]',9.6)
pgraph('2. Start with 2,100 net ft². Replace the 300 ft² food and 120 ft² lock allowances separately. Test a 3.2 × 7.2 m deck at 70% usable inside each 4.3 × 8.5 m reference cylinder. Round up [(1,680 × 0.09290304) + (4 × 2 × 0.45)] / (3.2 × 7.2 × 0.70) to 10 core segments. The hub receives no floor credit. [1, 7]',9.6)
pgraph('3. Four possible 2 m wall bays × 0.45 m × 3 tiers = 10.8 m² canopy. Each food segment holds two 6 × 0.6 m runs × 3 tiers = 21.6 m². Round up (561 − 10.8) / 21.6 to 26 food segments, retaining at least two for the original food room. One additional isolated fungal cylinder receives no canopy credit. [2]',9.6)
pgraph('4. Of 37 horizontal segments, reserve 4 core, 26 food and 1 fungal at grade. This exceeds the two-level minimum of 19. Footprint = 31 × 8.5 × 4.3 + 5.49 × 4 + π × 2.15² = 1,169.53 m². Reserve another 600 m² provisionally for a 150 m² yard, 100 m² apron and 350 m² of circulation and service space. Use an existing external control room. [7]',9.6)
pgraph('5. Recess two simulated windows into a removable interior lining. The model uses a 0.96 × 0.54 m active image behind a rounded 0.79 × 0.40 m opening with a 0.20 m reveal. Check visibility from all six seats, baffle reflections, display heat, cleaning and rear service access. Keep the entire assembly inside the pressure boundary.',9.6)
call('The area calculation omits detailed connector, stair, rescue and spacing geometry. No stacking, land-use or construction approval follows from a positive area result.')
end()
page(4,'ENERGY','Winter power and service access','Keep the main array accessible from grade. A roof option earns credit only after the team demonstrates cleaning and isolation without routine rooftop EVA, plus adequate strength, shading, service routes and drainage.')
title('Calculation appendix B   /   December proxy')
pgraph('1. Use the life support study’s 129.43 m² canopy and 613.81 kWh/day of lights for the partial case. For the expanded case use 561 m² and 1,978.6 kWh/day. Hold active canopy and lamp energy constant while changing tiers. Spare rack capacity stays unlit. These inputs transfer an electrical load for comparison only. [2]',10)
pgraph('2. Use a West Lafayette secondary estimate of 0.52 kWp per daily delivered kWh for an average December at 34° tilt. The source already includes losses. The expanded load gives 1,978.6 × 0.52 = 1,028.872 kWp DC. Two sensitivities at 67° are 0.45 for average December and 0.63 for December 2014. [8]',10)
pgraph('3. A standard 19% module at 1 kW/m² implies 0.19 kWp/m². Test a ground coverage ratio of 0.40. Required ground area = (1,028.872 / 0.19 − 0 roof area) / 0.40 = 13,537.79 m². Subtract the available 4,046.86 − 1,169.53 − 600 = 2,277.33 m². The extra parcel needs about 11,260 m² before other loads. [9]',10)
pgraph('4. The optional roof test uses 50% of the horizontal segment projection, or 566.53 m² of panel face. It assumes equal yield and cuts the extra PV land to 9,844 m². Combined PV capacity as a fraction of the target rises from 16.8% to 27.3%. Verify row pitch and hourly output independently.',10)
title('What the siting team needs next')
tbl([126,406],[['Owner','Review request'],['Facilities','Compare the original patch, the usable acre, a larger serviced parcel, an adjacent array and an indoor high bay. Account for indoor floor area and external land separately.'],['Power','Measure heat pumps, dehumidification, network, process and standby loads. Simulate hourly dispatch, storage losses, aging, peak power, recharge, cold snaps and outages.'],['Operations','Keep an independent safe supply. Confirm snow or dust removal, access lanes, cleaning frequency, fall hazards, recovery and winter inspection.']])
pgraph('Generation area alone cannot prove independence. These results exclude the remaining electrical loads and do not size batteries. Separate lunar and Martian solar studies need location, seasons, shadows and dust.',9.5)
end()
page(5,'OPERATIONS','Ground control and field equipment','Two external operators share a local data mirror with the crew. Use six fixed views for the hub, commons, lab, crop aisle, utilities and stores. The walkthrough uses synthetic interiors. No physical sensor or camera is connected.')
title('Calculation appendix C   /   console checks')
pgraph('1. The demo updates every 2 seconds. With a 3,000 ft² reference deck and assumed effective height of 2.4 m, air volume = 3,000 × 0.09290304 × 2.4 = 669 m³. At an assumed 0.65 air changes/hour, baseline exchange is 435 m³/h. Use ±4.5% variation for a moving trace. This tests displays only. [1, 5]',9.6)
pgraph('2. Gas volume per mole = 8.31446 × 295.15 / 99.2 = 24.74 L/mol. Per hour, 6 × (1,040 / 44.01) × 24.74 / 24 / 1,000 ≈ 0.146 m³ CO2. Adding 10⁶ × 0.146 / 435 to 420 ppm gives about 756 ppm. For dry oxygen, subtract 100 × (6 × 820 / 32 × 24.74 / 24 / 1,000) / 435 from 20.95%. This is a steady-state approximation. Other channels follow illustrative cycles. [5]',9.6)
pgraph('3. Cut the simulated link. The ground view must blank, retain the last readings with increasing age and show an outage. The crew clock and channels must continue. Restore the link and check each view. Exclude private and clinical spaces. Review consent, masks and access with Purdue before real observation. [3]',9.6)
pgraph('4. Two staffed seats × 24 h × 14 days = 672 seat-hours before relief. For each quote, extend quantity × unit cost. Separate startup and recurring work. Annual replacement reserve = sum of replacement prices / respective service lives. Credit only approved in-kind hours. Retain paid professional work and permits in both budgets.',9.6)
title('Equipment comparisons   /   do not sum')
tbl([93,139,300],[['System','Reference','What remains open'],['Suits','2 × $3,800–7,500 = $7,600–15,000','Supplier training suit comparison. Begin with open, ambient-pressure mock garments. Fit, cooling, telemetry and service need separate review. [10, 11]'],['Rover','MSRP + freight = $37,499 + $1,195','Electric utility chassis reference only. Test a parked sleeve and cabin first. No motion while attached. Obtain quotes for access, integration and recovery. [10, 11]'],['X/Y yard','Clinical comparator about $277,500','SAM demonstrated a single-axis trolley. Review ARGOS for tracking. A clinical award cannot price a custom yard. Require specialist design and surrogate testing. [12, 13]']],9)
pgraph('Ideal upward support fraction = 1 − target gravity / Earth gravity. Moon ≈ 83.3% and Mars ≈ 62%. Inertia remains. These are simulation concepts only. No harness or human loading instructions are authorized.',9.4)
end()
page(6,'REFERENCES','Sources and evidence limits','Links lead to the original documents or institutional references. Secondary estimates and vendor figures are separated from the project’s assumptions. The website includes the full registers and editable cost inputs.')
repo='https://github.com/JohnPeters359/ASTRO-USA/blob/main/'
refs=[
 ('Project basis','Peters et al., ICES-2026-251, pp. 7–13. Primary habitat work plan, pp. 1–5.',[('ICES paper',repo+'publications/ICES-2026-251/ASTRO-USA_Paper.pdf'),('Work plan',repo+'primary-habitat/ASTRO-USA_Primary_Habitat_Work_Plan.pdf')]),
 ('Nutrition and crops','Team life support study, pp. 1–3, 13, 27, 33, 37. Internal scenario estimates.',[('Study',repo+'moon-base-challenge/life-support/ASTRO-USA_Life_Support.pdf'),('Action plan',repo+'moon-base-challenge/life-support/ASTRO-USA_Life_Support_Action_Plan.pdf')]),
 ('Purdue review','Facilities policy IV.B.4 and Human Research Protection Program guidance.',[('Facilities','https://www.purdue.edu/vpec/policies/facilities-safety/ivb4/'),('Human research','https://research.purdue.edu/resources-for-researchers/compliance-and-security/hrpp/hrpp-getting-started/')]),
 ('Human systems','NASA-STD-3001 Vol. 2 Rev. F, V2 7003, V2 8043 and Table 6.3-1.',[('Standard','https://standards.nasa.gov/standard/NASA/NASA-STD-3001_VOL_2'),('Moon','https://science.nasa.gov/moon/facts/'),('Mars','https://science.nasa.gov/mars/facts/')]),
 ('Gas exchange','NASA OCHMO-TB-004 and Earth Fact Sheet. Synthetic mixing and volumes are assumptions.',[('Carbon dioxide','https://www.nasa.gov/ochmo-tb-004-carbon-dioxide-2/'),('Earth','https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html')]),
 ('Site','Google Earth imagery and project screenshot. Trace via visible scale bar, not cadastral GIS.',[('Map','https://earth.google.com/web/search/ADM+Agricultural+Innovation+Center,+West+Lafayette,+IN/'),('Original image',repo+'primary-habitat/site/adm-site-outline.webp'),('Vertices',repo+'primary-habitat/mission/Boundary_points.csv')]),
 ('ISS heritage','NASA Destiny and Quest. ASTRO-USA deck, rack and footprint assumptions are original.',[('Destiny','https://www.nasa.gov/international-space-station/destiny-laboratory-module/'),('Quest','https://www.nasa.gov/international-space-station/quest-airlock/')]),
 ('December yield','SolarPosition.org West Lafayette. Screening proxy. Replace with site-specific hourly data.',[('Local estimate','https://solarposition.org/solar/west-lafayette-us/')]),
 ('PV geometry','PVWatts standard module and API defaults. Actual shading and equipment remain open.',[('Module type','https://pvwatts.nlr.gov/docs/help_module_type.php'),('PVWatts V8','https://developer.nlr.gov/docs/solar/pvwatts/v8/')]),
 ('Analog operations','University of North Dakota Human Spaceflight Laboratory. The sleeve is a proposed variation.',[('ILMAH rover','https://aero.und.edu/space/_files/docs/human-spaceflight-laboratory-brochure.pdf#page=11'),('NDX-2','https://aero.und.edu/space/human-spaceflight-lab/projects/ndx-2.html'),('Suitport','https://aero.und.edu/space/human-spaceflight-lab/projects/suitport.html')]),
 ('Vendor comparisons','Smith Exploration Garments and Polaris 2027 XP Kinetic. USD list figures, not Purdue bids.',[('Training suit','https://smithexplorationgarments.com/extravehicular-activity-space-training-suit'),('Electric vehicle','https://www.polaris.com/en-us/off-road/ranger/models/ranger-xp-kinetic/')]),
 ('Reduced gravity','SAM 2023 trolley test and NASA ARGOS. The proposed tracking yard is unqualified.',[('SAM','https://moonandmars.space/2023/12/10/test-of-the-reduced-gravity-simulator-trolley/'),('NASA ARGOS','https://technology.nasa.gov/patent/MSC-TOPS-60')]),
 ('Cost comparator','FY2024 VA award 36C25524P0508 for a clinical system, reported by Federal Compass.',[('Award record','https://www.federalcompass.com/fed-contract-award/36C25524P0508')])]
for i,(name,desc,urls) in enumerate(refs,1):
    text(40,y,'['+str(i)+']','M',9.4,teal)
    text(76,y,name,'B',9.5)
    x=214
    for n,uri in urls:link(x,y,n,uri,9.2);x+=fm.stringWidth(n,'B',9.2)+19
    y+=16
    for line in simpleSplit(desc,'R',9.3,496):
        text(76,y,line,'R',9.3,gray);y+=12
    y+=10
pgraph('Traceability includes a separate 35-requirement register, 12 asset checks, 12 synthetic channels and 50 equipment lines. Confirm funding, site allocation, ownership, test results and human-use clearance separately.',9.6)
end()
c.save()
