"""Linked public P11 release, complete positioning and flow input ledger."""
from loads import *
import hashlib
def get(n):return read('reinforce/'+n)
def info():
    def cv(t):
        try:return float(t)
        except ValueError:return t
    ui=dict(mass={r['Part']:float(r['Each kg'])for r in get('P11-masses')},
        deck=[[cv(x)for x in a.values()]for a in get('Top-force')],
        tilt={r['ID']:[float(r['Tilt south kN']),float(r['Tilt north kN'])]for r in get('Tilt-check')})
    js('p11-info','P11_INFO',ui)
def run():
    info()
    a=get('P11-air')
    m=get('P11-masses')
    c=get('P11-closures')
    wall=sum(float(r['Total all kg']) for r in m)
    ends=sum(int(r['Count'])*float(r['P11 kg']) for r in c)
    assert sum(int(r['Full rings'])*int(r['Count']) for r in m)==751
    assert len(c)==13 and sum(int(r['Count']) for r in c)==169
    table('P11-changes','ID,Revision,Action before downstream use',[
      ['S01','All 82 rooms carry 9 complete rings each. The hub has 6 and the airlock has 7. Skin is 80 mm and radial build is 40 mm.','Check plate transitions, pressure welds, fatigue, material condition and imperfections. Use P11 CAD only.'],
      ['S02','170 mm end closures and full divider. Rectangular cutouts and door leaves remain separate.','Resolve corner radii, welds, pressure thrust, hatches and seals. The intact plate calculation excludes penetrations.'],
      ['S03','Chamber volumes before occupancy are %.5f and %.5f m3.'%tuple(float(t['Occupied m3'])for t in a),'Use Airlock-P11.zip instead of either P10 air solid. No credit for sealed penetrations without detailed hardware.'],
      ['S04','End faces intrude 50 mm farther per end of a room. Room length inside plates is 8.16 m. Hub loses 60 mm at each end.','Rebuild each CFD void from the changed interior faces. Deduct structure, ducts, occupants and equipment.'],
      ['S05','Shell and ring mass %.1f kg. End plate and divider stock %.1f kg, apertures deducted.'%(wall,ends),'Rework foundation, launch, deployment and assembly budgets. No door, sleeve, outfit or site equipment included in these figures.'],
      ['S06','In 78 restrained settlement cases a support would lift. Compatible tilt gives positive net reactions.','Demonstrate actual travel, axial slip, hold-down, leakage and thermal flexibility. A guide is only a boundary condition, not a released bearing.'],
      ['S07','Direct cover and independent deck are alternative load paths. Keep P08 cover, P05 racks and P09 centerlines as location references.','Preserve entrances and vents. Do not install solar posts on loose cover. A higher deck needs structural and layout work.'],
      ['S08','Pressure, gravity and wind are sensitivity cases. P11 does not resize telescoping galleries, rover docking seals or the site.','Complete independent structural, ground pressure and human occupancy reviews. No pressure or manned test authorization.'],
      ['S09','One single-axis brush per table. The 108 upper cleaners add 8034.66 kg to the panel loads.','Check drive and wind reactions, rim tolerance, rack anchorage and actual cleaning demand. Preserve the vent exclusions.']])
    z=read('structure/CFD-zones')
    for r in z:
        if r['Tag']in ('AL-Inner','AL-Outer'):
            vol=float(a[0 if r['Tag']=='AL-Inner'else 1]['Occupied m3'])
            r['New reference void m3']=vol
            r['Delta pct']=100*(vol/float(r['Proxy m3'])-1)
            r['Action']='Use P11 air volume. Split returns and local supplies across the closed divider.'
        elif r['Tag']in ('HUB',*[b['Tag']for b in read('solar/P09-rooms')]):
            r['Action']='Rebuild from P11 end faces and subtract obstructions before CFD. Original proxy only.'
    table('P11-zones',','.join(z[0]),[r.values() for r in z])
    ledger=[]
    for f in [r['Path relative to primary-habitat']for r in read('structure/CFD-inputs')if 'structure/' not in r['Path relative to primary-habitat']]+['structure/CFD-ports.csv']+['reinforce/'+f for f in ['P11-changes.csv','P11-zones.csv','P11-air.csv','P11-closures.csv','ASTRO-USA_ZR7_P11.zip','P11-Sections.zip','Airlock-P11.zip']]:
        data0=(P/f).read_bytes()
        ledger.append([f,len(data0),hashlib.sha256(data0).hexdigest()])
    table('P11-CFD','Path relative to primary-habitat,Bytes,SHA256',ledger)
    names=[0,1,2,3,4,5]
    ref=read('structure/References')
    table('References','Use,Source,URL',[list(ref[i].values())for i in names]+[
      ['Nonlinear ring pressure context','NASA NTRS','https://ntrs.nasa.gov/citations/19890020440'],
      ['Upper array geometry','ASTRO-USA P05','../solar/Rack-layout.csv'],
      ['Pressure cases','ASTRO-USA Stage 13','../waste/Pressure-cases.csv'],
      ['Original shell sensitivity','ASTRO-USA P10','../structure/ASTRO-USA_Structure19.pdf'],
      ['Glass coating wear','NREL','https://www.nrel.gov/docs/fy20osti/72853.pdf'],
      ['Abrasive lunar dust','NASA','https://science.nasa.gov/science-research/science-enabling-technology/technology-highlights/new-moon-duster-will-help-clean-nasa-assets-in-space/']])
if __name__=='__main__':run()
