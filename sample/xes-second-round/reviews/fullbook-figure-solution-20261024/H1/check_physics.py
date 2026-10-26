from pathlib import Path
import json,hashlib
import numpy as np
import sympy as S
from scipy.integrate import quad,solve_ivp
from scipy.linalg import eigh,expm
R=Path(__file__).resolve().parent;B=R.parents[2];checks=[]
def ok(n,b):checks.append(dict(name=n,passed=bool(b)))
def near(n,a,b,tol=1e-8):ok(n,np.allclose(np.asarray(a,dtype=float),np.asarray(b,dtype=float),rtol=tol,atol=tol))
def zero(n,a):ok(n,S.simplify(a)==0)
# Independent rank of the twelve rigid constraints.
xs=S.symbols('x0:18');V=[S.Matrix(xs[i:i+3])for i in range(0,18,3)]
u=(V[0]-V[1])/2;v=(V[2]-V[3])/2;w=(V[4]-V[5])/2
F=list(V[0]+V[1]-V[2]-V[3])+list(V[0]+V[1]-V[4]-V[5])+[u.dot(u)-4,v.dot(v)-9,w.dot(w)-16,u.dot(v),v.dot(w),w.dot(u)]
pt=dict(zip(xs,[2,0,0,-2,0,0,0,3,0,0,-3,0,0,0,4,0,0,-4]))
ok('constraint Jacobian rank',S.Matrix(F).jacobian(xs).subs(pt).rank()==12)
near('constraint values',S.Matrix(F).subs(pt),np.zeros((12,1)))
t=S.symbols('t',positive=True);th=S.Function('th')(t);ph=S.Function('ph')(t)
m,c=S.symbols('m c',positive=True)
T=m*(c*c+c*c*t*t*(S.diff(th,t)**2+S.sin(th)**2*S.diff(ph,t)**2))/2
EL=lambda L,q:S.diff(S.diff(L,S.diff(q,t)),t)-S.diff(L,q)
zero('sphere theta force projection',EL(T,th)-m*c*c*(t*t*S.diff(th,t,2)+2*t*S.diff(th,t)-t*t*S.sin(th)*S.cos(th)*S.diff(ph,t)**2))
zero('sphere phi cyclic',EL(T,ph)-S.diff(m*c*c*t*t*S.sin(th)**2*S.diff(ph,t),t))
# Solve original oscillator, rather than evaluate a restatement of its analytic solution.
for gam in [.2,.1,.03,.01]:
 om=1.4;sol=solve_ivp(lambda tt,y:[y[1],-2*gam*y[1]-om*om*y[0]],[0,1/gam],[.8,.3],rtol=1e-10,atol=1e-11,dense_output=True)
 tt=np.linspace(0,1/gam,301);q,qd=sol.sol(tt);Q=np.exp(gam*tt)*q;Qd=np.exp(gam*tt)*(qd+gam*q)
 inv=(Qd**2+(om*om-gam*gam)*Q**2)/2
 near('oscillator conserved integral '+str(gam),inv,np.full_like(inv,inv[0]),2e-7)
 H=(Qd-gam*Q)**2/2+om*om*Q**2/2
 ok('oscillator uniform energy bound '+str(gam),np.max(np.abs(H-inv))<3*gam)
M0,mm,r,l,d=S.symbols('M m R ell delta',positive=True)
In=(M0+2*mm)*r*r+2*mm*l*l+4*mm*r*l*S.cos(d);D=2*mm*(l*l+r*l*S.cos(d));C=2*mm*l*l
zero('unwound mass metric determinant',C*In-D**2-2*mm*l*l*r*r*(M0+2*mm*S.sin(d)**2))
M=np.array([[2,.3],[.3,1.2]]);K=np.array([[4,-1],[-1,2]])
ev,A=eigh(K,M);near('normal coordinates inertia',A.T@M@A,np.eye(2));near('normal coordinates stiffness',A.T@K@A,np.diag(ev))
om,Om=S.symbols('omega Omega',real=True);ws=S.sqrt(om*om+Om*Om/4)
z=S.exp(S.I*Om*t/2)*S.cos(ws*t)
zero('Foucault ODE',S.diff(z,t,2)-S.I*Om*S.diff(z,t)+om*om*z)
def cross(a):
 x,y,z=a;return np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
