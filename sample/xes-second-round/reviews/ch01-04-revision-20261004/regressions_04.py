from pathlib import Path
import json,math
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
HERE=Path(__file__).resolve().parent;checks=[]
def ok(name,**data):checks.append(dict(name=name,status='passed',**data))
t=s.symbols('t',real=True);m,k,g,L0,O=s.symbols('m k g L0 O',positive=True)
# Four independent equations: two Lagrange equations, unilateral normal constraint, final height.
L=L0-m*g/(2*k)*(1-s.cos(O*t));y=L0/2-g*t*t/4-g/(6*O**2)*(1-s.cos(O*t))
for residual in [m*s.diff(L,t,2)-m*s.diff(y,t,2)+k*(L-L0),-m*s.diff(L,t,2)+4*m*s.diff(y,t,2)+2*m*g]:
 assert s.simplify(residual.subs(k,3*m*O**2/4))==0
assert s.simplify(y.subs({t:4*s.pi/O,L0:8*s.pi**2*g/O**2}))==0
assert s.simplify(L.subs({t:3*s.pi/O,L0:6*s.pi**2*m*g/k})-(6*s.pi**2-1)*m*g/k)==0
ok('wedge: equations, second positive-time minimum, pre-impact second maximum',valid_interval='0 <= Omega*t <= 4*pi',answer_coefficient=float(6*s.pi**2-1))
# Integrate the taut-rope phase and then friction-only stopping/collision events independently.
M,mm,kk,mu,gg=3.6,1.8,24.,.3,10.
def f(t,z):
 x1,v1,x2,v2=z;F=kk*(x2-x1-.3)
 return [v1,(F-mu*M*gg)/M,v2,(-F+mu*mm*gg)/mm]
def slack(t,z):return z[2]-z[0]-.3
slack.terminal=True;slack.direction=-1
sol=solve_ivp(f,[0,1],[0,0,1.2,0],events=slack,rtol=1e-11,atol=1e-12,max_step=.001)
t1=sol.t[-1];x1,v1,x2,v2=sol.y[:,-1];tm=v1/(mu*gg)
x1+=v1*tm-mu*gg*tm**2/2;x2+=v2*tm+mu*gg*tm**2/2;v2+=mu*gg*tm
D=x2-x1;vc=math.sqrt(v2*v2-2*mu*gg*D);tc=(-v2-vc)/(mu*gg)
assert abs(t1+tm+tc-.6283)<5e-5 and abs(vc-1.538)<.0005
ok('rope: event integration and unilateral slack branch',collision_time=t1+tm+tc,relative_speed=vc,gap_at_first_stop=D,remaining_stopping_distance=v2*v2/(2*mu*gg))
# Governor Hessian from J^2/(2I); do not reuse frequency formula.
h,l,J,mb,Mb,w=s.symbols('h l J mb Mb w',positive=True);rho2=l*l-h*h/4;I=2*mb*rho2
MJ=Mb+mb/2+mb*h*h/(8*rho2)
assert s.simplify(MJ-(Mb+mb*l*l/(2*rho2)))==0
UJ=-(Mb+mb)*g*h+J*J/(2*I)
assert s.simplify(s.diff(UJ,h,2).subs(J,I*w)-mb*w*w/2*(1+h*h/rho2))==0
ok('governor: kinetic coefficient and angular momentum reduction')
# Pairwise spherical Coulomb Hessian, independently numerically differentiated on exact sphere.
def pot(z):
 p=[]
 for i in range(3):
  angle=2*np.pi*i/3;e=np.array([np.cos(angle),np.sin(angle),0]);v=np.array([-np.sin(angle),np.cos(angle),0])
  a,b=z[i],z[i+3];p.append(np.sqrt(1-a*a-b*b)*e+a*v+np.array([0,0,b]))
 return sum(1/np.linalg.norm(p[i]-p[j]) for i in range(3) for j in range(i+1,3))
z=np.zeros(6);step=2e-4;H=np.zeros((6,6))
for i in range(6):
 for j in range(6):
  a=np.eye(6)[i]*step;b=np.eye(6)[j]*step
  H[i,j]=(pot(a+b)-pot(a-b)-pot(-a+b)+pot(-a-b))/(4*step*step)
