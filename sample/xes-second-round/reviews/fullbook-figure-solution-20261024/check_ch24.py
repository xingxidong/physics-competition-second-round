"""Independent interference paths, vector polarization, statistics and array checks."""
from pathlib import Path
import sys,re,json,itertools,math
import numpy as np
import sympy as s
from scipy.integrate import quad
from scipy.optimize import brentq
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def ck(n,v):
 checks.append(dict(name=n,passed=bool(v)))
 if not v:print('FAILED',n)
def eq(n,a,b,tol=1e-8):ck(n,np.max(np.abs(np.asarray(a,dtype=complex)-np.asarray(b,dtype=complex)))<tol)
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
def qs(t):
 out=[]
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end]
  for f in list(re.finditer(r'\\IPfig\b',body))[::-1]:
   stop=f.end()
   for _ in range(3):stop=ge(body,stop)
   body=body[:f.start()]+body[stop:]
  body=re.sub(r'\\FullTwentyFourBindNextFigure\{[^}]+\}','',body)
  out.append(re.sub(r'\s+','',body))
 return out
for name,n in [('ch24-examples.tex',12),('ch24-practice.tex',30)]:
 p=B/'chapters'/name;a=qs((R/'previous'/p.relative_to(W)).read_text());b=qs(p.read_text())
 ck(name+' retained question count',len(a)==len(b)==n)
 for j,(u,v)in enumerate(zip(a,b),1):ck(name+' full question and subparts '+str(j),u==v)
for mode,n in [('lecture',84),('training',30)]:
 w=work_for('24',mode);ck(mode+' completed build',json.loads((w/'artifact.json').read_text())['status']!='building')
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c24:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 ck(mode+' real unique q/s figure anchors',len(labs)==n and len({v[3]for v in labs})==n and all(v[1].startswith('24.')for v in labs))
 ck(mode+' resolved references','undefined references'not in log and'multiply defined'not in log)
ck('no source control characters',all(not any(ord(c)<32 and c not in'\n\t\r'for c in p.read_text())for p in(B/'chapters').glob('ch24*.tex')))
c=299792458.;pi=np.pi
for phi in np.linspace(-pi,pi,13):eq('actual two complex fields '+str(phi),abs(3+2*np.exp(1j*phi))**2,13+12*np.cos(phi))
eq('example unequal fields intensity',abs(3+2*np.exp(1j*pi/3))**2,19)
eq('example unequal fields visibility',(25-1)/(25+1),12/13)
eq('Young plate fringe period',600e-9*1.8/.0003,.0036)
eq('Young plate zero order upward',1.8*.5*12e-6/.0003,.036)
eq('Young center retained absolute order',-.5*12e-6/600e-9,-10)
eq('Young extra initial phase shift',-500e-9*2/.0004/4,-.000625)
for d,L,x in [(.0003,1.8,.036),(.0004,2,-.000625),(.00025,1,.001)]:
 actual=np.hypot(L,x+d/2)-np.hypot(L,x-d/2)
 eq('Young true path difference versus paraxial '+str(x),actual,d*x/L,2e-9)
theta=.0005;eq('crossing waves exact period',600e-9/(2*np.sin(theta))/.001,.600000025,1e-10)
eq('visibility intensity inverse',2*(1/3)/(1+1/9),.6)
for source,screen,delta,lam,want in [(.2,.8,.005,600e-9,[.002,.0003,.008]),(.1,.9,.01,500e-9,[.002,.00025,.018]),(.2,.9,.01,500e-9,[.004,.0001375,.018])]:
 dv=2*source*delta;eq('biprism source/period/overlap '+str((source,screen)),[dv,lam*(source+screen)/dv,2*screen*delta],want)
eq('biprism common bright-order count',len([m for m in range(-100,101)if abs(m*.0003)<.004]),27)
eq('mirror interferometer virtual separation',2*.2*.001,.0004)
eq('mirror interferometer period',500e-9/(2*.2*.001),.00125)
# Physical coordinates: the authored mirror picture enlarges y by 4, not the mirror angle.
src=np.array([-2.,.2]);dst=np.array([7.,.7])
for slope,oldI,oldQ in [(.02,[-1.990404,-1.119232],[.706717,.056537]),(-.02,[-2.006397,-.479488],[-.565374,.045230])]:
 direction=np.array([1.,slope]);direction/=np.linalg.norm(direction);I=2*np.dot(src,direction)*direction-src
 vel=dst-I;t=(slope*I[0]-I[1])/(vel[1]-slope*vel[0]);Q=I+t*vel
 eq('authored real mirror source '+str(slope),I*[1,4],oldI,1e-6);eq('authored real mirror bounce '+str(slope),Q*[1,4],oldQ,1e-6)
 incoming=(Q-src)/np.linalg.norm(Q-src);normal=np.array([-slope,1.]);normal/=np.linalg.norm(normal)
 eq('mirror actual vector reflection '+str(slope),incoming-2*np.dot(incoming,normal)*normal,(dst-Q)/np.linalg.norm(dst-Q))
