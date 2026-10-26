"""Independent symbolic/numeric checks for the expanded knowledge explanations."""
from pathlib import Path
import hashlib
import json
import math
import sympy as s
from scipy.integrate import quad
from scipy.special import j1
from scipy.optimize import brentq

R=Path(__file__).resolve().parent
B=R.parents[1]
W=B.parents[1]
checks=[]
def check(name, condition):
    passed=bool(condition)
    checks.append(dict(name=name,passed=passed))
    assert passed,name
def zero(expr):
    return s.simplify(expr)==0

# Independent constraints at a shared planar hinge.
J=s.Matrix([[-1,0,1,0,0,0],[0,-1,0,1,0,0],[-1,0,0,0,1,0],[0,-1,0,0,0,1],[0,0,-1,0,1,0],[0,0,0,-1,0,1]])
check('three planar bodies at one hinge give four independent constraints',J.rank()==4)
n,k,m,h,r=s.symbols('n k m h r',positive=True)
R0=s.symbols('R0',positive=True)
curvature=n*k*r**(n-1)+3*m*h*h/r**4
check('power-law orbit curvature',zero(curvature.subs({k:m*h*h/R0**(n+3),r:R0})-(n+3)*m*h*h/R0**4))
src=(B/'chapters/ch05-theory.tex').read_text()
check('power-law exceptional exponent is explicitly excluded',r'对 $n\ne-3$' in src)
x,t,T,mu=s.symbols('x t T mu',positive=True)
y=s.Function('y')(x,t)
energy=mu*s.diff(y,t)**2/2+T*s.diff(y,x)**2/2
flux=-T*s.diff(y,t)*s.diff(y,x)
check('string energy continuity',zero((s.diff(energy,t)+s.diff(flux,x)).subs(s.diff(y,t,2),T/mu*s.diff(y,x,2))))
theta=s.symbols('theta',real=True)
check('isotropic photon reflected pressure angular factor',zero(s.integrate(s.cos(theta)**2*s.sin(theta),(theta,0,s.pi/2))-s.Rational(1,3)))
check('isotropic photon one-way energy flux angular factor',zero(s.integrate(s.cos(theta)*s.sin(theta),(theta,0,s.pi/2))/2-s.Rational(1,4)))
check('absorbing pressure is half the reflecting pressure',zero(s.integrate(s.cos(theta)**2*s.sin(theta),(theta,0,s.pi/2))/2-s.Rational(1,6)))
temp,temp0,dH,dG0=s.symbols('temp temp0 dH dG0',positive=True)
dG=temp/temp0*dG0+dH*(1-temp/temp0)
check('integrated Gibbs-Helmholtz slope',zero(s.diff(dG/temp,temp)+dH/temp**2))
check('Gibbs-Helmholtz reference value',zero(dG.subs(temp,temp0)-dG0))
beta,delta=s.symbols('beta delta',positive=True)
Z=1+s.exp(-beta*delta)
U=-s.diff(s.log(Z),beta)
variance=delta**2*s.exp(-beta*delta)/Z-U**2
check('two-state partition variance from second derivative',zero(s.diff(s.log(Z),beta,2)-variance))
check('two-state energy is probability-weighted',zero(U-delta*s.exp(-beta*delta)/Z))
pa,pb=s.symbols('pa pb',positive=True)
check('independent partition factors multiply',zero((1+pa)*(1+pb)-(1+pa+pb+pa*pb)))
q=s.symbols('q',positive=True)
check('Gaussian state fluctuation nonnegative',float(variance.subs({beta:2,delta:3}))>0)

tau,u0,uinf=s.symbols('tau u0 uinf',positive=True)
u=uinf+(u0-uinf)*s.exp(-t/tau)
check('first-order RC differential equation',zero(tau*s.diff(u,t)+u-uinf))
check('RC initial condition',zero(u.subs(t,0)-u0))
check('RC final condition',zero(s.limit(u,t,s.oo)-uinf))
z=s.symbols('z',positive=True)
H=1/(1+s.I*z)
check('RC magnitude squared',zero(s.expand_complex(H*s.conjugate(H))-1/(1+z*z)))
check('RC cutoff half power',zero((H*s.conjugate(H)).subs(z,1)-s.Rational(1,2)))
Rs,RL,Xs,E=s.symbols('Rs RL Xs E',positive=True)
power=E**2*RL/((Rs+RL)**2+Xs**2)
check('constrained load power derivative',zero(s.diff(power,RL)-E**2*(Rs**2+Xs**2-RL**2)/((Rs+RL)**2+Xs**2)**2))
check('resistive optimum',zero(s.diff(power,RL).subs(RL,s.sqrt(Rs**2+Xs**2))))
check('conjugate-match maximum power',zero(power.subs({RL:Rs,Xs:0})-E**2/(4*Rs)))
Q=s.symbols('Q',positive=True)
D=(1-z*z)**2+z*z/Q**2
check('capacitor-response stationary condition',zero(s.diff(D,z)-2*z*(2*z*z-2+1/Q**2)))
check('capacitor-response peak location',zero(s.diff(D,z).subs(z,s.sqrt(1-1/(2*Q**2)))))
ss,RR,CC=s.symbols('ss RR CC',positive=True)
low=1/(1+ss*RR*CC);high=ss*RR*CC/(1+ss*RR*CC)
check('complementary RC outputs',zero(low+high-1))
check('RC natural root',zero((1+ss*RR*CC).subs(ss,-1/(RR*CC))))
Um,period=s.symbols('Um period',positive=True)
check('triangular-wave mean square',zero(4/period*s.integrate((4*Um*t/period)**2,(t,0,period/4))-Um**2/3))
check('rectified sine average',zero(s.integrate(s.sin(theta),(theta,0,s.pi))/s.pi-2/s.pi))
for order in [1,2,3,5]:
    coeff=2/(2*s.pi)*(s.integrate(s.sin(order*theta),(theta,0,s.pi))-s.integrate(s.sin(order*theta),(theta,s.pi,2*s.pi)))
    check(f'square-wave coefficient n={order}',zero(coeff-2*(1-(-1)**order)/(order*s.pi)))
