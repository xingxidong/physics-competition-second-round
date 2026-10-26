from pathlib import Path
import json,hashlib,math,cmath
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq

H=Path(__file__).resolve().parent;B=H.parents[1];checks=[]
def near(name,a,b,rtol=2e-8,atol=1e-10):
    assert np.allclose(a,b,rtol=rtol,atol=atol),(name,a,b)
    checks.append(dict(name=name,method='independent equations, quadrature or ODE',passed=True))
def eq(name,a):
    v=s.simplify(a);assert v==0,(name,v)
    checks.append(dict(name=name,method='symbolic algebra and differentiation',passed=True))
def condition(name,v):
    assert v,name;checks.append(dict(name=name,method='boundary or existence check',passed=True))

# Boundary-condition linear systems, rather than substituting the printed coefficients.
def boundary(n1,n2,i,pol):
    ci=math.cos(i);st=n1*math.sin(i)/n2;ct=cmath.sqrt(1-st*st+0j)
    if pol=='s':mat=np.array([[1,-1],[-n1*ci,-n2*ct]],complex);rhs=np.array([-1,-n1*ci])
    else:mat=np.array([[-ci,-ct],[n1,-n2]],complex);rhs=np.array([-ci,-n1])
    r,t=np.linalg.solve(mat,rhs);return r,t,ct
rs,rp=[],[]
for n1,n2 in [(1,1.5),(1.2,1.8),(1.5,1)]:
    for pol in ['s','p']:
        vals=[]
        for ideg in [0,20,30,45,60,80]:
            i=math.radians(ideg);r,t,ct=boundary(n1,n2,i,pol)
            vals.append(abs(r)**2+n2*ct.real/(n1*math.cos(i))*abs(t)**2)
        near(f'Fresnel power conservation n1={n1} n2={n2} {pol}',vals,np.ones(6))
i=math.pi/4
near('example2 direct s boundary solve',boundary(1,1.5,i,'s')[0],-.30333704529042343)
near('example2 direct p boundary solve',boundary(1,1.5,i,'p')[0],.09201336304552447)
near('practice2 normal incidence coefficients',[boundary(1.2,1.8,0,p)[0] for p in ['s','p']],[-.2,.2])
condition('example3 first layer propagates and last layer evanescent',1<1.5/math.sqrt(2)<4/3)
near('critical reverse glass water',math.sin(math.asin(8/9)),(4/3)/1.5)
for n1,n2 in [(1,1.5),(1.5,1),(1,1.6)]:
    i=math.atan(n2/n1)
    near(f'Brewster zero from linear boundary system {n1}/{n2}',boundary(n1,n2,i,'p')[0],0)

x=s.symbols('x',real=True);L=s.sqrt(x*x+9)+s.Rational(3,2)*s.sqrt((5-x)**2+16)
root=brentq(s.lambdify(x,s.diff(L,x),'numpy'),0,5)
near('example1 crossing numerical root',root,2.9058005737881807)
near('example1 optical length',float(L.subs(x,root)),10.949136943530416)
condition('example1 convexity on and beyond footpoints',all(float(s.diff(L,x,2).subs(x,z))>0 for z in np.linspace(-10,15,51)))

A,D,n=s.symbols('A D n',positive=True)
ninv=s.sin((A+D)/2)/s.sin(A/2)
eq('prism error derivative delta',s.diff(ninv,D)/ninv-s.cot((A+D)/2)/2)
eq('prism error derivative apex',s.diff(ninv,A)/ninv-(s.cot((A+D)/2)-s.cot(A/2))/2)
near('minimum deviation numeric',2*math.degrees(math.asin(.75))-60,37.18075578145829)
aa=math.radians(40);nn=1.6;dndlam=-.04
der=2*math.sin(aa/2)/math.sqrt(1-nn*nn*math.sin(aa/2)**2)*dndlam
f=lambda z:2*math.asin((nn+dndlam*z)*math.sin(aa/2))-aa
near('minimum deviation dispersion derivative',(f(1e-5)-f(-1e-5))/2e-5,der,rtol=2e-7)