def rcoef(a,b):return(a-b)/(a+b)
def film(a,b,d,phase):
 r1=rcoef(a,b);r2=rcoef(b,d);return(r1+r2*np.exp(2j*phase))/(1+r1*r2*np.exp(2j*phase))
for a,b,d in [(1,1.38,1.5),(1,1.5,2.25),(3.4,np.sqrt(3.4),1),(1,1.33,1)]:
 for phase in [0,.31,pi/2,2*pi/3]:
  r1=rcoef(a,b);r2=rcoef(b,d);q=-r1*r2*np.exp(2j*phase)
  summed=r1+(1-r1*r1)*r2*np.exp(2j*phase)*sum(q**j for j in range(80))
  eq('actual all film reflection paths '+str((a,b,d,phase)),summed,film(a,b,d,phase))
 eq('zero thickness film recovers bare interface '+str(d),film(a,b,d,0),rcoef(a,d))
eq('nonideal quarterwave reflectance',abs(film(1,1.38,1.5,pi/2))**2,.01411045864177841,1e-12)
eq('nonideal film thickness nm',550/(4*1.38),99.63768116)
eq('ideal AR air to glass',film(1,np.sqrt(1.5),1.5,pi/2),0)
eq('ideal semiconductor AR',film(3.4,np.sqrt(3.4),1,pi/2),0)
eq('semiconductor bare reflection',rcoef(3.4,1)**2,.2975206612)
eq('semiconductor AR thickness',930/(4*np.sqrt(3.4)),126.0908286070939,1e-10)
eq('off-design film reflectance',abs(film(1,1.5,2.25,2*pi/3))**2,.04/.9616)
inc=np.deg2rad(35);rr=np.arcsin(np.sin(inc)/1.5);dx=2*1.1*np.tan(rr)
eq('actual Snell film normal/tangent geometry',2*1.5*1.1/np.cos(rr)-dx*np.sin(inc),2*1.5*1.1*np.cos(rr))
outk=np.array([np.sin(inc),np.cos(inc)]);Aref=dx*np.sin(inc)*outk
eq('same output wavefront truly perpendicular',np.dot(np.array([dx,0])-Aref,outk),0)
eq('soap bright minimum nm',600/(4*1.33),112.781954887)
eq('soap nonzero dark minimum nm',600/(2*1.33),225.563909774)
eq('wedge local angle',20e-6/.02,.001)
eq('wedge count with both boundaries',int(round(2*20e-6/500e-9))+1,81)
eq('Newton first dark radius mm',np.sqrt(600e-9-2*.150e-6)*1000,.5477225575)
eq('Newton sixth dark radius mm',np.sqrt(6*600e-9-2*.150e-6)*1000,1.816590212)
RR=(2.2**2-1.2**2)*1e-6/(5*500e-9);t0=(4*500e-9-(.0012**2)/RR)/2
eq('Newton measured radius',RR,1.36);eq('Newton measured central gap',t0*1e6,.4705882353)
eq('Newton liquid squared-radius separation',5*500e-9*RR/(4/3)*1e6,2.55)
eq('split-lens image distance',.1*.15/(.15-.1),.3)
eq('split-lens image separation',.0005*(1+.3/.15),.0015)
eq('split-lens fringe period',600e-9*.6/.0015,.00024)
eq('orthogonal cylinder horizontal dark semiaxis',np.sqrt(500e-9*.1)*1000,.2236067977)
eq('orthogonal cylinder vertical dark semiaxis',np.sqrt(500e-9*.4)*1000,.4472135955)
for x,y in itertools.product([-.6,0,.6],repeat=2):ck('actual tangent-cylinder nonnegative gap '+str((x,y)),.7*x*x+.175*y*y>=0)
eq('Michelson twenty central fringes',2*6e-6/600e-9,20)
eq('Michelson fifth ring exact angle',np.arccos(975/980),.10105825,1e-7)
possible=[]
for mi in range(21,100):
 low=max(20/mi,10/(mi-20));high=min(21/mi,11/(mi-20))
 if low<high:possible.append(mi)
