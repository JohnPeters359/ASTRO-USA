"""Build coordinated, replaceable Stage 05 issue data. Run at repository root."""
import sys
sys.dont_write_bytecode=True
from model import *
REFS=[
 ['01','ASTRO-USA work plan, pp. 2–3','Five zones, clear floor targets and three walkthroughs. Cylindrical hub supersedes the sphere.','primary-habitat/ASTRO-USA_Primary_Habitat_Work_Plan.pdf#page=2'],
 ['02','Mission basis • Stage 02','Six people. Farm canopy targets, tiers and dry core allowance.','primary-habitat/mission/ASTRO-USA_Mission_Basis.pdf'],
 ['03','Site issue P02 • A-101 and A-102','Previous bay IDs, two ADM block sizes, rotated Discovery pad and Zucrow pad. Positions change in Stage 05.','primary-habitat/site/drawings/ASTRO-USA_Site_Review.pdf#page=5'],
 ['04','Transport P01 • T-102','R and W clear rectangles. Retain the 120 mm radial allowance as a sensitivity.','primary-habitat/launch/ASTRO-USA_Launch_Review.pdf#page=3'],
 ['05','Purdue • Facilities policy IV.B.4','Confirm project approval, design authority and site assignment.','https://www.purdue.edu/vpec/policies/facilities-safety/ivb4/'],
 ['06','Purdue • Fire Department','Coordinate access, response, exit discharge and emergency planning with campus reviewers.','https://www.purdue.edu/ehps/fire/'],
 ['07','OSHA • 29 CFR 1910.36','Workplace exit layout and separation review. Verify applicable requirements for this use.','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.36'],
 ['08','OSHA • 29 CFR 1910.37','Review obstructions, lighting, signs and readiness during construction and changes.','https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.37'],
 ['09','US Access Board • ADA chapter 4','Check actual doors, landings, turns, reach, elevation change and accessible routes.','https://www.access-board.gov/ada/chapter/ch04/'],
 ['10','NASA • STD-3001 Vol. 2, §8.3','Evaluate assisted movement, equipment transfer and hazards for future flight designs. See V2 8020.','https://standards.nasa.gov/node/237']]
