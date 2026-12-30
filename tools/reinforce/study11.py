"""Simultaneous gravity, gas, cover and upper PV loading on three reinforced sections."""
from solver import *
from zipfile import ZipFile
import base64,zlib
gas=[0,*points]
env={'Earth':('Earth',101.325),'Site':('Earth',99.2),'Vacuum':('Moon',0.),'Mars':('Mars',.6),'High Mars':('Mars',1.)}
def runs(k,world,d):
    if not d:return ['Open']+(['Settle']if k=='Room'else [])
    p=['Bridge','Soil','Direct','Side','Half','Other half']
    if k=='Room':p+=['Mapped']
    if world=='Earth':
        p+=['Wet','Combined']
        if k=='Room':p+=['Tilt','Bridge wet']
    return p
def savefields(z,m):
    stream=io.BytesIO()
    np.savez_compressed(stream,coordinates=m.nd,connectivity=m.cells,sections=m.meta[:,:5],U_m_rad=m.U.astype('f4'),stress_MPa=m.sig.astype('f4'),R=m.R)
    dump(z,m.k+'.npz',stream.getvalue())
def produce():
    result=[];ui={};cases=[];anchors=[];numerics=[];stats=[]
    with ZipFile(OUT/'P11-Fields.zip','w')as z:
        dump(z,'README.txt','P11 shell FE solution bases. Linear combination coefficients in P11-vectors.csv. Axis order of U is node, component [tangent, axial, radial, two rotations], basis. Stress has surface [inside, outside], element, component [hoop, axial, shear], basis. Mesh coordinates are arc and axial position in m. Zero-based quad connectivity. Section columns are arc and axial centroids, arc and axial sizes and local wall thickness in m. Material uses E=69 GPa and Poisson ratio 0.33. Surface centroid results only. No pressure or personnel authorization.')
        for k in GEO:
            m=Barrel(k,T,.10);idx=[];heat={};savefields(z,m)
            print('Assembled',k,len(m.cells),m.res,flush=True)
            # A compact, exact max by arc and station bin for the review cases.
            ni=64;nj=42
            a0=m.meta[:,0];y0=m.meta[:,1]
            ii=np.floor(ni*(a0-m.xx[0])/(m.xx[-1]-m.xx[0])).astype(int)
            jj=np.floor(nj*(m.yy[-1]-y0)/(m.yy[-1]-m.yy[0])).astype(int)
            for envname,(w,pout) in env.items():
                for d in covers:
                    for path in runs(k,w,d):
                        for j,pin in enumerate(gas):
                            f=m.vector(w,d,path,pin,pout)
                            sol=m.solve(f);vm,u,sig=m.solve(f,True)
                            rid=len(result)+1
                            g,front,curve,side0,side1,lat,st,ss,pv,col,soil=combinations(w,d,'Combined' if path=='Tilt'else path,k)
                            top=(front+side0)
                            loads=m.ext*f
                            PVert=loads[2:6].sum()+loads[8]+loads[9]
                            Pv=loads[8]+loads[9] if path=='Mapped'else (pv*(m.ext[2] if path not in ['Half','Other half']else m.ext[4]))
                            snowwater=(top-soil-pv)*m.ext[2] if path not in ['Half','Other half']else (top-soil-pv)*m.ext[4]
                            soilforce=PVert-Pv-snowwater
                            selfweight=loads[1]
                            assert abs(sol[4]+sol[5]-loads.sum())<.001
                            assert abs(sol[4]+sol[5]-selfweight-PVert)<.001
                            flags=[]
                            if k=='Room' and min(sol[4:6])<-.1:flags+=['Uplift']
                            if sol[0]>69:flags+=['Stress']
                            if sol[2]>10:flags+=['Motion']
                            status='+'.join(flags)or 'Within trial limits'
                            result.append([rid,k,envname,d,path,pin,pout,pin-pout,col,soil,pv,top,curve+side1,lat,st,selfweight,soilforce,snowwater,Pv,PVert,*sol,status])
                            cases.append([rid,k,*f])
                            idx.append([envname,d,path,j,rid,*[round(float(x),4) for x in result[-1][7:26]],status])
                            a=np.zeros(ni*nj);np.maximum.at(a,jj*ni+ii,vm)
                            heat[rid]=base64.b64encode(np.where(a==0,0,np.clip(np.rint(254*np.sqrt(a/max(a.max(),1e-8))),1,254)+1).astype(np.uint8)).decode()
                            if k=='Room':
                                # Equipment allowance, largest filled farm, end hardware and floor added separately.
                                static=(8000+3701.2+2*(math.pi*2.03**2-2.52)*.17*2700)*g/1000
                                L=sol[4]+static/2;R=sol[5]+static/2
                                anchors.append([rid,envname,d,path,pin,L,R,max(0,-min(L,R)),max(L,R)/2,max(L,R)/2/(.66*.68),max(L,R)/2/1.44])
            if k=='Lock':
                for d in covers:
                    for j,p in enumerate(gas[1:]):
                        for a,b in [(p,0),(0,p)]:
                            f=m.vector('Moon',d,'Direct' if d else 'Open',a,0);f[10]=b-a
                            sol=m.solve(f)
                            stats.append([d,a,b,(a-b)*math.pi*1.88**2,(a-b)*2.52,*sol])
            numerics.append([k,len(m.cells),len(m.nd)*5,m.res,max(abs(m.err)),m.ext[0],m.ext[2],m.ext[8],m.ext[9]])
            ui[k]={'rows':idx,'maps':heat,'rings':ribs(k),'length':GEO[k][2]-GEO[k][1],'start':GEO[k][1],'critical':quarter(k),'bound':design(k)}
            print('Complete',k,len(idx),'last id',rid,'maps',len(heat),flush=True)
            del m
    prefix='ID,Part,Environment,Cover in,Path,Inside kPa,Outside kPa,Gas difference kPa,Local depth m,Direct soil crown kPa,PV envelope kPa,Top distributed kPa,Curvature addition kPa,Lateral kPa,Settlement mm,Shell weight kN,Soil kN,Water and snow kN,PV kN,Overhead total kN,'
    tail='Peak MPa,P95 MPa,Motion mm,Radial mm,First kN,Second kN,Peak arc m,Peak axis m,Local wall m'
    table('P11-combined',prefix+tail+',Flags',result)
    table('P11-ports','Cover in,Inner kPa,Outer kPa,Divider thrust kN,Central hatch kN,'+tail,stats)
    table('P11-vectors','ID,Part,Gas kPa,Gravity,Uniform kPa,Curved kPa,Half uniform,Half curved,Lateral,Restrained mm,Patch gravity,Patch wind,Outer delta kPa,Tilt mm',cases)
    table('P11-supports','ID,Environment,Cover in,Path,Inside kPa,South kN,North kN,Restraint kN,Max per pad kN,Bearing on small pad kPa,Bearing on large pad kPa',anchors)
    table('P11-balance','Part,Elements,DOF,Max residual SI,Max vertical residual kN per basis,Gas resultant per kPa,Area m2,Patch tonnes,Patch wind kN',numerics)
    with (OUT/'P11-Fields.zip').open('rb')as f:print('archive',len(f.read()))
    js('p11-model','P11_MODEL',ui)
    print('Flags',set(r[-1]for r in result),len(result))
if __name__=='__main__':produce()
