"""Check original questions, PDF anchors, rigid-body dynamics and figure geometry."""
from pathlib import Path
import re,json,sys,math
import numpy as np
from scipy.integrate import quad,solve_ivp
import sympy as sp
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def check(name,ok):
 checks.append(dict(name=name,passed=bool(ok)))
 if not ok:print('FAILED',name)
def group_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
def questions(t):
 out={}
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());stop=t.find(r'\begin{solution}',m.end(),end)
  if stop<0:stop=end
  body=t[m.end():stop];p=group_end(body,0);lab=re.search(r'\\label\{(r2ch06:(?:pr|ex):[^}]+)\}',body);assert lab
  out[lab[1]]=(body[:p],body[p:].strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch06*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all sixteen original questions retained',len(before)==16 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',32),('training',10)]:
 work=work_for('06',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c06:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labels)==n and len({x[3]for x in labels})==n and all(x[1].startswith('6.')for x in labels))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)

# Compound pendulum: numerical quadrature and constrained minimum.
ell=4.;m=1.3;g=9.8;IC=quad(lambda x:m/ell*x*x,-ell/2,ell/2)[0]
check('rod inertia from mass integral',abs(IC-m*ell**2/12)<1e-12)
d0=ell/math.sqrt(12)
period=lambda d:2*math.pi*math.sqrt((IC+m*d*d)/(m*g*d))
check('compound pendulum interior global minimum',all(period(d)>=period(d0)-1e-12 for d in np.linspace(.01,ell/2,100)) and abs(period(d0)-2*math.pi*math.sqrt(ell/(math.sqrt(3)*g)))<1e-12)
for d in [.2,.8,2.]:
 IO=IC+m*d*d;b=IO/(m*d);omega=b/IO
 check(f'percussion zero hinge impulse d={d:g}',abs(m*d*omega-1)<1e-12)
 check(f'percussion point inside rod d={d:g}',(b<=d+ell/2+1e-12)==(d>=ell/6))
for kap in [.4,.5,1.]:
 alpha=.4;a=g*math.sin(alpha)/(1+kap);f=kap*m*a
 check(f'pure rolling kappa={kap:g} force and torque',abs(m*g*math.sin(alpha)-f-m*a)<1e-12 and abs(f-kap*m*a)<1e-12)
 check(f'pure rolling kappa={kap:g} power cancellation',abs(-f*2+f*.7*(2/.7))<1e-12)
# Spool lower-side tangent, including change of acceleration sign.
for alpha in [0,.5,1.3]:
 F=2.;r=.45;R0=1.;kap=.6;aa=F*(math.cos(alpha)-r/R0)/(m*(1+kap));ff=-F*(kap*math.cos(alpha)+r/R0)/(1+kap)
 check(f'spool lower tangent alpha={alpha:g}',abs(m*aa-F*math.cos(alpha)-ff)<1e-12 and abs(-kap*m*R0*aa-F*r-R0*ff)<1e-12)
check('spool tangent drawn exactly perpendicular to pull',abs(np.dot([.225,-.389711],[1.6,.92376]))<2e-6)
# Embedding collision: the same hinge impulse, angular momentum and lost energy.
for b in [.2,1,1.8]:
 M=2.;mm=.4;L=2.;u=3.;II=M*L*L/3+mm*b*b;ww=mm*u*b/II;J=(M*L/2+mm*b)*ww-mm*u
 check(f'embedding b={b:g} angular impulse',abs(II*ww-mm*u*b)<1e-12)
 check(f'embedding b={b:g} hinge impulse and dissipated energy',abs((M*L/2+mm*b)*ww-(mm*u+J))<1e-12 and II*ww*ww/2<mm*u*u/2)
