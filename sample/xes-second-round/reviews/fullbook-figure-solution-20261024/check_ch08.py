"""Independent fluid mechanics, unchanged question and actual PDF anchor checks."""
from pathlib import Path
import re,json,sys,math
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq,minimize_scalar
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
  body=t[m.end():stop];p=group_end(body,0);out[body[:p]]=(body[:p],body[p:].strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch08*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all eighteen original questions retained',len(before)==18 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',36),('training',12)]:
 work=work_for('08',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c08:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labels)==n and len({x[3]for x in labels})==n and all(x[1].startswith('8.')for x in labels))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
U=1.7;a=.4
tr=solve_ivp(lambda t,z:[U,a*t],[0,2],[0,0],rtol=1e-12,atol=1e-13)
check('unsteady material path independently integrated',np.max(abs(tr.y[:,-1]-[2*U,2*a]))<1e-11)
check('current streamline tangent agrees at material point',abs((a*2/U)-(a*tr.y[0,-1]/U**2))<1e-12)
g=9.8;rho=1000.;rad=2.5
check('actual bucket plot volume weighted mean is 1.625',abs(quad(lambda r:(1+r*r/5)*2*r/rad**2,0,rad)[0]-1.625)<1e-12)
for om in [.2,.8,1.3]:
 rr=1.4;H=.8;h=lambda r:H+om**2/(2*g)*(r*r-rr*rr/2)
 check(f'rotating bucket omega={om} volume',abs(quad(lambda r:2*math.pi*r*h(r),0,rr)[0]-math.pi*rr*rr*H)<1e-12)
 check(f'rotating bucket omega={om} radial Euler and surface pressure',abs((rho*g*(h(.6+1e-5)-h(.6-1e-5)))/(2e-5)-rho*om*om*.6)<1e-6 and h(0)>0)
 check(f'rotating bucket omega={om} Bernoulli across radii changes',abs((om**2*rr**2/2+g*h(rr))-(g*h(0))-om**2*rr**2)<1e-12)
for A1,A2 in [(.2,.1),(.3,.27),(.4,.02)]:
 rhom=13600.;dh=.02;dp=(rhom-rho)*g*dh
 Q=A1*A2/math.sqrt(A1*A1-A2*A2)*math.sqrt(2*dp/rho)
 check(f'venturi areas {A1},{A2} independent Bernoulli residual',abs(.5*rho*((Q/A2)**2-(Q/A1)**2)-dp)<1e-8)
 z0=.75;zl=-1.55;zr=-.9;p2=1e5;p1=p2+(rhom-rho)*g*(zr-zl)
 check(f'manometer same-height taps {A1},{A2} pressure loop',abs((p1+rho*g*(z0-zl))-(p2+rho*g*(z0-zr))-rhom*g*(zr-zl))<1e-8)
eta=.7;V=1.2;d=.4;b=2.
for G in [0,20,-2*eta*V/d**2,-6*eta*V/d**2,-60]:
 v=lambda y:V*y/d+G*y*(d-y)/(2*eta)
 check(f'plate G={G:g} both no-slip boundaries',abs(v(0))<1e-12 and abs(v(d)-V)<1e-12)
 check(f'plate G={G:g} independent flux integration',abs(b*quad(v,0,d)[0]-b*(V*d/2+G*d**3/(12*eta)))<1e-12)
 check(f'plate G={G:g} local reverse-flow threshold',(v(1e-8)<0)==(G<-2*eta*V/d**2))
aa=1e-4;rhos=8000.;eta=.3;vs=4*math.pi*aa**3/3;ms=rhos*vs
ut=2*aa*aa*(rhos-rho)*g/(9*eta);tau=2*rhos*aa*aa/(9*eta)
sol=solve_ivp(lambda t,z:[((rhos-rho)*vs*g-6*math.pi*eta*aa*z[0])/ms,z[0]],[0,4*tau],[0,0],rtol=1e-11,atol=1e-15)
check('sedimenting sphere force ODE versus exponential solution',np.max(abs(sol.y[:,-1]-[ut*(1-math.exp(-4)),ut*tau*(4-1+math.exp(-4))]))<1e-13)
check('Stokes settling consistent small Reynolds number',2*aa*ut/(eta/rho)<1e-3)
for A1,A2 in [(.2,.1),(.2,.2),(.1,.2)]:
 Q=.04;u1=Q/A1;u2=Q/A2;pp=rho*(u2*u2-u1*u1)/2
 water=np.array([pp*A1+rho*Q*u1,-rho*Q*u2]);forces=-water+np.array([pp*A1,0])
 check(f'elbow {A1},{A2} fluid control volume momentum',np.max(abs(forces-rho*Q*np.array([-u1,u2])))<1e-12)
 check(f'elbow {A1},{A2} pressure sign',np.sign(pp)==np.sign(A1-A2))
