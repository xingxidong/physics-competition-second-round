from pathlib import Path
import json,math
import sympy as s
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.special import jv
HERE=Path(__file__).resolve().parent;checks=[]
def symbolic(name,v):
    v=s.simplify(v);assert v==0,(name,v)
    checks.append(dict(name=name,method="independent symbolic derivation",passed=True))
def numeric(name,v,e,tol=1e-9):
    assert np.allclose(v,e,rtol=tol,atol=tol*(float(np.max(np.abs(e))) if np.any(np.asarray(e)!=0) else 1.0)),(name,v,e)
    checks.append(dict(name=name,method="independent integration or numerical dynamics",passed=True))
x=s.symbols('x',positive=True)
J0=s.besselj(0,x).series(x,0,10).removeO();J1=s.besselj(1,x).series(x,0,11).removeO();J2=s.besselj(2,x).series(x,0,10).removeO()
Cratio=4*J1**2/(x*x*(J0*J0+J1*J1));Lratio=2*(1-J0*J2/J1**2)
symbolic("capacitor electric-energy first frequency correction",s.series(Cratio,x,0,6).removeO()-(1-x**4/192))
symbolic("capacitor magnetic-energy first frequency correction",s.series(Lratio,x,0,4).removeO()-(1+x*x/12))
for xx in [.1,.3,.7]:
    d=.2;WE=math.pi*d*quad(lambda r:jv(0,xx*r)**2*r,0,1,epsabs=1e-12)[0]
    WB=math.pi*d*quad(lambda r:jv(1,xx*r)**2*r,0,1,epsabs=1e-12)[0]
    Q=2*math.pi*jv(1,xx)/xx;I=xx*Q
    numeric(f"circular capacitor electric-energy radial quadrature x={xx}",Q*Q/(2*WE)/(math.pi/d),4*jv(1,xx)**2/(xx*xx*(jv(0,xx)**2+jv(1,xx)**2)))
    numeric(f"circular capacitor magnetic-energy radial quadrature x={xx}",2*WB/(I*I)/(d/(8*math.pi)),2*(1-jv(0,xx)*jv(2,xx)/jv(1,xx)**2))
mu,eps,sig,beta,a,r,t,l=s.symbols('mu eps sig beta a r t l',positive=True)
Bz=mu*sig*beta*a*t;Ephi=-mu*sig*beta*a*r/2;Sr=Ephi*Bz/mu
symbolic("charged shell pointwise Poynting balance",s.diff(Bz*Bz/(2*mu),t)+s.diff(r*Sr,r)/r)
surface_input=-sig*beta*a*t*Ephi.subs(r,a)*2*s.pi*a
symbolic("charged shell surface work and magnetic energy",surface_input-s.diff(Bz*Bz/(2*mu)*s.pi*a*a,t))
E,c=s.symbols('E c',positive=True)
pressure=2*eps*E*E*s.cos(x)**2
symbolic("perfect reflection time-averaged sheet force",s.integrate(pressure,(x,0,2*s.pi))/(2*s.pi)-eps*E*E)
Z0,Zs=s.symbols('Z0 Zs',positive=True);reflection=(Zs-Z0)/(Zs+Z0)
symbolic("finite surface impedance electric boundary",1+reflection-Zs/Z0*(1-reflection))
v0,u,w=s.symbols('v0 u w',positive=True)
vx=u+(v0-u)*s.cos(w*t);vy=-(v0-u)*s.sin(w*t)
symbolic("classical crossed-fields x equation",s.diff(vx,t)-w*vy)
symbolic("classical crossed-fields y equation",s.diff(vy,t)-w*(u-vx))
gamma0=1/math.sqrt(1-.8**2);p0=gamma0*.8
cross_results=[]
for ud in [.3,.45,.51,.8,1.,1.2]:
    rhs=lambda time,P:np.array([P[1]/math.sqrt(1+P@P),ud-P[0]/math.sqrt(1+P@P)])
    sol=solve_ivp(rhs,[0,80],[p0,0],rtol=1e-10,atol=1e-12,max_step=.025)
    energy=np.sqrt(1+np.sum(sol.y*sol.y,axis=0));K=gamma0-ud*p0
    numeric(f"relativistic crossed-field conserved energy/px u={ud}",energy-ud*sol.y[0],np.full(len(energy),K),2e-8)
    actual=bool(sol.y[0].min()<-1e-6);expected=ud<.8/(1+math.sqrt(1-.8**2))
    assert actual==expected,(ud,actual,expected)
    checks.append(dict(name=f"relativistic crossed-field turn by original momentum ODE u={ud}",method="direct numerical Lorentz dynamics",passed=True))
    cross_results.append(dict(u=ud,min_px=float(sol.y[0].min()),turn=actual))
def event(time,P):return P[0]
event.terminal=True;event.direction=-1
for charge in [1,-1]:
    ud=.3;K=gamma0-ud*p0
    sol=solve_ivp(lambda t,P:charge*np.array([P[1]/math.sqrt(1+P@P),ud-P[0]/math.sqrt(1+P@P)]),[0,20],[p0,0],events=event,rtol=1e-12,atol=1e-13,max_step=.01)
    pt=sol.y_events[0][0];actual=pt[1]/math.sqrt(1+pt@pt)
    numeric(f"relativistic turn velocity sign q={charge}",actual,-charge*math.sqrt(1-1/(K*K)))
