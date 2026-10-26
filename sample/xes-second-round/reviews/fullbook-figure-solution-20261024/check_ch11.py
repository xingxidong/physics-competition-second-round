"""Independent material calculations, lattice modes, physical geometry and real anchors."""
from pathlib import Path
import math,re,json,sys
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
import sympy as sp
R0=Path(__file__).resolve().parent;B=R0.parents[1];W=B.parents[1]
sys.path.insert(0,str(R0));from build_scope import work_for
checks=[]
def check(name,ok):
 checks.append(dict(name=name,passed=bool(ok)))
 if not ok:print('FAILED',name)
def close(name,a,b,tol=1e-9):check(name,abs(a-b)<tol)
def group_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
def questions(t):
 out={}
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=group_end(body,0)
  out[body[:p]]=body[p:].strip()
 return out
before={};after={}
for p in (B/'chapters').glob('ch11*.tex'):
 old=R0/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all twenty-six original questions retained',len(before)==26 and set(before)==set(after))
for title,body in before.items():check(title+' original wording retained',body in after[title])
for mode,n in [('lecture',52),('training',18)]:
 work=work_for('11',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c11:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('11.')for x in labs))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
R=8.31446261815324;kB=1.380649e-23
close('NaCl heat by atom count',.5*2*3*R*50,1247.169393,1e-5)
close('alumina heat by atom count',.2*5*3*R*40,997.735514,1e-5)
E1=200e9;E2=100e9;A=1e-4;L1=L2=.5;alpha1=12e-6;alpha2=20e-6;DT=50
F=brentq(lambda f:alpha1*L1*DT+f*L1/(A*E1)+alpha2*L2*DT+f*L2/(A*E2),-1e5,0)
close('series constrained independent force root',F,-10666.6666666667,1e-8)
close('series rod one actual extension',alpha1*L1*DT+F*L1/(A*E1),1/30000,1e-12)
close('series rod two actual extension',alpha2*L2*DT+F*L2/(A*E2),-1/30000,1e-12)
close('series drawn displacement balance',(.3-.2666666666667)+(.5-.5333333333333),0,1e-12)
beta=brentq(lambda b:20/(1+b*20)-20.96/(1+b*80),0,.01)
close('UTube volume coefficient',beta,.0008130081300813,1e-12)
close('UTube changed reference coefficient',beta/(1+20*beta),.0008,1e-12)
close('UTube actual height ratio in diagram',(1.396+.7)/(1.3+.7),20.96/20)
da=2*.05*.02;wi=.03*da;q=-300*(-1e-4)*da
close('film work from force integration',quad(lambda x:2*.03*.05,0,.02)[0],wi)
close('film entropy heat plus work',wi+q,1.2e-4)
r0=.001;p0=1e5;sigma=.025
rf=brentq(lambda r:4*sigma*r*r-(p0+4*sigma/r0)*r0**3,r0,1)
close('bubble final radius from independent root',rf,r0*math.sqrt(1001),1e-12)
NRT=(p0+4*sigma/r0)*4*math.pi*r0**3/3
close('bubble equilibrium free-energy derivative',-3*NRT/rf+16*math.pi*sigma*rf,0)
close('bubble curvature at equilibrium',3*NRT/rf**2+16*math.pi*sigma,32*math.pi*sigma)
for ratio in [1,2,10,math.sqrt(1001)]:
 pe=(p0+4*sigma/r0)/ratio**3-4*sigma/(r0*ratio)
 close(f'bubble drawn state ratio={ratio:g}',pe/p0,1.001/ratio**3-.001/ratio)