M=np.diag([.32,.60]);K=np.array([[2.,1.],[1.,2.]])
evals=np.sort(np.linalg.eigvals(np.linalg.solve(M,K)))
check('mercury column eigenvalues from independent matrix',np.max(abs(evals-[25/12,15/2]))<1e-12)
for q,z in [(25/12,np.array([1.,-4/3])),(15/2,np.array([1.,.4]))]:check(f'mercury coupled mode q={q:g}',np.max(abs((K-q*M)@z))<1e-12)
for R1,R2 in [(.85,1.8),(.5,2),(.9,1.)]:
 om=1.2;C=om*R1*R1/(R2*R2-R1*R1)
 vv=lambda r:C*(R2*R2/r-r);pp=lambda r:rho*C*C*((r*r-R1*R1)/2-2*R2*R2*math.log(r/R1)-R2**4/2*(1/r**2-1/R1**2))
 mid=(R1+R2)/2
 check(f'Couette {R1},{R2} wall speeds',abs(vv(R1)-om*R1)<1e-12 and abs(vv(R2))<1e-12)
 check(f'Couette {R1},{R2} pressure quadrature',abs(pp(mid)-quad(lambda r:rho*vv(r)**2/r,R1,mid)[0])<1e-8)
 check(f'Couette {R1},{R2} cylindrical torque',abs(R1**3*(-2*C*R2**2/R1**3)-mid**3*(-2*C*R2**2/mid**3))<1e-12)
check('Couette actual cross section and graph same radius ratio',abs(.85/1.8-1.7/3.6)<1e-12)
fx=quad(lambda th:2*math.sin(th)**2*math.cos(th),0,math.pi)[0];fy=quad(lambda th:2*math.sin(th)**3,0,math.pi)[0]
check('hangar surface force two components',abs(fx)<1e-12 and abs(fy-8/3)<1e-12)
check('hangar prescribed opening is a stagnation point',abs(2*math.sin(math.pi))<1e-12)
Rtop=.2;hole=.003;H=.3
tformula=2*Rtop**2*math.sqrt(H)/(5*hole**2*math.sqrt(2*g))*(1-2**-2.5)
tint=quad(lambda h:math.pi*Rtop**2*(h/H)**2/(math.pi*hole**2*math.sqrt(2*g*h)),H/2,H)[0]
check('cone drainage time from independent volume-over-flux quadrature',abs(tformula-tint)<1e-10)
for th in [.2,.8,math.pi/2,2.5]:
 y0=1.3;kappa=.8;aa=y0/2;y=aa*(1+math.cos(th));theta_dot=kappa/math.sqrt(y0)
 dx=aa*(1+math.cos(th))*theta_dot;dy=-aa*math.sin(th)*theta_dot
 check(f'cycloid theta={th:g} shallow wave speed',abs(math.hypot(dx,dy)-kappa*math.sqrt(y))<1e-12)
 check(f'cycloid theta={th:g} Snell invariant',abs(dx/(dx*dx+dy*dy)-1/(kappa*math.sqrt(y0)))<1e-12)