# Binary: derive from orbital energy and quadrupole loss.
G,m1,m2,Rad,light=s.symbols('G m1 m2 Rad light',positive=True)
M=m1+m2;red=m1*m2/M;Om=s.sqrt(G*M/Rad**3)
orb=-G*M*red/(2*Rad);P=32*G*red**2*Rad**4*Om**6/(5*light**5)
Rdot=-P/s.diff(orb,Rad);Omdot=s.diff(Om,Rad)*Rdot
symbolic("coherent binary quadrupole mass combination",m1*(m2*Rad/M)**2+m2*(m1*Rad/M)**2-red*Rad**2)
symbolic("binary quadrupole full power",P-32*G**4*m1*m1*m2*m2*M/(5*light**5*Rad**5))
symbolic("binary orbital frequency from energy loss",Omdot-96*G**s.Rational(5,3)*red*M**s.Rational(2,3)*Om**s.Rational(11,3)/(5*light**5))
for mm,nn in [(2.,3.),(1.,1.)]:
    mc=(mm*nn)**.6/(mm+nn)**.2
    numeric(f"chirp mass fifth-third combination masses {mm},{nn}",mc**(5/3),(mm*nn/(mm+nn))*(mm+nn)**(2/3))
# Coupled dipoles: Hessian and angular radiation integrals.
th1,th2,J,Kd=s.symbols('th1 th2 J Kd',real=True)
potential=Kd*(s.sin(th1)*s.sin(th2)-2*s.cos(th1)*s.cos(th2))
Hess=s.hessian(potential,(th1,th2)).subs({th1:0,th2:0})
symbolic("dipole same-phase normal frequency",(Hess*s.Matrix([1,1]))[0]/J-3*Kd/J)
symbolic("dipole opposite-phase normal frequency",(Hess*s.Matrix([1,-1]))[0]/J-Kd/J)
theta,phi=s.symbols('theta phi',real=True)
bright=s.integrate(s.sin(theta)**3,(theta,0,s.pi))*2*s.pi
dark=s.integrate(s.integrate((1-s.sin(theta)**2*s.sin(phi)**2)*(s.sin(theta)*s.cos(phi))**2*s.sin(theta),(phi,0,2*s.pi)),(theta,0,s.pi))
symbolic("radiation dipole angular integral",bright-8*s.pi/3)
symbolic("anti-phase finite-separation angular integral",dark-16*s.pi/15)
# Laser rate equations, nonlinear gain and the full two-direction cavity.
A,Bc,D,tau,nph,h,nu,vel=s.symbols('A Bc D tau nph h nu vel',positive=True)
n1=D*tau;n2=D*(1+Bc*tau*nph)/(A+Bc*nph)
symbolic("laser upper population stationary equation",D-A*n2-Bc*(n2-n1)*nph)
symbolic("laser lower population stationary equation",A*n2+Bc*(n2-n1)*nph-n1/tau)
symbolic("laser saturated inversion",n2-n1-D*(1-A*tau)/(A+Bc*nph))
Is=A*h*nu*vel/Bc;G0=Bc*D*(1-A*tau)/(vel*A);intensity=s.symbols('intensity',positive=True)
symbolic("laser optical gain from stimulated number rate",Bc*(n2-n1).subs(nph,intensity/(h*nu*vel))/vel-G0/(1+intensity/Is))
reflect,Ic=s.symbols('reflect Ic',positive=True);I0=s.sqrt(reflect)*Ic;prod=reflect*Ic**2
length_expr=s.log(Ic/I0)+(Ic-I0)/Is+prod/Is*(1/I0-1/Ic)
symbolic("laser full counterbeam saturated cavity integral",s.expand_log(length_expr,force=True)+s.log(reflect)/2-(1-reflect)*Ic/Is)
# Classical oscillator dielectric and passivity.
n,q,m,om0,damp,ww=s.symbols('n q m om0 damp ww',positive=True);Ea=s.symbols('Ea',real=True)
xa=q*Ea/(m*(om0*om0-ww*ww-s.I*damp*ww))
eps_im=n*q*q*damp*ww/(m*((om0*om0-ww*ww)**2+damp*damp*ww*ww))
symbolic("Lorentz oscillator absorption equals mechanical dissipation",ww*eps_im*Ea**2/2-n*m*damp*ww*ww*xa*s.conjugate(xa)/2)
# Plane-wave/coax energy and good conductor.
U,I,aa,bb=s.symbols('U I aa bb',positive=True)
symbolic("coax Poynting cross-section integral",s.integrate(U*I/(2*s.pi*r*r*s.log(bb/aa))*2*s.pi*r,(r,aa,bb))-U*I)
sigma,mu0,omega=s.symbols('sigma mu0 omega',positive=True)
delta=s.sqrt(2/(mu0*sigma*omega));Z=(1-s.I)*s.sqrt(mu0*omega/(2*sigma))
symbolic("good conductor volume heat versus surface magnetic amplitude",sigma*Z*s.conjugate(Z)*delta/4-s.re(Z)/2)
numeric("skin depth supplied sample parameters",math.sqrt(2/(4*math.pi*1e-7*5.8e7*2*math.pi*1e6)),66.0854931008e-6,1e-8)
numeric("surface resistance supplied sample parameters",math.sqrt(4*math.pi*1e-7*2*math.pi*1e6/(2*5.8e7)),.000260895069,1e-8)
re=1.602176634e-19**2/(4*math.pi*8.8541878128e-12*9.1093837e-31*299792458**2)
numeric("classical electron radius",re,2.8179403e-15,1e-7)
numeric("Thomson scattering cross section",8*math.pi*re*re/3,6.6524587e-29,1e-7)
result=dict(status="passed",count=len(checks),checks=checks,crossed_fields_numerical_results=cross_results)
(HERE/'ch19_physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(len(checks),"independent checks passed")