L,C,omega=s.symbols('L C omega',positive=True)
Zlad=s.sqrt(L/C-omega**2*L**2/4)+s.I*omega*L/2
check('LC ladder input-root quadratic',zero(Zlad**2-s.I*omega*L*Zlad-L/C))
check('LC lattice dispersion from node equation',zero(s.exp(s.I*theta)+s.exp(-s.I*theta)-2+4*s.sin(theta/2)**2))

index,angle,thickness=s.symbols('index angle thickness',positive=True)
film=2*index*thickness/s.cos(angle)-2*index*s.sin(angle)*thickness*s.tan(angle)
check('thin-film projection correction',zero(s.trigsimp(film-2*index*thickness*s.cos(angle))))
reflect,phase=s.symbols('reflect phase',real=True)
check('Airy denominator',zero(s.expand_trig((1-reflect)**2+4*reflect*s.sin(phase/2)**2)-(1+reflect**2-2*reflect*s.cos(phase))))
for beams in [2,5,12]:
    psi=2*math.pi/beams
    amplitude=sum(complex(math.cos(j*psi),math.sin(j*psi)) for j in range(beams))
    check(f'finite-beam first zero N={beams}',abs(amplitude)<1e-12)
k0,f,xx,yy,xi,eta=s.symbols('k0 f xx yy xi eta',real=True)
check('lens cancellation of aperture quadratic phase',zero(k0*((xx-xi)**2+(yy-eta)**2)/(2*f)-k0*(xi*xi+eta*eta)/(2*f)-(k0*(xx*xx+yy*yy)/(2*f)-k0*(xx*xi+yy*eta)/f)))
a,qq=s.symbols('a qq',positive=True)
check('rectangular-cell Fourier integral',zero(s.expand_complex(s.integrate(s.exp(-s.I*qq*xi),(xi,-a/2,a/2))-2*s.sin(qq*a/2)/qq)))
check('sinc power integral',abs(quad(lambda v:(math.sin(v)/v)**2 if v else 1,0,10000,limit=2000)[0]+.00005-math.pi/2)<2e-8)
airy_zero=brentq(j1,3.5,4.0)
check('Airy first-zero coefficient',abs(airy_zero/math.pi-1.219669891)<1e-9)
for phase_step in [.3,1.2,math.pi]:
    u=.8;M=7
    direct=sum(complex(math.cos(j*phase_step),math.sin(j*phase_step))*complex(math.cos(-u*(j+.5)),math.sin(-u*(j+.5))) for j in range(M))
    factor=complex(math.cos(-u/2),math.sin(-u/2))*sum(complex(math.cos(j*(phase_step-u)),math.sin(j*(phase_step-u))) for j in range(M))
    check(f'step-phase grating factorization delta={phase_step}',abs(direct-factor)<1e-12)
T0,Bb=s.symbols('T0 Bb',positive=True)
TL=s.sqrt(T0*T0+Bb*Bb/(T0*T0))
check('Gaussian width ratio',zero(TL/T0-s.sqrt(1+(Bb/T0**2)**2)))
check('Gaussian integrated envelope unchanged',zero((T0/TL)*s.sqrt(s.pi)*TL-s.sqrt(s.pi)*T0))
check('Gaussian intensity half-maximum position',zero(s.exp(-(TL*s.sqrt(s.log(2)))**2/TL**2)-s.Rational(1,2)))
check('illustrative broadened plot has equal area',abs(quad(lambda v:math.exp(-v*v),-10,10)[0]-quad(lambda v:math.exp(-v*v/2)/math.sqrt(2),-10,10)[0])<1e-10)

bindings={str(p.relative_to(W)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((B/'chapters').glob('ch*.tex'))}
out=dict(status='passed',count=len(checks),checks=checks,current_source_sha256=bindings)
(R/'physics_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Independent physics checks passed:',len(checks))