n=np.array([1,2,3.]);n/=np.linalg.norm(n);N=cross(n)
for ang in [.2,1.2,2.7]:
 rot=expm(ang*N);near('Rodrigues independent exponent '+str(ang),rot,np.eye(3)+np.sin(ang)*N+(1-np.cos(ang))*N@N)
 near('rotation metric '+str(ang),rot.T@rot,np.eye(3))
 near('axial rotation '+str(ang),rot@cross([.4,-.3,.8])@rot.T,cross(rot@np.array([.4,-.3,.8])))
O=np.diag([-1,1,1]);near('reflection axial determinant',O@cross([0,0,1])@O.T,cross([0,0,-1]))
h=S.sqrt(3)/2;y=S.symbols('y',nonnegative=True);x=S.symbols('x',real=True);mass=S.integrate(y/h,(y,0,h))
Iy=S.integrate(y*y*y/h,(y,0,h))/mass
Ix=S.integrate(S.integrate(x*x,(x,-y/(2*h),y/(2*h))),(y,0,h))/mass
zero('triangle median second moment',Iy-S.Rational(3,8));zero('triangle transverse second moment',Ix-S.Rational(1,24))
a,j,s,k=S.symbols('a j s k',real=True);It=S.symbols('It',positive=True)
U=(j-s*S.cos(a))**2/(2*It*S.sin(a)**2)+k*S.cos(a)
zero('top curvature from effective potential',S.diff(U,a,2).subs(j,It*Om*S.sin(a)**2+s*S.cos(a)).subs(k,s*Om-It*Om*Om*S.cos(a))/It-(Om**2*S.sin(a)**2+(s/It-2*Om*S.cos(a))**2))
A0,C0=S.symbols('A C',positive=True);Dt=C0+A0*S.sin(a)**2;Ut=-k*S.cos(a)+j*j/(2*Dt)
zero('triangle free nutation curvature',S.diff(Ut,a,2).subs(j,Dt*Om).subs(k,A0*Om**2*S.cos(a))/A0-Om**2*S.sin(a)**2*(1+4*A0*S.cos(a)**2/Dt))
sig=1.7;f=lambda v:np.exp(-v*v/(2*sig*sig))/(sig*np.sqrt(2*np.pi))
for power,target in [(0,1),(1,0),(2,sig*sig)]:near('Gaussian constraint '+str(power),quad(lambda v:v**power*f(v),-np.inf,np.inf)[0],target)
# Calibration gradient from the endpoint Jacobian.
for tau in [.3,1.7,3.5,5.5]:
 scale=.8;g=9.8;jac=np.array([[tau-np.sin(tau),scale*(1-np.cos(tau))],[1-np.cos(tau),scale*np.sin(tau)]])
 grad=np.linalg.solve(jac.T,[tau/(2*np.sqrt(scale*g)),np.sqrt(scale/g)])
 near('cycloid eikonal '+str(tau),grad@grad,1/(2*g*scale*(1-np.cos(tau))))
 near('cycloid wavefront tangent '+str(tau),grad[0]*jac[1,1]-grad[1]*jac[0,1],0)
near('inverse square critical angle',2*quad(lambda u:2/(3*(1+u*u)),0,np.inf)[0],2*np.pi/3)
for radius in [.5,1,2]:
 Gm=1.3;tr=quad(lambda th:2*radius*np.cos(th)**2*np.sqrt(radius/(2*Gm)),0,np.pi/2)[0]
 near('radial fall infimum '+str(radius),2*tr,np.pi*np.sqrt(radius**3/(2*Gm)))
for q0 in [.1,.25,.5]:
 aa=1-q0;bb=q0;tt=np.linspace(.1,2*np.pi-.1,29)
 zz=aa*np.exp(1j*q0*tt)+bb*np.exp(-1j*(1-q0)*tt)
 zp=1j*q0*aa*np.exp(1j*q0*tt)-1j*(1-q0)*bb*np.exp(-1j*(1-q0)*tt)
 vel=np.sqrt(1-np.abs(zz)**2)
 near('hypocycloid flight time density '+str(q0),np.abs(zp)/vel,np.full_like(tt,np.sqrt(aa*bb)))
 ray=np.imag(np.conj(zz)*zp)/(vel*np.abs(zp))
 near('hypocycloid angular ray invariant '+str(q0),ray,np.full_like(tt,ray[0]))
 end=aa*np.exp(2j*np.pi*q0)+bb*np.exp(-2j*np.pi*(1-q0))
 near('hypocycloid endpoint '+str(q0),[end.real,end.imag],[np.cos(2*np.pi*q0),np.sin(2*np.pi*q0)])
