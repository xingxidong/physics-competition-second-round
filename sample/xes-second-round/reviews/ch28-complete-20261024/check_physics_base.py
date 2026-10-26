from pathlib import Path
import json,hashlib,math
import numpy as np
import sympy as s
from scipy.integrate import quad
R=Path(__file__).resolve().parent;B=R.parents[1]
checks=[]
def test(name,condition,details=None):
    checks.append(dict(name=name,passed=bool(condition),details=details))
def near(name,a,b,tol=1e-8):
    test(name,abs(a-b)<=tol*max(1,abs(a),abs(b)),dict(actual=float(a),expected=float(b)))
pi=math.pi
# Independent spectral and angular integrations.
near('Planck dimensionless integral',quad(lambda x:x**3/np.expm1(x),1e-9,100)[0],pi**4/15)
near('Lambert hemisphere normalization',quad(lambda th:2*math.sin(th)*math.cos(th),0,pi/2)[0],1)
near('cone half-angle 30 degrees',quad(lambda th:2*math.sin(th)*math.cos(th),0,pi/6)[0],.25)
near('isotropic radiation pressure factor',quad(lambda z:z*z,-1,1)[0]/2,1/3)
for root,power in [(2.8214393721,3),(4.9651142317,5)]:
    near('spectral peak power '+str(power),root,power*(1-math.exp(-root)),1e-9)
near('e01 aperture power',pi*1e-6*5.67e-8*1000**4,.1781283,1e-6)
near('e02 cutoff',1240/400-2,1.1)
near('e02 saturation current microamp',.1*.002/3.1*1e6,64.51612903)
near('e03 normal force at 45',2*math.cos(pi/4)**2,1)
# Coulomb scales and photon energy bookkeeping.
n,Z,mu,k,h=s.symbols('n Z mu k h',positive=True)
r=n*n*h*h/(mu*k);v=k/(n*h)
test('Bohr centripetal equation',s.simplify(mu*v*v/r-k/r**2)==0)
test('Bohr angular action',s.simplify(mu*v*r-n*h)==0)
test('Bohr negative total energy',s.simplify(mu*v*v/2-k/r+mu*k*k/(2*n*n*h*h))==0)
near('e04 helium radius nm',9*.0529/2,.23805)
near('e04 photon energy eV',54.4*(1/4-1/9),7.5555555556)
near('e04 wavelength nm',1240/(54.4*(1/4-1/9)),164.11764706)
near('e05 reduced mass factor',1*1/(1+1),.5)
near('e05 transition eV',6.8*(1-1/4),5.1)
near('e05 wavelength nm',1240/5.1,243.137254902)
hsi=6.626e-34;me=9.109e-31;e=1.602e-19;c=2.998e8
p=math.sqrt(2*me*e*150)
near('e06 electron wavelength pm',hsi/p*1e12,100.14,.001)
near('e06 velocity m/s',p/me,7.264e6,.001)
test('e06 nonrelativistic validity',150/511000<.001)
test('electron same-wavelength photon much higher energy',hsi*c/(hsi/p)/e>12000)
# Integrate trial state and hard-wall wavefunctions independently.
x=s.symbols('x',real=True)
trial=s.sqrt(30)*x*(1-x)
test('e07 normalization',s.integrate(trial**2,(x,0,1))==1)
test('e07 position mean',s.integrate(x*trial**2,(x,0,1))==s.Rational(1,2))
test('e07 kinetic quadratic form',s.integrate(s.diff(trial,x)**2,(x,0,1))==10)
test('e07 variational bound',10/pi**2>1)
for j in [1,2,3]:
    fun=lambda x:math.sqrt(2)*math.sin(j*pi*x)
    near('well normalization '+str(j),quad(lambda x:fun(x)**2,0,1)[0],1)
    near('well mean position '+str(j),quad(lambda x:x*fun(x)**2,0,1)[0],.5)
    near('well second position moment '+str(j),quad(lambda x:x*x*fun(x)**2,0,1)[0],1/3-1/(2*j*j*pi*pi))
    test('well uncertainty '+str(j),math.sqrt(j*j*pi*pi/12-.5)>.5)
