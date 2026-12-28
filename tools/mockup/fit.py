"""Unoccupied spatial review at room pressure, mm. Recompute before a mock-up."""
import math, csv, json
from pathlib import Path
out=Path('primary-habitat/mockup')
def rows(name):
    with (out/(name+'.csv')).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def emit(name,head,items):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
        w=csv.writer(f);w.writerow(head.split('|'));w.writerows(items)
def js(name,var,doc):
    Path('website/'+name+'.js').write_text('const '+var+'='+json.dumps(doc,separators=(',',':'))+';\n')
def calculate():
    full=max(float(t['Rack m']) for t in rows('ZR1-Link-furnishings'))*1000
    assert full==2350
    probes=[['Suit',575,900,1960],['Basket',2184.4,609.6,203.2],['Whole rack',full,400,1900],
            ['Split rack',full/2,400,1900],['Basket + side helper',2184.4,609.6+500,1960]]
    checks=[];trials=[]
    def test(zone,metric,have,need,reason):
        checks.append([zone,metric,round(have,2),round(need,2),round(have-need,2),'Fits envelope' if have>=need else 'Revise',reason])
    # 20 mm at each side, 20 mm overhead and 10 mm on the floor are trial reserves.
    W=2*(580-18-42);H=2100-30
    for zone,length in [('Bay',8500),('Lock',5490)]:
        for side in 'AB':
            t=zone+' '+side
            test(t,'Opening at 90 degrees',W,815,'Centred gauge. Front approach only.')
            test(t,'Head clearance',H,2032,'No hardware over lane. Measure installed clear height.')
            test(t,'Front pull depth',length/2-160-(2510 if zone=='Bay' else 40),1525,'Keep clear in every operating state.')
            test(t,'Pull side extension',(1600 if zone=='Bay' else 1400)-600,455,'Latch side only. Verify recessed approach.')
            test(t,'Front push depth',2000 if zone=='Bay' or side=='A' else 3600,1220,'Flat datum proxy. Review outer platform.')
            test(t,'Push extension with closer + latch',0,305,'No closer in fixture. Widen approach if this combination applies.')
            test(t,'Centred port radius',1250,math.hypot(600,1050),'Nominal rough rectangle in collar.')
            # Support both directions on the same footprint. Turn is a separate screen.
            for probe,l,w,h in probes:
                for direction in ('In','Out'):
                    for a in (0,5,10,15):
                        r=math.radians(a);y=w*math.cos(r)+l*math.sin(r)
                        sidegap=(W-y)/2-20;headgap=H-h-30
                        trials.append([t,direction,probe,a,l,w,h,round(y,2),round(sidegap,2),round(headgap,2),
                                       'Fits envelope' if min(sidegap,headgap)>=0 else 'Revise'])
        test(zone,'Doors in series',length-320,1220+2*1150,'Both end leaves open into the space. MID remains open.')
    test('Bay','Front pull depth with setup reserve',4090-2510,1525+20,'No furniture beyond the face marks.')
    test('Bay','Clear turning circle',1560,1525,'Centre in aisle, one spot. No person or rack staged.')
    test('Bay','Turn with setup reserve',1560,1525+40,'20 mm each side. Move storage or widen the local bay.')
    test('Lock','Turn beside open leaf',1400+520,1525,'Circle centre 320 mm toward clear side.')
    for probe,l,w,h in probes:
        for loc,clear in [('Bay aisle',1560),('Gallery',2000),('Lock open leaf',1920),('Cabin rear',2400)]:
            test(loc,'Full rotation / '+probe,clear,math.hypot(l+40,w+40),'Sufficient square test. Does not rule out a translated turn.')
    test('Link','Bore vs deck underside',1260,math.hypot(600,1090),'40 mm deck, axis 1050 above floor. Verify support deflection.')
    test('Link','Bore vs deck with 20 mm vertical error',1260,math.hypot(600,1110),'Test case, not an installation tolerance.')
    test('Link','Annular gap at witness',1440-1420-5,0,'Nominal only. 1350 minus 1330 minus 5 gives the same at stage 2.')
    test('Ring','Centred pin radial gap',15-10,0,'Loose test gauge only.')
    test('Ring','Offset pin trial',15-10,6,'Abort at interference. Never force a mismatch.')
    test('Link','Parallel 1525 turn on deck',1200,1525,'Provide turn outside the link.')
    test('CAB','West rear clear square',2520-120,1525,'Seatbacks fixed. No boarding platform credit.')
    test('CAB','Space after nose on apron',46390-39990,4224,'Parked only. Excludes all movement and safety zones.')
    emit('Clearance-matrix','Location|Check|Available mm|Demand mm|Margin mm|Screen|Notes',checks)
    emit('Transit-tests','Door|Direction|Template|Yaw deg|L mm|W mm|H mm|Projected W mm|Spare per side mm|Spare above mm|Screen',trials)
    js('mockup-probes','MOCK_PROBES',probes)
    print(len(checks),'space checks,',sum(a[5]=='Revise' for a in checks),'revise.',len(trials),'transits,',sum(t[-1]=='Revise'for t in trials),'revise.')
    print('Deck',round(1260-math.hypot(600,1090),3),'mm, basket rotation',round(math.hypot(2224.4,649.6),2),'mm')
if __name__=='__main__':calculate()
