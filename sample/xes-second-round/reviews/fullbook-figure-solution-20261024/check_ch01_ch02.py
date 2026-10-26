"""Independent geometry, dynamics, question-preservation and PDF-link checks."""
from pathlib import Path
import re,json,math,sys
import numpy as np
from scipy.integrate import quad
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
  body=t[m.end():stop];p=group_end(body,0);title=body[:p]
  label=re.search(r'\\label\{(r2ch\d+:(?:pr|ex):[^}]+)\}',body)
  assert label
  out[label[1]]=(title,body[p:].strip())
 return out
for key in ['01','02']:
 before={};after={}
 for p in (B/'chapters').glob('ch'+key+'*.tex'):
  old=R/'previous'/p.relative_to(W)
  if old.exists():before.update(questions(old.read_text()))
  after.update(questions(p.read_text()))
 check(key+' question identities preserved',set(before)==set(after))
 for label,(title,body)in before.items():
  check(label+' wording/subparts preserved',title==after[label][0]and body in after[label][1])
 for mode,n in [('lecture',2*len(before)),('training',sum(':pr:'in x for x in before))]:
  work=work_for(key,mode);aux=(work/'main.aux').read_text();fls=(work/'main.log').read_text(errors='replace')
  labels=re.findall(r'^\\newlabel\{(full:c'+key+r':[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
  check(key+' '+mode+' bound label count',len(labels)==n)
  check(key+' '+mode+' figure anchors',all(x[1].startswith(str(int(key))+'.')and x[3].startswith('figure.')for x in labels))
  check(key+' '+mode+' unique figure targets',len({x[3]for x in labels})==n)
  check(key+' '+mode+' resolved labels','undefined references'not in fls and 'multiply defined'not in fls)
P=np.array([3.,2.]);H=np.array([-.2,.4]);check('closest-point diagram is perpendicular',abs(H@(P-H))<1e-12)
check('closest-point diagram agrees with projection',np.allclose(H,P-(P@np.array([2.,1.]))/5*np.array([2.,1.])))
for sigma in [-1,1]:
 ex,ey,ez=np.eye(3);omega=2*(ez+sigma*ey);beta=-4*sigma*(1-sigma)*ex
 accel=-2*ey+np.cross(beta,ez)+np.cross(omega,np.cross(omega,ez))
 check('cone branch '+str(sigma),np.allclose(accel,(-6+8*sigma)*ey-4*ez))
def rod_angle(t):
 q=np.array([math.cos(t)-3,math.sin(t)]);a=math.atan2(q[1],q[0])
 if a<0:a+=2*math.pi
 return a-math.asin(1/np.linalg.norm(q))
h=1e-4;a0=rod_angle(0)
check('tangent-rod angular velocity from actual tangent geometry',abs((rod_angle(h)-rod_angle(-h))/(2*h)+.5)<1e-7)
check('tangent-rod angular acceleration from actual tangent geometry',abs((rod_angle(h)-2*a0+rod_angle(-h))/h**2-math.sqrt(3)/4)<1e-6)
for alpha in [0,.2,.8,1.2]:
 for height in [.1,1,3]:
  vz=.8;vx=1.1;g=2.;c=vz+vx*math.tan(alpha);hit=(c+math.sqrt(c*c+2*g*height))/g
  check(f'slope first impact alpha={alpha} h={height}',all(height+c*t-g*t*t/2>0 for t in np.linspace(0,hit,31)[:-1])and abs(height+c*hit-g*hit**2/2)<1e-10)
def weight(theta):
 s=math.sin(theta);return 1/math.sqrt(1+s*s)
den=quad(weight,-math.pi/2,math.pi/2)[0]
pot=quad(lambda th:math.sin(th)**4*weight(th),-math.pi/2,math.pi/2)[0]/den
check('quartic potential time average by independent quadrature',abs(pot-1/3)<1e-10)
rng=np.random.default_rng(20261024)
for i in range(30):
 m1,m2=rng.uniform(.2,4,2);u1=rng.uniform(1,5);u2=rng.uniform(-2,.5);e=rng.uniform(0,1)
 I=m1*m2/(m1+m2)*(1+e)*(u1-u2);v1=u1-I/m1;v2=u2+I/m2
 loss=(m1*u1*u1+m2*u2*u2-m1*v1*v1-m2*v2*v2)/2
 check(f'collision impulse/energy identity {i}',abs(loss-I*((u1-u2)-(v2-v1))/2)<1e-10)
for qB in [3.,-3.]:
 roots=np.roots([1,qB,1]);energies=[.5*(w*w-1)for w in roots]
 check('two same-direction magnetic modes '+str(qB),all(w*qB<0 for w in roots)and energies[0]*energies[1]<0)
for i in range(20):
 n=5;end=7.;logs=rng.normal(size=n);logs-=logs.mean();logs+=math.log(end)/n
 speed=float(np.prod(2/(1+np.exp(logs))));best=(2/(1+end**(1/n)))**n
 check(f'geometric collision chain is globally optimal sample {i}',speed<=best+1e-12)
mpi=139.6;mmu=105.7;p=200000.;gamma=math.hypot(p,mpi)/mpi;beta=p/math.hypot(p,mpi)
star=(mpi**2-mmu**2)/(2*mpi);energy=(mpi**2+mmu**2)/(2*mpi)
f=lambda a:star*math.sin(a)/(gamma*(beta*energy+star*math.cos(a)))
opt=minimize_scalar(lambda a:-f(a),bounds=(0,math.pi),method='bounded')
analytic=star/(gamma*math.sqrt(beta**2*energy**2-star**2))
check('pion maximum lab angle by independent optimization',abs(-opt.fun-analytic)<1e-12)
u=1.;v=0.;k=100.;blocks=walls=0
while u>v+1e-14:
 u,v=((1-k)*u+2*k*v)/(1+k),(2*u+(k-1)*v)/(1+k);blocks+=1
 if u<0:u=-u;walls+=1
 else:break
check('frequent collision exact event count k=100',blocks==8 and walls==7)
src=(B/'chapters/ch02-review-figures.tex').read_text()
check('quartic plotted with parentheses on negative domain',r'{.7*(\x)^4}'in src)
record=dict(status='passed'if all(c['passed']for c in checks)else'failed',count=len(checks),checks=checks)
(R/'ch01-ch02-independent-checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(record['status'],len(checks),'checks')
if record['status']!='passed':raise SystemExit(1)
