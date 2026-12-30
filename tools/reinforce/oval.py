"""Independent geometrically nonlinear, unit-width, unbraced skin ring check with initial ovality.
No strength contribution from hoop ribs. Distributed follower pressure from signed enclosed area.
"""
from loads import *
from scipy.linalg import null_space,solve,eigh
def run(k,t,n,oval,pressure):
    R=radius(k,t)
    # use uniaxial 69 GPa, intentionally no Poisson stiffness enhancement
    E=69.e9; EA=E*t;D=E*t**3/12
    a=np.arange(n)*2*np.pi/n
    X=(np.c_[np.cos(a),np.sin(a)]*(R*(1+oval*np.cos(2*a)))[:,None]).ravel()
    J=np.roll(np.eye(n),-1,axis=0)-np.eye(n);B=np.kron(J,np.eye(2))
    Q=null_space(np.array([np.tile([1.,0.],n),np.tile([0.,1.],n),np.column_stack([-X[1::2],X[::2]]).ravel()]))
    A=np.kron((J-J.T)/2,np.array([[0.,1.],[-1.,0.]]))
    assert X@A@X>0
    edges=(B@X).reshape(n,2);L=np.linalg.norm(edges,axis=1)
    W=J.T@np.diag(D/((L+np.roll(L,-1))/2))@J
    def state(x,p):
        d=(B@x).reshape(n,2)
        h=np.linalg.norm(d,axis=1);u=d/h[:,None];v=np.c_[-u[:,1],u[:,0]]
        theta=np.arctan2(d[:,1]*edges[:,0]-d[:,0]*edges[:,1],(d*edges).sum(1))
        N=EA*(h/L-1);M=W@theta
        grad=B.T@(N[:,None]*u+(M/h)[:,None]*v).ravel()+p*(A@x)
        def op(y):return y[:,0,None]*B[::2]+y[:,1,None]*B[1::2]
        g=op(u);s=op(v)/h[:,None]
        mix=g.T@((-M/h)[:,None]*s)
        tangent=g.T@((EA/L)[:,None]*g)+s.T@((W+np.diag(N*h))@s)+mix+mix.T+p*A
        stress=np.max(abs(N/t)+6*abs(D*(J@theta)/((L+np.roll(L,-1))/2))/t**2)/1e6
        return Q.T@grad,Q.T@tangent@Q,stress
    x=X.copy();g,K0,vm=state(x,0);history=[]
    for factor in [.25,.5,.75,1.,1.15]:
        p=pressure*factor*1000
        for i in range(24):
            g,K,vm=state(x,p)
            if np.linalg.norm(g,np.inf)<.0001:break
            step=solve(K,-g,assume_a='sym');x+=Q@step
        assert i<23 and abs(g).max()<.0001
        m=eigh(K,K0,eigvals_only=True,subset_by_index=[0,0])[0]
        history.append([k,t*1000,n,oval*100,R*oval*1000,pressure,factor,p*.001,i,abs(g).max(),m,np.linalg.norm((x-X).reshape(n,2),axis=1).max()*1000,vm])
    return history
if __name__=='__main__':
    out=[]
    for k in ['Room','Lock','Hub']:
        for e in [0.,.005,.01]:
            for n in [48,96,144]:
                a=run(k,T,n,e,design(k));out+=a
                if n==144:print(k,e,'stiffness, motion, stress',np.round(a[-1][-3:],5),flush=True)
    table('P11-ovality','Part,Wall mm,Segments,Ovality pct,Initial radius deviation mm,Bound kPa,Load factor,Pressure kPa,Iterations,Residual N,Least tangent ratio,Added movement mm,Peak MPa',out)
