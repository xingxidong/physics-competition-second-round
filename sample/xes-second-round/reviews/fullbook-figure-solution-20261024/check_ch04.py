"""Independent equations, boundary cases, original questions and PDF links."""
from pathlib import Path
import re,json,sys,math
import numpy as np
import sympy as sp
from scipy.integrate import quad,solve_ivp
from scipy.linalg import eigh
from scipy.optimize import minimize_scalar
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
  body=t[m.end():stop];p=group_end(body,0);lab=re.search(r'\\label\{(r2ch04:(?:pr|ex):[^}]+)\}',body);assert lab
  out[lab[1]]=(body[:p],body[p:].strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch04*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all nineteen questions retained',len(before)==19 and set(before)==set(after))
for lab,(title,body)in before.items():
 check(lab+' exact original wording and subparts retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',38),('training',14)]:
 work=work_for('04',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c04:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' labels bind independent actual figure anchors',len(labels)==n and len({x[3]for x in labels})==n and all(x[1].startswith('4.')for x in labels))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
# Exact forced resonance solution, including the initially cancelling velocity.
t=sp.symbols('t',real=True);beta=sp.Rational(1,10);wd=sp.sqrt(1-beta**2)
z=(sp.sin(t)-sp.exp(-beta*t)*sp.sin(wd*t)/wd)/(2*beta)
check('resonant build satisfies full ODE',sp.simplify(sp.diff(z,t,2)+2*beta*sp.diff(z,t)+z-sp.cos(t))==0)
check('resonant build satisfies both zero initial data',z.subs(t,0)==0 and sp.diff(z,t).subs(t,0)==0)
check('pure rolling translational and rotational equations agree',abs(-4/3-(-2+2/3))<1e-12 and abs(2/3+.5*(-4/3))<1e-12)
# Governor: differentiate the actual reduced potentials independently.
h=sp.symbols('h',real=True);I=2*(9-h*h/4);h0=3;omega02=2;J2=I.subs(h,h0)**2*omega02
Uw=-3*h-I*omega02/2;UJ=-3*h+J2/(2*I)
check('governor common equilibrium',sp.diff(Uw,h).subs(h,h0)==0 and sp.diff(UJ,h).subs(h,h0)==0)
check('governor fixed-speed stiffness',sp.diff(Uw,h,2).subs(h,h0)==1)
check('governor fixed-momentum stiffness',sp.diff(UJ,h,2).subs(h,h0)==sp.Rational(7,3))
# Non-elastic pickup/drop: derive power from variable-mass kinetic energy.
for velocity in [-.6,.6]:
 lam=1.2;y=1.5;k=2.;H=3.;g=1.
 force=k*(H-y)-lam*g*y
 acc=(force-(lam*velocity**2 if velocity>0 else 0))/(lam*y)
 dE=.5*lam*velocity**3+(lam*y*acc-force)*velocity
 check('chain energy loss on '+('pickup'if velocity>0 else'drop'),abs(dE+.5*lam*abs(velocity)**3)<1e-12)
check('chain cubic velocity average',abs(quad(lambda u:abs(math.sin(u))**3,0,2*math.pi)[0]/(2*math.pi)-4/(3*math.pi))<1e-12)
# Wedges: numerical integration of both Euler-Lagrange equations.
Om=math.sqrt(4/3);L0=6*math.pi**2;stop=4*math.pi/Om
def rhs(t,z):
 acc=np.linalg.solve([[1,-1],[-1,4]],[-(z[0]-L0),-2])
 return [z[2],z[3],*acc]
sol=solve_ivp(rhs,[0,stop],[L0,L0/2,0,0],rtol=2e-11,atol=2e-11,dense_output=True,max_step=.1)
for u in [math.pi,2*math.pi,3*math.pi,4*math.pi]:
 tt=u/Om;z=sol.sol(tt);L=L0-.5+.5*math.cos(u);y=L0/2-tt*tt/4-(1-math.cos(u))/(6*Om*Om)
 check(f'wedge integrated geometry at phase {u/math.pi:g} pi',max(abs(z[0]-L),abs(z[1]-y))<1e-8)
check('wedge second maximum rod length',abs(sol.sol(3*math.pi/Om)[0]-(6*math.pi**2-1))<1e-8)
check('wedge first ground contact at specified second minimum',abs(sol.sol(stop)[1])<1e-8 and min(sol.sol(np.linspace(0,stop,30)[:-1])[1])>0)
# Full six-coordinate Hessian from actual constrained Cartesian Coulomb energy.
angles=np.array([0,2*math.pi/3,4*math.pi/3]);e=np.column_stack([np.cos(angles),np.sin(angles),np.zeros(3)])
tan=np.column_stack([-np.sin(angles),np.cos(angles),np.zeros(3)])
def potential(z):
 r=e+z[:3,None]*tan+z[3:,None]*np.array([0,0,1]);r=r/np.linalg.norm(r,axis=1)[:,None]
 return sum(1/np.linalg.norm(r[i]-r[j])for i in range(3)for j in range(i))
eps=1e-4;eye=np.eye(6)*eps;Hess=np.empty((6,6));zero=np.zeros(6)
for i in range(6):
 for j in range(6):
  Hess[i,j]=(potential(eye[i]+eye[j])-potential(eye[i]-eye[j])-potential(-eye[i]+eye[j])+potential(-eye[i]-eye[j]))/(4*eps**2)