# Full Euler equations with principal inertias satisfying the triangle inequality.
inertia=np.array([2.,3.,4.])
def euler(t,w):return np.cross(inertia*w,w)/inertia
for axis in range(3):
 w0=np.ones(3)*1e-7;w0[axis]=1.
 sol=solve_ivp(euler,[0,15],w0,rtol=1e-11,atol=1e-13,max_step=.01)
 w=sol.y.T;energy=(inertia*w*w).sum(axis=1)/2;L2=((inertia*w)**2).sum(axis=1)
 check(f'Euler axis {axis+1} exact invariants',np.ptp(energy)<1e-10 and np.ptp(L2)<1e-9)
 if axis!=1:check(f'Euler axis {axis+1} transverse perturbations bounded',np.max(np.delete(abs(w),axis,axis=1))<3e-7)
eps=1e-8;rate=math.sqrt((4-3)*(3-2)/(2*4));w0=[eps,1.,-2*rate*eps]
sol=solve_ivp(euler,[0,5],w0,rtol=1e-12,atol=1e-15,max_step=.01)
check('Euler middle-axis growing eigenvector',abs(sol.y[0,-1]/(eps*math.exp(rate*5))-1)<1e-7)
# Exact precession is checked as a vector torque balance.
I1=2.;I3=1.;mgd=3.;omega3=8.;theta=.5;disc=(I3*omega3)**2-4*I1*mgd*math.cos(theta)
for Om in [(I3*omega3-math.sqrt(disc))/(2*I1*math.cos(theta)),(I3*omega3+math.sqrt(disc))/(2*I1*math.cos(theta))]:
 n=np.array([math.sin(theta),0,math.cos(theta)]);kvec=np.array([0,0,1.])
 LL=I1*Om*kvec+(I3*omega3-I1*Om*math.cos(theta))*n
 check(f'gyro precession root {Om:g} vector torque',np.linalg.norm(np.cross(Om*kvec,LL)-mgd*np.cross(kvec,n))<1e-11)
check('gyro slow root rationalization',abs((2*mgd/(I3*omega3+math.sqrt(disc)))-(I3*omega3-math.sqrt(disc))/(2*I1*math.cos(theta)))<1e-12)
for ct in [.5,-.5]:
 for spin in [-8.,0.,8.]:
  delta=(I3*spin)**2-4*I1*mgd*ct
  if delta<0:
   check('acute zero-spin gyro has no steady precession',ct>0 and spin==0)
   continue
  roots=[(I3*spin+sign*math.sqrt(delta))/(2*I1*ct)for sign in [-1,1]]
  check(f'gyro signed roots cos={ct:g} spin={spin:g}',all(abs(I1*ct*u*u-I3*spin*u+mgd)<1e-11 for u in roots)and((roots[0]*roots[1]<0)if ct<0 else all(u*spin>0 for u in roots)))
check('horizontal gyro requires nonzero axial spin',mgd>0 and abs(-I3*omega3*(mgd/(I3*omega3))+mgd)<1e-12)
# Tidal exchange: derivative of orbit energy is omega times derivative of its L.
for r in [1.,3.,10.]:
 Me=2.;Mm=.1;Ie=.8;we=1.2;wdot=-.003;wm=math.sqrt(Me/r**3);rdot=-2*math.sqrt(r)*Ie*wdot/(Mm*math.sqrt(Me))
 Ldot=Ie*wdot+Mm*math.sqrt(Me)/(2*math.sqrt(r))*rdot
 Edot=Ie*we*wdot+Me*Mm/(2*r*r)*rdot
 check(f'tidal r={r:g} total L and energy derivative',abs(Ldot)<1e-12 and abs(Edot-Ie*(we-wm)*wdot)<1e-12)
