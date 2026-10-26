"""Independent algebra, circuit equations, quadrature, and time-domain checks."""
from pathlib import Path
import json,hashlib,math,itertools,cmath
import sympy as s
import numpy as np
from scipy.integrate import quad,solve_ivp
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1];checks=[]
def eq(name,value):
    ans=s.simplify(value);assert ans==0,(name,ans)
    checks.append(dict(name=name,method='symbolic equations or differentiation',passed=True))
def near(name,actual,expected,rtol=1e-9,atol=1e-11):
    assert np.allclose(actual,expected,rtol=rtol,atol=atol),(name,actual,expected)
    checks.append(dict(name=name,method='independent numerical or time-domain check',passed=True))
R,L,C,w,G,x=s.symbols('R L C w G x',positive=True)
j=s.I
# RMS and single-frequency circuits.
uu=lambda t:2+6*math.cos(t)+8*math.sin(t)+3*math.cos(3*t)
ii=lambda t:.4-.2*math.cos(t)+1.4*math.sin(t)+.06*math.cos(3*t)+.18*math.sin(3*t)
near('multifrequency voltage RMS squared',quad(lambda t:uu(t)**2,0,2*math.pi)[0]/(2*math.pi),58.5)
near('multifrequency current RMS squared',quad(lambda t:ii(t)**2,0,2*math.pi)[0]/(2*math.pi),1.178)
near('multifrequency input power direct integral',quad(lambda t:uu(t)*ii(t),0,2*math.pi)[0]/(2*math.pi),5.89)
eq('multifrequency RL ODE',5*(s.Rational(2,5)-s.Rational(1,5)*s.cos(x)+s.Rational(7,5)*s.sin(x)+s.Rational(3,50)*s.cos(3*x)+s.Rational(9,50)*s.sin(3*x))+5*s.diff(s.Rational(2,5)-s.Rational(1,5)*s.cos(x)+s.Rational(7,5)*s.sin(x)+s.Rational(3,50)*s.cos(3*x)+s.Rational(9,50)*s.sin(3*x),x)-(2+6*s.cos(x)+8*s.sin(x)+3*s.cos(3*x)))
near('phasor active power',abs(10/(3+4j))**2*3,12)
eq('lossy capacitor series model',1/(G+j*w*C)-(G/(G*G+w*w*C*C)-j*w*C/(G*G+w*w*C*C)))
Rl=s.symbols('Rl',positive=True)
Hp=Rl/(R+Rl+j*w*C*R*Rl)
eq('loaded lowpass node equation',(1-Hp)/R-Hp*(1/Rl+j*w*C))
near('loaded lowpass corner',1/(500*1e-7)/(2*math.pi),3183.098861837907)
z=j*w*L+R/(1+j*w*C*R)
eq('L in series with RC branch current at LC frequency',(1/z/(1+j*w*C*R)).subs(C,1/(L*w*w))-1/(j*w*L))
near('parallel load current power',100*(2+1j),200+100j)
eq('highpass capacitor/resistor equation',j*x/(1+j*x)-R/(R+1/(j*x/R)))
near('mutual inductance dot conventions',[4+9+2*.5*math.sqrt(4*9),4+9-2*.5*math.sqrt(4*9)],[19,7])
# Matching, resonance and distinct peak definitions.
Rs,Xs,RL,E=s.symbols('Rs Xs RL E',positive=True)
power=E*E*RL/((Rs+RL)**2+Xs**2)
eq('pure resistance optimum derivative',s.diff(power,RL).subs(RL,s.sqrt(Rs**2+Xs**2)))
eq('pure resistance maximum closed expression',power.subs(RL,s.sqrt(Rs**2+Xs**2))-E*E/(2*(Rs+s.sqrt(Rs**2+Xs**2))))
near('conjugate and real-only numeric maxima',[100/16,500/90],[6.25,5.555555555555556])
wm=(s.sqrt(R*R+4*L/C)-R)/(2*L);wp=(s.sqrt(R*R+4*L/C)+R)/(2*L)
eq('series lower half-power',wm*L-1/(wm*C)+R)
eq('series upper half-power',wp*L-1/(wp*C)-R)
eq('series exact bandwidth',wp-wm-R/L)
eq('series geometric center',wp*wm-1/(L*C))
Q,y,eta=s.symbols('Q y eta',positive=True)
D=(1-x*x)**2+x*x/Q**2
eq('capacitor peak derivative',s.diff(D,x).subs(x,s.sqrt(1-1/(2*Q*Q))))
eq('capacitor peak height',D.subs(x,s.sqrt(1-1/(2*Q*Q)))-(1-1/(4*Q*Q))/(Q*Q))
eq('inductor peak derivative',s.diff(x**4/D,x).subs(x,1/s.sqrt(1-1/(2*Q*Q))))
F=(eta*eta+y)/((1-y)**2+eta*eta*y)
eq('real-coil impedance peak',s.diff(F,y).subs(y,s.sqrt(1+2*eta*eta)-eta*eta))
near('distinct numerical parallel peaks',[math.sqrt(1e8-4e6),1e4*math.sqrt(math.sqrt(1.08)-.04)],[9797.958971132712,9996.151682147773],rtol=2e-9)
near('transformer power conservation',100*(100/(40+24j)).real,abs(100/(40+24j))**2*40)
near('series resonant storage and loss Q',2*math.pi*(.02*.1**2)/(.1*(2*math.pi/5000)),10)
# Fourier response checked against exact piecewise ODE for square wave.
Rm,Lm,Um,T=2.,.3,3.,1.2;tau=Lm/Rm
a=math.exp(-T/(2*tau));Ip=Um/Rm*(1-a)/(1+a)
ipiece=lambda t:Um/Rm+(-Ip-Um/Rm)*math.exp(-t/tau)
ns=np.arange(1,20000,2);om=2*math.pi/T
irms2=8*Um**2/math.pi**2*np.sum(1/(ns**2*(Rm*Rm+(ns*om*Lm)**2)))
near('square wave Fourier RMS versus exact half-period dynamics',irms2,2/T*quad(lambda t:ipiece(t)**2,0,T/2)[0],rtol=1e-8)
for tm in [.13,.42,.58]:
    four=np.sum(4*Um/(math.pi*ns*np.sqrt(Rm**2+(ns*om*Lm)**2))*np.sin(ns*om*tm-np.arctan(ns*om*Lm/Rm)))
    near(f'square wave current Fourier/time t={tm}',four,ipiece(tm),rtol=1e-6,atol=1e-7)