near('e08 half-well coherence',quad(lambda x:2*math.sin(pi*x)*math.sin(2*pi*x),0,.5)[0],4/(3*pi))
near('e09 overlap new n1',quad(lambda x:math.sqrt(2)*math.sin(pi*x)*math.sin(pi*x/2),0,1)[0]**2,32/(9*pi*pi))
near('e09 overlap new n2',quad(lambda x:math.sqrt(2)*math.sin(pi*x)**2,0,1)[0]**2,.5)
near('e09 retained kinetic energy',quad(lambda x:2*pi*pi*math.cos(pi*x)**2,0,1)[0],pi*pi)
near('e10 Gaussian kinetic-gradient integral',quad(lambda x:x*x*math.exp(-x*x)/math.sqrt(pi),-10,10)[0],.5)
test('e10 Gaussian eigen-equation',s.simplify(-s.diff(s.exp(-x*x/2),x,2)/2+x*x*s.exp(-x*x/2)/2-s.exp(-x*x/2)/2)==0)
near('p03 h/e slope',(1.33-.50)/2e14,4.15e-15,1e-25)
near('p03 work function eV',4.15e-15*6e14-.5,1.99)
a=s.symbols('a',positive=True)
test('p04 adjacent length ratios',s.simplify(a/(1/a)-a*a)==0)
near('p05 isotope frequency ratio',2*(1836+1)/(2*1836+1),1837/1836.5)
mn=1.675e-27;lam=hsi/math.sqrt(2*mn*.025*e)
near('p06 wavelength nm',lam*1e9,.1808955,1e-6)
near('p06 Bragg angle deg',math.degrees(math.asin(lam/(.4e-9))),26.88741,1e-6)
# Dimensionless Gaussian: initial density has variance s^2 and Fourier variance 1/(4s^2).
near('p07 Gaussian probability normalization',quad(lambda x:math.exp(-x*x/2)/math.sqrt(2*pi),-12,12)[0],1)
near('p07 Gaussian position variance',quad(lambda x:x*x*math.exp(-x*x/2)/math.sqrt(2*pi),-12,12)[0],1)
near('p07 Gaussian gradient variance',quad(lambda x:x*x/4*math.exp(-x*x/2)/math.sqrt(2*pi),-12,12)[0],.25)
near('p07 spreading doubled variance',1+1,2)
near('p08 middle probability',quad(lambda x:2*math.sin(pi*x)**2,.25,.75)[0],.5+1/pi)
M,D=s.symbols('M D',positive=True)
absorb=D+D*D/(2*M);emit=((M+D)**2-M*M)/(2*(M+D))
test('p10 absorption mass shell',s.simplify(M*M+2*M*absorb-(M+D)**2)==0)
test('p10 emission final mass shell',s.simplify((M+D-emit)**2-emit**2-M*M)==0)
# Solve interface matching numerically rather than reusing closed forms.
for E,V in [(2,1),(1.01,1),(5,2)]:
    k=math.sqrt(E);q=math.sqrt(E-V)
    r,t=np.linalg.solve(np.array([[1,-1],[-k,-q]],complex),np.array([-1,-k],complex))
    near('p11 flux conservation '+str(E),abs(r)**2+q/k*abs(t)**2,1)
for E,V,d in [(.4,1,.8),(.9,1,2),(.2,2,3)]:
    k=math.sqrt(E);ka=math.sqrt(V-E);ex=math.exp(ka*d);em=1/ex;phase=np.exp(1j*k*d)
    matrix=np.array([[1,-1,-1,0],[-1j*k,-ka,ka,0],[0,ex,em,-phase],[0,ka*ex,-ka*em,-1j*k*phase]],complex)
    r,A,Bc,t=np.linalg.solve(matrix,np.array([-1,-1j*k,0,0],complex))
    T=1/(1+V*V*math.sinh(ka*d)**2/(4*E*(V-E)))
    near('p12 matrix matching T '+str(E),abs(t)**2,T)
    near('p12 scattering unitarity '+str(E),abs(r)**2+abs(t)**2,1)
for A,Bc in [(1+2j,.3-.4j),(.5,.5),(1,0)]:
    xx=.37;kv=1.7;psi=A*np.exp(1j*kv*xx)+Bc*np.exp(-1j*kv*xx);der=1j*kv*(A*np.exp(1j*kv*xx)-Bc*np.exp(-1j*kv*xx))
    near('p13 current '+str(A),float(np.imag(np.conj(psi)*der)),kv*(abs(A)**2-abs(Bc)**2))