h=2*.072*math.cos(math.pi/3)/(1000*9.8*.0005)
close('inclined capillary actual height',h,.0146938775510204)
close('inclined capillary length',h/math.sin(math.pi/6),.0293877551020408)
gam=(.0062-.0038)/(16-4);inter=.0038-gam*4
close('low-temperature fit slope',gam,.0002)
close('low-temperature fit intercept',inter,.003)
theta=(12*math.pi**4*R/(5*gam))**(1/3)
close('Debye fitted temperature',theta,213.4,.1)
close('heat capacity crossover',math.sqrt(inter/gam),math.sqrt(15))
close('heat capacity at 3K',inter*3+gam*27,.0144)
close('fit points and intercept true common scale',1.52/1.2,.0038/.003)
close('fit second point common scale',2.48/1.2,.0062/.003)
eps=(E1*alpha1+E2*alpha2)*DT/(E1+E2)
close('parallel common strain',eps,11/15000)
s1=E1*(eps-alpha1*DT);s2=E2*(eps-alpha2*DT)
close('parallel force balance',s1+s2,0,1e-7)
close('parallel actual tension',s1,26.6666666667e6,.001)
close('ruler actual length correction',100*(1+12e-6*30),100.036)
close('gap closure temperature',.0003/(12e-6*1),25)
close('gap final compressive stress',200e9*(.0003-12e-6*100),-180e6,1e-6)
close('hole area exact affine determinant',np.linalg.det(np.diag([1.001,1.002])),1.003002)
close('hole uniform enlargement of x increment',(1.3-1)/.001,300)
close('hole uniform enlargement of y increment',(1.6-1)/.002,300)
rr=.001;small=(rr**3/8)**(1/3)
close('split volume conservation',small,.0005)
close('split mechanical work',.072*(8*4*math.pi*small**2-4*math.pi*rr**2),9.047786842e-7,1e-16)
close('two bubble initial pressure difference',4*.025*(1/.001-1/.002),50)
check('two bubble radius derivative gives positive feedback',-4*.025/.001**2<0)
close('ring two contact-line forces',4*math.pi*.01*.072,.009047786842,1e-12)
close('cylinder signed Laplace pressure',.05*(1/.001+0),50)
close('saddle signed Laplace pressure',.05*(1/.002-1/.002),0)
close('Young contact angle',math.acos(.036/.072),math.pi/3)
close('Young-Dupre work',.072+.036,.108)
close('spreading coefficient',.036-.072,-.036)
close('plates pressure and force height',2*.072/(1000*9.8*.0008),.0183673469387755)
fs=.8*2*math.pi*.002*.072;fp=500*math.pi*.002**2
close('liquid bridge projected tension',fs,.000723822947,1e-12)
close('liquid bridge pressure plus tension',fs+fp,.007007008254,1e-12)
close('liquid bridge drawn tangent projection',.8/math.hypot(.6,.8),.8)
close('Washburn time from viscous-flow ODE',2*.001*.04**2/(.0001*.03),16/15)
close('Washburn diagram slope physical units',.0001*.03/(2*.001)*1e4,15)
area=4*math.pi*(.002)**2-8*4*math.pi*(.001)**2
close('merging drop total surface area',area,-16*math.pi*1e-6)
close('merging total energy from work plus heat',.03*area-300*(-1e-4)*area,2*.03*area)
f=lambda z:z*z*math.exp(-z)/(1-math.exp(-z))**2
close('Einstein two temperatures ratio',f(3)/f(1),.53903,.00001)
close('Einstein normalized heat at 100K',f(3),.496269,.000001)
close('Einstein normalized heat at 300K',f(1),.920674,.000001)
close('zone edge amplitude temperature',.02*10*(.3e-9)**2/kB,1303.734693,1e-4)
K=10;m=2.;amp=.1;qa=.8
w=2*math.sqrt(K/m)*abs(math.sin(qa/2))
kin=quad(lambda phase:.5*m*(amp*w*math.sin(phase))**2,0,2*math.pi)[0]/(2*math.pi)
pot=quad(lambda phase:.5*K*(amp*math.cos(phase+qa)-amp*math.cos(phase))**2,0,2*math.pi)[0]/(2*math.pi)
close('monatomic wave kinetic potential time averages',kin,pot)
ratio=math.exp(.1/8.61733e-5*(1/300-1/600))
close('vacancy concentration length reciprocal ratio',ratio,6.918,.001)
close('vacancy velocity at 300K',math.sqrt(.99),.9949874,.000001)
close('vacancy velocity at 600K',math.sqrt(1-.01*ratio),.96479,.00001)
x=sp.symbols('x');V=x**-12-2*x**-6
close('Lennard-Jones harmonic coefficient',float(sp.diff(V,x,2).subs(x,1)),72)
close('Lennard-Jones cubic derivative',float(sp.diff(V,x,3).subs(x,1)),-1512)
close('microscopic thermal expansion coefficient',3*252/(4*36**2),7/48)
for N in [4,5,8]:
 u=np.arange(N)**2/(N*N);Q=np.fft.fft(u)/N
 close(f'Fourier N={N} inverse displacement',np.max(abs(np.fft.ifft(Q)*N-u)),0)
 close(f'Fourier N={N} Parseval',sum(abs(u)**2),N*sum(abs(Q)**2))
 w2=4*np.sin(np.arange(N)*math.pi/N)**2
 close(f'Fourier N={N} spring energy',.5*sum(abs(np.roll(u,-1)-u)**2),.5*N*sum(w2*abs(Q)**2))
u=np.array([1,0,-1,0]);Q=np.fft.fft(u)/4
check('four atom ring mode coefficients',np.max(abs(Q-np.array([0,.5,0,.5])))<1e-12)
close('four atom ring independent initial elastic energy',.5*sum((np.roll(u,-1)-u)**2),2)
for q in np.linspace(0,math.pi,7):
 dyn=np.array([[11,-(10+np.exp(-1j*q))],[-(10+np.exp(1j*q)),11]])
 ev=np.linalg.eigvalsh(dyn);expected=np.array([11-math.sqrt(101+20*math.cos(q)),11+math.sqrt(101+20*math.cos(q))])
 check(f'alternating chain q={q:.4f} matrix eigenvalues',np.max(abs(ev-expected))<1e-12)
q=.0001;low=11-math.sqrt(101+20*math.cos(q))
close('alternating chain long wavelength sound speed',low/q**2,5/11,1e-7)
t=(B/'chapters/ch11-diagrams.tex').read_text();table=t.split(r'table[row sep=\\]{x y\\',1)[1].split('};',1)[0]
points=re.findall(r'([\d.]+) ([\d.]+)\\\\',table)
check('Debye table all fifty points located',len(points)==50)
for a,b in points:
 temp=float(a);val=3*temp**3*quad(lambda z:z**4*math.exp(-z)/(1-math.exp(-z))**2,0,1/temp)[0]
 close('Debye numerical integral T/Theta='+a,val,float(b),2e-7)
bos=quad(lambda z:z**3*math.exp(-z)/(1-math.exp(-z)),0,100)[0]
fer=quad(lambda z:z**3*math.exp(-z)/(1+math.exp(-z)),0,100)[0]
close('relativistic Bose integral',bos,math.pi**4/15)
close('relativistic Fermi relative factor',fer/bos,7/8)
close('two flavor ideal quark gluon degrees of freedom',16+7/8*24,37)
report=dict(chapter='11',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R0/'ch11-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
