from pathlib import Path
import runpy,json,math,hashlib
import numpy as np
import sympy as sp
from scipy.integrate import quad,solve_ivp
from scipy.stats import binom
R=Path(__file__).resolve().parent;B=R.parents[1]
runpy.run_path(str(R/'check_physics_base.py'),run_name='__main__')
base=json.loads((R/'physics_checks.json').read_text())
(R/'physics_checks_base.json').write_text(json.dumps(base,ensure_ascii=False,indent=2)+'\n')
checks=[]
def test(name,condition,details=None):checks.append(dict(name=name,passed=bool(condition),details=details))
def near(name,a,b,tol=1e-8):test(name,abs(a-b)<=tol*max(1,abs(a),abs(b)),dict(actual=float(a),expected=float(b)))
# Thresholds: independently construct the common-velocity final state and check its mass shells.
a,M,d=sp.symbols('a M d',positive=True)
K=((a+M+d)**2-(a+M)**2)/(2*M)
test('threshold exact expansion',sp.simplify(K-d*(1+a/M)-d*d/(2*M))==0)
for ma,mt,delta in [(1000,4000,3),(2,3,.4),(1,1000,.01),(5,2,1)]:
    ki=float(K.subs({a:ma,M:mt,d:delta}));pa=math.sqrt(ki*(ki+2*ma));Et=ma+mt+ki
    beta=pa/Et;gamma=1/math.sqrt(1-beta*beta);mf=ma+mt+delta
    eb=gamma*mf*.37;ec=gamma*mf*.63;pb=gamma*beta*mf*.37;pc=gamma*beta*mf*.63
    near('threshold invariant '+str(mt),Et*Et-pa*pa,mf*mf)
    near('threshold outgoing momentum '+str(mt),pb+pc,pa)
    near('threshold outgoing energy '+str(mt),eb+ec,Et)
    near('threshold kinetic release '+str(mt),eb+ec-mf,ki-delta)
    test('threshold additional lab kinetic '+str(mt),ki>delta)
near('e11 threshold MeV',float(K.subs({a:1000,M:4000,d:3})),3.751125)
near('e11 beta',math.sqrt(3.751125*2003.751125)/5003.751125,.0173259,1e-6)
# Atomic/nuclear masses: retain electron binding until the last step.
Z,mp,me,mn,AN,MN,Be,BH=sp.symbols('Z mp me mn A MN Be BH')
Mat=MN+Z*me-Be;mH=mp+me-BH;Best=Z*mH+(AN-Z)*mn-Mat;Btrue=Z*mp+(AN-Z)*mn-MN
test('atomic mass cancellation with binding correction',sp.simplify(Best-Btrue-Be+Z*BH)==0)
near('p25 binding MeV',(2*1.007825+2*1.008665-4.002603)*931.5,28.2961755)
near('p25 per nucleon MeV',28.2961755/4,7.074043875)
near('p25 electron mass error MeV',2*.511,1.022)
near('p26 light kinetic',5*232/236,4.915254237)
near('p26 recoil kinetic',5*4/236,.0847457627)
pa=math.sqrt(2*4*(5*232/236));pd=math.sqrt(2*232*(5*4/236))
near('p26 opposite momenta',pa,pd)
near('p26 velocity ratio',(pa/4)/(pd/232),58)
test('p26 nonrelativistic ratio',4.915254237/(4*931.5)<.002)
near('p27 beta plus Q',.8-2*.511,-.222)
test('p27 EC allowed and positron forbidden',.8>0 and .8-1.022<0)
# Memoryless survival, finite-window integrals and half-life inference.
lam=math.log(2)/600
for T,dt in [(0,300),(600,300),(100,900)]:
    numerical=quad(lambda t:lam*math.exp(-lam*t),T,T+dt)[0]
    near('window survival integral '+str(T),numerical,math.exp(-lam*T)*(1-math.exp(-lam*dt)))
    near('conditional survival '+str(T),math.exp(-lam*(T+dt))/math.exp(-lam*T),math.exp(-lam*dt))
near('mean lifetime dimensionless',quad(lambda x:math.exp(-x),0,np.inf)[0],1)
near('e12 net ratio',750/1500,math.exp(-600*lam))
A=1500*lam/(.25*(1-math.exp(-300*lam)))
near('e12 initial activity',A,23.665525045884)
for start,total in [(0,1800),(600,1050)]:
    near('e12 independent integrated gross '+str(start),quad(lambda t:.25*A*math.exp(-lam*t)+1,start,start+300)[0],total)
test('e12 finite-window approximation underestimates initial',1500/(.25*300)<A)
# Decay chains: solve ODE numerically, compare all time samples and integrated production.
for l1,l2,b in [(1,3,.6),(.7,.7,1),(1,10,.3),(2,.5,.8)]:
    grid=np.linspace(0,10/min(l1,l2),101)
    sol=solve_ivp(lambda t,y:[-l1*y[0],b*l1*y[0]-l2*y[1]],(0,grid[-1]),[1,0],t_eval=grid,rtol=2e-11,atol=1e-13).y
    if l1==l2:analytic=b*l1*grid*np.exp(-l1*grid)
    else:analytic=b*l1/(l2-l1)*(np.exp(-l1*grid)-np.exp(-l2*grid))
    test('chain ODE independent integration '+str((l1,l2,b)),np.max(abs(sol[1]-analytic))<1e-9)
    peak=1/l1 if l1==l2 else math.log(l2/l1)/(l2-l1)
    n1=math.exp(-l1*peak)
    n2=b*l1*peak*math.exp(-l1*peak)if l1==l2 else b*l1/(l2-l1)*(math.exp(-l1*peak)-math.exp(-l2*peak))
    near('chain peak source loss '+str((l1,l2)),b*l1*n1,l2*n2)
    f=lambda t:b*l1*t*math.exp(-l1*t)if l1==l2 else b*l1/(l2-l1)*(math.exp(-l1*t)-math.exp(-l2*t))
    near('chain integrated daughter decays '+str((l1,l2)),quad(lambda t:l2*f(t),0,np.inf)[0],b)