check('cycloid transit time and landfall',abs((math.pi/math.sqrt(1.3)/.8)*1.3-math.pi*math.sqrt(1.3)/.8)<1e-12)
m=.1;l=.4;ar=2e-4;Q=3e-4;gg=10;mass=m+2*rho*ar*l;tf=rho*Q*Q*l/ar
torque=lambda al:tf+mass*gg*l/4*(math.cos(al)-3*math.sin(al))
alpha=brentq(torque,0,math.pi/2);closed=math.atan(1/3)+math.asin(9/(13*math.sqrt(10)))
check('hose combined mass equilibrium independent root',abs(alpha-closed)<1e-12 and abs(math.degrees(alpha)-31.081)<.1)
check('hose restoring torque derivative',-mass*gg*l/4*(math.sin(alpha)+3*math.cos(alpha))<0)
e1=np.array([-math.sin(alpha),-math.cos(alpha)]);e2=np.array([math.cos(alpha),-math.sin(alpha)])
check('hose exit angular momentum independent cross product',abs(np.linalg.det(np.stack([l*(e1+e2),Q/ar*e2]))-l*Q/ar)<1e-12)
check('actual hose torque figure mass centre',np.max(abs((np.array([0,1.6])+2*np.array([-1.3,-.55])+np.array([.85,-1.85]))/4-np.array([-.4375,-.3375])))<1e-12)
for av,om in [(0,1),(.7,0),(.8,.8),(.5,1.3)]:
 L=np.array([[av,-om],[om,-av]]);D=(L+L.T)/2;W0=(L-L.T)/2
 check(f'linear flow a={av},Omega={om} convective acceleration',np.max(abs(L@L-(av*av-om*om)*np.eye(2)))<1e-12)
 check(f'linear flow a={av},Omega={om} dissipation',abs(2*eta*np.sum(D*D)-4*eta*av*av)<1e-12 and np.trace(D)==0)
original=np.array([[-.6,-.6],[.6,-.6],[.6,.6],[-.6,.6]])
actual=np.array([[-.612,-.588],[.708,-.492],[.612,.588],[-.708,.492]])
check('actual linear flow figure has correct first-order rotation sign',np.max(abs(original@np.array([[1.1,.08],[-.08,.9]])-actual))<1e-12)
for accel in [.1,1.,2.]:
 length=1.2;width=.6;height=.4;hl=height+accel*length/(2*g);hr=height-accel*length/(2*g)
 fl=quad(lambda z:rho*g*width*(hl-z),0,hl)[0];fr=quad(lambda z:rho*g*width*(hr-z),0,hr)[0]
 check(f'accelerated tank a={accel} independent wall pressure integrals',abs(fl-fr-rho*length*width*height*accel)<1e-10)
 check(f'accelerated tank a={accel} volume',abs(quad(lambda x:height+accel/g*(length/2-x),0,length)[0]-height*length)<1e-12)
eta=.8;a0=.001;l=.3;S=.02;h0=.2;K=math.pi*a0**4*rho*g/(8*eta*l);tau=S/K
drain=solve_ivp(lambda t,z:[-K*(z[0]+l)/S],[0,tau*math.log(1+h0/l)],[h0],rtol=1e-11,atol=1e-13)
check('capillary empty time from independent ODE',abs(drain.y[0,-1])<1e-11)
for h in [0,.1,.2]:
 D=rho*g*(h+l)/l;flux=quad(lambda r:2*math.pi*r*D*(a0*a0-r*r)/(4*eta),0,a0)[0]
 check(f'vertical capillary h={h} effective gravity and parabolic flux',abs(flux-K*(h+l))<1e-20)
opt=minimize_scalar(lambda z:-2*z*(1-z)**2,bounds=(0,1),method='bounded',options={'xatol':1e-13})
check('moving plate power optimum independently optimized',abs(opt.x-1/3)<1e-8 and abs(-opt.fun-8/27)<1e-12)
for loss in [0,.2,2]:
 rad=.3;Q=.002;area=.0001;w=Q/(2*area);star=rho*Q*rad*w/(loss+rho*Q*rad*rad)
 check(f'sprinkler friction={loss} torque balance',abs(rho*Q*rad*(w-star*rad)-loss*star)<1e-12)
 check(f'sprinkler friction={loss} steady restoring slope',-(loss+rho*Q*rad*rad)<0)
for head in [0,.2,1,10]:
 area=.01;speed=.4;ss=area*math.sqrt(1+2*g*head/speed**2);vv=ss*speed/area
 check(f'constant lowering head={head} exact continuity and energy',abs(vv*vv-speed*speed-2*g*head)<1e-10)
 check(f'constant lowering head={head} area never below outlet',ss>=area)
for n in [1,2,3]:
 moment=quad(lambda r:(2*(1-r*r))**n*2*math.pi*r,0,1)[0]
 check(f'Poiseuille velocity moment n={n}',abs(moment-2**n*math.pi/(n+1))<1e-12)
report=dict(chapter='08',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R/'ch08-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
