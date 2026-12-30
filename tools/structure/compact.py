"""Keep direct output, mesh and pressure displacement fields while limiting download size."""
from common import *
def compact():
    p=D/'Shell-fields.zip';dst=D/'Reduced.zip'
    with zipfile.ZipFile(p)as a,zipfile.ZipFile(dst,'w')as z:
        for k in a.namelist():
            if k.endswith('.csv'):dump(z,k,a.read(k));continue
            x=np.load(io.BytesIO(a.read(k)));f=io.BytesIO()
            np.savez_compressed(f,arc_axis_m=x['nodes'],nodes=x['connectivity'].astype('i4'),t_m=x['thickness'],R_m=x['radius'],displacement_per_kPa=x['U'][:,:,0].astype('f4'))
            dump(z,k,f.getvalue())
        dump(z,'README.txt','Shell midsurface. Arc in m from the +X radius toward +Z, axial y in m relative to the component center. SI units, pressure-displacement basis for +1 kPa. Nodal columns tangent, axial, radial, director tangent and director axial. Rotations in rad. Zero-based quad nodes. Field CSV stresses in MPa, centroid motion in mm. Vacuum2 = 2 atm internal against vacuum. EarthLow = 0.5 atm internal against 1 atm gas alone. Earth36 adds gravity and 36-inch cover as direct vertical load. Band is an equivalent reinforcement comparison. Use complete calculations in the repository for recombination. No material rating.')
    dst.replace(p)
if __name__=='__main__':compact()