xx,L,q,E,IA=S.symbols('x L q E IA',positive=True)
beam=q*(6*L*L*xx*xx-4*L*xx**3+xx**4)/(24*E*IA)
for order,where,value in [(0,0,0),(1,0,0),(2,L,0),(3,L,0),(4,xx,q/(E*IA))]:
 zero('beam boundary or field equation '+str(order),S.diff(beam,xx,order).subs(xx,where)-value)
near('pure shear axes',np.linalg.eigvalsh(np.array([[1,.05],[.05,1]])),[.95,1.05])
N6=np.zeros((6,6))
for i in range(6):N6[i,i]=2;N6[i,(i-1)%6]=-1;N6[i,(i+1)%6]=-1
near('six point ring stiffness eigenvalues',np.linalg.eigvalsh(N6),[0,1,1,3,3,4])
for total in range(5):
 for p in range(total+1):
  q=total-p;near('square moment '+str((p,q)),quad(lambda v:v**p,0,1)[0]*quad(lambda v:v**q,0,1)[0],1/((p+1)*(q+1)))
eq=2.
for _ in range(40):eq=1+eq/(1+eq)
near('finite ladder limit',eq,(1+np.sqrt(5))/2)
chi=lambda ell:sum(x**i for i in range(-ell,ell+1))
zero('three tensor rotation weights',(x**-1+1+x)**3-chi(3)-2*chi(2)-3*chi(1)-chi(0))
ok('flat surface area fixed-boundary variation',quad(lambda v:np.sqrt(1+(.2*np.pi*np.cos(np.pi*v))**2),0,1)[0]>1)
for la in [-.5,.2,2.]:
 mu=1;rho=1.4;kv=np.array([1,2,.5]);kn=np.linalg.norm(kv)
 mat=(mu*kn*kn*np.eye(3)+(la+mu)*np.outer(kv,kv))/rho
 near('elastic plane wave eigenvalues '+str(la),np.linalg.eigvalsh(mat),np.sort([mu*kn*kn/rho]*2+[(la+2*mu)*kn*kn/rho]))
near('hangar pressure integral',quad(lambda a:.5*(4*np.sin(a)**2-1)*np.sin(a),0,np.pi)[0],5/3)
for wi,wo in [(3,1),(1,3),(2,2)]:
 r1,r2,eta,height=1,2,.7,1.3;aa=(wo*r2*r2-wi*r1*r1)/(r2*r2-r1*r1);bb=(wi-wo)*r1*r1*r2*r2/(r2*r2-r1*r1)
 near('Couette inner wall '+str((wi,wo)),aa*r1+bb/r1,wi*r1)
 near('Couette outer wall '+str((wi,wo)),aa*r2+bb/r2,wo*r2)
 near('Couette dissipation integral '+str((wi,wo)),quad(lambda r:eta*(-2*bb/r**2)**2*2*np.pi*r*height,r1,r2)[0],4*np.pi*eta*height*bb*(wi-wo))
xx,yy,zz=S.symbols('x y z');pos=S.Matrix([xx,yy,zz]);vv=S.Matrix([xx*yy,yy*zz,zz*xx]);GG=vv.jacobian(pos);acc=GG*vv
matdot=GG.applyfunc(lambda e:sum(S.diff(e,pos[i])*vv[i]for i in range(3)))
for i in range(3):
 for j in range(3):zero('material spatial derivative commutator '+str((i,j)),matdot[i,j]-(acc.jacobian(pos)-GG*GG)[i,j])