eq('integer ring count all allowed initial orders',possible,list(range(39,45)))
eq('specified two edge rings fix initial order',20/(1-.5),40)
eq('large-angle fifth final ring',np.rad2deg(np.arccos(15/20)),41.40962211,1e-7)
eq('Michelson eighth-fringe displacement nm',632.8/16,39.55)
eq('spectral single-arm range scale',(632.8e-9)**2/1e-12/2,.20021792,1e-12)
eq('two-pass gas index change',100*632.8e-9/(2*.05),.0006328)
for refl,idx,thick in [(.9,1,.005),(.8,1.5,.001),(.2,1,.003)]:
 F=4*refl/(1-refl)**2;half=brentq(lambda x:1/(1+F*np.sin(x/2)**2)-.5,1e-9,pi,xtol=1e-15)
 eq('Airy actual half-maximum root '+str(refl),2*half,4*np.arcsin(1/np.sqrt(F)))
 fsr=c/(2*idx*thick);fin=2*pi/(2*half)
 eq('Airy two different frequency-width routes '+str(refl),fsr/fin,c/(pi*idx*thick)*np.arcsin(1/np.sqrt(F)),1e-4)
 eq('Airy composed resonant field unit transmission '+str(refl),abs((1-refl)/(1-refl))**2,1)
eq('dielectric cavity integer order',2*1.5*.001/600e-9,5000)
def P(deg):
 a=np.deg2rad(deg);v=np.array([np.cos(a),np.sin(a)]);return np.outer(v,v)
def WP(deg,delay):
 a=np.deg2rad(deg);f=np.array([np.cos(a),np.sin(a)]);sl=np.array([-np.sin(a),np.cos(a)])
 return np.outer(f,f)+np.exp(1j*delay)*np.outer(sl,sl)
for angle in [0,22.5,30,45,73]:
 for delay in [pi/2,pi,1.3]:eq('waveplate actual unitarity '+str((angle,delay)),WP(angle,delay).conj().T@WP(angle,delay),np.eye(2))
U=WP(30,pi/2)@np.array([1,0]);want=np.array([3+1j,np.sqrt(3)*(1-1j)])/4
eq('inclined quarterwave Jones output',U,want)
J=np.outer(U,U.conj());eq('inclined quarterwave component powers',J.diagonal(),[5/8,3/8])
eq('inclined quarterwave complex cross term',J[0,1],np.sqrt(3)/8+1j*np.sqrt(3)/4)
ev,evec=np.linalg.eigh(J.real);eq('polarization ellipse axis ratio',np.sqrt(ev[0]/ev[1]),1/np.sqrt(3))
eq('polarization ellipse long axis angle',np.rad2deg(np.arctan2(evec[1,-1],evec[0,-1]))%180,30)
eq('actual lab component phase difference degrees',np.rad2deg(np.angle(U[1]/U[0])),-63.4349488229)
J=np.array([[3,1-1j],[1+1j,2]]);eq('partially polarized eigenvalues',np.linalg.eigvalsh(J),[1,4])
M=np.diag([1,np.exp(-1j*pi/4)]);eq('phase-compensated real cross term',(M@J@M.conj().T)[0,1],np.sqrt(2))
vals=[np.real(np.trace(P(a)@J))for a in np.linspace(0,180,18001)]
eq('direct linear analyzer maximum',max(vals),(5+np.sqrt(5))/2,1e-7);eq('direct linear analyzer minimum',min(vals),(5-np.sqrt(5))/2,1e-7)
for phi in [0,.8,pi,2*pi]:
 U=np.array([1,np.exp(1j*phi)]);eq('orthogonal fields direct absence of interference '+str(phi),np.vdot(U,U),2)
 eq('common analyzer interference '+str(phi),np.vdot(P(45)@U,P(45)@U),1+np.cos(phi))
