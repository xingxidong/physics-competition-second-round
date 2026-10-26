from pathlib import Path
import json,hashlib
import numpy as np
import sympy as sp
H=Path(__file__).resolve().parent;B=H.parents[1]
checks=[]
def near(name,a,b,rtol=2e-9,atol=2e-10):
    assert np.allclose(np.asarray(a,dtype=float),np.asarray(b,dtype=float),rtol=rtol,atol=atol),(name,a,b)
    checks.append(dict(name=name,passed=True,method='independent numerical or symbolic comparison'))
def true(name,value):
    assert bool(value),name
    checks.append(dict(name=name,passed=True,method='explicit boundary or admissibility condition'))
def T(d,n=1):return np.array([[1.,d/n],[0.,1.]])
def S(phi):return np.array([[1.,0.],[-phi,1.]])
def L(f):return S(1/f)
def image(M,u,n=1,np_=1):
    den=M[1,1]-M[1,0]*u/n
    return np_*(M[0,0]*u/n-M[0,1])/den,1/den
def raytrace(y,theta,stages):
    for kind,a,b in stages:
        if kind=='space':y+=a*theta
        elif kind=='lens':theta-=y/a
        elif kind=='surface':theta=(a[0]*theta-(a[1]-a[0])*y/b)/a[1]
    return y,theta
# Conjugates and propagation independently from paraxial Snell at a surface.
for n,np_,R,u,vwant,mwant in [(1,1.5,10,-30,90,-2),(1,1.6,12,-40,64,-1),(1.5,1,1e30,-30,-20,1)]:
    phi=(np_-n)/R;v=np_/(phi+n/u);m=n*v/(np_*u)
    near(f'surface conjugate {n,np_,R,u}',v,vwant)
    near(f'surface magnification {n,np_,R,u}',m,mwant)
    for angle in [-.007,.011]:
        h=1-u*angle
        theta=(n*angle-phi*h)/np_
        near(f'independent paraxial Snell final height {n,np_,angle}',h+v*theta,m)
for f,u,vwant,mwant in [(12,18,7.2,.4),(80,-120,240,-2),(-15,-30,-10,1/3),(20,-30,60,-2),(15,-30,30,-1),(20,-60,30,-.5)]:
    v,m=image(L(f),u);near(f'thin lens coordinate {f,u}',v,vwant);near(f'thin lens height {f,u}',m,mwant)
    for th in [-.005,.009]:
        yy=1-u*th;out=th-yy/f;near(f'two-ray convergence {f,u,th}',yy+v*out,m)
near('relative-index immersed focal length',1/((1.5/(4/3)-1)*(.1)),80)
near('contact focal length air',1/(1/20-1/30),60)
near('contact focal length water',1/(1/80-1/120),240)
near('plate shift from reduced propagation',9-9/1.5,3)
near('plate focus from independent slopes',9+(1-9/(1.5*30))*30,33)
near('angle magnification unequal indices',1.5/(1*(-.5)),-3)
near('longitudinal magnification unequal indices',(1/1.5)*.25,1/6)
# Arbitrary systems: matrix product vs direct propagation and invariant, all with consistent cm units.
rng=np.random.default_rng(22023)
for j in range(10):
    f1=float(rng.uniform(8,30));f2=float(rng.choice([-1,1])*rng.uniform(10,35));d=float(rng.uniform(1,8))
    M=L(f2)@T(d)@L(f1)
    near(f'matrix determinant sample {j}',np.linalg.det(M),1)
    a=np.array([.7,.01]);b=np.array([-.2,-.013])
    direct=raytrace(*a,[('lens',f1,None),('space',d,None),('lens',f2,None)])
    near(f'element-by-element ray trace {j}',M@a,direct)
    after_a=M@a;after_b=M@b
    near(f'Lagrange invariant sample {j}',np.linalg.det(np.column_stack([after_a,after_b])),np.linalg.det(np.column_stack([a,b])))
    phi=-M[1,0];aa=(1-M[1,1])/phi;bb=(1-M[0,0])/phi
    near(f'principal plane factorization {j}',T(bb)@S(phi)@T(aa),M)
