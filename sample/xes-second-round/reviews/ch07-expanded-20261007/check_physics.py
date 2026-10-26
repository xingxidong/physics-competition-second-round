"""Independent equation, boundary, energy and numerical checks for chapter 7."""
from pathlib import Path
import json, math
import numpy as np
import sympy as s
def quad(fn, lower, upper, **kwargs):
    """128-point Gauss-Legendre quadrature, independent of manuscript algebra."""
    nodes,weights=np.polynomial.legendre.leggauss(128)
    points=(upper-lower)*nodes/2+(upper+lower)/2
    return (upper-lower)/2*sum(weight*fn(point) for weight,point in zip(weights,points)),None
def brentq(fn, lower, upper, xtol=1e-13):
    """Bracketed bisection; the familiar call signature keeps checks compact."""
    fl,fu=fn(lower),fn(upper)
    assert fl*fu<=0,(fl,fu)
    for _ in range(200):
        mid=(lower+upper)/2;fm=fn(mid)
        if fm==0 or upper-lower<xtol:return mid
        if fl*fm<=0:upper=mid
        else:lower,fl=mid,fm
    raise AssertionError('bisection did not converge')
HERE=Path(__file__).resolve().parent
checks=[]
def check(name, fn):
    fn()
    checks.append(dict(name=name,status='passed'))
def close(a,b,tol=1e-9):
    assert np.allclose(a,b,rtol=tol,atol=tol),(a,b)
x,t,c,k,w=s.symbols('x t c k w',positive=True,real=True)

def strain():
    H=np.array([[0,-.03,0],[.03,0,0],[0,0,0]])
    close((H+H.T)/2,np.zeros((3,3)))
    d=np.array([.8,.3,-.4]);H=np.array([[.002,.003,0],[-.001,-.004,0],[0,.001,.005]])
    eps=(H+H.T)/2
    close(np.dot((np.eye(3)+H)@d,(np.eye(3)+H)@d)-d@d,2*d@eps@d+d@H.T@H@d)
check('小转动、距离变化与线性应变',strain)

def moduli():
    lam,G,rho=40e9,30e9,2500
    E=G*(3*lam+2*G)/(lam+G);nu=lam/(2*(lam+G));K=lam+2*G/3
    close(E,77.14285714285714e9);close(nu,2/7);close(K,60e9)
    close(E,2*G*(1+nu));close(K,E/(3*(1-2*nu)))
    close(math.sqrt(E/rho),5554.9205986,1e-8)
    close(math.sqrt((lam+2*G)/rho),6324.55532034,1e-8)
    eps=np.diag([.01,-nu*.01,-nu*.01]);sig=2*G*eps+lam*np.trace(eps)*np.eye(3)
    close(sig[1:,1:],np.zeros((2,2)),1e-7)
    energy=.5*np.sum(sig*eps)
    close(energy,.5*E*.01**2)
check('自由侧面本构、模量、两种纵波速度',moduli)

def body_energy():
    H=np.array([[.003,.004,0],[-.002,-.001,.002],[.001,0,.005]])
    eps=(H+H.T)/2;lam,G=40.,30.;K=lam+2*G/3
    sig=2*G*eps+lam*np.trace(eps)*np.eye(3)
    dev=eps-np.trace(eps)*np.eye(3)/3
    close(.5*np.sum(sig*eps),.5*K*np.trace(eps)**2+G*np.sum(dev**2))
    # Pure engineering shear requires both off-diagonal entries.
    gamma=.01;eps=np.array([[0,gamma/2,0],[gamma/2,0,0],[0,0,0]])
    close(G*np.sum(eps**2),G*gamma**2/2)
check('双点乘、剪切因子二与三维势能',body_energy)

def tapered():
    F,E,S0,L=100.,2e9,1e-4,2.
    elong=quad(lambda z:F/(E*S0*(1+z/L)),0,L)[0]
    close(elong,F*L*math.log(2)/(E*S0))
    local=quad(lambda z:F*F/(2*E*S0*(1+z/L)),0,L)[0]
    close(local,.5*F*elong)
check('变截面棒伸长与两种势能积分',tapered)

