"""Check the released files without the original solver cache."""
from whole import *
from frame import el,E,G
import tempfile
import vtk
from vtk.util.numpy_support import vtk_to_numpy
def rows(k):return read('flow/'+k)
def near(a,b,t=1e-5):assert abs(float(a)-float(b))<t,(a,b)
verify()
for r in rows('Inputs'):assert sha(Path(r['Path']).read_bytes())==r['SHA256']
geo=json.loads(Path('website/flow-inventory.js').read_text().split('=',1)[1].strip(';\n'))
with zipfile.ZipFile(D/'P11-Flow-planes.zip')as z:
    assert sha(z.read('P11-Flow-planes.step'))==geo['plane_sha']
assert Counter(r['Circuit']for r in rows('Terminals'))=={'main':166,'dry':132,'local':14}
for k,count in [('Cases',52),('Failure-sensitivity',6),('Scalar-step',5),('Mixed-check',58),('Volumes',269),('Loss',162),('Makeup',324),('Reserve',24),('Balance',208),('Assembly-FEA',73),('Assembly-zone-FEA',269*73),('Assembly-CFD',8),('Assembly-zone-CFD',269*8),('Assembly-links',362*8),('Assembly-balance',32),('Field-index',31)]:
    assert len(rows(k))==count,k
near(sum(float(a['Working m3'])for a in rows('Volumes')),geo['V'])
near(geo['lock'],24.83533663)
for r in rows('Balance')+rows('Assembly-balance'):assert abs(float(r['Relative error']))<1e-6
for r in rows('Cases')+rows('Failure-sensitivity'):
    assert float(r['Max cell imbalance m3s'])<1.e-7 and float(r['Scalar balance relative'])<1.e-6
for r in rows('Mixed-check'):
    if float(r['ACH'])==0:near(r['Mixed CO2 mmHg'],r['CFD mean mmHg'],.000001)
# Analytic cantilever in global X. Check free-end force, bending plus shear, axial and torsion.
L,T,K,A,I=el(np.zeros(3),np.array([5.,0,0]),1.78,.12,1.)
assert np.allclose(K,K.T)
d=np.linalg.solve(K[6:,6:],np.array([1e5,0.,-1e5,1e5,0,0]))
near(d[0],1e5*L/(E*A),1.e-13);near(d[2],-1e5*(L**3/(3*E*I)+L/(.5*A*G)),1e-13);near(d[3],1e5*L/(2*G*I),1e-13)
for r in rows('Assembly-FEA'):
    near(r['Reaction MN'],r['Total down MN']);near(float(r['Gravity MN'])+float(r['Soil snow pond MN'])+float(r['PV and wind down MN']),r['Total down MN'])
    near(r['Difference kPa'],float(r['Inside absolute kPa'])-float(r['Outside absolute kPa']))
    assert max(float(r[k])for k in ['Force residual ppm','Moment residual ppm'])<.01
for k in ['Moon-36-05','Moon-36-1','Earth-0-05','Earth-0-2','Wet-36-1','Pair-36','Pier-36']:assert k in {a['Key']for a in rows('Assembly-FEA')}
for r in rows('Assembly-CFD'):
    z=[t for t in rows('Assembly-zone-CFD')if t['Key']==r['Key']]
    assert {t['Tag']for t in z}==set(bytag)
    near(sum(float(t['Air m3'])for t in z),r['Air m3'])
    near(max(float(t['Peak 1h CO2 mmHg'])for t in z),r['Peak 1h CO2 mmHg'])
    assert float(r['Max cell imbalance m3s'])<1e-7 and float(r['Max zone imbalance m3h'])<1e-3
    if r['Key'].startswith('West'):
        assert {a['Tag'] for a in z if a['First saturation min']=='6.0'}=={'F-W02','F-W09','F-W16','F-W17'}
def vtkread(b,frame=False):
    with tempfile.TemporaryDirectory()as tmp:
        p=Path(tmp)/'test.vtk';p.write_bytes(b)
        v=vtk.vtkPolyDataReader()if frame else vtk.vtkStructuredPointsReader()
        v.SetFileName(str(p));v.ReadAllVectorsOn();v.ReadAllScalarsOn();v.Update()
        assert v.GetErrorCode()==0
        return v.GetOutput()
with zipfile.ZipFile(D/'Assembly-frame.zip')as z:
    assert sum(k.endswith('.vtk')for k in z.namelist())==8 and {'README.txt','Assembly-members.csv','Assembly-seats.csv'}<=set(z.namelist())
    for name in z.namelist():
        if name.endswith('.vtk'):
            x=vtkread(z.read(name),True)
            assert x.GetNumberOfLines()==3187 and x.GetNumberOfPoints()==3094
            r=next(a for a in rows('Assembly-FEA')if a['Key']==name[:-4])
            near(np.linalg.norm(vtk_to_numpy(x.GetPointData().GetVectors()),axis=1).max(),r['Peak displacement mm'])
for k in ['Duty','West']:
    with zipfile.ZipFile(D/('Assembly-'+k+'.zip'))as z:
        x=vtkread(z.read(k+'.vtk')).GetPointData();a=vtk_to_numpy(x.GetArray('TagID'))
        assert np.count_nonzero(a)==138236 and len(np.unique(a))==270
        for name in ['Velocity_m_s','Startup_K','CO2_1h_mmHg','Vapor_pct22C','Original_pct','West_pct']:assert np.isfinite(vtk_to_numpy(x.GetArray(name))).all()
for r in rows('Field-index'):
    with zipfile.ZipFile(D/r['Archive'])as z:
        b=z.read(r['Member']);assert sha(b)==r['SHA256']
        grid=vtkread(b).GetPointData();rec=next(i for i in rows('Cases')if i['Key']==r['Key'])
        assert np.count_nonzero(vtk_to_numpy(grid.GetArray('region')))==int(rec['Cells'])
        near(vtk_to_numpy(grid.GetArray('CO2_hour_mmHg')).max(),rec['Peak cell 1h mmHg'])
with zipfile.ZipFile(D/'Stage20-Review.zip')as z:
    for p in D.iterdir():
        if p.suffix in ['.csv','.pdf']:assert p.read_bytes()==z.read(p.name)
    assert Path('tools/flow/README.md').read_bytes()==z.read('Methods.md')
print('Verified 269 zones, 362 interfaces, FE reference solution and equilibrium, 73 frame cases, 8 global flow cases, 58 room runs and 41 VTK files.')
