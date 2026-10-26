"""Check original questions, PDF anchors, orbit dynamics and drawn conics."""
from pathlib import Path
import re,json,sys,math
import numpy as np
from scipy.integrate import quad,solve_ivp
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
  body=t[m.end():stop];p=group_end(body,0);lab=re.search(r'\\label\{(r2ch05:(?:pr|ex):[^}]+)\}',body);assert lab
  out[lab[1]]=(body[:p],body[p:].strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch05*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all eleven original questions retained',len(before)==11 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',22),('training',6)]:
 work=work_for('05',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c05:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labels)==n and len({x[3]for x in labels})==n and all(x[1].startswith('5.')for x in labels))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
# Independently integrate initial tangential motion in dimensionless GM=R=1 units.
def orbit(t,z,drag=0,k=0):
 r=np.linalg.norm(z[:2]);return [z[2],z[3],*(-z[:2]/r**3-drag*z[2:]+k*z[:2])]
for lam in [.6,1,math.sqrt(1.5),math.sqrt(2),1.7]:
 sol=solve_ivp(orbit,[0,1],[1,0,0,lam],rtol=2e-11,atol=2e-12,max_step=.005)
 z=sol.y.T;r=np.linalg.norm(z[:,:2],axis=1);h=z[:,0]*z[:,3]-z[:,1]*z[:,2];E=(z[:,2:]**2).sum(axis=1)/2-1/r
 check(f'tangential launch {lam:g} energy and momentum',max(np.max(abs(h-lam)),np.max(abs(E-(lam*lam/2-1))))<1e-8)
 ecc=np.column_stack([z[:,3]*h,-z[:,2]*h])-z[:,:2]/r[:,None]
 check(f'tangential launch {lam:g} Runge Lenz vector',np.max(abs(ecc-np.array([lam*lam-1,0])))<1e-8)
# Linear central force is an exact oscillator in Cartesian coordinates.
t=np.linspace(0,2*math.pi,150);A=2.3;C=1.2;x=A*np.cos(t);y=C*np.sin(t);vx=-A*np.sin(t);vy=C*np.cos(t)
check('Hooke orbit energy and angular momentum',np.ptp((vx*vx+vy*vy+x*x+y*y)/2)<1e-12 and np.ptp(x*vy-y*vx)<1e-12)
check('Hooke radius repeats after half revolution',np.max(abs(x*x+y*y-(A*np.cos(t+math.pi))**2-(C*np.sin(t+math.pi))**2))<1e-12)
for ratio in [.01,.2,.9,.999]:
 direct=quad(lambda s:1/math.sqrt(2*(1/s-1)),ratio,1,epsabs=1e-11)[0]
 closed=(math.acos(math.sqrt(ratio))+math.sqrt(ratio*(1-ratio)))/math.sqrt(2)
 check(f'radial fall time to {ratio:g}',abs(direct-closed)<2e-9)
check('radial fall centre time',abs(quad(lambda eta:math.sqrt(2)*math.cos(eta)**2,0,math.pi/2)[0]-math.pi/math.sqrt(8))<1e-12)
for R2 in [1.01,2,20]:
 a=(1+R2)/2;vp=math.sqrt(2-1/a);va=math.sqrt(2/R2-1/a)
 check(f'transfer R2={R2:g} same ellipse invariants',abs(vp-R2*va)<1e-12 and abs(vp*vp/2-1-(va*va/2-1/R2))<1e-12)
 check(f'transfer R2={R2:g} both impulses prograde',vp>1 and va<1/math.sqrt(R2))
# Halley numerical calculation from original period, not rounded diagram parameters.
a=76.1**(2/3);e=1-.590/a;p=a*(1-e*e);th=math.radians(72);r=p/(1+e*math.cos(th));U=2*math.pi/math.sqrt(p)
vr=U*e*math.sin(th);vt=U*(1+e*math.cos(th));speed=math.hypot(vr,vt);alpha=math.degrees(math.atan2(vt,vr));psi=math.degrees(math.atan2(U*(e+math.cos(th)),-U*math.sin(th)))
check('Halley rounded radius and speed',abs(r-.8936)<5e-5 and abs(speed*1.5e8/(365.25*86400)-44.1)<.05)
check('Halley angle reference and quadrant',abs(alpha-54.7)<.05 and abs(psi-126.7)<.05 and abs(psi-72-alpha)<1e-12)
check('Halley velocity triangle actual scale',np.linalg.norm(np.array([.49737,1.53082])-.3*vr*np.array([math.cos(th),math.sin(th)]))<.0006 and np.linalg.norm(np.array([-1.66393,2.23307])-np.array([.49737,1.53082])-.3*vt*np.array([-math.sin(th),math.cos(th)]))<.0006)
for delta in [0,.3,1.4,1.5,1.8]:
 M=2.;m=1.;v2=M+m;mu=M+m-delta;energy=v2/2-mu;h2=v2;ep=math.sqrt(max(0,1+2*energy*h2/mu**2))
 check(f'mass loss {delta:g} eccentricity',abs(ep-delta/mu)<1e-12)
 check(f'mass loss {delta:g} bound threshold',(energy<0)==(delta<(M+m)/2))
 if energy<0:
  aa=-mu/(2*energy);check(f'mass loss {delta:g} explosion remains pericentre',abs(aa*(1-ep)-1)<1e-12)
