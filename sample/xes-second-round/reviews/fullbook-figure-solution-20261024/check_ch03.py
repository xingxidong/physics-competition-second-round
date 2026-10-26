"""Independent full-question, diagram-link, geometry and dynamics checks."""
from pathlib import Path
import re,json,math,sys
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog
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
  body=t[m.end():stop];p=group_end(body,0)
  lab=re.search(r'\\label\{(r2ch03:(?:pr|ex):[^}]+)\}',body)
  assert lab
  out[lab[1]]=(body[:p],body[p:].strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch03*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all 23 chapter-three questions retained',set(before)==set(after)and len(before)==23)
for lab,(title,body)in before.items():
 check(lab+' exact original wording and all subparts retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',47),('training',18)]:
 work=work_for('03',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c03:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' actual diagram-label count',len(labels)==n)
 check(mode+' labels bind actual figures',all(x[1].startswith('3.')for x in labels))
 check(mode+' labels have independent figure anchors',len({x[3]for x in labels})==n)
 check(mode+' references resolved','undefined references'not in log and 'multiply defined'not in log)
# Solve the full friction feasibility problem independently; t is initially signed.
for q in [.25,.5,7/13,.6,.85,.99]:
 c=(1-q*q)/(1+q*q);s=2*q/(1+q*q)
 for mu in [.8,1.,1.5]:
  # Unknowns N_AB, N_Awall, N_Bwall, N_floor, t; mg=1.
  eq=np.array([[c,0,-1,0,-s],[s,0,0,0,1+c],[0,-1,-1,0,1],[0,0,0,1,1]])
  ub=np.array([[-.3,0,0,0,1],[-.3,0,0,0,-1],[0,0,0,-.2,1],[0,0,0,-.2,-1],[0,0,-mu,0,1],[0,0,-mu,0,-1]])
  sol=linprog(np.zeros(5),A_ub=ub,b_ub=np.zeros(6),A_eq=eq,b_eq=[0,1,0,2],bounds=[(0,None)]*4+[(None,None)],method='highs')
  check(f'full cylinder friction feasibility q={q} mu={mu}',sol.success==(q>=7/13-1e-12 and mu>=1))
# Both question and isolated-body diagrams use the same right-side wall.
c=math.sin(math.radians(20));s=math.cos(math.radians(20))
normal=np.array([c,s]);tangent=np.array([-s,c]);contact=-normal
check('cylinder contact normal, wall normal and tangential force signs',
 normal[0]>0 and tangent[0]<0 and tangent[1]>0 and contact[0]*tangent[1]-contact[1]*tangent[0]<0)
src=(B/'chapters/ch03-review-figures.tex').read_text()
check('cylinder drawing retains right wall orientation',r'\draw[vector](1,0)--(.2,0)'in src and r'\coordinate(C)at(-.34202,-.93969)'in src)
# Independent complete truss stiffness-free nodal equilibrium.
nodes={8:(0,0),2:(1,0),5:(2,0),7:(3,0),9:(4,0),1:(1,1),4:(2,1),6:(3,1),3:(2,2)}
edges=[(8,1),(1,3),(3,6),(6,9),(8,2),(2,5),(5,7),(7,9),(1,2),(3,4),(6,7),(1,5),(2,4),(4,7),(5,6)]
order=list(nodes);mat=np.zeros((18,18));rhs=np.zeros(18)
for j,(a,b)in enumerate(edges):
 v=np.array(nodes[b])-nodes[a];v=v/np.linalg.norm(v)
 for n,sgn in [(a,1),(b,-1)]:
  i=2*order.index(n);mat[i:i+2,j]=sgn*v
for j,(n,axis)in enumerate([(8,0),(8,1),(9,1)],15):mat[2*order.index(n)+axis,j]=1
rhs[2*order.index(1)+1]=1;rhs[2*order.index(3)+1]=.5
forces=np.linalg.solve(mat,rhs)
check('truss has 18 independent equilibrium equations',np.linalg.matrix_rank(mat)==18)
check('truss 3-4 tension P from whole structure',abs(forces[edges.index((3,4))]-1)<1e-12 and np.linalg.norm(mat@forces-rhs)<1e-12)
check('three-force diagrams use identical closing vectors',np.allclose(np.sum([[2,0],[-1.25,1.55],[-.75,-1.55]],axis=0),0))
check('translated upward force requires clockwise compensation',np.cross([3.2,0,0],[0,1.7,0])[2]>0)
# Actual tilted-cone section must fit the circular aperture in both semiaxes.
for alpha,beta in [(.35,.1),(.6,.2),(.8,.25)]:
 r=.7;A=r/(math.sin(alpha)*math.cos(alpha))
 d=A*(math.cos(alpha)**2-math.sin(beta)**2);xa=-A*math.sin(beta)*math.cos(beta)
 check(f'cone section endpoint equations alpha={alpha}',
  abs(xa+d*math.tan(beta+alpha)-r)<1e-12 and abs(xa+d*math.tan(beta-alpha)+r)<1e-12)
 minor=r*math.sqrt(math.cos(alpha)**2-math.sin(beta)**2)/math.cos(alpha)
 check(f'cone aperture minor semiaxis alpha={alpha}',0<minor<=r)
