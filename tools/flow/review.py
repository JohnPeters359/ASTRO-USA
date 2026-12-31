"""Traceability, independent mixed-volume checks and decisions for mission integration."""
from publish import *
def evaluate():
    verify()
    sources=[]
    paths={str(P/r['Path relative to primary-habitat']) for r in read('reinforce/P11-CFD')}
    paths.add('website/cad12.js')
    paths.update(str(P/(f+'.csv')) for f in ['reinforce/P11-masses','reinforce/Rack-posts','structure/Farm-loads','reinforce/P11-CFD','reinforce/P11-register','reinforce/P11-air','reinforce/P11-changes','reinforce/P11-zones','reinforce/P11-closures','air/Paths','air/Crew-profile','air/Volume-proxy','air/Equipment','air/Atmospheres','air/Bay-cycles','air/Transfer-loss','air/Emergency-reserve','water/Full-bays','structure/CFD-ports'])
    paths.update(str(P/'reinforce'/fn) for fn in ['Airlock-P11.zip',read('reinforce/P11-register')[0]['Archive']])
    for fn in sorted(paths):
        b=Path(fn).read_bytes()
        sources.append(dict(Path=fn,Bytes=len(b),SHA256=sha(b)))
    save('Inputs',sources)
    ext=[
        ('NASA Office of the Chief Health and Medical Officer','OCHMO-TB-004, V2 6004','One-hour comparison only. No personal exposure or compliance finding.','https://www.nasa.gov/ochmo-tb-004-carbon-dioxide-2/'),
        ('NASA Glenn','Spatial convergence','Check multiple grids. Voxel geometry and nonmonotone results limit extrapolation.','https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html'),
        ('NASA Glenn','Iterative convergence','Review the quantities of interest and residuals separately.','https://www.grc.nasa.gov/www/wind/valid/tutorial/iterconv.html'),
        ('NIST Chemistry WebBook SRD 69','Water, Antoine coefficients 273 to 303 K','Bridgeman and Aldrich fit at 295.15 K. Pressure in bar.','https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=4')]
    save('References',[dict(zip(['Source','Document','Use','URL'],r)) for r in ext])
    checks=[]
    for r in table('Cases')+table('Failure-sensitivity'):
        V,Q,G=[float(r[c])for c in ['Volume m3','Supply m3h','CO2 gph']]
        # Direct solution dC/dt = a - k*(C-2) over one hour.
        a=ppm*G*.001/V;k=Q/V
        mean=2+(a/k*(1+math.expm1(-k)/k)if k else a*.5)
        computed=float(r['Mean 1h mmHg'])
        checks.append(dict(zip(['Key','ACH','Mixed CO2 mmHg','CFD mean mmHg','CFD minus mixed mmHg','CFD max minus mixed mmHg','Mixed tracer left pct','CFD tracer left pct'],[r['Key'],k,mean,computed,computed-mean,float(r['Peak cell 1h mmHg'])-mean,100*math.exp(-k),r['Tracer left pct']])))
        if not k:
            assert abs(computed-mean)<1e-7 and abs(float(r['Tracer left pct'])-100)<1e-6
    save('Mixed-check',checks)
    events=[
        ('Assembly','Long tunnel flexibility and support load','Assembly-FEA / Assembly-refinement','Verify joint stiffness, bearing travel and foundations. Compare independent cover support and two tunnel piers. No retrofit has been approved.'),
        ('West','Shared dryer outage in 22 bays','Assembly-CFD / Assembly-zone-CFD','Test backup supply, drain and heat removal for rice at F-W02, F-W09, F-W16 and F-W17. Include wet gallery sensors.'),
        ('C-A5','Two simultaneous exercise loads, loss of ventilation','gym-A / gym-half / gym-off','Model common fan failure and backup delay. Check independent flow sensing and stop the trial on loss of verified flow.'),
        ('U-A3','Supply and return placement','bunk-A / bunk-short','Keep the separated ends in the next fit study. Check both berths and a blocked return with tracer measurements.'),
        ('F-W01','Local wheat drying unavailable','wheat-A / wheat-dryer-off / wheat-off','Include backup dehumidification, condensate storage, heat rejection and a correlated power failure. The saturation time is not an allowed outage.'),
        ('F-W05','Local turnip drying unavailable','leaf-A / leaf-dryer-off','Test an independent level of crop monitoring. Do not extrapolate either bay to all 66 farms without a crop schedule.'),
        ('AL','Transfer across inner divider','door-A / door-bridge','Isolate exterior doors and track relief, purge, air recovery and sensor health separately. Tracer exchange excludes dust deposition.'),
        ('Inventory','Three mission durations','Volumes / Loss / Makeup / Reserve','Use revised P11 estimates. Apply daily leaks and discrete shared outer exchanges once. Keep startup gas separate from running makeup and 72 h contingency.'),
        ('Thermal','Off-world makeup only','Exchange-heat','Apply the delta once per event where Stage 15 already carries an exchange. Recalculate if the gas state changes.'),
        ('P11','No cuts in pressure boundaries','Terminals / Air-solid-check','Send any opening, support, restraint or geometry change through structural review before repeating the affected flow cases.'),
        ('Power','No fission credit','Stage 18 battery and Stage 19 brush energy','Keep the brush energy, fans, standby losses and dryer electrical load in the power balance. Avoid counting an existing end use twice.')]
    save('Stage21-handoff',[dict(zip(['Zone','Event','Evidence','Action'],r)) for r in events])
if __name__=='__main__':evaluate()