# Exact stratified rays checked through the original unit-tangent equation.
def ray_rhs(nfun,grad):
    def rhs(ss,Y):
        r=Y[:2];t=Y[2:4];nv=nfun(r);gg=np.array(grad(r))
        return np.r_[t,(gg-t*np.dot(t,gg))/nv,nv]
    return rhs
a=.7;n0=1.3
nf=lambda r:n0*math.sqrt(1+a*r[1])
gr=lambda r:[0,n0*a/(2*math.sqrt(1+a*r[1]))]
def hitx(X,direction=1):
    def event(t,Y):return Y[0]-X
    event.terminal=True;event.direction=direction;return event
sol=solve_ivp(ray_rhs(nf,gr),(0,20),[0,0,1,0,0],events=hitx(2),rtol=1e-11,atol=1e-12)
near('example5 ray equation trajectory',sol.y[1,-1],a)
near('example5 ray equation action',sol.y[4,-1],n0*(2+a*a*8/12))
condition('example5 ray stayed in prescribed region',sol.y[1].min()>-1e-10)
for b in [.1,.5,.8]:
    g=.8;n0=1.4;p=n0*math.sqrt(1-g*g*b*b)
    nf=lambda r:n0*math.sqrt(1-g*g*r[1]**2)
    gr=lambda r:[0,-n0*g*g*r[1]/math.sqrt(1-g*g*r[1]**2)]
    xf=math.pi*p/(2*n0*g)
    sol=solve_ivp(ray_rhs(nf,gr),(0,20),[0,b,1,0,0],events=hitx(xf),rtol=1e-11,atol=1e-12)
    near(f'example6 exact first-axis crossing b={b}',sol.y[1,-1],0,atol=1e-8)

# Artmann derivative is evaluated from a boundary-condition solve in k_parallel.
k1=2*math.pi*1.5/.633;kx=k1*math.sin(math.pi/3)
for pol,expect in [('s',.42089921273801667),('p',.2927994523394899)]:
    h=1e-5
    phases=[cmath.phase(boundary(1.5,1,math.asin((kx+sgn*h)/k1),pol)[0]) for sgn in [-1,1]]
    near(f'GH {pol} derivative of solved complex reflection',-(phases[1]-phases[0])/(2*h),expect,rtol=2e-7)

for ll in [2.,4.]:
    eps=.0005;g=1.;n0=1.2
    for mode in [1,2]:
        val=quad(lambda x:n0*math.sqrt(1-g*g*eps*eps*math.sin(mode*math.pi*x/ll)**2)*math.sqrt(1+(eps*mode*math.pi/ll*math.cos(mode*math.pi*x/ll))**2),0,ll,epsabs=1e-12)[0]
        near(f'Fermat second variation L={ll} mode={mode}',(val-n0*ll)/eps**2,n0*ll/4*((mode*math.pi/ll)**2-g*g),rtol=3e-6,atol=1e-8)

# Kepler analogy: integrate the original auxiliary equation including action.
def kepler(t,Y):
    r=Y[:2];pp=Y[2:4];rad=np.linalg.norm(r)
    return np.r_[pp,-r/rad**3,2/rad-1]
e=.4;r0=1-e;p0=math.sqrt(2/r0-1)
sol=solve_ivp(kepler,(0,2*math.pi),[r0,0,0,p0,0],rtol=1e-11,atol=1e-12)
near('Kepler complete orbit position momentum',sol.y[:4,-1],[r0,0,0,p0],rtol=2e-8,atol=2e-8)
near('Kepler full-cycle action',sol.y[4,-1],2*math.pi)
near('Kepler conserved angular momentum',sol.y[0]*sol.y[3]-sol.y[1]*sol.y[2],np.full(sol.t.shape,r0*p0),rtol=1e-8)

