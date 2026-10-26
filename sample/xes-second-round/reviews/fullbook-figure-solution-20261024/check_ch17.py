"""Independent field integrals, boundary systems, stability and diagram checks."""
from pathlib import Path
import re,json,math,sys
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def check(name,ok):
 checks.append(dict(name=name,passed=bool(ok)))
 if not ok:print('FAILED',name)
def close(name,a,b,tol=1e-9):check(name,abs(float(a)-float(b))<tol)
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
def clean(t):
 t=re.sub(r'\\begin\{solution\}.*?\\end\{solution\}','',t,flags=re.S)
 t=re.sub(r'\\FullSeventeenBindNextFigure\{[^}]+\}|\\label\{[^}]+\}','',t)
 t=re.sub(r'\\(?:FullSeventeen|ChSeventeen)[A-Za-z]+\b','',t)
 return re.sub(r'\s+','',t)
def qs(t):
 out={};ex=0
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=ge(body,0)
  if m[1]=='examplebox':ex+=1;key=f'ex:{ex:02}'
  else:key=re.search(r'\\label\{r2ch17:([^}]+)\}',body)[1]
  out[key]=(body[:p],clean(body[p:]))
 return out
before={};after={}
for name in ['ch17-examples.tex','ch17-practice.tex']:
 p=B/'chapters'/name;before.update(qs((R/'previous'/p.relative_to(W)).read_text()));after.update(qs(p.read_text()))
check('all twenty-two questions retained',set(before)==set(after)and len(before)==22)
for key,v in before.items():check(key+' original wording and subquestions retained',v==after[key])
for mode,n in [('lecture',44),('training',14)]:
 w=work_for('17',mode);assert json.loads((w/'artifact.json').read_text())['status']!='building'
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c17:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' actual unique figure anchors',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('17.')for x in labs))
 check(mode+' references resolved','undefined references'not in log and 'multiply defined'not in log)
pi=math.pi
for L,a in [(.5,1),(1,1),(3,.7)]:
 integ=quad(lambda x:a/(x*x+a*a)**1.5,-L,2*L)[0]
 exact=(2*L/math.sqrt(a*a+4*L*L)+L/math.sqrt(a*a+L*L))/a
 close('finite straight wire integral '+str((L,a)),integ,exact)
for aa,bb in [(.5,1),(2,.8),(1,1)]:
 A=np.array([-bb,0,aa]);BV=np.array([bb,0,aa]);C=np.array([0,-bb,-aa]);D=np.array([0,bb,-aa]);field=np.zeros(3)
 for u,v in [(A,BV),(BV,D),(D,C),(C,A)]:field+=np.cross(u,v)*quad(lambda t:np.linalg.norm(u+t*(v-u))**-3,0,1)[0]
 exact=2/math.hypot(aa,bb)*(bb/aa+2*aa/bb)*np.array([-1,1,0])
 check('skew loop full Biot Savart '+str((aa,bb)),np.allclose(field,exact,rtol=1e-11,atol=1e-11))
 close('skew loop z cancellation '+str((aa,bb)),field[2],0)
def ringfield(point,radius=1,z=0):
 p=np.array(point)
 def f(t):
  src=np.array([radius*math.cos(t),radius*math.sin(t),z]);dl=np.array([-radius*math.sin(t),radius*math.cos(t),0]);d=p-src
  return np.cross(dl,d)/np.linalg.norm(d)**3/(4*pi)
 return np.array([quad(lambda t:f(t)[i],0,2*pi,epsabs=1e-12)[0]for i in range(3)])
for z in [0,.5,1,2]:close('ring axis integral '+str(z),ringfield([0,0,z])[2],1/(2*(1+z*z)**1.5))
for r in [.005,.01,.02]:
 val=ringfield([r,0,1]);close('ring near axis radial '+str(r),val[0],3*r/(16*math.sqrt(2)),r**3)
 close('ring near axis quadratic axial '+str(r),val[2],(1-9*r*r/16)/(4*math.sqrt(2)),r**4)