# Differential cross section from numerical derivative of b(chi).
ag=.2
for chi in [.2,.7,2.4]:
 eps=1e-6;b=ag/math.tan(chi/2);db=(ag/math.tan((chi+eps)/2)-ag/math.tan((chi-eps)/2))/(2*eps)
 numeric=b*abs(db)/math.sin(chi);formula=(ag/2)**2/math.sin(chi/2)**4
 check(f'cross section Jacobian chi {chi:g}',abs(numeric/formula-1)<1e-8)
for ag in [.0001,.05,2.]:
 rs=1.;outer=20.;numeric=quad(lambda b:2*math.pi*b*(1-math.cos(2*math.atan(ag/b))),rs,outer,epsabs=1e-11)[0]
 exact=2*math.pi*ag**2*math.log((outer**2+ag**2)/(rs**2+ag**2))
 check(f'exact longitudinal momentum integral ag={ag:g}',abs(numeric-exact)<1e-10)
check('small angle integral logarithmic limit',abs((2*math.pi*1e-8*math.log((400+1e-8)/(1+1e-8)))/(4*math.pi*1e-8*math.log(20))-1)<2e-9)
# Integrate nearly circular perturbed orbit; measure radial oscillation period.
k=.002;Om=math.sqrt(1-k);kap=math.sqrt(1-4*k);small=1e-5
sol=solve_ivp(lambda t,z:orbit(t,z,k=k),[0,10],[1+small,0,0,Om/(1+small)],rtol=2e-12,atol=2e-13,max_step=.01,dense_output=True)
check('perturbed circular radial frequency from full trajectory',abs(np.linalg.norm(sol.sol(2*math.pi/kap)[:2])-(1+small))<2e-9)
check('precession first order coefficient',abs((math.sqrt(1-1e-7)-math.sqrt(1-4e-7))/1e-7-1.5)<3e-7)
# Weak drag: period-average energy loss and nearly fixed eccentricity.
ecc0=.4;rp=1-ecc0;vperi=math.sqrt((1+ecc0)/(1-ecc0));drag=1e-6
sol=solve_ivp(lambda t,z:orbit(t,z,drag=drag),[0,2*math.pi],[rp,0,0,vperi],rtol=2e-12,atol=2e-13,max_step=.005)
z=sol.y[:,-1];rr=np.linalg.norm(z[:2]);EE=np.dot(z[2:],z[2:])/2-1/rr;hh=z[0]*z[3]-z[1]*z[2];eccend=math.sqrt(1+2*EE*hh**2)
check('weak drag orbit average energy',abs((EE+.5)/(drag*2*math.pi)+1)<1e-4)
check('weak drag exact angular momentum decay',abs(hh-math.sqrt(1-ecc0**2)*math.exp(-drag*2*math.pi))<1e-10)
check('weak drag eccentricity has no secular first order change',abs(eccend-ecc0)<2e-9)
# Read every stored trajectory, checking its actual coordinates against its conic.
diagrams=(B/'chapters/ch05-diagrams.tex').read_text()
def arrays(name):
 text=diagrams.split('\\newcommand{\\'+name+'}',1)[1].split('\\newcommand',1)[0]
 return [np.array([(float(x),float(y))for x,y in re.findall(r'\((-?[\d.]+),(-?[\d.]+)\)',s)])for s in re.findall(r'plot coordinates \{([^}]+)\}',text)]
def conic(name,idx,p,ex,ey,tol=3e-5):
 pts=arrays(name)[idx];res=np.linalg.norm(pts,axis=1)+ex*pts[:,0]+ey*pts[:,1]-p
 check(name+f' actual coordinate array {idx}',np.max(abs(res))<tol)
conic('figCentralStates',0,1.6,1,math.sqrt(5.25))
conic('figGravityScattering',0,1.6,1,math.sqrt(5.25))
conic('figHalleyOrbit',0,1.1606,.96715,0)
conic('figLRLGeometry',0,1.6,.6,0)
conic('figApsidalAdvance',0,2,.18,0)
conic('figApsidalAdvance',1,2,.18*math.cos(math.radians(24)),.18*math.sin(math.radians(24)))
for i,scale in enumerate([1,.75,.5]):conic('figDampedOrbit',i,2.4*scale,.42,0)
power=arrays('figPowerLawEffective')
for i,func in enumerate([lambda r:2.5/r**2-(5/3)/r**3,lambda r:1/r**2-2/r,lambda r:.275*(r*r+1/r**2)]):
 pts=power[i];check(f'power-law effective potential points {i}',np.max(abs(pts[:,1]-func(pts[:,0])))<1e-5)
grazing=(B/'chapters/ch05-examples.tex').read_text().split('b_{\\max}/R_*',1)[0]
pts=np.array([(float(x),float(y))for x,y in re.findall(r'\((-?[\d.]+),(-?[\d.]+)\)',re.findall(r'plot coordinates \{([^}]+)\}',grazing)[0])])
check('grazing hyperbola all coordinates',np.max(abs(np.linalg.norm(pts,axis=1)+pts[:,0]+2.4*pts[:,1]-3.6))<3e-6)
normal=pts[-1]/np.linalg.norm(pts[-1]);tangent=np.array([normal[1]+2.4,-(normal[0]+1)])
check('grazing endpoint is surface tangent',abs(np.linalg.norm(pts[-1])-1)<1e-6 and abs(np.dot(normal,tangent))<2e-6)
report=dict(status='passed'if all(x['passed']for x in checks)else'failed',checks=len(checks),failed=[x['name']for x in checks if not x['passed']],results=checks)
(R/'ch05-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report['status'],len(checks),'checks');sys.exit(0 if report['status']=='passed'else 1)