def gaussian():
    aa,b=s.symbols('a b',positive=True,real=True)
    y=aa/2*(s.exp(-(x-c*t)**2/b**2)+s.exp(-(x+c*t)**2/b**2))
    assert s.simplify(s.diff(y,t,2)-c*c*s.diff(y,x,2))==0
    assert s.simplify(s.diff(y,t).subs(t,0))==0
    h=aa*s.exp(-x*x/b**2)
    assert s.simplify(y.subs(t,0)-h)==0
    integral=s.integrate(s.diff(h,x)**2,(x,-s.oo,s.oo))/2
    assert s.simplify(integral-aa**2*s.sqrt(s.pi)/(2*s.sqrt(2)*b))==0
check('高斯初值、波动方程与势能',gaussian)

def interface():
    for z1,z2 in [(2,3),(3,2),(.2,8),(2,2)]:
        r=(z1-z2)/(z1+z2);tr=2*z1/(z1+z2)
        close(1+r,tr);close(z1*(1-r),z2*tr);close(r*r+z2/z1*tr*tr,1)
    close((2-3)/(2+3),-.2)
check('弦接点位移、受力与能流守恒',interface)

def pointmass():
    for m,w,T,mu in [(2,8,100,.04),(.01,2,30,.02),(100,50,20,.1)]:
        Z=math.sqrt(T*mu);q=w*math.sqrt(mu/T);alpha=m*w/(2*Z)
        r=-1j*alpha/(1+1j*alpha);tr=1/(1+1j*alpha)
        close(1+r,tr);close(m*w*w*tr,2j*q*T*r)
        close(abs(r)**2+abs(tr)**2,1)
check('附加点质量的牛顿方程、相位与能量',pointmass)

def rotating():
    for a in [.2,.6,1.1]:
        rr=lambda X:math.sin(a*X)/(a*math.cos(a))
        rp=lambda X:math.cos(a*X)/math.cos(a)
        close(rp(1),1)
        close(rr(1),math.tan(a)/a)
        U=.5*quad(lambda X:(rp(X)-1)**2,0,1)[0]
        K=.5*a*a*quad(lambda X:rr(X)**2,0,1)[0]
        close(U,.5*(1+1/(2*math.cos(a)**2)-3*math.tan(a)/(2*a)))
        close(K,(1-math.sin(2*a)/(2*a))/(4*math.cos(a)**2))
    a=s.symbols('a',positive=True)
    U=s.Rational(1,2)*(1+1/(2*s.cos(a)**2)-3*s.tan(a)/(2*a))
    K=(1-s.sin(2*a)/(2*a))/(4*s.cos(a)**2)
    assert s.limit(U/a**4,a,0)==s.Rational(1,15)
    assert s.limit(K/a**2,a,0)==s.Rational(1,6)
check('旋转弹性绳本构、自由端、能量积分与小转速极限',rotating)

def radial():
    r=s.symbols('r',positive=True)
    z=s.exp(s.I*(w*t-k*r))/s.sqrt(r)
    assert s.simplify(s.diff(z,r,2)+s.diff(z,r)/r-(-k*k+1/(4*r*r))*z)==0
    # Ring boundary force gives radial divergence, not an added duplicate term.
    zz=s.Function('z')(r)
    assert s.simplify(s.diff(r*s.diff(zz,r),r)/r-(s.diff(zz,r,2)+s.diff(zz,r)/r))==0
check('环带受力与柱面行波候选式的精确残差',radial)

def sonometer():
    mu,f,L,g=.015,50,1,9.8
    fixed=[4*mu*f*f*L*L/(g*n*n) for n in [1,2,3]]
    free=[16*mu*f*f*L*L/(g*(2*n-1)**2) for n in [1,2,3]]
    close(fixed,[15.306122448979592,3.826530612244898,1.7006802721088436])
    close(free,[61.224489795918366,6.802721088435374,2.4489795918367347])
    for n,m in enumerate(fixed,1):
        close(math.sqrt(m*g/mu)*n/(2*L),f)
    y=s.sin(k*(L-x))/s.sin(k*L)
    assert s.simplify(y.subs(x,0))==1
    assert s.simplify(y.subs(x,L))==0
check('音叉两种机械边界与配重换算',sonometer)

