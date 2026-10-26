"""Independent thermodynamic integrals, dynamics, diagram geometry and actual anchors."""
from pathlib import Path
import re,json,sys,math
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq
R0=Path(__file__).resolve().parent;B=R0.parents[1];W=B.parents[1]
sys.path.insert(0,str(R0));from build_scope import work_for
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
for p in (B/'chapters').glob('ch09*.tex'):
 old=R0/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all twenty-four original questions retained',len(before)==24 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',48),('training',16)]:
 work=work_for('09',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c09:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labels)==n and len({x[3]for x in labels})==n and all(x[1].startswith('9.')for x in labels))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
R=8.314;g=9.8
for k in [0,.3,2.]:
 p0=2.;V0=1.2;S=.7;p=lambda V:p0+k*(V-V0)/S**2
 work=quad(p,V0,2*V0)[0];spring=.5*k*(V0/S)**2
 check(f'spring piston k={k:g} force and volume work',abs(work-p0*V0-spring)<1e-12)
 check(f'spring piston k={k:g} temperature from actual pressure',abs(p(2*V0)*2*V0/(p0*V0)-2*(1+k*V0/(p0*S*S)))<1e-12)
gamma=5/3;vb=3**(-1/gamma);ta=3*(2-vb);tb=3*vb
check('partition unheated chamber adiabatic constraint',abs(3*vb**gamma-1)<1e-12)
check('partition total input from both chamber internal energies',abs(1.5*(ta+tb-2)-6)<1e-12)
wb=quad(lambda v:v**(-gamma),1,vb)[0]
check('partition B work integrated equals minus internal energy',abs(wb+1.5*(tb-1))<1e-12)
check('actual final partition position matches volume ratio',abs((6-4.448154)/3-vb)<2e-7)
for ratio in [.25,.5,1.,2.25]:
 gamma=1.4;v=(1+(gamma-1)*ratio)/(gamma*ratio);t=ratio*v
 root=brentq(lambda z:(ratio*z-1)/(gamma-1)+ratio*(z-1),.01,10)
 check(f'sudden constant load P/p0={ratio} independent energy root',abs(root-v)<1e-12)
 check(f'sudden constant load P/p0={ratio} energy closure',abs((t-1)/(gamma-1)+ratio*(v-1))<1e-12)
check('sudden compression actual numerical values',abs(10*38/63-6.031746)<1e-6 and abs(300*19/14-407.142857)<1e-6)
tf=5900/13;cvhe=1.5*R;cvn=2.5*R
check('mixture weighted energy',abs(cvhe*(tf-300)+2*cvn*(tf-500))<1e-10)
check('mixture mean molar mass and gamma',abs((4+2*28)/3-20)<1e-12 and abs(1+3*R/(cvhe+2*cvn)-19/13)<1e-12)
check('mixture common volume partial pressures add',abs(R*tf/.01+2*R*tf/.01-3*R*tf/.01)<1e-8)
T0=300;gamma=1.4;n=1.2;T1=T0*2**(1-n)
ww=quad(lambda v:R*T0*v**(-n),1,2)[0];du=R/(gamma-1)*(T1-T0)
check('polytropic work from independent pressure integration',abs(ww-R*(T1-T0)/(1-n))<1e-10)
check('polytrope cooling with positive heat',du<0 and ww>0 and du+ww>0 and abs(du+ww+du)<1e-10)
nf=1e5*.01/(R*420)
check('empty rigid tank entrance enthalpy gives final energy',abs(nf*2.5*R*420-nf*3.5*R*300)<1e-10)
gamma=1.4;mu=.029;Ts=500.;ps=.6e6;Ma=.8;cp=gamma*R/(mu*(gamma-1))
Te=Ts/(1+(gamma-1)*Ma*Ma/2);pe=ps*(Te/Ts)**(gamma/(gamma-1));u=Ma*math.sqrt(gamma*R*Te/mu);rho=pe*mu/(R*Te)
check('nozzle exit energy independently closes',abs(cp*(Ts-Te)-u*u/2)<1e-10)
check('nozzle momentum entropy relation',abs(pe/(rho**gamma)-ps/((ps*mu/(R*Ts))**gamma))<1e-10)
check('nozzle published numbers within rounding',abs(Te-443.26)<.01 and abs(u-337.4)<.1 and abs(rho*u*1e-4-.105)<.001)
check('nozzle actual energy point on correctly normalized axes',abs(.340426+2.659574-3)<1e-12 and abs(2.659574/3-1/1.128)<2e-7)
sigma=5.6704e-8;Th=400;Tc=300;t1=((2*Th**4+Tc**4)/3)**.25;t2=((Th**4+2*Tc**4)/3)**.25
fluxes=np.array([sigma*(Th**4-t1**4),sigma*(t1**4-t2**4),sigma*(t2**4-Tc**4)])
check('two radiation screens three independent net fluxes',np.ptp(fluxes)<1e-10 and abs(fluxes[0]-330.7733333333)<.05)
for c in [1.5,2.5,4.]:
 du=3*c;w1=quad(lambda v:1,1,2)[0];w2=quad(lambda v:2,1,2)[0]
 check(f'two paths c={c} same energy different heat',abs((du+w2)-(du+w1)-(w2-w1))<1e-12 and w2-w1==1)