t,alpha=s.symbols('t alpha',real=True);tau_s=s.symbols('tau',positive=True)
ph=s.atan(w*L/R);im=1/s.sqrt(R*R+w*w*L*L)
isw=im*(s.cos(w*t+alpha-ph)-s.cos(alpha-ph)*s.exp(-R*t/L))
eq('RL switch zero current',isw.subs(t,0))
eq('RL switch initial derivative',s.diff(isw,t).subs(t,0)*L-s.cos(alpha))
# Coupled matching independently from the two-loop linear system.
R1,R2,M,U=s.symbols('R1 R2 M U',positive=True)
Z2=R2+j*w*L;A=w*w*M*M*R2/(R2*R2+w*w*L*L)
Zin=R1+j*(w*L-1/(w*C))+w*w*M*M/Z2
M2=R1*(R2*R2+w*w*L*L)/(w*w*R2);Cm=1/(w*w*L*(1-R1/R2))
eq('joint matching real and reactive conditions',Zin.subs(M**2,M2).subs(C,Cm)-2*R1)
omega=1e4;ll=.01;mm=math.sqrt(10*(100**2+(omega*ll)**2)/(omega**2*100));cc=1/(omega**2*ll*.9)
curr=np.linalg.solve(np.array([[10+1j*(omega*ll-1/(omega*cc)),1j*omega*mm],[1j*omega*mm,100+1j*omega*ll]]),[10,0])
near('coupled matching direct 2x2 circuit power',abs(curr[1])**2*100,2.5)
assert 0<mm<ll and cc>0
checks.append(dict(name='coupled matching satisfies mutual-inductance bound',method='physical realizability',passed=True))
for dm,dc in [(.8,1),(1.2,1),(1,.8),(1,1.2)]:
    cr=np.linalg.solve(np.array([[10+1j*(omega*ll-1/(omega*cc*dc)),1j*omega*mm*dm],[1j*omega*mm*dm,100+1j*omega*ll]]),[10,0])
    assert abs(cr[1])**2*100<2.5
    checks.append(dict(name=f'joint optimum perturbation M={dm},C={dc}',method='numerical circuit recomputation',passed=True))