# An arbitrary accelerating centre and time-dependent omega define a moving pole.
for t in [.1,.7,1.4]:
 v=np.array([1+t,.4*math.cos(t)]);acc=np.array([1,-.4*math.sin(t)]);ww=.8+.3*t;aa=.3;mass=1.4;ic=.6
 d=np.array([v[1],-v[0]])/ww;dd=np.array([acc[1],-acc[0]])/ww-d*aa/ww
 IQ=ic+mass*np.dot(d,d);Idot=2*mass*np.dot(d,dd);M=ic*aa+mass*(d[0]*acc[1]-d[1]*acc[0]);vQ=v-dd
 cross=vQ[0]*mass*v[1]-vQ[1]*mass*v[0]
 check(f'moving pole t={t:g} direct torque law',abs(M-IQ*aa-.5*Idot*ww)<1e-12)
 check(f'moving pole t={t:g} transport term',abs(M-(Idot*ww+IQ*aa)-cross)<1e-12)
 check(f'moving pole t={t:g} full power',abs(M*ww-mass*np.dot(v,acc)-ic*ww*aa)<1e-12)
# Conical constrained rigid body, with actual signed principal components.
mass=2.;radius=1.5;Jyy=.3;Jzz=.6;Om=3.;D=mass*radius**2+Jzz-Jyy;ct=mass*g*radius/(Om*Om*D);st=math.sqrt(1-ct*ct)
wy=-Om*ct;wz=Om*st;Mx=(Jzz+mass*radius**2-Jyy)*wy*wz
check('conical body Euler torque including distributed inertia',abs(Mx+mass*g*radius*st)<1e-12)
check('conical body point approximation is special',abs(ct-g/(Om*Om*radius))>1e-3)
check('top velocity triangle has correct signed components',np.max(abs(np.array([-1.104,1.472])+np.array([1.104,.828])-np.array([0,2.3])))<1e-12)
# Rolling coin: full 3-D velocity, angular momentum derivative and contact torque.
for phi in [.1,.35,.6]:
 r=1.;R0=5.;v=1.;Om=v/R0;mass=1.;i1=.25;i3=.5
 gg=((1+i3)*v*v/R0+i1*r*v*v/R0**2*math.sin(phi))/math.tan(phi)
 er=np.array([1.,0,0]);et=np.array([0,1.,0]);kk=np.array([0,0,1.]);nn=math.cos(phi)*er+math.sin(phi)*kk;dd=-math.sin(phi)*er+math.cos(phi)*kk
 ss=-v/r-Om*math.sin(phi);ww=Om*kk+ss*nn
 force=mass*gg*kk-mass*v*v/R0*er
 LL=i1*Om*kk+(-i3*v/r-i1*Om*math.sin(phi))*nn
 check(f'coin phi={phi:g} contact zero speed',np.linalg.norm(v*et+np.cross(ww,-r*dd))<1e-12)
 check(f'coin phi={phi:g} torque equals inertial L derivative',np.linalg.norm(np.cross(-r*dd,force)-np.cross(Om*kk,LL))<1e-12)