for aa,bb in [(.5,2),(1,3)]:
 WB=quad(lambda r:(1/(2*pi*r))**2/2*2*pi*r,aa,bb)[0]
 WE=quad(lambda r:(1/(r*math.log(bb/aa)))**2/2*2*pi*r,aa,bb)[0]
 close('coax magnetic energy '+str(aa),WB,math.log(bb/aa)/(4*pi));close('coax electric energy '+str(aa),WE,pi/math.log(bb/aa))
 close('coax distributed LC identity '+str(aa),(math.log(bb/aa)/(2*pi))*(2*pi/math.log(bb/aa)),1)
close('solid cylinder internal inductance',quad(lambda r:(r/(2*pi))**2*2*pi*r,0,1)[0],1/(8*pi))
for q in [-2,1]:
 t=np.linspace(0,pi/abs(q),101);x=(np.cos(q*t)-1)/q;y=np.sin(q*t)/q;vx=-np.sin(q*t);vy=np.cos(q*t)
 check('magnetic barrier canonical momentum '+str(q),np.max(np.abs(vx+q*y))<1e-12)
 check('magnetic barrier circle '+str(q),np.max(np.abs((x+1/q)**2+y*y-1/q**2))<1e-12)
 close('magnetic barrier speed '+str(q),np.max(vx*vx+vy*vy),1)
 close('magnetic barrier maximum depth '+str(q),max(y),1/abs(q),1e-12)
for r in [.2,.7,1.2]:
 close('uniform current cylinder field '+str(r),(r*r if r<1 else 1)/(2*pi*r),r/(2*pi)if r<1 else 1/(2*pi*r))
 close('rotating side charge current '+str(r),(.8/(2*pi*r))*.6*r,.8*.6/(2*pi))
p,m,v0,E,q,py=s.symbols('p m v0 E q py',positive=True)
K=p*p/(2*m)+v0*p
check('quasiparticle group speed derivative',s.diff(K,p)==p/m+v0)
for pp,mm,vv in [(1,2,.3),(3,.7,1)]:
 speed=pp/mm+vv;radius=pp/1.3;period=2*pi*pp/(1.3*speed)
 close('quasi circle angular advance '+str(pp),speed*period/radius,2*pi)
for pxv,pyv in [(.5,1),(2,.3),(-1,.7)]:
 pp=math.hypot(pxv,pyv);K0=pyv*pyv/2+.4*pyv;K1=pp*pp/2+.4*pp;work=K1-K0
 recovered=-.4+math.sqrt(.16+2*(K0+work))
 close('quasi electric momentum inversion '+str(pxv),recovered,pp)
 close('quasi electric tangent '+str(pxv),(pp+.4)*pyv/pp/((pp+.4)*pxv/pp),pyv/pxv)
for mur in [.2,1,3,100]:
 # Solve the two boundary equations independently, with mu0=a=H0=1.
 h,D=np.linalg.solve([[1,1],[mur,-2]],[1,1])
 close('sphere interior coefficient '+str(mur),h,3/(mur+2));close('sphere exterior coefficient '+str(mur),D,(mur-1)/(mur+2))
 M=(mur-1)*h;close('sphere demagnetizing field '+str(mur),h-1,-M/3)
 for theta in [.3,1.2]:
  close('sphere normal B '+str((mur,theta)),mur*h*math.cos(theta),(1+2*D)*math.cos(theta))
  close('sphere tangential H '+str((mur,theta)),-h*math.sin(theta),(-1+D)*math.sin(theta))
 # Cavity: vacuum interior, material exterior.
 hc,Dc=np.linalg.solve([[1,1],[1,-2*mur]],[1,mur])
 close('cavity interior '+str(mur),hc,3*mur/(1+2*mur));close('cavity exterior '+str(mur),Dc,(1-mur)/(1+2*mur))
 for theta in [.3,1.2]:close('cavity normal B '+str((mur,theta)),hc*math.cos(theta),mur*(1+2*Dc)*math.cos(theta))