FLOW='Two-way ingress and egress'
INTERFACE='Door and module connection reserve. Keep clear. No approved exit credit.'
def run():
    group=cases()
    summary=[];ports=[];bays=[];routes0=[];walls=[];changes=[];zoning=[];galleries=[]
    for k,s in group.items():
        v=s['stats'];lev=s['levels'];suffix=s['size'];outer=s['phase']=='expanded'
        summary.append([k,'Linear' if s['kind']=='L' else 'Radial',s['phase'],s['d'],s['p'],v['lo'],6,v['lo']+8,v['width'],v['depth'],v['bbox'],v['buildW'],v['buildD'],
            *s['margins'],v['opt'],v['extension'],v['gradeGallery'],v['upperGallery'],v['peak'],v['roof'],0,v['farm'],v['farmEnds'],v['canopy'],v['target'],q(v['canopy']+10.8),q(v['canopy']+21.6),
            lev[0]['normal'],lev[0]['worst'],v['near4'],v['worst4'],lev[1]['normal'],lev[1]['worst'],v['coreNet'],v['coreNeed']])
        for j,lines in enumerate(s['lines']):
            for i,(a,b)in enumerate(lines):galleries.append([k,j+1,f'G{j+1}-{i+1:02}',*a,*b,2.4,.4,dist(a,b),'Bidirectional gallery. Concealed service band, no floor obstruction.'])
        for i,(a,b)in enumerate(s['hubLinks']):galleries.append([k,1,f'H-{i+1:02}',*a,*b,2.4,.4,dist(a,b),'Hub spur. Excluded from route model.'])
        for b in s['bays']:
            tag=b['tag'];lv=b['level'];r=b['routes']
            deck=v['deck'];ff=b['tag'][0]=='F'
            bays.append([k,tag,b['use'],lv,b['bank'],b['row'],b['slot'],b['axis'],*b['box'],*b['mid'],q(deck*7.2),PROGRAM.get(tag,['','',None])[2],21.6 if ff else 0,
                         b['tag'][1:]in UPPER and lv==1])
            for i,(door,e)in enumerate(zip(b['doors'],b['ends'])):
                x,y=door
                sameAxis=[m for m in s['bays'] if m!=b and lv==m['level'] and e in m['ends']]
                nextBay=[m for m in s['future']if e in m['ends']]if lv==1 else []
                facing=('Across link to '+sameAxis[0]['tag']) if sameAxis else ('Reserved for '+nextBay[0]['tag']if nextBay else 'Gallery / perimeter. Check clear extension volume.')
                opt=next((m['id']for m in s['dual']if tag==m['tag']and i==1),'')
                ports.append([k,tag,tag+'-'+('AB'[i]),lv,x,y,*e,1.20,2.10,FLOW,'Yes, subject to interface review',facing,opt,INTERFACE])
            for test,item in [('Independent A',r['pair'][0]),('Independent B',r['pair'][1]),('Only A open',r['via'][0]),('Only B open',r['via'][1]),('Worst single link',r['worst'])]+([('Also X3 and X4',b['four'])]if lv==1 else []):
                routes0.append([k,tag,lv,test,item['door'],item['to'],item['m'],json.dumps(item.get('cut',[])),json.dumps(item['path']),
                     'Midpoint to exterior wall face' if lv==1 else 'Midpoint to upper stair reserve. Vertical travel and discharge excluded.'])
        # HUB is the sole vertical cylinder. End closures and side portals are distinct.
        x=s['lock'][0]
        for name,n,a,b,txt in [('AL','A',(x,0),(x-H,0),'Inner opaque airlock door, faces gallery'),('AL','B',(q(x+5.49),0),None,'Outer opaque airlock door, parked rover interface'),
          ('HUB','A',(0,-2.15),(0,-s['b']),'South side portal'),('HUB','B',(0,2.15),(0,s['b']),'North side portal')]+([('HUB','C',(-2.15,0),(-s['j'],0),'West side portal'),('HUB','D',(2.15,0),(s['j'],0),'East side portal')] if s['kind']=='R' else []):
            ports.append([k,name,name+'-'+n,1,*a,*(b or ['','']),1.2,2.1,FLOW,'Yes, subject to interface review',txt,'',INTERFACE])
        for letter,desc in [('LOW','Lower axial door. Keep secured pending connection and lower receiving platform.'),('TOP','Upper axial door. Keep secured pending connection and upper receiving platform.')]:
            ports.append([k,'HUB','HUB-'+letter,'Axial',0,0,'','','','','Two-way ingress and egress when connected','Connectable axial door',desc,'','No connection or exposed opening. Verify floor, frame, edge and rescue.'])
        for rack in s['racks']:walls.append([k,rack['id'],'Base' if rack['id']in ['W1','W3','W5','W7']else 'Optional',*rack['box'],*rack['reach'],2.7,'No credit toward room program. Prove isolation, light, service and spill access.'])
        for g in s['dual']:
            changes.append([k,g['id'],g['tag']+'-B',g['inner']+'-B',g['outer']+'-B',*g['door'],*g['outside'],*g['apron'],*g['future'],
              'One terminal function at a time. Protect both independent exits. Commission the replacement discharge before retiring an existing one.'])
        for id,b in [('AL',s['lock']),('AP',s['apron']),('V-B3',s['void']['box']),('HUB',[-2.15,-2.15,4.3,4.3])]+[(t+str(i+1),e)for t,seq in [('X',s['exits']),('S',s['stairs'])]for i,e in enumerate(seq)]:
            zoning.append([k,id,*b,'Bounding rectangle. HUB is circular. Floor and site access unresolved.'])
    write('Layout-comparison',['Case','Pattern','Phase','OD m','Pitch m','Lower','Upper','With hub and AL','Total width m','Depth m','Bounding rectangle m2','Building width m','Building depth m','Left m','Right m','Bottom m','Top m','Min margin with X3/X4 pads m','Min margin with extra pair m','L1 bypass union m2','L2 bypass union m2','Shell crown m','Shell plan projection m2','Roof PV credit kW','Crop bays','Outer crop bays','Rack capacity m2','Target m2','With 4 walls m2','With 8 walls m2','L1 longest nearest m','L1 worst link m','L1 longest nearest with 4 exits m','L1 worst link with 4 exits m','L2 longest nearest stair m','L2 worst link m','Net core scenario m2','Core target m2'],summary)
    write('Module-positions',['Case','Tag','Program','Level','Bank','Row','Slot','Axis','X m','Y m','Width m','Depth m','CX m','CY m','Clear deck m2','Program ft2 excluding food','Rack capacity m2','Dry bay above'],bays)
    write('End-doors',['Case','Module','Door','Level','Door X m','Door Y m','Gallery X m','Gallery Y m','Test width m','Test height m','Traffic','Module interface','Faces','Optional aligned discharge','Release'],ports)
    write('Route-trials',['Case','Origin','Level','Test','Via door','Target','Length m','Lost link m XY','Ordered path m XY','Limits'],routes0)
    write('Wall-farms',['Case','Wall ID','Selection','Rack X m','Y m','Width m','Depth m','Reach X m','Y m','Width m','Depth m','Canopy at 3 tiers m2','Limits'],walls)
    write('Exit-transitions',['Case','Candidate','Terminal now','Pilot terminal','Expanded terminal','Door X','Door Y','Exterior X','Exterior Y','Landing X','Y','Width','Depth','Next bay X','Y','Width','Depth','Condition'],changes)
    write('Service-runs',['Case','Level','Run','X1','Y1','X2','Y2','Zone m','Utility reserve m','Length m','Note'],galleries)
    write('Support-locations',['Case','Tag','X m','Y m','Width m','Depth m','Notes'],zoning)
    rows=[[tag,name,allocation,ft,q(ft*.09290304),q(3.2*7.2*.70-ft*.09290304),q(3.6576*7.2*.70-ft*.09290304)] for tag,(name,allocation,ft)in PROGRAM.items()]
    write('Room-program',['Core tag','Use','Zone allocations in ft2','Assigned ft2','Assigned m2','Balance at R 70% m2','Balance at W 70% m2'],rows+[
      ['F-B4 + F-B5','Initial food research area within the farm allocation','C300',300,27.87091,'See rack plan','No extra bays'],
      ['AL','Two-zone lock allowance','E120',120,11.14836,'Check partitions','Check partitions']])
    write('Layout-sources',['Ref','Source','Scope','Location from repository root or URL'],REFS)
    Path('website/layout-data.js').write_text('const LAYOUTS = '+json.dumps(dict(cases=group,refs=REFS),ensure_ascii=False,separators=(',',':'))+';\n')
    print(len(group),'layouts,',len(bays),'bay rows,',len(ports),'interface rows,',len(routes0),'path rows')
if __name__=='__main__':run()