eig=np.linalg.eigvalsh(Hess);expected=np.array([0,0,0,math.sqrt(3)/3,5*math.sqrt(3)/12,5*math.sqrt(3)/12])
check('Coulomb sphere has three rotation zero modes and three stated internal modes',np.max(np.abs(eig-expected))<2e-7)
# Cubic spring-pendulum coefficients from the exact geometric potential.
x,y=sp.symbols('x y',real=True);m=sp.Rational(2);k=sp.Rational(5);g=sp.Rational(3);l0=sp.Rational(7,10);re=l0+m*g/k
V=k*(sp.sqrt(x*x+(re+y)**2)-l0)**2/2-m*g*(re+y)
for name,deriv,want in [
 ('horizontal quadratic',sp.diff(V,x,2),m*g/re),('vertical quadratic',sp.diff(V,y,2),k),
 ('x cubed',sp.diff(V,x,3)/6,0),('x squared y',sp.diff(V,x,2,y)/2,k*l0/(2*re**2)),
 ('x y squared',sp.diff(V,x,y,2)/2,0),('y cubed',sp.diff(V,y,3)/6,0)]:
 check('spring pendulum '+name,sp.simplify(deriv.subs({x:0,y:0})-want)==0)
# Asymmetric local solution must leave only second-order residual.
a=sp.symbols('a',real=True);z=sp.cos(t)+a*(-sp.Rational(1,2)+sp.cos(t)/3+sp.cos(2*t)/6)
res=sp.expand(sp.diff(z,t,2)+z+a*z*z)
check('asymmetric first-order waveform has no zero/first-order ODE residual',sp.simplify(res.subs(a,0))==0 and sp.simplify(sp.diff(res,a).subs(a,0))==0)
check('asymmetric waveform keeps initial amplitude and zero speed',sp.simplify(z.subs(t,0)-1)==0 and sp.diff(z,t).subs(t,0)==0)
check('phase first arrival uses increasing phase',abs((2*math.pi/3)-(-math.pi/3)-math.pi)<1e-12 and math.sin(2*math.pi/3)>0)
turns=[8.]
for direction in [-1,1,-1,1]:turns.append(2*direction*(-1)-turns[-1])
check('dry-friction turning sequence and loss',turns==[8.,-6.,4.,-2.,0.] and sum(abs(b-a)for a,b in zip(turns,turns[1:]))==32)
beta=math.log(2)/5;wd=2*math.pi;w0=math.hypot(wd,beta)
check('peak logarithmic decrement and exact same-phase energy',abs(math.exp(-10*beta)-.25)<1e-12 and abs(w0-6.28471)<5e-6)
den=lambda u:u**4-u*u+1
oa=minimize_scalar(den,bounds=(0,2),method='bounded')
check('displacement resonance maximum',abs(oa.x-1/math.sqrt(2))<2e-6 and abs(den(1/math.sqrt(2))-.75)<1e-12)
halves=[(math.sqrt(5)-1)/2,(math.sqrt(5)+1)/2]
check('power half heights and exact full width',all(abs(u*u/den(u)-.5)<1e-12 for u in halves)and abs(halves[1]-halves[0]-1)<1e-12)
M=np.diag([1.,2.]);K=np.array([[2.,-1.],[-1.,3.]])
u=np.array([1.,1.]);v=np.array([2.,-1.])
check('unequal pendula generalized eigensystem',np.allclose(K@u,M@u)and np.allclose(K@v,2.5*M@v)and u@M@v==0)
check('unequal pendula initial projection',(np.array_equal((u+v)/3,[1,0])))
K3=np.diag([2.,2.,2.])-np.eye(3,k=1)-np.eye(3,k=-1)
check('fixed three-mass chain frequencies',np.allclose(np.linalg.eigvalsh(K3),[2-math.sqrt(2),2,2+math.sqrt(2)]))
u1=np.array([1,math.sqrt(2),1]);u3=np.array([1,-math.sqrt(2),1])
check('fixed chain initial projection',np.allclose((u1-u3)/(2*math.sqrt(2)),[0,1,0]))
for z in [0.,.4,math.pi/3,math.pi]:
 Kb=np.array([[2,-1-np.exp(-1j*z)],[-1-np.exp(1j*z),2]])
 roots=eigh(Kb,np.diag([4.,1.]),eigvals_only=True)
 analytic=[1.25-math.sqrt(25/16-math.sin(z/2)**2),1.25+math.sqrt(25/16-math.sin(z/2)**2)]
 check(f'diatomic Bloch eigenvalues K a={z}',np.allclose(roots,analytic))
for amplitude in [.05,.1,math.pi/18,math.pi/9]:
 q=math.sin(amplitude/2);ratio=2/math.pi*quad(lambda u:1/math.sqrt(1-q*q*math.sin(u)**2),0,math.pi/2)[0]
 approx=1+amplitude*amplitude/16
 check(f'pendulum exact period vs first correction theta={amplitude}',0<ratio-approx<.004*amplitude**4)
# Axial stiffness has force units, Young's modulus requires the area.
S=2.;ka=7.;line=3.;E=ka/S;rho=line/S
check('continuum rod correspondence preserves area and dimensions',abs(E/rho-ka/line)<1e-12)
record=dict(status='passed'if all(x['passed']for x in checks)else'failed',count=len(checks),checks=checks)
(R/'ch04-independent-checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(record['status'],len(checks),'checks')
if record['status']!='passed':raise SystemExit(1)