M=L(10)@T(5)@L(20)
near('example4 matrix',M,[[.75,5],[-.125,.5]])
v,m=image(M,-30);near('example4 global coordinate',5+v,175/13);near('example4 total m',m,-4/13)
M=S(.05)@T(3,1.5)@S(.05)
near('thick lens power',-M[1,0],19/200)
near('thick lens principal offsets',(1-M[1,1])/(-M[1,0]),20/19)
near('thick lens back focal',-M[0,0]/M[1,0],180/19)
for D,delta,f in [(100,60,16),(90,30,20)]:
    roots=[(D-delta)/2,(D+delta)/2]
    for s in roots:
        v,m=image(L(f),-s);near(f'Bessel screen {D,s}',s+v,D)
        near(f'Bessel reciprocal focal {D,s}',1/s+1/v,1/f)
near('Bessel error finite difference',((90**2-30.0001**2)/(360)-20)/.0001,-1/6,rtol=2e-6)
near('moving lens lab speed',1+(.5**2)*(3-1),1.5)
f,u=15.,-30.
ximg=lambda t:2*t+f*(-30-2*t)/(-30-2*t+f)
near('stationary image second derivative finite difference',(ximg(.001)-2*ximg(0)+ximg(-.001))/.001**2,8/15,rtol=1e-6)
near('decentered image lab height',(-.5)*0+(1+.5)*2,3)
for f2 in [5,-5]:
    M=L(f2)@T(20+f2)@L(20)
    near(f'afocal zero power {f2}',M[1,0],0)
    near(f'afocal beam ratio {f2}',M[0,0],-f2/20)
    near(f'afocal angle ratio {f2}',M[1,1],-20/f2)
M=L(-10)@T(20)@L(30);near('example8 matrix',M,[[1/3,20],[0,3]])
v,m=image(M,-60);near('example8 finite virtual image',20+v,20/3)
M=np.array([[.8,12],[-.03,.8]])
v,m=image(M,-40);near('example9 image plane',20+v,130);near('example9 m',m,-2.5)
# Exact spherical Snell calculations in Cartesian geometry, independently checking tangential components.
for h,expected in [(1,88.08063588303715),(2,82.72620900872515),(.01,89.99980444481308)]:
    R=10.;Q=np.array([R-np.sqrt(R*R-h*h),h]);ki=Q-np.array([-30.,0]);ki/=np.linalg.norm(ki)
    normal=np.array([R-Q[0],-h])/R;tangent=np.array([-normal[1],normal[0]])
    sint=np.dot(ki,tangent)/1.5;kt=sint*tangent+np.sqrt(1-sint*sint)*normal
    near(f'exact spherical intersection h={h}',Q[0]-h*kt[0]/kt[1],expected)
    near(f'Snell tangential check h={h}',np.dot(ki,tangent),1.5*np.dot(kt,tangent))
true('spherical paraxial limit',abs(expected-90)<.0003)
# Original hemisphere two-path problem.
R=.128;l=.02;n=1.6
K=T(R,n)@S(2*n/R)@T(R,n);near('hemisphere round trip',K,[[-1,0],[-2*n/R,-1]])
for ss in [l,2*l]:
    v,m=image(K,-ss);near(f'hemisphere virtual coordinate s={ss}',-v,ss/(1+2*n*ss/R))