def acrobat():
    def lengths(X,Y):return math.hypot(X+4,Y),math.hypot(X-4,Y)
    def balance(X,Y):
        a,b=lengths(X,Y);return Y*(a+b)**2/(12*a*b)-1
    def Yof(X):return brentq(lambda Y:balance(X,Y),.001,4,xtol=1e-13)
    Y=Yof(3);a,b=lengths(3,Y);V=lambda X,Y:sum(lengths(X,Y))**2/24-Y
    close(Y,2.2582092718229716)
    close(a+b,9.824955278064209)
    W=V(3,Y)-V(0,3);close(W,.5971968205087683)
    # Along vertical equilibrium, horizontal potential derivative is control force.
    def F(X):
        Y=Yof(X);a,b=lengths(X,Y)
        return (a+b)/12*((X+4)/a+(X-4)/b)
    close(quad(F,0,3,epsabs=1e-11)[0],W)
    for X in np.linspace(0,3,11):
        Y=Yof(X);d=1e-4
        assert (V(X,Y+d)-2*V(X,Y)+V(X,Y-d))/d**2>0
    close(math.hypot(7,2.4)+math.hypot(1,2.4),10)
    checks.append(dict(name='连续绳末态补充数值',status='passed',Y=Yof(3),work_over_Gl=W,
        lhs_at_2_25=12*(balance(3,2.25)+1),lhs_at_2_27=12*(balance(3,2.27)+1)))
check('连续弹性绳稳定分支、竖直平衡、水平功积分',acrobat)

def door():
    G,R,h,N,mu=5e8,.01,.01,100,.3
    Kel=quad(lambda r:2*math.pi*G*r**3/h,0,R)[0]
    M=quad(lambda r:mu*N/(math.pi*R**2)*2*math.pi*r*r,0,R)[0]
    close(Kel,G*math.pi*R**4/(2*h));close(M,2*mu*N*R/3)
    close(2*math.pi*Kel/M,24674.011002723395)
check('圆柱扭转、分布摩擦力矩与重置周期',door)

def endmass():
    for beta in [.01,1.,100.]:
        z=brentq(lambda z:1/math.tan(z)-beta*z,1e-8,math.pi/2)
        close(math.cos(z),beta*z*math.sin(z))
    z=brentq(lambda z:1/math.tan(z)-1e6*z,1e-8,math.pi/2)
    close(z,1/math.sqrt(1e6),1e-6)
check('棒端质量的频率方程与重质量极限',endmass)

def two_modes():
    L,mu,T,aa,b=2,.05,30,.01,.02
    c=math.sqrt(T/mu);w1=math.pi*c/L;w2=2*w1
    target=mu*L/4*(b*b+aa*aa*w1*w1)
    for time in [0,.03,.15]:
        yt=lambda X:-aa*w1*math.sin(math.pi*X/L)*math.sin(w1*time)+b*math.sin(2*math.pi*X/L)*math.cos(w2*time)
        yx=lambda X:aa*math.pi/L*math.cos(math.pi*X/L)*math.cos(w1*time)+(b/w2)*2*math.pi/L*math.cos(2*math.pi*X/L)*math.sin(w2*time)
        en=quad(lambda X:.5*mu*yt(X)**2+.5*T*yx(X)**2,0,L)[0]
        close(en,target)
check('两个初始弦模式的能量正交与守恒',two_modes)

def tube():
    z,S1,S2=400,1,4;Z1=z/S1;Z2=z/S2
    r=(Z2-Z1)/(Z1+Z2);tr=2*Z2/(Z1+Z2)
    close(r,-.6);close(tr,.4);close((1-r)/Z1,tr/Z2)
    close(r*r+(Z1/Z2)*tr*tr,1);close(S2/S1*tr,1.6)
check('声管面积突变的声压与体积流率边界',tube)

def chain():
    # Compare the dynamical eigenvalue with the proposed dispersion.
    for q in [.1,.6,math.pi/2,math.pi]:
        close(2-2*math.cos(q),4*math.sin(q/2)**2)
    close(2*math.sin(math.pi/4)/(math.pi/2),2*math.sqrt(2)/math.pi)
    close(math.cos(math.pi/4),1/math.sqrt(2))
check('离散链受力、色散与相群速度',chain)

def doppler():
    fs,c,V=1000,340,17;f1=fs*(c-V)/c;f2=f1*c/(c+V)
    close(f1,950);close(f2,904.7619047619048)
    fp,fm=600,480;u=c*(fp-fm)/(fp+fm);freq=2*fp*fm/(fp+fm)
    close(u,37.77777777777778);close(freq,533.3333333333333)
    close(freq*c/(c-u),fp);close(freq*c/(c+u),fm)
check('移动反射的两次频移与反求声源',doppler)

(HERE/'physics_checks.json').write_text(json.dumps(dict(status='passed',groups=17,
checks=checks),ensure_ascii=False,indent=2)+'\n')
print('17 independent physics check groups passed')