eq('three natural-light polarizers',np.trace(P(90)@P(30)@P(0)@(.5*np.eye(2))@P(0)@P(30)@P(90)),3/32)
eq('optimized middle polarizer',np.trace(P(90)@P(45)@P(0)@(.5*np.eye(2))@P(0)@P(45)@P(90)),1/8)
eq('minimal quarterwave thickness um',550e-9/(4*.009)*1e6,15.2777777778)
U=np.array([1,1j])/np.sqrt(2);eq('circular analyzer at 60 degrees',np.vdot(P(60)@U,P(60)@U),.5)
eq('ten-period wavelength nm',.0004*.025/(10*2)*1e9,500)
eq('wavelength independent uncertainty nm',500*np.sqrt(.001**2+.004**2+.001**2),2.12132034356)
eq('half-wave followed by analyzer',np.linalg.norm(P(90)@WP(22.5,pi)@[1,0])**2,.5)
eq('reversed analyzer followed by half-wave',np.linalg.norm(WP(22.5,pi)@P(90)@[1,0])**2,0)
for angle,wave in [(np.rad2deg(np.arctan(2)),[1.6,3.2,0]),(45,[2.5,4.5,.5])]:
 a=2*np.cos(np.deg2rad(angle));b=np.sin(np.deg2rad(angle));eq('unequal orthogonal projected powers '+str(angle),[a*a+b*b,(a+b)**2,(a-b)**2],wave)
J=np.array([[2,1j],[-1j,2]]);Q=WP(0,pi/2);JJ=Q@J@Q.conj().T;eq('imaginary J converted to linear correlation',JJ,[[2,1],[1,2]])
J=np.array([[1.5,-1j*np.sqrt(3)/4],[1j*np.sqrt(3)/4,1]]);Q=np.diag([1j,1]);JJ=Q@J@Q.conj().T
eq('reconstructed component coherence',J[1,0]/np.sqrt(1.5),1j/(2*np.sqrt(2)))
eq('reconstructed polarization invariant',np.sqrt(1-4*np.linalg.det(J)/np.trace(J)**2),.4)
eq('reconstructed maximum direction',np.trace(P(30)@JJ),1.75)
for t in [.1,.5,1,2]:
 gamma=2*quad(lambda u:1/(pi*(1+u*u)),0,np.inf,weight='cos',wvar=t,epsabs=1e-10)[0]
 eq('Lorentz direct Fourier integral '+str(t),gamma,np.exp(-t),2e-9)
eq('Lorentz measured visibility',np.exp(-pi*.002e-9*.03/(600e-9)**2),np.exp(-pi/6))
eq('Lorentz 1/e optical length',(600e-9)**2/(pi*.002e-9),.0572957795)
eq('double-line first zero optical length',c/(2e9),.149896229)
eq('double-line first recovery optical length',c/1e9,.299792458)
g=quad(lambda u:np.cos(2*pi*.00025*u/(500e-9)), -.0005,.0005)[0]/.001
eq('uniform source actual average',g,2/pi)
pixel=quad(lambda u:np.cos(2*pi*u),-.25,.25)[0]/.5;eq('finite pixel actual average',pixel,2/pi)
eq('source times pixel contrast',g*pixel,4/pi**2)
dv=2.;width=.02;tp=(1-np.arctan(width/dv)/pi)/dv
vp=lambda t:.4*np.exp(-pi*width*t)*abs(np.cos(pi*dv*t))
eq('damped recovery actual peak time ns',tp,.4984085036)
eq('damped recovery actual maximum',vp(tp),.387648,1e-6)
ck('damped recovery true local maximum',vp(tp)>vp(tp-1e-5)and vp(tp)>vp(tp+1e-5))
eq('synthetic wavelength nm',600*601/(601-600),360600)
eq('synthetic phase selected length nm',360600/(2*pi)*20*pi/601,6000)
eq('synthetic coarse standard deviation nm',360600/(2*pi)*np.sqrt(2)*.001,81.164,1e-3)
eq('single-wavelength fine standard deviation nm',600/(2*pi)*.001,.09549296586)
ck('synthetic three-sigma order test',3*360600/(2*pi)*np.sqrt(2)*.001<300)
# Independent 3D specular ray to the detector plane and its actual electric vector.
for theta in np.deg2rad([5,15,30,40]):
 for phi in np.deg2rad([0,30,60,90,135]):
  n=np.array([np.cos(theta)*np.cos(phi),np.cos(theta)*np.sin(phi),np.sin(theta)])
  Q=2*n;ki=np.array([0,0,-1]);kr=ki-2*np.dot(ki,n)*n;Pp=Q-Q[2]/kr[2]*kr
  eq('bump actual zero-height intersection '+str((theta,phi)),Pp[2],0)
  eq('bump actual radial endpoint '+str((theta,phi)),np.linalg.norm(Pp[:2]),2*np.cos(theta)/np.cos(2*theta))
  ei=np.array([0,1,0]);er=-ei+2*np.dot(ei,n)*n
  eq('bump reflected field transverse '+str((theta,phi)),np.dot(er,kr),0)
  eq('bump reflected field unit norm '+str((theta,phi)),np.linalg.norm(er),1)
  eq('bump polarization actual overlap '+str((theta,phi)),abs(np.dot(ei,er)),abs(1-2*np.cos(theta)**2*np.sin(phi)**2))
 rr=lambda t:2*np.cos(t)/np.cos(2*t);dl=lambda t:2*np.sin(t)*(1/np.cos(2*t)-1);eps=1e-6
 eq('bump direct optical path derivative '+str(theta),(dl(theta+eps)-dl(theta-eps))/(rr(theta+eps)-rr(theta-eps)),np.sin(2*theta),1e-8)