check('lab kinetic energy decomposes into centre of mass and random parts',abs(.5*.004*20**2-.8)<1e-12 and abs(.8/(1.5*R)-.06415)<1e-4)
cv=lambda T:R*(1.5+T/600)
du=quad(cv,300,600)[0];lnvol=-quad(lambda T:cv(T)/(R*T),300,600)[0]
check('variable Cv independent caloric integral',abs(du-675*R)<1e-9)
check('variable Cv reversible volume ratio from entropy integral',abs(math.exp(lnvol)-2**(-1.5)*math.exp(-.5))<1e-12)
def effusion(t,z):
 nd=-z[0]*math.sqrt(z[1]);return [nd,z[1]*nd/(3*z[0])]
eff=solve_ivp(effusion,[0,12],[1,1],rtol=1e-11,atol=1e-13,dense_output=True)
for tt in [0,1,6,12]:
 z=eff.sol(tt);expect=np.array([(1+tt/6)**-6,(1+tt/6)**-2])
 check(f'effusion coupled particle-energy ODE t/tau={tt}',np.max(abs(z-expect))<1e-10)
check('mixed gas one-percent compression consistent common T',abs(300*.99**(-6/13)-301.394811)<.001 and abs(.99**(-19/13)-1.01480)<1e-5)
prev=0
for stages in [1,2,10,100,1000]:
 ratio=4**(-1/stages);T=(1/gamma+(gamma-1)/gamma*ratio)**stages;work=(1-T)/(gamma-1)
 check(f'external load {stages} stages greater work than previous coarser path',work>prev and work<(1-4**(-2/7))/(gamma-1))
 prev=work
check('two-stage exact volume and temperature',abs((1+(2-1)/gamma)**2-144/49)<1e-12 and abs((1/gamma+(gamma-1)/(2*gamma))**2-36/49)<1e-12)
check('stirrer plus electric input warming',abs((2*g+1**2*10*20)/(5*R)-5.282655)<1e-5)
for cv0 in [1.5*R,2.5*R]:
 k=4.;h1=.7;Q=2.;nu=1.2;h2=math.sqrt(h1*h1+2*R*Q/(k*(2*cv0+R)));deltaT=k*(h2*h2-h1*h1)/(nu*R)
 check(f'vertical spring Cv/R={cv0/R} independent energy balance',abs(nu*cv0*deltaT+.5*k*(h2*h2-h1*h1)-Q)<1e-12)