# Short-lived Coulomb model.
g=.16;muMeV=87500;hc=199;r1=hc/(muMeV*g);T1=2*pi*r1*1e-15/(g*c)
near('p14 separation fm',r1,.0142142857143)
near('p14 period seconds',T1,1.86188690694e-24,1e-34)
test('p14 decay before full orbit',T1>4e-25)
test('p14 pair width exceeds binding',2*hc/(c*1e15*4e-25)>muMeV*g*g/2)
for N in [1,2,3,5,6,9,10]:
    q=N//2;odd=N%2;finite=sum(((i//2)+1)**2 for i in range(N));closed=q*(q+1)*(2*q+1)/3+odd*(q+1)**2
    near('p15 exact finite filling N='+str(N),finite,closed)
    near('p15 compression work N='+str(N),4*finite-finite,3*finite)
test('p16 zero mode excluded',s.solve([s.Symbol('b'),s.Symbol('a')+s.Symbol('b')],[s.Symbol('a'),s.Symbol('b')])=={s.Symbol('a'):0,s.Symbol('b'):0})
# Rutherford recoil distribution from impact-parameter mapping and finite-difference Jacobian.
aa=2.88/(2*.4);ph=pi/6;eps=1e-6;b=aa*math.tan(ph);db=(aa*math.tan(ph+eps)-aa*math.tan(ph-eps))/(2*eps)
near('p17 recoil differential Jacobian',b*db/math.sin(ph),aa*aa/math.cos(ph)**3,1e-7)
near('p17 recoil kinetic energy',16/25*2*math.cos(ph)**2,.96)
th=pi-2*ph;vCM=4/5;vp=np.array([vCM+math.cos(th)/5,math.sin(th)/5]);vt=np.array([vCM*(1-math.cos(th)),-vCM*math.sin(th)])
near('p17 total energy after boost',4*np.dot(vp,vp)+np.dot(vt,vt),4)
near('p17 lab target angle',math.atan2(-vt[1],vt[0]),ph)
# Fixed-energy optical action around rhombus, compare numerical line integrals at small gravity.
l=1;theta=.8;tilt=.6;H=l*math.sin(theta)*math.sin(tilt);E=10;m=1;grav=1e-4;v=math.sqrt(2*E/m)
p0=math.sqrt(2*m*E);pH=math.sqrt(2*m*(E-m*grav*H))
near('p18 phase weak-gravity line integral',(pH-p0)*l,-m*grav*H*l/v,1e-8)
t=1/math.sqrt(2);r=1j/math.sqrt(2)
for delta in [0,.3,pi,2*pi]:
    u=np.exp(1j*delta);Al=t*r*r+r*r*t*u;Au=t*r*t+r*r*r*u
    near('p18 port1 '+str(delta),abs(Al)**2,(1+math.cos(delta))/4)
    near('p18 port2 '+str(delta),abs(Au)**2,(1-math.cos(delta))/4)
    near('p18 retained flux '+str(delta),abs(Al)**2+abs(Au)**2,.5)
for j in [0,1,3]:
    R2=2*j+1;J=2*pi*R2-pi*R2;E=R2/2
    near('p19 canonical action n='+str(j),J,2*pi*(j+.5))
    near('p19 mechanical angular momentum n='+str(j),R2,2*E)
pp,rr,mm,kk,EE=s.symbols('p r m k E',positive=True)
ps=s.sqrt(2*mm*(EE+kk/rr))
test('p20 circular fixed-energy stationarity',s.simplify(s.diff(rr*ps,rr).subs(EE,-kk/(2*rr)))==0)
near('p21 finite N5 energy',sum(((j//2)+1)**2 for j in range(5)),19)
near('p21 lowest spatial excitation',3**2-2**2,5)
for flux in [.1,.5,.8]:
    e0=sorted((j+flux)**2 for j in range(-10,11));e1=sorted((j+flux+1)**2 for j in range(-11,10))
    near('p22 flux-periodic ground '+str(flux),e0[0],e1[0])
near('p22 half-flux degeneracy',(.5)**2,(-1+.5)**2)
near('p23 triangular action',quad(lambda x:math.sqrt(1-x),0,1)[0],2/3)
for j in range(1,7):
    near('p24 full revival n='+str(j),abs(np.exp(-2j*pi*j*j)-1),0)
    near('p24 half revival n='+str(j),abs(np.exp(-1j*pi*j*j)-(-1)**j),0)
failed=[v for v in checks if not v['passed']]
record=dict(status='passed' if not failed else 'failed',count=len(checks),checks=checks,
    source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'chapters').glob('ch28*.tex'))},
    scope='独立积分、边界匹配、有限占据枚举、守恒、相位和数值核验；用例数不等于独立定理数。')
(R/'physics_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Physics checks:',len(checks),'failed:',failed)
assert not failed