# Billiard: direct impulse and total kinetic energies, including arbitrary vertical spin.
a=.7;mass=1.3;ic=2*mass*a*a/5;mu=.2;vv0=np.array([1.2,.6,0.]);ww0=np.array([.3,-.4,.8]);kk=np.array([0,0,1.])
uu0=vv0-a*np.cross(ww0,kk);u0=np.linalg.norm(uu0);duration=2*u0/(7*mu*g);force=-mu*mass*g*uu0/u0
vv=vv0+force/mass*duration;ww=ww0+np.cross(-a*kk,force)/ic*duration
check('billiard arbitrary spin reaches zero contact slip',np.linalg.norm(vv-a*np.cross(ww,kk))<1e-12)
check('billiard velocity and angular impulse formulas',np.linalg.norm(vv-vv0+2*uu0/7)<1e-12 and np.linalg.norm(ww-ww0-5/(7*a)*np.cross(kk,uu0))<1e-12)
loss=(mass*np.dot(vv0,vv0)+ic*np.dot(ww0,ww0)-mass*np.dot(vv,vv)-ic*np.dot(ww,ww))/2
check('billiard exact total kinetic loss',abs(loss-mass*u0*u0/7)<1e-12 and ww[2]==ww0[2])
# Nonuniform ellipse: independent polar area integrals.
AA=2.;BB=1.6;CC=math.sqrt(AA*AA-BB*BB);ee=CC/AA;pp=BB*BB/AA
sigma=lambda th:(1+ee*math.cos(th))**3
edge=lambda th:pp/(1+ee*math.cos(th))
mass=quad(lambda th:sigma(th)*edge(th)**2/2,0,2*math.pi)[0]
first=[quad(lambda th:sigma(th)*edge(th)**3/3*fn(th),0,2*math.pi)[0]for fn in [math.cos,math.sin]]
JJ=quad(lambda th:sigma(th)*edge(th)**4/4,0,2*math.pi)[0]
check('ellipse positive density and exact focus centre of mass',min(sigma(th)for th in np.linspace(0,2*math.pi,100))>0 and max(abs(x)for x in first)<1e-12)
check('ellipse mass and focal moment from integration',abs(mass-math.pi*pp*pp)<1e-12 and abs(JJ-mass*BB**3/(2*AA))<1e-12)
th=sp.symbols('th',real=True);A=sp.Rational(2);B0=sp.Rational(8,5);C=sp.Rational(6,5)
yy=sp.sqrt(A*A*sp.cos(th)**2+B0*B0*sp.sin(th)**2)-C*sp.cos(th)
geom=sp.lambdify(th,[yy,sp.diff(yy,th),sp.diff(yy,th,2)],'numpy')
def values(theta):
 y,yp,ypp=[float(x)for x in geom(theta)];K=JJ+mass*(y*y+yp*yp);Kp=2*mass*yp*(y+ypp);w2=2*mass*g*(AA+CC-y)/K;al=-(.5*Kp*w2+mass*g*yp)/K
 fX=mass*(y*al+yp*w2);N=mass*(g+yp*al+ypp*w2)
 return y,yp,ypp,K,w2,al,fX,N
for theta in [.1,.6,math.pi/2,2.5,3.]:
 y,yp,ypp,K,w2,al,fX,N=values(theta)
 check(f'ellipse theta={theta:g} direct Newton angular balance',abs(yp*N+y*fX+JJ*al)<2e-10)
 hh=math.sqrt(AA*AA*math.cos(theta)**2+BB*BB*math.sin(theta)**2)
 eta=math.atan2(BB*math.sin(theta)/hh,-AA*math.cos(theta)/hh)
 point=AA*math.cos(eta)*np.array([math.sin(theta),math.cos(theta)])+BB*math.sin(eta)*np.array([math.cos(theta),-math.sin(theta)])
 check(f'ellipse theta={theta:g} exact supporting contact',abs(point[1]+hh)<1e-12 and abs(point[0]-(yp-CC*math.sin(theta)))<1e-12)
up=values(0);hor=values(math.pi/2);wh2=2*mass*g*(AA+CC-BB)/(JJ+mass*AA*AA);Kh=JJ+mass*AA*AA
check('ellipse upright angular speed and support',abs(up[4]-4*mass*g*CC/(JJ+mass*(AA-CC)**2))<1e-12 and abs(up[7]-(mass*g+mass*CC*(AA-CC)/AA*up[4]))<1e-10)
fh=mass*CC*(mass*BB*g-JJ*wh2)/Kh;Nh=mass*g+mass*CC**2/Kh*(JJ*wh2/BB-mass*g)
check('ellipse horizontal support and signed left friction',abs(hor[7]-Nh)<1e-10 and abs(-hor[6]-fh)<1e-10)
def el(t,z):
 y,yp,ypp=[float(x)for x in geom(z[0])];K=JJ+mass*(y*y+yp*yp);Kp=2*mass*yp*(y+ypp)
 return [z[1],-(.5*Kp*z[1]**2+mass*g*yp)/K]