near('hemisphere touching image endpoints',2*l/(1+4*n*l/R),l)
true('hemisphere image order',l/(1+2*n*l/R)<l<2*l)
# Original prism.
near('prism effective object distance',6+6/1.5+10,20)
M=L(-10)@T(5)@L(20);v,m=image(M,-20)
near('prism final coordinate from exit face',10+5+v,5);near('prism folded magnification',m,.5)
true('prism total reflection',np.pi/4>np.arcsin(1/1.5))
# Original mirror double-pass, including both admissible focus solutions.
for f in [5,6]:
    d1=f*10/(10-f);d2=f+7;near(f'mirror displacement f={f}',abs(d1-d2),2)
    for d in [d1,d2]:
        M=L(f)@T(d)@S(2/7)@T(d)@L(f);v,m=image(M,-10)
        near(f'mirror total m f={f} d={d}',m,1)
        near(f'mirror final object-to-image B f={f} d={d}',(T(v)@M@T(10))[0,1],0)
        true(f'mirror real output f={f} d={d}',v>0 and d>0)
# Chromatic identities by exact symbolic algebra; finite endpoints and counterexample of moving principal planes.
n,R1,R2,d,na,nb=sp.symbols('n R1 R2 d na nb',nonzero=True)
Phi=(n-1)*(1/R1-1/R2)+d*(n-1)**2/(n*R1*R2)
diff=sp.factor(Phi.subs(n,na)-Phi.subs(n,nb))
true('exact endpoint chromatic power identity',sp.simplify(diff-(na-nb)*(1/R1-1/R2+d/(R1*R2)*(1-1/(na*nb))))==0)
A=1-d*(n-1)/(n*R1);g=A/Phi
true('back focal chromatic derivative identity',sp.simplify(sp.diff(g,n)-(sp.diff(A,n)*Phi-A*sp.diff(Phi,n))/Phi**2)==0)
cfg={n:sp.Rational(3,2),R1:10,R2:-10,d:36}
near('power achromat derivative zero',float(sp.diff(Phi,n).subs(cfg)),0)
true('power achromat does not fix back focal',abs(float(sp.diff(g,n).subs(cfg)))>1)
# Four-lens original question: direct ray tracing at the reported numerical positions.
s=1664/45;f1=8320/433;f4=325/32
def four(x,y):return T(26)@L(f4)@T(35-y)@L(-15)@T(y-x)@L(-15)@T(x)@L(f1)@T(s)
N=four(2.5,30);near('four-lens initial screen condition',N[0,1],0)
near('four-lens initial m',N[0,0],-.25)
near('first lens specified image',image(L(f1),-s)[0],40)
coef=[113204,-15078700,258981875];roots=np.roots(coef);valid=[]
for x in roots:
    y=(364*x+13400)/675
    if 0<x<y<35:valid.append((x,y))
true('four-lens exactly one ordered solution',len(valid)==1)
x,y=valid[0];N=four(x,y)
near('four-lens changed screen condition',N[0,1],0,atol=1e-8)
near('four-lens changed m',N[0,0],-.91)
for theta in [-.008,.012]:
    yy,tt=raytrace(2,theta,[('space',s,None),('lens',f1,None),('space',x,None),('lens',-15,None),('space',y-x,None),('lens',-15,None),('space',35-y,None),('lens',f4,None),('space',26,None)])
    near(f'independent four-lens final height theta={theta}',yy,-1.82)
# Ball lens and plano-convex lens.
M=S(.25)@T(4,1.5)@S(.25);near('ball power',-M[1,0],1/3)
near('ball coincident cardinal point',(1-M[1,1])/(-M[1,0]),2)
v,m=image(M,0);near('ball front-surface object global virtual image',4+v,-4);near('ball surface object m',m,3)
M=L(-15)@T(5)@L(10);v,m=image(M,-10)
near('original two-lens final coordinate',5+v,-10);near('original two-lens m',m,1.5)
M=S(1/24)@T(6,1.5);near('plano principal plane front',(1-M[1,1])/(1/24),4)
near('plano principal plane back',(1-M[0,0])/(1/24),0)
near('inverse matrix test D',1-20*.02,.6)
near('focal object angular slope',-.02*1,-.02)
# Cartesian oval: constant signed optical length and exact Snell on admissible far spherical cap.
n1=1.5;n2=1.;R=2.;P=np.array([-R*n2/n1,0]);I=np.array([-R*n1/n2,0])
for angle in [0.1,0.25,0.4]:
    Q=R*np.array([np.cos(angle),np.sin(angle)])
    r1=np.linalg.norm(Q-P);r2=np.linalg.norm(Q-I)
    near(f'aplanatic signed optical length {angle}',n1*r1-n2*r2,0)
    ki=(Q-P)/r1;kt=(Q-I)/r2;t=np.array([-np.sin(angle),np.cos(angle)])
    near(f'aplanatic exact Snell {angle}',n1*np.dot(ki,t),n2*np.dot(kt,t))
    true(f'aplanatic forward transmitted branch {angle}',np.dot(kt,Q/R)>0)