rr=6e6;hh=1.7
xd=quad(lambda z:2*math.sqrt(rr)/math.sqrt(2+z*z/rr),0,math.sqrt(hh),epsabs=1e-9)[0]
near('runway direct quadrature vs acosh',xd,rr*math.acosh(1+hh/rr),rtol=2e-8)
near('practice1 phase gradient norm',np.linalg.norm([1.2,1.6]),2)
near('practice4 analyzer brightness contrast',(.25-.04)/(.25+.04),21/29)
near('practice5 evanescent dispersion',2*math.sin(math.pi/3)**2-1,.5)
near('practice6 turning height',(1.2-1.2*math.cos(math.pi/6))/.3,4-2*math.sqrt(3))
near('practice7 unfolded crossing',-3+5*(2/3),1/3)
near('practice8 circle and output Snell',[((1-13)**2+5**2),1.2/(1-1/13)*(5/13)],[169,.5])
p=brentq(lambda p:p/math.sqrt(1-p*p)+p/math.sqrt(2.25-p*p)+2*p/math.sqrt(1.44-p*p)-4,0,.999999)
near('practice9 layer endpoint closure',p,.8239236930367793)
near('practice9 crossing x2',p/math.sqrt(1-p*p)+p/math.sqrt(2.25-p*p),2.111217573096246)
for nn,expected in [(1.329,42.66337394689387),(1.343,40.64588052321756)]:
    i=math.acos(math.sqrt((nn*nn-1)/3));r=math.asin(math.sin(i)/nn)
    near(f'rainbow stationary derivative n={nn}',2-4*math.cos(i)/(nn*math.cos(r)),0)
    near(f'rainbow angular position n={nn}',math.degrees(4*r-2*i),expected)
    df=lambda u:math.pi+2*u-4*math.asin(math.sin(u)/nn)
    condition(f'rainbow local minimum n={nn}',df(i-1e-3)>df(i) and df(i+1e-3)>df(i))
R=.04
near('incoherent full transmission from finite summation',sum((1-R)**2*R**(2*j) for j in range(50)),12/13)
near('incoherent reflection independent sum',R+sum((1-R)**2*R**(2*j+1) for j in range(50)),1/13)
height=8.314462618*300/(.029*9.8)
near('atmosphere required density ratio',height/(6.4e6-height)/.0003,4.577476466336008)
rs=boundary(1,1.5,math.pi/6,'s')[0];rp=boundary(1,1.5,math.pi/6,'p')[0]
near('window analyzer ratio',abs(rs/rp)**2,2.289017098637808,rtol=2e-4)
rs=boundary(math.sqrt(3),1,math.pi/4,'s')[0];rp=boundary(math.sqrt(3),1,math.pi/4,'p')[0]
for ratio in [.5,1,2]:
    Ein=np.array([ratio,cmath.exp(1j*math.pi/6)])
    near(f'conjugate ellipse arbitrary amplitude ratio {ratio}',np.array([rs,rp])*Ein,rs*np.conj(Ein))

aa=s.symbols('a',positive=True)
eq('inverse parabola index through ray invariant',(1+4*aa*(aa*x*x))-(1+s.diff(aa*x*x,x)**2))
beta=.7;al=.3;xv=math.cos(beta)/al*math.acosh(1/math.cos(beta));yv=(1-math.cos(beta))/al
y=lambda x:(1-math.cos(beta)*math.cosh(al*(x-xv)/math.cos(beta)))/al
near('turning trajectory endpoints',[y(0),y(xv),y(2*xv)],[0,yv,0])
near('fiber aperture Snell and critical closure',1.5**2*(1-(1.48/1.5)**2),1.5**2-1.48**2)
rB=abs(boundary(1,1.5,math.atan(1.5),'s')[0])**2
near('two-surface Brewster s transmission',(1-rB)/(1+rB),72/97)
near('two-surface Brewster polarization degree',(1-72/97)/(1+72/97),25/169)
ps=math.pi/3;C=1.7;r0=.8
near('log spiral optical action quadrature',quad(lambda phi:(C/(r0*math.exp(phi/math.tan(ps))))*(r0*math.exp(phi/math.tan(ps)))/math.sin(ps),0,1.2)[0],C*1.2/math.sin(ps))

# Luneburg and fish eye, independently integrated using the unit-tangent ray equation.
for bb in [-.8,-.3,0,.6]:
    x0=-math.sqrt(1-bb*bb)
    nf=lambda r:math.sqrt(2-np.dot(r,r));gr=lambda r:-np.array(r)/math.sqrt(2-np.dot(r,r))
    sol=solve_ivp(ray_rhs(nf,gr),(0,6),[x0,bb,1,0,0],events=hitx(1),rtol=1e-10,atol=1e-11,max_step=.03)
    near(f'Luneburg ray focus b={bb}',sol.y[:2,-1],[1,0],atol=2e-8)
    near(f'Luneburg full plane-to-focus action b={bb}',sol.y[4,-1]+1+x0,1+math.pi/2,atol=2e-8)