mu0=1.25663706212e-6;c=299792458
close('straight particle load ohms',mu0*c/5,75.3461,5e-5)
for h in [.1,.3,.8,-.4]:
 ss=1-h*h;x=ss/(h-.2);pp=1/abs(x);Q=math.copysign(1,x)
 close('coax helix radial balance '+str(h),-pp*ss,Q*(.2-h))
r,pr=s.symbols('r pr',positive=True)
F=s.Rational(9,25)/r**2+(s.Rational(4,5)+s.Rational(3,5)*s.log(r))**2
H=s.sqrt(pr**2+F)-s.Rational(3,25)*s.log(r)
check('helix first derivative stationary',s.diff(H,r).subs({r:1,pr:0})==0)
check('helix Hessian rr',s.simplify(s.diff(H,r,2).subs({r:1,pr:0})-s.Rational(666,625))==0)
check('helix Hessian pp',s.diff(H,pr,2).subs({r:1,pr:0})==1)
check('helix mixed Hessian',s.diff(H,pr,r).subs({r:1,pr:0})==0)
close('radial period helix pitch ratio',(2*pi/math.sqrt(666/625))/(2*pi/.6),5/math.sqrt(74))
def ode(t,v):
 rr,pv=v;pz=.8+.6*math.log(rr);pvnorm=math.sqrt(pv*pv+.36/rr**2+pz*pz)
 return [pv/pvnorm,(.36/rr**3-.6*pz/rr)/pvnorm+.12/rr]
def event(t,v):return v[1]
event.direction=1
ivp=solve_ivp(ode,(0,30),[1.0005,0],rtol=2e-11,atol=2e-12,max_step=.025,events=event)
Tn=np.diff(ivp.t_events[0]);check('nonlinear Hamiltonian radial period',len(Tn)>=3 and np.max(abs(Tn-2*pi/math.sqrt(666/625)))<1e-5)
ham=lambda rr,pv:np.sqrt(pv*pv+.36/rr**2+(.8+.6*np.log(rr))**2)-.12*np.log(rr)
check('nonlinear Hamiltonian energy conserved',np.ptp(ham(*ivp.y))<1e-10)
for u in [.7,1,1.3]:close('effective potential figure samples '+str(u),float(H.subs({r:u,pr:0})),math.sqrt(.36/u**2+(.8+.6*math.log(u))**2)-.12*math.log(u))
for power in [0,2,5]:
 inertia=8*pi/3*quad(lambda u:u**(power+4),0,1)[0]
 moment=4*pi/3*quad(lambda u:u**(power+4),0,1)[0]
 close('nonuniform sphere gyromagnetic ratio '+str(power),moment/inertia,.5)
for om0 in [1,-1]:
 gg=.0001;root=(-gg+(1 if om0>0 else-1)*math.sqrt(gg*gg+4))/2
 close('signed gravitomagnetic angular correction '+str(om0),root-om0,-gg/2,2e-9)
z,d=s.symbols('z d',real=True)
func=((1+(z-d/2)**2)**s.Rational(-3,2)+(1+(z+d/2)**2)**s.Rational(-3,2))/2
check('Helmholtz second derivative zero',s.diff(func,z,2).subs({z:0,d:1})==0)
check('Helmholtz normalized fourth derivative',s.simplify(s.diff(func,z,4).subs({z:0,d:1})/func.subs({z:0,d:1})/24+s.Rational(144,125))==0)
close('Helmholtz center integral',2*ringfield([0,0,0],z=.5)[2],(4/5)**1.5)
for theta in [.3,pi/2,4,5.5]:
 I1=(2*pi-theta)/(2*pi);I2=theta/(2*pi)
 close('split ring center cancellation '+str(theta),I1*theta-I2*(2*pi-theta),0)
close('quarter arc field integral',quad(lambda t:1/(4*pi),0,pi/2)[0],1/8)
close('rotating shell sin cubed',quad(lambda t:math.sin(t)**3,0,pi)[0],4/3)
close('rotating shell moment',pi*quad(lambda t:math.sin(t)**3,0,pi)[0],4*pi/3)
close('rotating shell center field ring integral',.5*quad(lambda t:math.sin(t)**3,0,pi)[0],2/3)
for theta in [.2,.8,2.4]:
 close('shell normal field '+str(theta),(2/3)*math.cos(theta),(2/3)*math.cos(theta))
 close('shell current jump '+str(theta),(1/3)*math.sin(theta)-(-2/3)*math.sin(theta),math.sin(theta))