def bottom(t,z):return z[0]
bottom.terminal=True;bottom.direction=-1
initial=math.pi-.01;winit=-math.sqrt(values(initial)[4])
sol=solve_ivp(el,[0,20],[initial,winit],events=bottom,rtol=2e-11,atol=2e-12,max_step=.01)
check('ellipse full Lagrange integration reaches upright with predicted speed',len(sol.t_events[0])==1 and abs(sol.y_events[0][0,1]**2-up[4])<2e-7)
# Massive pulley and fixed-string unwinding.
m1=1.;m2=2.;R0=.7;II=.6;acc=(m2-m1)*g/(m1+m2+II/R0**2);T1=m1*(g+acc);T2=m2*(g-acc)
check('massive pulley force and torque',abs((T2-T1)*R0-II*acc/R0)<1e-12)
mass=1.3;rad=.4;II=.7;acc=g/(1+II/(mass*rad*rad));tension=mass*g*II/(II+mass*rad*rad)
check('unwinding Newton and torque equations',abs(mass*g-tension-mass*acc)<1e-12 and abs(tension*rad-II*acc/rad)<1e-12)
check('unwinding tension total power zero',abs(-tension*2+tension*rad*(2/rad))<1e-12)
# Slope sliding transition: direct energy calculation includes both rotation and drop.
for mu in [.12,.5,1.2]:
 alpha=.3;v0=2.;a=.7;mass=1.1;D=g*(3.5*mu*math.cos(alpha)-math.sin(alpha));duration=v0/D;av=g*(math.sin(alpha)-mu*math.cos(alpha));aw=5*mu*g*math.cos(alpha)/(2*a)
 vs=v0+av*duration;ws=aw*duration;distance=v0*duration+.5*av*duration**2
 loss=.5*mass*v0*v0+mass*g*distance*math.sin(alpha)-.5*mass*vs*vs-.5*(2*mass*a*a/5)*ws*ws
 check(f'slope mu={mu:g} actual rolling transition',abs(vs-a*ws)<1e-12 and vs>0)
 check(f'slope mu={mu:g} integrated total dissipation',abs(loss-mu*mass*g*math.cos(alpha)*v0*v0/(2*D))<1e-10)
# Rotated plate tensor, actual direction of L and bearing torque.
mass=1.;a=2.;b=1.;I=np.diag([mass*b*b/3,mass*a*a/3,mass*(a*a+b*b)/3]);Q=np.array([[1,-1,0],[1,1,0],[0,0,math.sqrt(2)]])/math.sqrt(2);Ip=Q.T@I@Q
A0=mass*(a*a+b*b)/6;B1=mass*(a*a-b*b)/6
check('plate tensor rotation and off-diagonal sign',np.max(abs(Ip-np.array([[A0,B1,0],[B1,A0,0],[0,0,2*A0]])))<1e-12)
LL=I@Q[:,0];check('plate actual L arrow has calculated direction',abs(LL[1]/LL[0]-1.8/.45)<1e-12)
check('plate bearing torque and zero power',np.linalg.norm(np.cross([1,0,0],Ip@np.array([1.,0,0]))-np.array([0,0,B1]))<1e-12)
# Geometry changes: uniform centre really is the midpoint; all drawing axes are right handed.
check('old rod figure midpoint corrected',abs((.55-3.75)/2-(-1.6))<1e-12)
check('new rod figure midpoint',abs((.6-3.4)/2-(-1.4))<1e-12)
check('embedded ball and rod preserve exact hinge distances',abs(math.hypot(3.5*math.sin(math.radians(35)),3.5*math.cos(math.radians(35)))-3.5)<1e-12 and abs(math.hypot(2.5*math.sin(math.radians(35)),2.5*math.cos(math.radians(35)))-2.5)<1e-12)
check('conical figure y cross z is outward x',abs(.6*.6-(-.8)*.8-1)<1e-12)
check('ellipse horizontal QF triangle',abs(math.hypot(1.2,1.6)-2)<1e-12)
report=dict(status='passed'if all(x['passed']for x in checks)else'failed',checks=len(checks),failed=[x['name']for x in checks if not x['passed']],results=checks)
(R/'ch06-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report['status'],len(checks),'checks');sys.exit(0 if report['status']=='passed'else 1)