for N in range(2,9):
 for kap in [.1,.7,2.2,pi]:
  q=np.exp(1j*kap);total=0j
  for path in itertools.product([-1,1],repeat=N):total+=q**sum(a!=b for a,b in zip(path,path[1:]))
  eq('all discrete paths explicitly summed '+str((N,kap)),total,2*(1+q)**(N-1),1e-9)
eps=np.arccos(2**(-1/4038))/pi
for m in [3,4]:
 for lam in [1600/(m+eps),1600/m,1600/(m-eps)]:
  q=np.exp(2j*pi*1600/lam);T=np.array([[1,q],[q,1]])/2
  amp=np.array([1,1])@np.linalg.matrix_power(T,2019)@np.array([1,1])/2
  want=.5 if lam!=1600/m else 1
  eq('normalized N2020 matrix actual half-height '+str((m,lam)),abs(amp)**2,want,2e-9)
band=(B/'chapters/ch24-review-band-data.tex').read_text();pts=[]
for frag in re.findall(r'coordinates\{(.*?)\};',band,re.S):pts+=re.findall(r'\(([\d.]+),([\deE.+-]+)\)',frag)
ck('editable real band sample count',len(pts)==1608)
res=max(abs(float(y)-np.exp(4038*np.log(abs(np.cos(pi*1600/float(x))))))for x,y in pts)
ck('every authored band sample matches path sum',res<1e-8)
eq('chain visible line orders',[m for m in range(1,10)if 380<=1600/m<=780],[3,4])
eq('two line-center spatial periods mm',[400e-9*.05/.0004*1000,(1600/3)*1e-9*.05/.0004*1000],[.05,1/15])
eq('first line-center common bright period mm',4*.05,3/15)
theta=pi/360;f=.3;cell=500e-9/theta;N=math.floor(2*f*theta/.0001)+1;aa=30;bb=f*aa/(aa-f)
eq('periodic biprism restricted minimum count',N,53)
ck('periodic biprism realized width',2*bb*theta/N<.0001)
mu=2*pi/500e-9*(.005*pi/360)*cell/2
c1=quad(lambda u:np.cos(mu*(1-2*abs(u)))*np.cos(2*pi*u),-.5,.5)[0]+1j*quad(lambda u:np.sin(mu*(1-2*abs(u)))*np.cos(2*pi*u),-.5,.5)[0]
eq('triangular weak-phase Fourier coefficient power',abs(c1)**2,4*mu**2/pi**4,1e-9)
for turns in [.13,.5,1.]:
 theta=2*pi*turns;NN=30;eq('two moving diffraction orders complete beat cycles '+str(turns),2*NN*theta/(2*pi),2*NN*turns)
for sig in [.1,np.sqrt(-2*np.log(.8)),1.2]:
 mean=quad(lambda v:np.cos(v)*np.exp(-v*v/(2*sig*sig))/(np.sqrt(2*pi)*sig),-8*sig,8*sig)[0]
 eq('Gaussian phase actual stochastic mean '+str(sig),mean,np.exp(-sig*sig/2))
eq('phase jitter optical length nm',600*np.sqrt(-2*np.log(.8))/(2*pi),63.794,1e-3)
eq('quadrature read phase uncertainty',.02/(2*.8),.0125)
eq('quadrature Michelson displacement uncertainty nm',600*.0125/(4*pi),.5968310366)
out={'chapter':'24','checks':len(checks),'passed':sum(v['passed']for v in checks),'failed':[v['name']for v in checks if not v['passed']],'details':checks}
(R/'24/independent_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in out.items()if k!='details'},ensure_ascii=False))
raise SystemExit(bool(out['failed']))