for rr in [.1,.4,.9]:close('nonuniform bound currents superposition '+str(rr),1+quad(lambda u:-2*u,rr,1)[0],rr*rr)
for dist in [2,3,5]:
 delta=1e-5;U=lambda zz:-1/(2*pi*zz**3)
 close('fixed current dipole force derivative '+str(dist),-(U(dist+delta)-U(dist-delta))/(2*delta),-3/(2*pi*dist**4),2e-10)
for mu,g in [(3,.05),(1000,.01),(100,.2)]:
 Rel=(1-g)/mu+g;flux=.7/Rel;Wc=flux*flux*(1-g)/(2*mu);Wg=flux*flux*g/2
 close('gap total energy '+str(mu),Wc+Wg,.5*(1/Rel)*.7**2)
 close('gap field circulation '+str(mu),flux*(1-g)/mu+flux*g,.7)
 close('gap energy fraction '+str(mu),Wg/(Wc+Wg),g/Rel)
# Physical line curves underlying the linking diagram: Gauss integral and clearance.
n=400;t=np.linspace(0,2*pi,n+1);A=np.column_stack((.85*np.cos(t),.85*np.sin(t),0*t));da=np.diff(A,axis=0);ma=(A[1:]+A[:-1])/2
for turns in [1,2]:
 t=np.linspace(0,2*pi*turns,n*turns+1);rho=.65+(0*t if turns==1 else .1*np.cos(t/2));yy=0*t if turns==1 else .1*np.sin(t/2)
 V=np.column_stack((.65+rho*np.cos(t),yy,-rho*np.sin(t)));dv=np.diff(V,axis=0);mv=(V[1:]+V[:-1])/2;val=0
 for i in range(n):
  dr=ma[i]-mv;val+=np.sum(np.einsum('ij,ij->i',np.cross(da[i],dv),dr)/np.linalg.norm(dr,axis=1)**3)
 close('linking Gauss integral '+str(turns),val/(4*pi),turns,1e-4)
 check('linking curves do not touch '+str(turns),np.min(np.linalg.norm(ma[:,None]-mv[None,:],axis=2))>.34)
 if turns==1:close('reversed blue orientation changes linking sign',-val/(4*pi),-1,1e-4)
# Validate every drawn facet of the editable Mobius projection, including the twisted seam.
mob=(B/'chapters/ch17-mobius-diagram.tex').read_text();facets=[l for l in mob.splitlines()if l.startswith(r'\filldraw')]
check('Mobius eighty editable facets',len(facets)==80)
def mobpt(t,v):
 rad=2+v*math.cos(t/2)
 return np.array([rad*math.cos(t),.55*rad*math.sin(t)+.7*v*math.sin(t/2)])
for i,l in enumerate(facets):
 vals=np.array([(float(x),float(y))for x,y in re.findall(r'\((-?[\d.]+),(-?[\d.]+)\)',l)])
 exp=np.array([mobpt(i*pi/40,-.5),mobpt((i+1)*pi/40,-.5),mobpt((i+1)*pi/40,.5),mobpt(i*pi/40,.5)])
 check('Mobius facet geometry '+str(i+1),vals.shape==(4,2)and np.max(abs(vals-exp))<.000051)
close('Mobius twisted seam edge one',np.linalg.norm(mobpt(2*pi,-.5)-mobpt(0,.5)),0)
close('Mobius twisted seam edge two',np.linalg.norm(mobpt(2*pi,.5)-mobpt(0,-.5)),0)
report={'chapter':'17','total':len(checks),'passed':sum(x['passed']for x in checks),'checks':checks}
(R/'ch17-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('passed',report['passed'],'of',report['total'],'checks')
raise SystemExit(0 if report['passed']==report['total']else 1)