W=np.array([[0,-2,0],[2,0,0],[0,0,0.]])
near('rigid rotation pressure strain balance',-np.diag([4,4,0])-W@W,np.zeros((3,3)))
near('rigid rotation curl factor',2*W[1,0],4)
# Piston: solve original boundary, integral volume flux and force equations.
for ratio in [1.05,1.2,2,5]:
 rr=.02;RR=ratio*rr;eta=.4;drho=600;g=9.8;lam=np.log(ratio);delta=RR*RR-rr*rr;Cc=drho*g*rr*rr/(2*eta)
 mat=np.array([[delta/(4*eta),1],[np.pi*delta*delta/(8*eta),-np.pi*rr*rr]])
 rhs=np.array([Cc*lam,-Cc*np.pi*(rr*rr*lam-delta/2)])
 G,vv=np.linalg.solve(mat,rhs);speed=lambda ss:G*(RR*RR-ss*ss)/(4*eta)+Cc*np.log(ss/RR)
 near('piston inner wall '+str(ratio),speed(rr),-vv)
 near('piston net return flux '+str(ratio),quad(lambda ss:2*np.pi*ss*speed(ss),rr,RR)[0],np.pi*rr*rr*vv)
 near('piston inferred viscosity '+str(ratio),drho*g*rr*rr*(lam-delta/(RR*RR+rr*rr))/(2*vv),eta,1e-7)
 shear=2*np.pi*rr*eta*(-G*rr/(2*eta)+Cc/rr);press=np.pi*rr*rr*G
 near('piston total force '+str(ratio),shear+press,drho*g*np.pi*rr*rr)
# Post-unwinding check from Newton forces; compare conserved energy/momentum and Routh quadrature.
for cylmass,ballmass,ell in [(2,.3,.7),(1,.8,1.5),(4,.2,.4)]:
 rad=1.;omega0=.8
 def motion(tt,y):
  alpha,beta,ad,bd=y;delta=beta-alpha
  tension=ballmass*cylmass*(rad*ad*ad*np.cos(delta)+ell*bd*bd)/(cylmass+2*ballmass*np.sin(delta)**2)
  add=2*tension*np.sin(delta)/(cylmass*rad)
  bdd=-rad*(add*np.cos(delta)+ad*ad*np.sin(delta))/ell
  return[ad,bd,add,bdd]
 def event(tt,y):return y[1]-y[0]+np.pi/2
 event.terminal=True;event.direction=-1
 sol=solve_ivp(motion,[0,20],[0,np.pi/2,omega0,0],events=event,rtol=2e-10,atol=1e-11,dense_output=True)
 ok('unwinding return contact '+str(ell),len(sol.t_events[0])==1)
 ts=np.linspace(0,sol.t[-1],201);alpha,beta,ad,bd=sol.sol(ts);delta=beta-alpha
 energy=(cylmass+2*ballmass)*rad*rad*ad*ad/2+ballmass*ell*ell*bd*bd+2*ballmass*rad*ell*np.cos(delta)*ad*bd
 momentum=((cylmass+2*ballmass)*rad*rad+2*ballmass*rad*ell*np.cos(delta))*ad+(2*ballmass*ell*ell+2*ballmass*rad*ell*np.cos(delta))*bd
 near('unwinding Newton energy '+str(ell),energy,np.full_like(ts,(cylmass+2*ballmass)*rad*rad*omega0**2/2),3e-8)
 near('unwinding Newton momentum '+str(ell),momentum,np.full_like(ts,(cylmass+2*ballmass)*rad*rad*omega0),3e-8)
 # Independent time integral to delta=0, compared to the Newton integration.
 J0=(cylmass+2*ballmass)*rad*rad*omega0;E0=J0*omega0/2
 def density(u):
  inertia=(cylmass+2*ballmass)*rad*rad+2*ballmass*ell*ell+4*ballmass*rad*ell*np.cos(u)
  coupling=2*ballmass*(ell*ell+rad*ell*np.cos(u))
  return np.sqrt((2*ballmass*ell*ell-coupling**2/inertia)/(2*(E0-J0*J0/(2*inertia))))
 tt0=quad(density,0,np.pi/2)[0]
 v0=sol.sol(tt0);near('unwinding Routh time '+str(ell),v0[1]-v0[0],0,3e-8)
# LC equation has the inductance in the inertial coefficient.
charge=S.Function('charge')(t);ind,cap=S.symbols('ind cap',positive=True)
zero('LC Euler equation',EL(ind*S.diff(charge,t)**2/2-charge**2/(2*cap),charge)-(ind*S.diff(charge,t,2)+charge/cap))
bad=[x for x in checks if not x['passed']]
record=dict(status='passed'if not bad else'failed',count=len(checks),checks=checks,scope='独立符号微分、矩阵本征分解、ODE积分、压强与耗散积分及边界和奇异极限；计数为用例数。',
 source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'advanced').glob('h1*.tex'))})
(R/'physics_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Physics checks:',len(checks),'failed:',bad);assert not bad