# Practice circuit node equations.
H=1/(1+3*x+x*x);v1=(1+x)*H
eq('two unbuffered lowpass nodes',(2+x)*v1-H-1)
eq('single LC loaded transfer', (1-1/(1-w*w*L*C+j*w*L/R))/(j*w*L)-(1/R+j*w*C)/(1-w*w*L*C+j*w*L/R))
w1=2*math.pi*60;w0=2*math.pi*1000;rr=1000;xx=1/math.sqrt(.01**2-1/rr**2)
ll=xx*w1/(w0*w0-w1*w1);cc=1/(w0*w0*ll)
near('inferred RLC 60Hz current',abs(1/rr+1/(1j*(w1*ll-1/(w1*cc)))),.01)
near('inferred RLC resonance',1/math.sqrt(ll*cc),w0)
theta=.01;omega=2*math.pi*200;mm=.001;rr=2*omega*mm/math.sin(theta);cc=math.tan(theta)/(2*omega*rr)
zt=rr*rr/(2*rr+1/(1j*omega*cc))
near('RC transfer magnitude',abs(zt),omega*mm)
near('RC transfer phase error',math.pi/2-cmath.phase(zt),theta)
for angle in [.0,.4]:
    p=quad(lambda t:math.sqrt(2)*100*math.cos(t)*(math.sqrt(2)*2*math.cos(t-angle)+math.sqrt(2)*3*math.cos(3*t+.7)),0,2*math.pi)[0]/(2*math.pi)
    near(f'harmonic real power phase={angle}',p,200*math.cos(angle))
gamma,wd,Qs,beta=s.symbols('gamma wd Qs beta',real=True)
aa=-Qs*s.cos(beta);bb=(w*Qs*s.sin(beta)+gamma*aa)/wd
qt=Qs*s.cos(w*t+beta)+s.exp(-gamma*t)*(aa*s.cos(wd*t)+bb*s.sin(wd*t))
eq('RLC switch initial charge',qt.subs(t,0));eq('RLC switch initial current',s.diff(qt,t).subs(t,0))
for n,coeff,target in [(1,.75,.3-.15j),(3,.25,9/74-3j/148)]:
    val=coeff*1j*n/(1+2j*n)
    near(f'cos-cubed harmonic {n}',np.array([val.real,-val.imag]),np.array([target.real,target.imag]))
# Power-factor full intervals, not just one endpoint.
omega=2*math.pi*50;uu=220;pp=2904;qq=3872;kt=math.sqrt(1/.95**2-1)
for cp in [(qq-pp*kt)/(omega*uu*uu),(qq+pp*kt)/(omega*uu*uu)]:
    current=uu/(6+8j)+1j*omega*cp*uu
    near('parallel compensation boundary true PF',current.real/abs(current),.95)
for cs in [1/(omega*(8+6*kt)),1/(omega*(8-6*kt))]:
    current=uu/(6+1j*(8-1/(omega*cs)))
    near('series compensation boundary true PF',current.real/abs(current),.95)
near('series correction changes original load power',(uu*.95/6)**2*6,7280.166666666667)
# Radio conditions and exact detuning formula.
coef=4*math.pi*1e-7*200*1e-5/.03
valid=[]
for N in range(1,150):
    ll=coef*N*N;c_low=1/((2*math.pi*5e5)**2*ll);c_high=1/((2*math.pi*1.5e6)**2*ll)
    if c_low<=300e-12 and c_high>=30e-12:valid.append(N)
assert valid==[64,65,66];checks.append(dict(name='all and only feasible integer turns',method='endpoint inequalities',passed=True))
ll=coef*65**2;rr=1.7e-8*65*2*math.sqrt(math.pi*1e-5)/(math.pi*.0005**2/4);w0=2*math.pi*1151e3;cc=1/(w0*w0*ll);ww=2*math.pi*1214e3
near('radio current ratio direct impedance',rr/abs(rr+1j*(ww*ll-1/(ww*cc))),.0002311314873343752)
# Twin-T independently solve full three-node matrix.
k=s.symbols('k',positive=True);va,vb,vo=s.symbols('va vb vo')
sol=s.solve([(2+k*x)*va-vo-1,(2*x+2)*vb-x*vo-x,(1+x)*vo-va-x*vb],[va,vb,vo])
eq('Twin T complete transfer',sol[vo].subs(k,2)-(1+x*x)/(1+4*x+x*x))
eq('Twin T zero at normalized frequency one',sol[vo].subs({k:2,x:j}))
# Infinite network: iterative positive-loss circuit, and outgoing lossless limit.
for omega in [.4,1.3,2.7]:
    zL=.002+1j*omega;zC=1/(1j*omega);zin=0j
    for _ in range(15000):zin=zL+1/(1/zC+1/zin) if zin!=0 else zL
    zexact=(zL+cmath.sqrt(zL*zL+4*zL*zC))/2
    near(f'positive-loss infinite LC iteration omega={omega}',zin,zexact,rtol=2e-7)
    lossless=(1j*omega+cmath.sqrt(4-omega*omega+0j))/2
    near(f'outgoing LC root equation omega={omega}',lossless**2-1j*omega*lossless-1,0,atol=1e-10)