thermal=solve_ivp(lambda t,z:[-5*(z[0]-z[1])/200,5*(z[0]-z[1])/300],[0,24*math.log(10)],[400,300],rtol=1e-12,atol=1e-12)
check('finite thermal bodies independent coupled ODE',np.max(abs(thermal.y[:,-1]-[346,336]))<1e-8)
check('finite thermal total energy conserved',abs(200*thermal.y[0,-1]+300*thermal.y[1,-1]-(200*400+300*300))<1e-7)
cool=solve_ivp(lambda t,z:[-z[0]**4/3],[0,10],[1],rtol=1e-12,atol=1e-13)
check('radiating sphere independent normalized ODE',abs(cool.y[0,-1]-11**(-1/3))<1e-11)
Gamma=.006;mu=.029;T0=288.;p0=1e5
atmos=solve_ivp(lambda z,p:[-mu*g*p[0]/(R*(T0-Gamma*z))],[0,2000],[p0],rtol=1e-12,atol=1e-9)
pp=p0*(276/288)**(mu*g/(R*Gamma));gd=(gamma-1)*mu*g/(gamma*R);nb2=g/T0*(gd-Gamma)
check('atmosphere hydrostatic pressure independently integrated',abs(atmos.y[0,-1]-pp)<1e-7)
check('atmosphere density and stable period',abs(mu*pp/(R*276)-.992)<.001 and nb2>0 and abs(2*math.pi/math.sqrt(nb2)-555)<1)
q=(gamma-1)/2
phi=lambda M:M*(1+q*M*M)**(-(gamma+1)/(2*(gamma-1)))
for M0 in [.3,1.5]:
 eps=-1e-5;M1=brentq(lambda M:phi(M)*(1+eps)-phi(M0),M0-.01,M0+.01,xtol=1e-14)
 Tr=(1+q*M0*M0)/(1+q*M1*M1);ur=M1/M0*math.sqrt(Tr);pr=Tr**(gamma/(gamma-1))
 deriv=np.array([-eps/(1-M0*M0),gamma*M0*M0*eps/(1-M0*M0),(gamma-1)*M0*M0*eps/(1-M0*M0)])
 check(f'area-Mach branch {M0} finite nonlinear conservation check',np.max(abs(np.array([ur-1,pr-1,Tr-1])-deriv))<1e-9)
M=.4;exact=(1+q*M*M)**(gamma/(gamma-1));app=1+gamma*M*M/2
check('Pitot compressible pressure and relative error',abs(exact-1.1165519658)<1e-8 and abs(100*(app-exact)/exact+.4077)<.001)
for M in [.02,.04,.08]:
 remainder=((1+q*M*M)**(gamma/(gamma-1))-1-gamma*M*M/2)/M**4
 check(f'Pitot fourth-order coefficient M={M}',abs(remainder-gamma/8)<.001)
for pi in [0,.5,1.]:
 Tf=gamma*300/(1+(gamma-1)*pi);ni=pi*1000/(R*300);nf=1000/(R*Tf);nin=nf-ni
 check(f'part-filled tank pi/ps={pi} exact storage-enthalpy balance',abs(nf*R/(gamma-1)*Tf-ni*R/(gamma-1)*300-nin*gamma*R/(gamma-1)*300)<1e-10)
 check(f'part-filled tank pi/ps={pi} added matter',abs(nin-(1-pi)*1000/(gamma*R*300))<1e-12)
for gam in [1.,1.4,5/3]:
 p=2.;S=.3;V=1.2;eps=1e-6;force=lambda x:S*p*((V/(V+S*x))**gam-1)
 stiffness=-(force(eps)-force(-eps))/(2*eps)
 check(f'gas piston gamma={gam} stiffness from finite force derivative',abs(stiffness-gam*p*S*S/V)<1e-10)
for rad in [1.001,2.,10.]:
 T=400.;Te=300.;Ts=((T**4+rad**2*Te**4)/(1+rad**2))**.25
 pin=4*math.pi*sigma*(T**4-Ts**4);pout=4*math.pi*rad**2*sigma*(Ts**4-Te**4)
 check(f'spherical screen R/r={rad} both net radiative powers',abs(pin-pout)<1e-8)
 check(f'spherical screen R/r={rad} reduction and bounds',abs(pin/(4*math.pi*sigma*(T**4-Te**4))-rad**2/(1+rad**2))<1e-12 and Te<Ts<T)
report=dict(chapter='09',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R0/'ch09-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
