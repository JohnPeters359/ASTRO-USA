"""Signed pressure loading for the P07 concept. No strength or human-rating inference."""
from model import *
atm=101.325;psi=6.894757;r=2.03;opening=1.2*2.1
points=[['Low limit',.5*atm],['Lunar reference A',8.2*psi],['Lunar reference B',10.2*psi],['One atmosphere',atm],['High limit',2*atm]]
outside=[['Vacuum',0],['Zucrow proxy',99.2],['Standard Earth',atm],['Mars low',.6],['Mars high',1.]]
def result(pin,pout):
    p=pin-pout
    return [p,'outward' if p>0 else 'inward' if p<0 else 'balanced',p*r,p*r/2,p*math.pi*r*r,p*opening]
rows=[];checks=[]
for place,pout in outside:
    for k,pin in points:
        p,d,N,A,F,H=result(pin,pout)
        for cover in (0,.3048,.9144):
            rows.append([place,k,pin/atm,pin,pout,cover,cover+1.19 if cover else 0,*result(pin,pout),'Pressure component only. Add independent cover, foundation and environmental loads.'])
        # Verify global resultant from a triangulated circular end and half a cylindrical wall.
        for n in (32,128,512):
            dt=2*math.pi/n
            x=[r*math.cos(dt*j) for j in range(n+1)]
            y=[r*math.sin(dt*j) for j in range(n+1)]
            end=sum((x[j]*y[j+1]-x[j+1]*y[j])*p/2 for j in range(n))
            hoop=sum((x[j]-x[j+1])*p for j in range(n//2))/2
            err=abs(end-F)/abs(F) if F else 0
            assert abs(hoop-N)<1e-7 and (n<512 or err<.000026)
            checks.append([place,k,n,F,end,err*100,N,hoop,'Load integration only'])
write('Pressure-cases','Exterior,Case,Inside atm abs,Inside kPa abs,Outside kPa abs,Hub cover m,Bay crown cover m,Delta kPa,Direction,Hoop kN per m,Axial kN per m,Circular end kN,Closed 1.2 x 2.1 m opening kN,Limit',rows)
write('Load-checks','Exterior,Case,Facets,Analytical end kN,Facet sum kN,Absolute error percent,Hoop kN per m,Half cylinder check kN per m,Scope',checks)
partition=[]
for a,b in [(2,.5),(.5,2),(1,0),(.5,0),(2,0),(0,2),(0,1),(1,1)]:
    p=(a-b)*atm;partition.append([a,b,p,p*opening,'Out of range fault boundary' if not min(a,b)else 'Opposite face comparison'])
write('Hatch-loads','Side A atm abs,Side B atm abs,A minus B kPa,Force toward B kN,Case type',partition)
spec=[
['R07.1','All pressure boundaries','0.5 through 2.0 atm absolute internal. Reference 1 atm = 101.325 kPa.','Require documented external conditions, service envelope, design margins and applicable standards before sizing.'],
['R07.2','Vacuum','External 0 kPa with 0.5 and 1 atm inside are mandatory. Also check the 2 atm upper limit.','Confirm shell, end, hub, tunnel, joint and anchor loads. No atmospheric offset.'],
['R07.3','Earth analog','Low pressure inside can reverse load. Use measured exterior range and bounding loss-of-pressure faults.','Independent external buckling, initial shape, ovality, bearing, groundwater and fatigue assessment.'],
['R07.4','Connections','Check both directions across all closed hatches, isolation bulkheads, penetrations, endcaps, sleeves and rover interface.','Resolve lock retention, seals, relief and vacuum protection with independent review. Include one side depressurized.'],
['R07.5','Cover','Earth, lunar and Mars gravity. Exposed, 12 in and 3 ft above hub at level top.','Carry soil on a separate support concept. Compare direct burial with nonuniform bearing, placement, saturation and lateral loads. No offset of pressure by overburden.'],
['R07.6','Verification','Open. Concept geometry and loads only.','Qualified pressure systems review, material data, coupled buckling and strength FEA, fatigue, leak integrity and authorized unoccupied qualification before any occupancy review.'],
['R12.1','Airlock and rover','Account for chamber state, blocked and failed isolation and gas transfer during cycling.','Separate occupancy and pressure rating for each chamber, passage and closed boundary.'],
['R13.1','Lunar studies','Carry 8.2 psia and 10.2 psia as references. Nominal crew condition remains open.','Review oxygen partial pressure, fire and materials, medical limits, decompression, evacuation, atmosphere control and rescue with qualified personnel. No occupied operation authorized.']]
write('Structural-basis','ID,Scope,Requirement,Verification needed',spec)
refs=[
['S1','NIST conversions','atm and psi in Pa','https://www.nist.gov/pml/owm/metric-si/unit-conversion/pressure-and-gas-flow-unit-conversions'],
['S2','NASA lunar surface habitat reference, p. 2','8.2 and 10.2 psia concept cases. No approved crew setpoint.','https://ntrs.nasa.gov/citations/20220013669'],
['S3','NASA evolution of lunar habitation, slide 12','Lunar operating pressure range for concept review.','https://ntrs.nasa.gov/citations/20240010692'],
['S4','NASA exploration atmosphere study','Medical and decompression validation remain separate.','https://ntrs.nasa.gov/citations/20220009536'],
['S5','NASA Mars atmosphere comparison','6 to 10 mbar reference only.','https://science.nasa.gov/resource/wind-flow-on-mars/'],
['S6','ASME PVHO-1','Human occupancy reference for qualified applicability review. No assertion of compliance.','https://www.asme.org/codes-standards/find-codes-standards/safety-standard-for-pressure-vessels-for-human-occupancy'],
['S7','FMCSA selected formulas, appendix B','Cylinder equilibrium and external pressure buckling distinction.','https://www.fmcsa.dot.gov/sites/fmcsa.dot.gov/files/2026-01/Consolidated-eFOTM-Appendices%209.9.pdf#page=209'],
['P1','Project telemetry H-P01','99.2 kPa illustrative Zucrow ambient. Verify site extremes.','../mission/Telemetry.csv'],
['P2','ZR7 geometry','2.03 m inner radius and nominal 1.20 by 2.10 m opening. CAD envelope thickness is not a material specification.','../water/ASTRO-USA_ZR7_P07.zip']]
write('Pressure-sources','ID,Source,Use,Link',refs)
Path('website/pressure13.js').write_text('const PRESSURE13='+json.dumps(dict(points=points,outside=outside,r=r,opening=opening,sources=refs),separators=(',',':'))+';\n')
assert result(.5*atm,0)[0]==50.6625 and result(atm,0)[0]==101.325
if __name__=='__main__':
    for k,p in points:print(k,p,result(p,0))
