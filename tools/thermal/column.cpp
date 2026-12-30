// Unit-area wall section, backward Euler. Resistances in m2 K/W, capacities J/m2 K.
// Eliminate the interior cells. The last equation is the nonlinear surface balance.
#include <cmath>
#include <algorithm>
extern "C" int column(int n,int cells,int repeats,double dt,double *r,double *cap,double *ti,
 double *h,double *forcing,double eps,double *q,double *skin,double *inside,double *info){
    constexpr double sb=5.670374419e-8;
    double t[64],before[64],d[64],b[64],a[64],g[64],v[64];
    if(cells>63)return -1;
    for(int j=0;j<=cells;j++)g[j]=1/r[j];
    double F=0,H=0;for(int i=0;i<n;i++){H+=h[i]/n;F+=forcing[i]/n;}
    double x=265,tot=0;for(int j=0;j<=cells;j++)tot+=r[j];
    for(int j=0;j<12;j++)x-=(eps*sb*x*x*x*x+H*x-F+(x-ti[0])/tot)/(4*eps*sb*x*x*x+H+1/tot);
    double rr=0;
    for(int j=0;j<cells;j++){
        rr+=r[j];t[j]=ti[0]+(x-ti[0])*rr/tot;a[j]=cap[j]/dt;
        d[j]=a[j]+g[j]+g[j+1]-(j?g[j]*v[j-1]:0);
        v[j]=g[j+1]/d[j];
    }
    for(int pass=1;pass<=repeats;pass++){
        for(int j=0;j<cells;j++)before[j]=t[j];
        double residual=0;
        for(int i=0;i<n;i++){
            for(int j=0;j<cells;j++)b[j]=(a[j]*t[j]+g[j]*(j?b[j-1]:ti[i]))/d[j];
            double A=h[i]+g[cells]*(1-v[cells-1]), B=forcing[i]+g[cells]*b[cells-1];
            for(int l=0;l<18;l++){
                double dx=(eps*sb*x*x*x*x+A*x-B)/(4*eps*sb*x*x*x+A);
                x-=dx;if(std::abs(dx)<1e-8)break;
            }
            skin[i]=x;double y=x,e=0;
            for(int j=cells-1;j>=0;j--){
                y=b[j]+v[j]*y;e+=a[j]*(y-t[j]);t[j]=y;
            }
            inside[i]=t[0];q[i]=g[0]*(t[0]-ti[i]);
            residual=std::max(residual,std::abs(e+q[i]+eps*sb*x*x*x*x+h[i]*x-forcing[i]));
        }
        double delta=0;for(int j=0;j<cells;j++)delta=std::max(delta,std::abs(before[j]-t[j]));
        info[0]=delta;info[1]=residual;
        if(delta<.005 || repeats==1)return pass;
    }
    return -2;
}
