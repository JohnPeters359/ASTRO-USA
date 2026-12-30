"""Straight-ray primary-proton transport in an illustrative SiO2 slab. No tissue or dose calculation."""
from common import *
def range_table(n):
    T=np.geomspace(1,10000,n);M=938.272;me=.51099895;I=.0001392
    gamma=1+T/M;b2=1-gamma**-2
    Tmax=2*me*b2*gamma**2/(1+2*gamma*me/M+(me/M)**2)
    S=.307075*.49930/b2*(.5*np.log(2*me*b2*gamma**2*Tmax/(I**2))-b2)
    return T,np.r_[0.,np.cumsum(.5*np.diff(T)*(1/S[1:]+1/S[:-1]))]
def slab(T,x,table):
    e,r=table;stop=np.interp(T,e,r);alive=x<stop
    # survival against a constant high-energy interaction length, separate from ionization
    return stop,np.where(alive,np.interp(stop-x,r,e),0),np.exp(-x/97.8)*alive,1-np.exp(-np.minimum(x,stop)/97.8)
def inside(p,x,y):
    a=np.zeros(x.shape,bool)
    for (u,v),(s,t) in zip(p,p[1:]+p[:1]):
        if t!=v:a^=((v>y)!=(t>y))&(x<(s-u)*(y-v)/(t-v)+u)
    return a
def ray(p,x,y,z,density,H,depth,n=48):
    # Isotropic incident intensity crossing a horizontal plane. Uniform in cos²(theta).
    mu=np.sqrt((np.arange(n)+.5)/n)
    az=(np.arange(4*n)+.5)*2*np.pi/(4*n)
    u=np.sqrt(1-mu**2)/mu
    vx=np.outer(u,np.cos(az));vy=np.outer(u,np.sin(az))
    k=12;length=np.zeros_like(vx)
    for h in H+depth*(np.arange(k)+.5)/k:
        length+=inside(p,x+(h-z)*vx,y+(h-z)*vy)*depth/k
    return density*.1*length/mu[:,None]
if __name__=='__main__':
    slabrows=[];rays=[];converge=[];events=[]
    for n in [501,2001,8001]:
        table=range_table(n)
        for energy in [50,100,200,300,500,1000,5000]:
            converge.append([n,energy,float(np.interp(energy,*table))])
    # These are energy probes, not fitted event spectra.
    families=[('SPE',50),('SPE',100),('SPE',200),('SPE',300),('GCR p',500),('GCR p',1000),('GCR p',5000)]
    contour=data('cover13')[0]['rim'][0]
    for w,(g,rho,ambient)in worlds.items():
        for d,depth in covers.items():
            for loc,L in [('Hub',depth),('Bay direct',depth+1.19 if d else 0.),('Opening',0.)]:
                x=.1*L*rho
                for name,t in families:
                    r,e,s,inter=slab(t,x,table)
                    slabrows.append([w,d,loc,L,rho,x,name,t,r,e,s,inter])
            for k,x,y,z in [('Hub',0,0,3.1),('East farm',44.25,-5.5,3.1),('Exit C-X5B',14.95,16.75,3.1),('Rover door',0,44.24,2.58),('EVA door',2.14,42.86,2.58),('Ramp',15,52.5,1.5)]:
                col=ray(contour,x,y,z,rho,7.01,depth)
                rays.append([w,d,k,x,y,z,100*(col<1e-8).mean(),np.median(col),np.percentile(col,10),np.mean(slab(200,col,table)[2]),np.mean(slab(1000,col,table)[2])])
                if w=='Moon':
                    for n in [16,32,48]:
                        u=ray(contour,x,y,z,rho,7.01,depth,n);events.append([d,k,n,4*n*n,100*(u<1.e-8).mean(),np.mean(slab(1000,u,table)[2])])
    save('Transport','World,Cover in,Path,m,kg per m3,g per cm2,Probe,Incident MeV,CSDA range g per cm2,Residual MeV if uncollided,Primary fraction,Interaction opportunity',slabrows)
    save('Sightlines','World,Cover in,Position,X,Y,Z,Clear projected sky pct,Median g per cm2,P10 g per cm2,200 MeV primary fraction,1000 MeV primary fraction',rays)
    save('Proton-convergence','Steps,Incident MeV,Range g per cm2',converge)
    save('Ray-convergence','Cover in,Position,Angle bins,Rays,Clear sky pct,1000 MeV primary fraction',events)
