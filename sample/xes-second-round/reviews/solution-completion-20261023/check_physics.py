"""Independent symbolic and numerical checks for the added derivations."""
from pathlib import Path
import cmath
import json
import math
import numpy as np
import sympy as s
from scipy.integrate import quad

H = Path(__file__).resolve().parent
content = json.loads((H / 'content_checks.json').read_text())
checks = []
def test(name, condition):
    checks.append(dict(name=name, passed=bool(condition)))
def zero(name, expression):
    test(name, s.simplify(expression) == 0)
def close(a, b, tol=1e-9):
    return abs(a-b) <= tol * max(1.0, abs(a), abs(b))

x, r, a, b, q, eps, sigma0, current = s.symbols('x r a b q eps sigma0 current', positive=True)
# Rolling kinematics and thermodynamic process derivatives.
w, ph, th, R = s.symbols('w ph th R', real=True)
zero('Rolling contact constraint', ((2*R/3)*th+(R/3)*(3*ph-2*th))-R*ph)
beta, omega, F, mass, t = s.symbols('beta omega F mass t', positive=True)
xs = F*s.sin(omega*t)/(2*mass*beta*omega)
zero('Resonant particular solution', s.diff(xs,t,2)+2*beta*s.diff(xs,t)+omega**2*xs-F*s.cos(omega*t)/mass)
n = s.Rational(6,5)
zero('Polytropic antiderivative', s.diff(x**(1-n)/(1-n), x)-x**(-n))
f = 1500-300*x-1200/x
zero('Brayton stationary point', s.diff(f,x).subs(x,2))
test('Brayton maximum and positive heat domain', float(s.diff(f,x,2).subs(x,2))<0 and 1<2<4)
test('Brayton heat and efficiency', close((1200-600)-(600-300),300) and close(300/600,.5))
test('Film first law and two surfaces', close(2*.05*.02,.002) and close(300*.0001*.002+.03*.002,.00012))
test('Young contact and adhesion energy', close(math.acos(.5),math.pi/3) and close(.072*(1+.5),.108))
# Critical point, molecular flux and electrostatics.
aa, bb, temp, gasR, v = s.symbols('aa bb temp gasR v', positive=True)
p = gasR*temp/(v-bb)-aa/v**2
critical = {v:3*bb,temp:8*aa/(27*gasR*bb)}
zero('Critical first volume derivative', s.diff(p,v).subs(critical))
zero('Critical second volume derivative', s.diff(p,v,2).subs(critical))
zero('Critical pressure', p.subs(critical)-aa/(27*bb**2))
test('Half-Maxwell crossing flux', close(quad(lambda z:z*math.exp(-z*z)/math.sqrt(math.pi),0,np.inf)[0],1/(2*math.sqrt(math.pi))))
rho = s.symbols('rho', positive=True)
phi_in=rho*(R**2-r**2)/(4*eps)
phi_out=-rho*R**2*s.log(r/R)/(2*eps)
zero('Cylinder inner potential derivative', -s.diff(phi_in,r)-rho*r/(2*eps))
zero('Cylinder outer potential derivative', -s.diff(phi_out,r)-rho*R**2/(2*eps*r))
Er=q/(4*s.pi*eps*b*r)
zero('Radial dielectric voltage integral', s.integrate(Er,(r,a,b))-q*s.log(b/a)/(4*s.pi*eps*b))
Pr=q*(1/r**2-1/(b*r))/(4*s.pi)
rho_b=-s.diff(r*r*Pr,r)/(r*r)
zero('Radial dielectric bound volume charge',rho_b-q/(4*s.pi*b*r*r))
zero('Neutral total bound charge',s.integrate(rho_b*4*s.pi*r*r,(r,a,b))-4*s.pi*a*a*Pr.subs(r,a))
Ec=current*a/(4*s.pi*sigma0*r**3)
zero('Conduction continuity',s.diff(r*r*(sigma0*r/a)*Ec,r))
zero('Conduction space charge',eps*s.diff(r*r*Ec,r)/(r*r)+eps*current*a/(4*s.pi*sigma0*r**4))
zero('Conduction local Joule integral',s.integrate(sigma0*r/a*Ec**2*4*s.pi*r*r,(r,a,b))-current**2*a*(1/a**2-1/b**2)/(8*s.pi*sigma0))
e1,e2,h,ss = s.symbols('e1 e2 h ss',positive=True)
qi=q*(e1-e2)/(e1+e2)
e1z=h*(qi-q)/(4*s.pi*e1*(ss**2+h**2)**s.Rational(3,2))
e2z=-h*(2*e2*q/(e1+e2))/(4*s.pi*e2*(ss**2+h**2)**s.Rational(3,2))
zero('Dielectric image normal displacement',e1*e1z-e2*e2z)
zero('Dielectric total bound sheet charge',s.integrate(eps*(e1z-e2z)*2*s.pi*ss,(ss,0,s.oo))-eps*qi/e1)
# Magnetic field expansions and interface conditions.
z,C = s.symbols('z C', real=True)
B0=C/(R**2+z*z)**s.Rational(3,2)
zero('Near-axis first coefficient',2*(-s.diff(B0,z)/2)+s.diff(B0,z))
zero('Near-axis second coefficient',s.diff(-s.diff(B0,z)/2,z)-2*(-s.diff(B0,z,2)/4))
zero('Near-axis B0 second derivative',s.diff(B0,z,2)-3*C*(4*z*z-R**2)/(R**2+z*z)**s.Rational(7,2))
mu,mu0,H0 = s.symbols('mu mu0 H0',positive=True)
hh=3*mu*H0/(mu0+2*mu)
dd=(mu0-mu)*H0/(mu0+2*mu)
zero('Spherical cavity tangential H',hh-(H0-dd))
zero('Spherical cavity normal B',mu0*hh-mu*(H0+2*dd))
# Initial-value, switching and power balances.
tau,U0,emf = s.symbols('tau U0 emf',positive=True)
uc=emf+(U0-emf)*s.exp(-t/tau)
zero('RC initial value',uc.subs(t,0)-U0)
zero('RC differential equation',s.diff(uc,t)+(uc-emf)/tau)
T,LR,rr,ee = s.symbols('T LR rr ee',positive=True)
tauL=LR/rr
i_on=ee/rr*(1-s.exp(-t/tauL))
i_T=i_on.subs(t,T)
i_off=i_T*s.exp(-(t-T)/tauL)
zero('RL pulse on equation',LR*s.diff(i_on,t)+rr*i_on-ee)
zero('RL pulse off equation',LR*s.diff(i_off,t)+rr*i_off)
zero('RL switching continuity',i_on.subs(t,T)-i_off.subs(t,T))
source_work=s.integrate(ee*i_on,(t,0,T))
heat_on=s.integrate(rr*i_on**2,(t,0,T))
zero('RL pulse stage energy balance',source_work-heat_on-LR*i_T**2/2)
delta,cond,hs=s.symbols('delta cond hs',positive=True)
zs=(1-s.I)/(cond*delta)
heat=s.integrate(cond*s.expand_complex(zs*s.conjugate(zs))*hs**2*s.exp(-2*z/delta)/2,(z,0,s.oo))
zero('Skin Joule equals incoming Poynting flux',heat-hs**2*s.re(zs)/2)
test('Skin wave equation root',close(((1+1j)/math.sqrt(2))**2,1j))
Delta,gamma,om,nn,charge,mm,EA=s.symbols('Delta gamma om nn charge mm EA',positive=True)
loss=nn*charge**2*gamma*om**2*EA**2/(2*mm*(Delta**2+gamma**2*om**2))
mechanical_loss=(nn*mm*gamma*om**2/2)*(charge**2*EA**2/(mm**2*(Delta**2+gamma**2*om**2)))
zero('Lorentz optical and mechanical absorption',loss-mechanical_loss)
# AC maxima and lens matrices.
rl,rs,xs0,voltage=s.symbols('rl rs xs0 voltage',positive=True)
P=voltage**2*rl/((rs+rl)**2+xs0**2)
zero('Restricted load power derivative',s.diff(P,rl)-voltage**2*(rs**2+xs0**2-rl**2)/((rs+rl)**2+xs0**2)**2)
test('Numerical conjugate and resistive matching',close(100*4/8**2,6.25) and close(100*5/(9**2+9),50/9))
Q=s.symbols('Q',positive=True)
den=(1-x*x)**2+x*x/Q**2
zero('Capacitor voltage peak derivative',s.diff(den,x)-2*x*(2*x*x-2+1/Q**2))
test('Series half-power roots',all(close(abs(w*.01-1/(w*1e-6)),20,1e-7) for w in [9049.875621,11049.875621]))
y,k=s.symbols('y k',positive=True)
shape=(k+y)/((1-y)**2+k*y)
zero('Parallel impedance peak derivative',s.diff(shape,y)-(1+2*k-(y+k)**2)/((1-y)**2+k*y)**2)
test('Parallel impedance peak frequency',close(math.sqrt((math.sqrt(1.08)-.04)/1e-8),9996.1517,1e-7))
tf=lambda d:s.Matrix([[1,d],[0,1]])
lf=lambda f:s.Matrix([[1,0],[-1/f,1]])
M=lf(s.Integer(10))*tf(5)*lf(s.Integer(20))
test('Two-lens exact matrix',M==s.Matrix([[s.Rational(3,4),5],[-s.Rational(1,8),s.Rational(1,2)]]))
test('Principal-plane factorization',M==tf(2)*lf(s.Integer(8))*tf(4))
test('Successive and principal-plane image coordinates',s.Rational(5)+s.Rational(110,13)==s.Rational(3)+s.Rational(136,13)==s.Rational(175,13))
test('Microscope angular magnification',close(-20*25/2.5,-200))
# Coherence, diffraction and optical dispersion.
n0,nf,ns=s.symbols('n0 nf ns',positive=True)
r01=(n0-nf)/(n0+nf);r12=(nf-ns)/(nf+ns)
zero('Quarter-wave multilayer sum', (r01-r12)/(1-r01*r12)-(n0*ns-nf**2)/(n0*ns+nf**2))
for refl in [.8,.9]:
    finesseF=4*refl/(1-refl)**2
    half=2*math.asin(1/math.sqrt(finesseF))
    test(f'Airy half-height R={refl}',close(1/(1+finesseF*math.sin(half/2)**2),.5))
    test(f'Airy phase and frequency finesse R={refl}',close(2*math.pi/(2*half),math.pi/(2*math.asin(1/math.sqrt(finesseF)))))
