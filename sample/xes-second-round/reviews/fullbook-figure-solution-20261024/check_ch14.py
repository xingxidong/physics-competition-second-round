"""Independent electrostatics, energy, projection, orbit and real-anchor checks."""
from pathlib import Path
import math,re,json,sys
import numpy as np
import sympy as s
from scipy.integrate import quad
R0=Path(__file__).resolve().parent;B=R0.parents[1];W=B.parents[1]
sys.path.insert(0,str(R0));from build_scope import work_for
checks=[]
def check(name,ok):
 checks.append(dict(name=name,passed=bool(ok)))
 if not ok:print('FAILED',name)
def close(name,a,b,tol=1e-9):check(name,abs(float(a)-float(b))<tol)
def group_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
def clean(t):
 t=re.sub(r'\\begin\{solution\}.*?\\end\{solution\}','',t,flags=re.S)
 for macro,ng in [(r'\rTwoFourteenFigure',2),(r'\FullFourteenBindNextFigure',1)]:
  while macro in t:
   a=t.index(macro);b=a+len(macro)
   for _ in range(ng):b=group_end(t,b)
   t=t[:a]+t[b:]
 t=re.sub(r'\\FullFourteen[A-Za-z]+Q\b','',t)
 return re.sub(r'\s+','',t)
def questions(t):
 out={}
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=group_end(body,0)
  label=re.search(r'\\label\{([^}]+)\}',body[p:]);assert label
  out[label[1]]=(body[:p],clean(body[p:]))
 return out
before={};after={}
for p in (B/'chapters').glob('ch14*.tex'):
 old=R0/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all thirty-five original questions retained',len(before)==35 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body==after[lab][1])
