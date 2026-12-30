"""Study north +Y, hub = (91,231) in local metres. Racks face south. P05 ground, P09 EVA."""
from engine import *
ANGLE=67
RISE=LEN*math.sin(ANGLE*DEG);DEP=dep(ANGLE)
GP=3.615;EP=3.71;SP=4.0
totalG=38*28*8
totalR=42*18+52*9+34*9
def rows17():
    r=[]
    def table(tag,row,bank,x,y,n):
        r.append([tag,row,bank,x,y,span(n),DEP,n,ANGLE,.68])
    # Outer y includes the thickness of the table, which is rotated about its south edge.
    for f,c,sy in [('PV1',0,-223),('PV2',150,-221)]:
        for i in range(38):
            for j in range(4):
                table(f,i+1,j+1,c-(span(28)*4+3*2.25)/2+j*(span(28)+2.25),sy+3.012+i*GP+1.5*(i>=19),28)
    for i in range(18):
        for sign,z in [(-1,'W'),(1,'E')]:
            for j,n in enumerate([10,11]):
                x=50.475-(span(11)+span(10)+2.25)/2+j*(span(10)+2.25)
                table(z,i+1,j+1,x if sign==1 else -x-span(n),-(EP*17+DEP)/2+EP*i,n)
    for i in range(9):
        for sign,side in [(-1,'W'),(1,'E')]:
            table('S',i+1,1 if sign==-1 else 2,-1.125-span(26) if sign==-1 else 1.125,-65.1+SP*i,26)
            table('I'+side,i+1,1,-12.3-span(17) if sign==-1 else 12.3,-29.1+SP*i,17)
    return r
def ground():
    return earth(67,GP,38,1)*totalG*PAN
def cap():
    # Inner rows continue behind the south rack. No extra first-row credit for that portion.
    s=earth(67,SP,9,roof=True)
    col=earth(67,SP,18,roof=True)
    return (earth(67,EP,18,roof=True)*42*18+18*9*s+34*18*col)*PAN
# Ramp 3 x 7.20 m separated by level 2.0 m landings. From apron east, separate from the rover.
F=1.5308;AL=42.86;X=4.05;Y=52.5;X0=5.05;RUN=7.20;LAND=2.;RW=2.
def ramp():
    for j in range(3):
        a=X0+(RUN+LAND)*j;b=a+RUN
        yield 'R'+str(j+1),a,b,F*(3-j)/3,F*(2-j)/3
        yield 'L'+str(j+1),b,b+LAND,F*(2-j)/3,F*(2-j)/3
def current():
    t=rows17()
    save('Rack-layout','Area,Row,Bank,Hub X west m,Hub Y south m,Span m,Depth m,Modules,Tilt deg,Low support m',t)
    save('EVA-profile','Segment,Start X m,End X m,Y m,Width m,Start Z m,End Z m,Grade pct',
         [[k,a,b,Y,RW,u,v,(u-v)*100/(b-a)]for k,a,b,u,v in ramp()])
    print('Rack total',len(t),sum(row[7]for row in t))
    for d in DEPTHS:
        q=load('Earth',d);pv=ground()+cap()*(d!=0);h=slice(-744,None)
        print(d,'Full',q.sum(),pv.sum(),'Dec',q[h].sum(),ground()[h].sum(),cap()[h].sum(),pv[h].sum(),cash(q[h],pv[h]).sum(),draw(q[h],pv[h]),cyclic(q,pv))
if __name__=='__main__':current()