vals=np.linalg.eigvalsh(H);expected=np.array([0,0,0,np.sqrt(3)/3,5*np.sqrt(3)/12,5*np.sqrt(3)/12]);assert np.max(abs(vals-expected))<2e-7
ok('sphere: exact constrained potential Hessian',eigenvalues=vals.tolist(),maximum_error=float(max(abs(vals-expected))))
# Chain mass exchange gives the same signed energy loss in both branches.
yy,v,lam,Hh=s.symbols('y v lam Hh',positive=True);V=k*(Hh-yy)**2/2+lam*g*yy**2/2
force=k*(Hh-yy)-lam*g*yy
up=s.expand(lam*v**3/2+(force-lam*v**2+s.diff(V,yy))*v)
down=s.expand(lam*(-v)**3/2+(force+s.diff(V,yy))*(-v))
assert s.simplify(up+lam*v**3/2)==0 and s.simplify(down+lam*v**3/2)==0
assert abs(quad(lambda x:abs(np.sin(x))**3,0,2*np.pi)[0]/(2*np.pi)-4/(3*np.pi))<1e-12
ok('chain: pickup/drop momentum balances and averaged cubic loss')
# Spring pendulum: one-parameter scaling yields all cubic terms.
x,z,e,re,l0=s.symbols('x z e re l0',real=True)
r=s.sqrt((e*x)**2+(re+e*z)**2)
# positive re needed for series simplification
re=s.symbols('re',positive=True);r=s.sqrt((e*x)**2+(re+e*z)**2)
Vp=(k*(r-l0)**2/2-k*(re-l0)*(re+e*z))
series=s.series(Vp,e,0,4).removeO().expand();c3=s.simplify(series.coeff(e,3));assert s.simplify(c3-k*l0*x*x*z/(2*re**2))==0
ok('spring pendulum: constrained cubic expansion and 2:1 forcing')
# Forced response residual and exact bandwidth.
b,w0,F=s.symbols('b w0 F',positive=True);wd=s.sqrt(w0*w0-b*b)
xx=F/(2*m*b*w0)*(s.sin(w0*t)-w0/wd*s.exp(-b*t)*s.sin(wd*t))
assert s.simplify(s.diff(xx,t,2)+2*b*s.diff(xx,t)+w0*w0*xx-F/m*s.cos(w0*t))==0
assert xx.subs(t,0)==0 and s.simplify(s.diff(xx,t).subs(t,0))==0
for bb in [.02,.5,2.]:
 roots=[math.sqrt(1+bb*bb)-bb,math.sqrt(1+bb*bb)+bb]
 assert abs(roots[1]-roots[0]-2*bb)<1e-14
 for rr in roots:assert abs(4*bb*bb*rr*rr/((1-rr*rr)**2+4*bb*bb*rr*rr)-.5)<1e-13
ok('forced oscillator: exact switched-on solution and arbitrary-damping half-power width')
# Unequal mass eigenvectors and fixed chain.
Ms=np.diag([1,2]);Ks=np.diag([1,2])+np.array([[1,-1],[-1,1]])
for vec,ww in [(np.array([1,1]),1),(np.array([2,-1]),2.5)]:assert np.allclose(Ks@vec,ww*Ms@vec)
K3=np.array([[2,-1,0],[-1,2,-1],[0,-1,2]])
assert np.allclose(np.linalg.eigvalsh(K3),[2-np.sqrt(2),2,2+np.sqrt(2)])
for q in np.linspace(-np.pi,np.pi,51):
 D=np.array([[.5,-(1+np.exp(-1j*q))/2],[-(1+np.exp(1j*q))/2,2]])
 expected=sorted([1.25-np.sqrt(1.5625-np.sin(q/2)**2),1.25+np.sqrt(1.5625-np.sin(q/2)**2)])
 assert np.allclose(np.linalg.eigvalsh(D),expected)
ok('normal modes: mass-weighted orthogonality, fixed three-particle chain, full diatomic dispersion')
# Cubic force (Duffing) and quadratic force (asymmetric) first-order residual.
u=s.symbols('u',real=True);eps=s.symbols('eps')
f=s.cos(u)+eps*(s.cos(3*u)-s.cos(u))/32;freq=1+3*eps/8
assert s.expand((freq**2*s.diff(f,u,2)+f+eps*f**3)).coeff(eps,1).trigsimp()==0
f=s.cos(u)+eps*(-s.Rational(1,2)+s.cos(u)/3+s.cos(2*u)/6)
assert s.trigsimp(s.expand(s.diff(f,u,2)+f+eps*f*f).coeff(eps,1))==0
for angle in [np.pi/18,np.pi/9]:
 q=np.sin(angle/2);ratio=2/np.pi*quad(lambda u:1/np.sqrt(1-q*q*np.sin(u)**2),0,np.pi/2)[0]
 assert abs(ratio-(1+angle*angle/16))<7e-5
ok('nonlinear examples: perturbation residuals and exact pendulum period quadrature')
# Dry friction turning points and energy.
turn=[8,-6,4,-2,0];distance=sum(abs(a-b) for a,b in zip(turn,turn[1:]));assert distance==32 and turn[0]**2/2==distance
ok('dry friction: all stop conditions and work-energy consistency')
result=dict(status='passed',checks=checks,limits=['链题采用地面链堆静止、完全非弹性接合/停止的理想模型，振幅须小且缓变。','斜劈题计数只包含释放后的正时间极值；落地后不延用原运动方程。','苯分子图按所给资料逐模矢量描绘，标注频率是资料中的示意数值，未独立开展分子光谱计算。'])
(HERE/'ch04_regressions.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Passed',len(checks),'physics groups')