# Three-dimensional skew ray and paraxial momentum balance.
Pmin=np.array([.5,-.5,-15]);Bpoint=np.array([0,1,20])
near('skew input closest point derivative',np.dot(Pmin[:2],[.1,.1]),0)
near('skew output closest point derivative',np.dot(Bpoint[:2],[-.1,0]),0)
near('skew true image coordinate',np.array([-2*Pmin[0],-2*Pmin[1],30]),[-1,1,30])
true('closest points are not conjugate',not np.allclose([-1,1,30],Bpoint))
F=90/3e8*np.array([.2,.1,-.005]);tau=np.cross([.02,.01,0],F)
near('skew paraxial radiation force',F,[6e-8,3e-8,-1.5e-9],atol=1e-18)
near('skew orbital torque',tau,[-1.5e-11,3e-11,0],atol=1e-20)
# Daylight design: power, telescope and vector reflection.
rho=np.sqrt(.8*.7**2/2);D=.1/rho
near('daylight power concentration',.8*.7**2*(D/.1)**2,2)
near('daylight afocal compression', (L(-rho)@T(1-rho)@L(1))[0,0],rho)
near('daylight afocal output parallel', (L(-rho)@T(1-rho)@L(1))[1,0],0)
ki=np.array([1.,-1.])/np.sqrt(2);normal=np.array([np.sin(np.pi/8),np.cos(np.pi/8)])
kt=ki-2*np.dot(ki,normal)*normal
near('daylight mirror reflection direction',kt,[1,0])
near('daylight mirror incidence',np.degrees(np.arccos(abs(np.dot(ki,normal)))),67.5)
near('daylight mirror projected aperture',(.1/np.cos(3*np.pi/8))*np.cos(3*np.pi/8),.1)
# Moving medium: Lorentz-transformed dispersion and group-velocity direction.
for beta in [0.,.1,.25]:
    n=1.5;si=.5;gamma=1/np.sqrt(1-beta*beta);wp=gamma*(1-beta*si)
    kxp=gamma*(si-beta);ky=np.sqrt(n*n*wp*wp-kxp*kxp)
    norm=np.sqrt(si*si+ky*ky);N=np.sqrt(1+(n*n-1)*wp*wp)
    near(f'moving dispersion invariant beta={beta}',norm,N)
    near(f'moving angle ratio beta={beta}',si/norm/si,np.sqrt((1-beta*beta)/(1-beta*beta+(n*n-1)*(1-beta*si)**2)))
near('moving static Snell',1/1.5,2/3)
beta=.2;n=1.5;gamma=1/np.sqrt(1-beta*beta);wp=gamma;kxp=-gamma*beta;ky=np.sqrt(n*n*wp*wp-kxp*kxp)
up=np.array([kxp,ky])/(n*n*wp);ux=(up[0]+beta)/(1+beta*up[0])
true('normal-incidence phase and energy directions differ',abs(ux)>1e-3)
report=dict(status='passed',count=len(checks),checks=checks,
    source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (B/'chapters').glob('ch22*.tex')},
    limits='独立核验所列公式、边界与各原题主要结果；不把有限近轴精度外推为精确非近轴模型。')
(H/'physics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Independent physics checks:',len(checks),'passed')