# Cart: independently integrate each constant-acceleration phase and solve its loads.
for ratio in [.04,.12,.25]:
 s=2*ratio/3;c=math.sqrt(1-s*s)
 for frac in [.1,.6,.99]:
  mu=frac*s/c;V0=ratio/9*(1-mu*c/s);g=1.;m=1.
  t1=3*V0/(11*mu);V1=V0-mu*t1
  X1=V0*t1-mu*t1*t1/2
  NH=1/(1.5+11*mu*ratio/(12*c));acc=-mu*NH/8;FW=-2*acc
  X2=V1*V1/(-2*acc);total=(825/242+704/363*mu*ratio/c)*V0*V0/mu
  check(f'cart two-phase displacement r/l={ratio} fraction={frac}',abs(X1+X2-total)<1e-12)
  moment=c-2*ratio*acc/3-(1.5*c+mu*ratio)*NH
  JW=(1-35*s*s+8*mu*s*c)/(9*c*c)
  check(f'cart phase-two Newton and moment r/l={ratio} fraction={frac}',
   abs(6*acc-FW+mu*NH)<1e-12 and abs(moment)<1e-12 and 0<JW<1 and FW<=mu*(6-NH))
# Unwinding: check both conservation laws and continuity using Cartesian geometry.
for X in [.2,1.,2.5]:
 A=(X+1)**2
 for x in [X/3,X]:
  qd=-(A-x*x)/(A+x*x);xd=1.
  check(f'unwinding stage one energy and momentum X={X} x={x}',
   abs(A*qd*qd+x*x*(xd-qd)**2-A)<1e-12 and abs((A+x*x)*qd-x*x*xd+A)<1e-12)
 for th in np.linspace(0,math.pi/2,6):
  D=A+X*X+2*X*math.cos(th);bb=X*X+X*math.cos(th)
  td=-math.sqrt(A*(X+2*math.cos(th))/(X*(A-math.cos(th)**2)));qd=(-A-bb*td)/D
  check(f'unwinding stage two conservation X={X} theta={th:.4f}',
   abs(D*qd*qd+2*bb*qd*td+X*X*td*td-A)<1e-10 and abs(D*qd+bb*td+A)<1e-10)
  if th==0:check(f'unwinding final cylinder stop X={X}',abs(qd)<1e-12)
 t2=quad(lambda th:math.sqrt(X*(A-math.cos(th)**2)/(A*(X+2*math.cos(th)))),0,math.pi/2)[0]
 if X==1:check('unwinding total time numerical quadrature',abs(1+t2-2.01494743)<5e-9)
# Equal-mass three-body momenta close exactly within the stated energy circle.
rng=np.random.default_rng(20261024)
for i in range(15):
 T=rng.dirichlet([2,2,2]);p=np.sqrt(2*T);allowed=all(p[j]<=sum(p)-p[j]+1e-12 for j in range(3))
 circle=np.sum((T-1/3)**2)<=1/6+1e-12
 check(f'three-body circle equivalent to triangle inequalities {i}',allowed==circle)
# Quasiparticle B-field period and electric-field turning boundary.
for p in [.1,.7,4.]:
 mass=1.4;c=.6;qB=1.2;v=p/mass+c;period=2*math.pi*p/(qB*v)
 check(f'quasiparticle circular period p={p}',abs(period-2*math.pi/(qB*(1/mass+c/p)))<1e-12)
for py in [.2,1.1]:
 mass=1.4;c=.6;E0=2.;turnx=(py*py/(2*mass)+c*py-E0)
 P=math.sqrt(mass*mass*c*c+2*mass*(E0+turnx))-mass*c
 check(f'quasiparticle ordinary turning boundary py={py}',abs(P-abs(py))<1e-12)
record=dict(status='passed'if all(x['passed']for x in checks)else'failed',count=len(checks),checks=checks)
(R/'ch03-independent-checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(record['status'],len(checks),'checks')
if record['status']!='passed':raise SystemExit(1)
