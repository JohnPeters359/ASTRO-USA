from solver import *
from study import buckling
def keycases(k):
    return [('Vacuum','Open',202.65,0,0),('Inward','Open',50.6625,101.325,0),('Wet combined','Combined',50.6625,101.325,36),('Pressure loss','Combined',0.,101.325,36),('Half fill','Half',50.6625,101.325,36),('Earth high','Wet',202.65,101.325,36)]
def run():
    trial=[];sweep=[];modes=[]
    for k in GEO:
        for t in [.020,.040,.050,.060,.065,.070,.075,.080]:
            d=design(k,t);p=quarter(k,t)
            fe=buckling(radius(k,t),t,E,nu,96)
            assert abs(fe/(4*p)-1)<.00001
            trial.append([k,t*1000,radius(k,t),d,1.15*d,fe,4*p,p,p/d,p/(1.15*d),'Retain' if p>=1.15*d else 'Below screen'])
        for h,ring in [(.16,False),(.24,True),(.16,True),(.10,True),(.07,True)]:
            m=Barrel(k,T,h,ring,retain=ring and h in (.24,.16))
            for name,path,pin,ext,dep in keycases(k):
                v=m.vector('Earth',dep,path,pin,ext);f=m.solve(v)
                sweep.append([k,'P11'if ring else 'Bare 80',h,len(m.cells),len(m.nd)*5,name,m.res,*f])
                if name in ['Pressure loss','Wet combined']and hasattr(m,'extra'):
                    factor=m.eigen(v)
                    modes.append([k,h,name,factor])
            print(k,h,ring,[(i[5],round(i[7],1),round(i[9],3))for i in sweep[-6:]],modes[-1:],flush=True)
            del m
    table('Thickness','Part,Wall mm,Mean R m,Inward bound kPa,115 pct kPa,Ring FE kPa,Ideal kPa,Quarter kPa,Quarter over demand,Ratio at 115 pct,Status',trial)
    table('Refinement','Part,Section,Mesh m,Elements,DOF,Case,Max residual,Peak MPa,P95 MPa,Motion mm,Radial mm,First kN,Second kN,Peak arc m,Peak axis m,Local wall m',sweep)
    table('Modes','Part,Mesh m,Case,Linear multiplier',modes)
if __name__=='__main__':run()