for angle in [120,150,180,225]:
    rad=math.radians(angle);tv=np.array([math.cos(rad),math.sin(rad)])
    nf=lambda r:2/(1+np.dot(r,r));gr=lambda r:-4*np.array(r)/(1+np.dot(r,r))**2
    sol=solve_ivp(ray_rhs(nf,gr),(0,10),np.r_[1,0,tv,0],events=hitx(-1,-1),rtol=1e-10,atol=1e-11,max_step=.02)
    near(f'fish eye ray conjugate angle={angle}',sol.y[:2,-1],[-1,0],atol=2e-8)
    near(f'fish eye first-pass action angle={angle}',sol.y[4,-1],math.pi,atol=2e-8)

# Asymmetric waveguide boundary determinant, including cutoff and actual bound roots.
n1,n0,n2,d=1.5,1.45,1.,1.
AA=math.sqrt(n1*n1-n0*n0);BB=math.sqrt(n0*n0-n2*n2)
for pol,fac,expected in [('TE',1.,1.9777212551982437),('TM',n1*n1/n2**2,1.7118551175789642)]:
    lc=2*math.pi*d*AA/math.atan(fac*BB/AA)
    near(f'waveguide {pol} cutoff',lc,expected)
    k=2*math.pi/(lc*.8)
    def phase(N):
        a=math.sqrt(n1*n1-N*N);b0=math.sqrt(N*N-n0*n0);b2=math.sqrt(N*N-n2*n2)
        f0=1 if pol=='TE' else n1*n1/n0**2;f2=1 if pol=='TE' else n1*n1/n2**2
        return k*d*a-math.atan(f0*b0/a)-math.atan(f2*b2/a)
    N=brentq(phase,n0+1e-10,n1-1e-10)
    # Solve the matching determinant for the decaying exterior fields.
    h=k*math.sqrt(n1*n1-N*N);g0=k*math.sqrt(N*N-n0*n0);g2=k*math.sqrt(N*N-n2*n2)
    c0=1 if pol=='TE' else n1*n1/n0**2;c2=1 if pol=='TE' else n1*n1/n2**2
    left=c0*g0
    Eend=math.cos(h*d)+left/h*math.sin(h*d)
    Epend=-h*math.sin(h*d)+left*math.cos(h*d)
    near(f'waveguide {pol} independent derivative matching',Epend+c2*g2*Eend,0,atol=2e-9)

for th1,th2 in [(.2,.3),(.0,.0),(.7,.4)]:
    k1=np.array([0,math.sin(th1),math.cos(th1)]);k2=np.array([0,-math.sin(th2),math.cos(th2)])
    ex=np.array([1.,0,0]);e1=(ex+1j*np.cross(k1,ex))/math.sqrt(2);e2=(ex-1j*np.cross(k2,ex))/math.sqrt(2)
    near(f'noncollinear circular vector overlap {th1}/{th2}',np.dot(e1,np.conj(e2)),math.sin((th1+th2)/2)**2)
    delta=.4;ky=math.sin(th1)+math.sin(th2);ys=np.linspace(-3,3,21)
    actual=[np.linalg.norm(math.sqrt(2)*e1*cmath.exp(1j*math.sin(th1)*y)+math.sqrt(3)*e2*cmath.exp(1j*(-math.sin(th2)*y+delta)))**2 for y in ys]
    expected=5+2*math.sqrt(6)*math.sin((th1+th2)/2)**2*np.cos(ky*ys-delta)
    near(f'vector interference full field {th1}/{th2}',actual,expected)

result=dict(status='passed',count=len(checks),checks=checks,
    source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (B/'chapters').glob('ch21*.tex')},
    limits='核验针对文中明确的几何光学、透明界面与相干探测模型；不代表对所有实际光学装置的误差保证。')
(H/'physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(len(checks),'independent checks passed')