# Ideal diode-capacitor tripler: switched charge conservation, independent of narrative.
cap=np.array([[2.,-1.,0.],[-1.,1.,0.],[0.,0.,1.]])
inc=np.array([[1.,-1.,0.],[0.,1.,-1.],[0.,0.,1.]])
v=np.zeros(3);prevu=0.;last=[]
active_sets=[]
for bits in itertools.product([False,True],repeat=3):
    ids=np.flatnonzero(bits);da=inc[:,ids]
    matrix=np.block([[cap,-da],[da.T,np.zeros((len(ids),len(ids)))]])
    active_sets.append((ids,np.linalg.inv(matrix)))
for step in range(1,30001):
    u=math.sin(2*math.pi*step/500)
    rhs=cap@v+np.array([prevu-u,u-prevu,0.]);bounds=np.array([u,0.,0.])
    found=False
    for ids,inverse in active_sets:
        ans=inverse@np.r_[rhs,bounds[ids]];vv=ans[:3];dq=ans[3:]
        if np.min(inc.T@vv-bounds)>=-1e-9 and (len(dq)==0 or np.min(dq)>=-1e-9):
            v=vv;found=True;break
    assert found
    prevu=u
    if step>29500:last.append(v.copy())
last=np.array(last)
near('tripler asymptotic ground-referenced output',last[:,2],np.full(500,3.),rtol=2e-5)
near('tripler first capacitor peak level',last[:,0],np.ones(500),rtol=2e-5)
near('tripler pump node minimum and maximum',[last[:,1].min(),last[:,1].max()],[1.,3.],rtol=2e-5)
# Coupled mode substitution and energy.
q1,q2,i1,i2=s.symbols('q1 q2 i1 i2',real=True)
for sign in [1,-1]:eq(f'coupled mode {sign}',(L+sign*M)/(C*(L+sign*M))-1/C)
di=s.Matrix([[L,M],[M,L]]).inv()*s.Matrix([-q1/C,-q2/C])
eq('mutual magnetic-energy conservation',(L*i1+M*i2)*di[0]+(M*i1+L*i2)*di[1]+q1*i1/C+q2*i2/C)
# Rotating brush: integrate first-order field/circuit equations to periodic state.
rg,lg,cg,It,period=.7,.2,.4,1.3,2.
def rhs(tm,y):return [(It*(tm/period-.5)-y[1])/cg,(y[0]-rg*y[1])/lg]
state=np.zeros(2)
for _ in range(55):state=solve_ivp(rhs,[0,period],state,rtol=1e-11,atol=1e-12).y[:,-1]
tt=np.linspace(0,period,101);cycle=solve_ivp(rhs,[0,period],state,t_eval=tt,dense_output=True,rtol=1e-11,atol=1e-12)
near('rotating brush periodic state continuity',cycle.y[:,-1],state,rtol=1e-8)
n=np.arange(1,10001);om=2*math.pi/period;coeff=1j*It/(math.pi*n)*(rg+1j*n*om*lg)/(1-(n*om)**2*lg*cg+1j*n*om*rg*cg)
four=np.real(np.exp(1j*np.outer(tt,n*om))@coeff)
near('rotating brush Fourier voltage versus original two-state ODE',four,cycle.y[0],rtol=1e-4,atol=4e-5)
near('rotating brush average output',quad(lambda tm:cycle.sol(tm)[0],0,period,epsabs=1e-10)[0]/period,0,atol=1e-9)
tau=rg*cg
urc=lambda t:rg*It*(t/period-.5-tau/period+math.exp(-t/tau)/(1-math.exp(-period/tau)))
near('rotating brush RC endpoint continuity',urc(0),urc(period))
near('rotating brush RC zero mean',quad(urc,0,period)[0],0,atol=1e-10)
for tm in [.1,.7,1.5]:
    deriv=rg*It*(1/period-math.exp(-tm/tau)/(tau*(1-math.exp(-period/tau))))
    near(f'rotating brush RC differential equation t={tm}',tau*deriv+urc(tm),rg*It*(tm/period-.5))
result=dict(status='passed',count=len(checks),checks=checks,source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (BOOK/'chapters').glob('ch20*.tex')},limits='独立复算覆盖本文给出的主要模型、例题与全部训练；不能代替原件与图文审查，也不是穷尽性零错误证明。')
(HERE/'physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(len(checks),'checks passed')