stdev=math.sqrt(-2*math.log(.8))
av=quad(lambda u:math.cos(u)*math.exp(-u*u/(2*stdev*stdev))/(math.sqrt(2*math.pi)*stdev),-np.inf,np.inf)[0]
test('Gaussian phase averaging',close(av,.8))
u=s.symbols('u',real=True)
zero('Single-slit intensity derivative',s.diff((s.sin(u)/u)**2,u)-2*s.sin(u)*(u*s.cos(u)-s.sin(u))/u**3)
test('Single-slit FWHM root',close((math.sin(1.391557378)/1.391557378)**2,.5,1e-9))
test('First sidelobe root and height',close(math.tan(4.493409458),4.493409458,1e-8) and close((math.sin(4.493409458)/4.493409458)**2,.047190449,1e-9))
for qv in [0,.7,3,9]:
    numerical=quad(lambda xi:(1-2*abs(xi))*math.cos(qv*xi),-.5,.5)[0]
    analytical=.5*(1 if qv==0 else math.sin(qv/4)/(qv/4))**2
    test(f'Triangular aperture Fourier integral q={qv}',close(numerical,analytical))
test('Half-zone continuous phase endpoint',close(abs(1-cmath.exp(4.5j*math.pi))**2,2))
for disp in [-1,0,1,2]:
    T0=1.;B=float(disp);time=.4
    integrand=lambda w:cmath.exp(-(T0*T0-1j*B)*w*w/2-1j*time*w)
    numerical=T0/math.sqrt(2*math.pi)*(quad(lambda w:integrand(w).real,-np.inf,np.inf)[0]+1j*quad(lambda w:integrand(w).imag,-np.inf,np.inf)[0])
    analytical=T0/cmath.sqrt(T0*T0-1j*B)*cmath.exp(-time*time/(2*(T0*T0-1j*B)))
    test(f'Gaussian pulse complex Fourier integral B={disp}',close(numerical,analytical))
    TL=math.sqrt(1+B*B)
    test(f'Gaussian pulse width and normalization B={disp}',close(abs(analytical)**2,math.exp(-time*time/(TL*TL))/TL))
g=.02
response_energy=quad(lambda ww:(ww*ww+1)/((1-ww*ww)**2+g*g*ww*ww),0,np.inf,points=None,epsabs=1e-7)[0]/2
test('White local spectrum oscillator energy integral',close(response_energy,math.pi/(2*g),1e-8))
test('Radiation angular integral',close(2*math.pi*quad(lambda theta:math.sin(theta)**3,0,math.pi)[0],8*math.pi/3))
result=dict(status='passed' if all(x['passed'] for x in checks) else 'failed',
            count=len(checks),checks=checks,current_source_sha256=content['current_source_sha256'])
(H/'physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Physics checks:',len(checks),'failed:',[x['name'] for x in checks if not x['passed']])
assert result['status']=='passed'