for mode,n in [('lecture',70),('training',25)]:
 work=work_for('14',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c14:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all q/s anchors real and unique',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('14.')for x in labs))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
pi=math.pi;eps=8.8541878128e-12;ke=1/(4*pi*eps)
x,y,z=s.symbols('x y z',real=True);r=s.symbols('r',positive=True)
for L,a in [(1.,.3),(2.,1.),(.2,3.)]:
 f=quad(lambda u:a/(u*u+a*a)**1.5,-L,L)[0];phi=quad(lambda u:1/math.sqrt(u*u+a*a),-L,L)[0]
 close(f'finite rod field L={L} a={a}',f,2*L/(a*math.sqrt(L*L+a*a)))
 close(f'finite rod potential L={L} a={a}',phi,2*math.asinh(L/a))
close('graded ball charge direct shell integral',quad(lambda r:4*pi*r**3,0,1)[0],pi)
close('graded ball assembly energy scaled',quad(lambda r:4*r**6,0,1)[0],4/7)
close('graded ball inside field energy',quad(lambda r:.5*r**6,0,1)[0],1/14)
close('graded ball outside field energy',quad(lambda r:.5/r**2,1,np.inf)[0],.5)
close('graded ball inside fraction',float(s.Rational(1,14)/s.Rational(4,7)),1/8)
for zz in [-3.,-.1,.1,3.]:
 direct=quad(lambda ss:ss/math.sqrt(ss*ss+zz*zz),0,1)[0]
 close('disk axis potential z='+str(zz),direct,math.sqrt(1+zz*zz)-abs(zz))
 E=quad(lambda ss:zz*ss/(ss*ss+zz*zz)**1.5,0,1)[0]
 close('disk axis field z='+str(zz),E,math.copysign(1,zz)-zz/math.sqrt(1+zz*zz))
for theta in [0.,.5,1.2,pi/2]:
 moment=quad(lambda psi:3*(math.sin(theta)*math.cos(psi))**2-1,0,2*pi)[0]/(2*pi)
 close('disk angular quadrupole factor theta='+str(theta),moment,-(3*math.cos(theta)**2-1)/2)
close('disk radial second moment',quad(lambda ss:2*ss**3,0,1)[0],.5)
rr=np.array([.7,-.3,.5]);d=np.array([.2,.1,-.15])
check('cavity field independent point position',np.allclose(rr-(rr-d),d))
for rr in [np.array([0.,0.,0.]),np.array([.3,.1,-.2])]:
 phi=(3*4-np.dot(rr,rr))-(3*.4**2-np.dot(rr-d,rr-d))
 close('cavity potential expanded '+str(rr),phi,3*(4-.4**2)+np.dot(d,d)-2*np.dot(rr,d))
close('shell expansion energy work',.5-.25,.25)
close('shell pressure surface virtual work',4*pi*(1/(32*pi*pi)),1/(8*pi))
potential=-x-(x*x-y*y)/2;E=-s.Matrix([s.diff(potential,u)for u in[x,y,z]])
check('response exterior field divergence zero',sum(s.diff(E[j],u)for j,u in enumerate([x,y,z]))==0)
induced=-sum(v*v for v in E)/2
check('induced force x exact',s.simplify(-s.diff(induced,x)-(1+x))==0)
check('induced force y exact',s.simplify(-s.diff(induced,y)-y)==0)
theta=pi/4;phi=math.radians(50)
pa=np.array([math.sin(theta),0,math.cos(theta)]);pb=np.array([math.sin(theta)*math.cos(phi),math.sin(theta)*math.sin(phi),math.cos(theta)])
close('two tilted dipoles equal true magnitude',np.linalg.norm(pa),np.linalg.norm(pb))
close('two tilted dipoles equal polar angle',pa[2],pb[2])
close('tilted interaction tensor versus angles',pa@pb-3*pa[2]*pb[2],math.sin(theta)**2*math.cos(phi)-2*math.cos(theta)**2)
close('tilted field magnitude',np.linalg.norm(np.array([-pa[0],0,2*pa[2]])),math.sqrt(1+3*math.cos(theta)**2))
close('tilted Q projected B x',1.4*pb[0],.63633,.00001)
close('tilted Q projected B z',1.4*pb[2],.98995,.00001)
close('uniform polarization zero total charge angular',quad(lambda t:math.cos(t)*math.sin(t),0,pi)[0],0)
close('uniform polarization dipole angular moment',quad(lambda t:math.cos(t)**2*math.sin(t),0,pi)[0],2/3)
close('uniform polarization exterior angular energy',2*pi*quad(lambda t:(1+3*math.cos(t)**2)*math.sin(t),0,pi)[0],8*pi)
close('uniform polarization interior total energy ratio',s.Rational(1,18)/s.Rational(1,6),1/3)
close('uniform polarization exterior total energy ratio',s.Rational(1,9)/s.Rational(1,6),2/3)
close('ring line total force kernel',quad(lambda u:u/(1+u*u)**1.5,0,np.inf)[0],1)
for L in [.5,2,100]:close('ring line finite potential kernel L='+str(L),quad(lambda u:1/math.sqrt(1+u*u),0,L)[0],math.asinh(L))
rt,tt=s.symbols('rt tt',positive=True)
psi=(rt**2/2-1/rt)*s.sin(tt)**2
check('opposed dipole flux radial',s.simplify(s.diff(psi,tt)/(rt**2*s.sin(tt))-(1-2/rt**3)*s.cos(tt))==0)
check('opposed dipole flux polar',s.simplify(-s.diff(psi,rt)/(rt*s.sin(tt))+(1+1/rt**3)*s.sin(tt))==0)
close('opposed dipole separatrix radius',(2**(1/3))**3,2,1e-8)
close('triangle pair energy',1-2-2,-3)
close('triangle move external work',1-(-3),4)
close('cube centered six face flux sum',sum([1/6]*6),1)
for a in [.1,1,3]:close('screened continuous charge through radius '+str(a),quad(lambda u:-math.exp(-u),0,a)[0],math.exp(-a)-1)
close('screened continuous total charge',quad(lambda u:-math.exp(-u),0,np.inf)[0],-1)
H=s.hessian(x*x+y*y-2*z*z,[x,y,z]);check('quadratic potential Hessian trace zero',s.trace(H)==0)
for th in [.01,.7,pi-.01]:
 close('arc center field projection theta='+str(th),quad(lambda p:-math.cos(p),-th,th)[0],-2*math.sin(th))
close('decreasing sphere total charge coefficient',quad(lambda r:(1-r*r)*r*r,0,1)[0],2/15)
rmax=math.sqrt(5)/3
close('decreasing sphere peak field',rmax/3-rmax**3/5,2*math.sqrt(5)/27)
check('decreasing sphere global peak exceeds surface',2*math.sqrt(5)/27>2/15)
phiin=s.Rational(1,4)-r*r/6+r**4/20
check('decreasing sphere potential negative derivative',s.simplify(-s.diff(phiin,r)-(r/3-r**3/5))==0)
for a in [.2,.5,.9]:
 C=(1-a**3)/3;v=lambda r:(1.5-r*r/2-a**3/r)/3
 close('thick shell inner potential boundary a='+str(a),v(a),(1-a*a)/2)
 close('thick shell outer potential boundary a='+str(a),v(1),C)
 close('thick shell layer derivative a='+str(a),float(-s.diff((s.Rational(3,2)-r*r/2-a**3/r)/3,r).subs(r,.5*(1+a))),(.5*(1+a)-a**3/(.5*(1+a))**2)/3)
for xx in [-2.,-1.,-.5,.5,1.,2.]:
 e=max(-1,min(1,xx));phi=-xx*xx/2 if abs(xx)<=1 else -abs(xx)+.5
 close('slab potential continuity branch x='+str(xx),phi,-quad(lambda u:max(-1,min(1,u)),0,xx,points=[u for u in [-1,1]if min(0,xx)<u<max(0,xx)])[0],1e-8)
close('cylinder axis surface voltage',1e-6*.02**2/(4*eps),11.2941,.0001)
for xx in [-1,1]:
 for yy in [-1,1]:close('cross planes field equipotential orthogonal '+str((xx,yy)),np.dot([xx,-yy],[1,xx*yy]),0)
for zz in [2.,4.,10.]:close('quadrupole axial rational reduction z='+str(zz),1/(zz-1)+1/(zz+1)-2/zz,2/(zz*(zz*zz-1)))
close('charged dipole translated origin',3-1,2)
close('neutral dipole translated origin',3-0,3)
ringphi=1-z*z/2+(x*x+y*y)/4;check('ring center potential Laplacian',sum(s.diff(ringphi,u,2)for u in[x,y,z])==0)
close('uniform ball field energy interior',quad(lambda r:.5*r**4,0,1)[0],.1)
close('uniform ball assembly energy',quad(lambda r:3*r**4,0,1)[0],.6)
close('uniform ball numerical total energy',.6*ke*(5e-9)**2/.05,2.69627e-6,1e-11)
close('shell contraction work',1-.5,.5)
close('shell contraction pressure factor',1/.5**4,16)
close('radial polarization total bound charge',-3*4*pi/3+4*pi,0)
close('radial polarization energy coefficient',2*pi*quad(lambda r:r**4,0,1)[0],2*pi/5)
close('radial polarization potential continuity',float((r*r-1).subs(r,1))/2,0)
close('cavity field numerical total',20000+3e-7/(3*eps),31294.1,.1)
close('cavity field diagram sum scaled',2+1.12941,3.12941)
for sign in [-1,1]:
 U=-2*sign/r**3;force=-s.diff(U,r)
 close('coaxial dipole force sign '+str(sign),force.subs(r,1),-6*sign)
for delta in [1e-2,1e-4,1e-7]:close('sector common cutoff cancellation '+str(delta),-math.log(2.4/delta)+math.log(1.6/delta),math.log(1.6/2.4))
for L in [1e3,1e5]:close('opposite lines same cutoff '+str(L),math.asinh(L/1.1)-math.asinh(L/1.7),math.log(1.7/1.1),1e-6)
for alpha in [.1,.3,.7,1.2,1.55]:
 us=[np.array([math.sin(alpha)*math.cos(2*pi*j/3),math.sin(alpha)*math.sin(2*pi*j/3),math.cos(alpha)])for j in range(3)]
 normals=[np.cross(us[j],us[(j+1)%3])for j in range(3)]
 beta=math.acos((3*math.cos(alpha)**2-1)/2)
 boundary=.5*sum(beta*np.cross(us[j],us[(j+1)%3])[2]/math.sin(beta)for j in range(3))
 def projected(phi):
  limits=[math.atan2(n[2],-(n[0]*math.cos(phi)+n[1]*math.sin(phi)))for n in normals if n[0]*math.cos(phi)+n[1]*math.sin(phi)<0]
  return .5*math.sin(min(limits+[pi/2]))**2
 direct=quad(projected,0,2*pi,points=[2*pi/3,4*pi/3],epsabs=1e-10)[0]
 close('trihedron boundary versus independent solid angle integral alpha='+str(alpha),boundary,direct,1e-8)
 close('trihedron closed angular coefficient alpha='+str(alpha),boundary,3*math.sqrt(3)*beta*math.sin(alpha)**2/(4*math.sin(beta)))
for t in [0.,.5,2.,5.]:
 sx=math.cos(t);sy=math.sin(t);rq=np.array([.5*(1+sx),.5*(t+sy)]);rc=np.array([.5*(1-sx),.5*(t-sy)])
 check('moving ring trajectory sum and difference t='+str(t),np.allclose(rq-rc,[sx,sy])and np.allclose((rq+rc)/2,[.5,t/2]))
potential=-x-y/s.sqrt(2)/(x*x+y*y+z*z)**s.Rational(3,2)
at={x:s.sqrt(s.Rational(2,3)),y:1/s.sqrt(3),z:0}
check('perpendicular dipole zero gradient',all(s.simplify(s.diff(potential,u).subs(at))==0 for u in[x,y,z]))
H=s.simplify(s.hessian(potential,[x,y,z]).subs(at)*s.sqrt(6));expected=s.Matrix([[-7,-2*s.sqrt(2),0],[-2*s.sqrt(2),4,0],[0,0,3]])
check('perpendicular dipole full Hessian',H==expected)
check('perpendicular dipole trace zero',s.trace(H)==0)
angle=math.atan((3*math.sqrt(17)-11)/(4*math.sqrt(2)));u=np.array([math.sin(angle),-math.cos(angle)]);v=np.array([math.cos(angle),math.sin(angle)])
A=np.array(expected[:2,:2]).astype(float)
close('saddle positive principal direction',u@A@u,1.5*(-1+math.sqrt(17)))
close('saddle negative principal direction',v@A@v,1.5*(-1-math.sqrt(17)))
close('saddle orthogonal principal axes',u@v,0)
close('saddle rotation degrees',math.degrees(angle),13.61,.01)
close('hemisphere center angular field',2*pi*quad(lambda t:math.cos(t)*math.sin(t),0,pi/2)[0],pi)
close('hemiball center potential radial integral',quad(lambda r:r,0,1)[0],.5)
close('drawn scattering deflection',math.degrees(2*math.atan(.6)),61.927513,.000001)
close('drawn scattering outgoing tangent ratio',6.5625/3.5,math.tan(2*math.atan(.6)))
for e in [1.01,1.5,3.,10.,100.]:
 nu=math.acos(-1/e);direct=quad(lambda t:(1+e*math.cos(t))**2,-nu,nu)[0]
 close('hyperbolic radiation angular integral e='+str(e),direct,(2+e*e)*nu+3*math.sqrt(e*e-1),1e-8)
for kappa in [.1,.6,2.]:
 ell=1/kappa;e=math.sqrt(1+1/kappa**2);rmin=ell/(1+e)
 close('hyperbola eccentricity energy relation kappa='+str(kappa),kappa*kappa*(e*e-1)/2,.5)
 close('hyperbola pericenter energy kappa='+str(kappa),1/(2*rmin*rmin)-kappa/rmin,.5)
close('weak radiation straight path integral',quad(lambda t:1/(1+t*t)**2,-np.inf,np.inf)[0],pi/2)
close('induced scatter straight path integral',quad(lambda t:1/(1+t*t)**3,-np.inf,np.inf)[0],3*pi/8)
close('induced scatter angular impulse coefficient',2*3*pi/8,3*pi/4)
check('induced dipole energy force power',s.simplify(-s.diff(-1/(2*r**4),r)+2/r**5)==0)
report=dict(chapter='14',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R0/'ch14-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