near('e13 peak N2/N0',.3*(3**(-.5)-3**(-1.5)),.115470053838)
near('e13 peak activity relative',3*.115470053838,.6/math.sqrt(3))
near('p30 finite window daughter integral',quad(lambda x:x*math.exp(-x),0,1)[0],1-2/math.e)
near('p30 finite count probability',.4*(1-2/math.e),.105696447063)
for eps in [.01,.001,.0001]:
    l1=1;l2=1+eps;t=.7
    near('chain equal-rate limit eps='+str(eps),(math.exp(-t)-math.exp(-l2*t))/(l2-l1),t*math.exp(-t),eps)
# Activation: solve the source interval and a source-free cooling interval numerically.
l=math.log(2)/120;P=1e5
sol=solve_ivp(lambda t,y:[P-l*y[0]],(0,240),[0],rtol=1e-11,atol=1e-7)
N=sol.y[0,-1]
near('p28 activation ODE Nend',N,12984255.36800067,1e-9)
near('p28 activity saturation fraction',l*N/P,.75,1e-9)
count=quad(lambda t:.1*l*N*math.exp(-l*t),60,180)[0]
near('p28 integral after cooling',count,459062.750968555,1e-9)
near('activation short-time limit',(1-math.exp(-1e-6))/1e-6,1,1e-6)
test('activation long-time saturation',abs(1-math.exp(-30)-1)<1e-12)
# Independent Poisson counts: difference variance and optimal measurement allocation.
near('e14 net rate',2500/100-900/100,16)
near('e14 variance',2500/100**2+900/100**2,.34)
near('e14 activity standard deviation',math.sqrt(.34)/.2,2.915475947)
near('e14 optimal time ratio',math.sqrt(25/9),5/3)
V=lambda ts:25/ts+9/(200-ts)
near('e14 optimal variance',V(125),.32)
test('e14 optimal variance local check',V(120)>V(125)and V(130)>V(125))
test('e14 optimal variance beats equal time',V(125)<V(100))
# Non-extendable dead time: derive inverse using average renewal interval.
tau=1e-4
for obs in [0,200,1200,5000]:
    true=obs/(1-obs*tau)
    near('dead-time rate renewal inverse '+str(obs),true/(1+true*tau),obs)
rs=1200/(1-1200*tau)-200/(1-200*tau)
near('p29 true net',rs,1159.5547309833)
near('p29 activity',rs/.25,4638.2189239332)
test('p29 subtract before nonlinear correction is wrong',abs(rs-1000/.9)>48)
# Exact finite population distribution, not an implementation mirror or a random simulation.
ks=np.arange(101);prob=binom.pmf(ks,100,.1)
near('p31 normalization',sum(prob),1)
near('p31 expectation',sum(ks*prob),10)
near('p31 variance',sum((ks-10)**2*prob),9)
near('p31 no count probability',prob[0],.9**100)
test('p31 Poisson zero probability larger',math.exp(-10)>.9**100)
# Mixed nuclides: solve independently by linear algebra and forward integrate rates.
C=np.array([1600,600]);mat=np.array([[1,1],[.5,.25]])
X,Y=np.linalg.solve(mat,C);near('p32 slow first-window count',X,800);near('p32 fast first-window count',Y,800)
near('p32 third-window prediction',X/4+Y/16,250)
eps=.2;l=math.log(2);A1=X*l/(eps*.5);A2=Y*2*l/(eps*.75)
near('p32 initial activity ratio',A2/A1,4/3)
for j,expected in enumerate([1600,600,250]):
    near('p32 forward rate integral '+str(j),quad(lambda t:eps*(A1*math.exp(-l*t)+A2*math.exp(-2*l*t)),j,j+1)[0],expected)
near('p32 first apparent half life',math.log(2)/math.log(1600/600),.706695052611)
near('p32 next apparent half life',math.log(2)/math.log(600/250),.791744069189)
late=lambda j:X*2.**(-j)+Y*4.**(-j)
near('p32 late ratio',late(31)/late(30),.5,1e-8)
failed=[c for c in checks if not c['passed']]
record=dict(status='passed'if not failed else'failed',count=base['count']+len(checks),
    base_count=base['count'],new_count=len(checks),checks=base['checks']+checks,
    source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'chapters').glob('ch28*.tex'))},
    scope='原132项复核与新增核过程、ODE、积分、分布和测量模型核验；用例数不等于独立定理数。')
(R/'physics_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Combined physics checks:',record['count'],'new:',len(checks),'failed:',failed)
assert not failed
