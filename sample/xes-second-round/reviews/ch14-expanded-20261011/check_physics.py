"""Independent differentiation, quadrature and limiting checks for Chapter 14.

Normalized checks use Coulomb constant k_e=1. Numeric SI checks use epsilon_0
explicitly. These checks supplement the recorded reading of all 34 solutions.
"""
from pathlib import Path
import json
import mpmath as mp
import sympy as s

mp.mp.dps = 35
HERE = Path(__file__).resolve().parent
checks = []

def exact(name, expression):
    residual = s.simplify(expression)
    assert residual == 0, (name, residual)
    checks.append(dict(name=name, method='symbolic', residual='0'))

def close(name, actual, expected, tolerance=1e-25):
    error = abs(actual-expected)/max(1, abs(expected))
    assert error < tolerance, (name, actual, expected, error)
    checks.append(dict(name=name, method='quadrature_or_numeric', relative_error=float(error)))

x,y,z,r,R,a,b,L,q,Q,rho,p,E0,g,alpha = s.symbols(
    'x y z r R a b L q Q rho p E0 g alpha', positive=True)

# Finite rod: direct Coulomb and potential integrals, then differentiate.
for aa,ll in [(mp.mpf('0.6'),mp.mpf('1.3')),(mp.mpf('3'),mp.mpf('0.7'))]:
    close('ex01 rod field',mp.quad(lambda u:aa/(u*u+aa*aa)**mp.mpf('1.5'),[-ll,ll]),
          2*ll/(aa*mp.sqrt(ll*ll+aa*aa)))
    close('ex01 rod potential',mp.quad(lambda u:1/mp.sqrt(u*u+aa*aa),[-ll,ll]),2*mp.asinh(ll/aa))
exact('ex01 potential gradient',-s.diff(2*s.asinh(L/a),a)-2*L/(a*s.sqrt(L*L+a*a)))
exact('ex02 charge from density',s.integrate(4*s.pi*rho*r**3/R,(r,0,R))-s.pi*rho*R**3)
exact('ex02 interior potential gradient',-s.diff(Q/R*(s.Rational(4,3)-r**3/(3*R**3)),r)-Q*r*r/R**4)
exact('ex02 assembly energy',s.integrate(Q*(r/R)**4/r*4*Q*r**3/R**4,(r,0,R))-4*Q**2/(7*R))
exact('ex02 interior field energy',s.integrate((Q*r*r/R**4)**2*r*r/2,(r,0,R))-Q**2/(14*R))
exact('ex03 disk potential integral',s.integrate(2*Q/R**2*r/s.sqrt(r*r+z*z),(r,0,R))-2*Q/R**2*(s.sqrt(R*R+z*z)-z))
exact('ex03 disk field gradient',-s.diff(2*Q/R**2*(s.sqrt(R*R+z*z)-z),z)-2*Q/R**2*(1-z/s.sqrt(R*R+z*z)))
exact('ex03 disk quadrupole coefficient',s.limit(z**3*(2*Q/R**2*(s.sqrt(R*R+z*z)-z)-Q/z),z,s.oo)+Q*R**2/4)
eps=s.symbols('epsilon_0',positive=True)
phi_cavity=rho*(3*(R*R-a*a)+b*b-2*x*b)/(6*eps)
exact('ex04 cavity gradient',-s.diff(phi_cavity,x)-rho*b/(3*eps))
exact('ex05 shell pressure by virtual work',-s.diff(Q*Q/(2*R),R)/(4*s.pi*R*R)-Q*Q/(8*s.pi*R**4))
exact('ex05 shell expansion work',Q*Q/(2*R)-Q*Q/(4*R)-Q*Q/(4*R))
phi_ext=-E0*x-g*(x*x-y*y)/2
exact('ex06 external field is source-free',s.diff(phi_ext,x,2)+s.diff(phi_ext,y,2))
E_squared=(E0+g*x)**2+g*g*y*y
exact('ex06 induced longitudinal force',s.diff(alpha*E_squared/2,x)-alpha*g*(E0+g*x))
exact('ex06 induced transverse force',s.diff(alpha*E_squared/2,y)-alpha*g*g*y)
theta,az=s.symbols('theta az',real=True)
U=p*p/z**3*(s.sin(theta)**2*s.cos(az)-2*s.cos(theta)**2)
exact('ex07 longitudinal force',-s.diff(U,z)-3*p*p/z**4*(s.sin(theta)**2*s.cos(az)-2*s.cos(theta)**2))
exact('ex07 azimuthal torque',-s.diff(U,az)-p*p*s.sin(theta)**2*s.sin(az)/z**3)
exact('ex08 polarization total charge',s.integrate(s.cos(theta)*s.sin(theta),(theta,0,s.pi)))
exact('ex08 polarization angular energy',s.integrate(s.cos(theta)**2*s.sin(theta),(theta,0,s.pi))-s.Rational(2,3))
exact('ex08 external dipole angular integral',2*s.pi*s.integrate((1+3*s.cos(theta)**2)*s.sin(theta),(theta,0,s.pi))-8*s.pi)
exact('ex09 ring force on half-line',s.integrate(z/(R*R+z*z)**s.Rational(3,2),(z,0,s.oo))-1/R)
exact('ex09 finite half-line energy',s.integrate(1/s.sqrt(R*R+z*z),(z,0,L))-s.asinh(L/R))
Psi=(E0*r*r/2-p/r)*s.sin(theta)**2
exact('ex10 flux radial field',s.diff(Psi,theta)/(r*r*s.sin(theta))-(E0-2*p/r**3)*s.cos(theta))
exact('ex10 flux polar field',-s.diff(Psi,r)/(r*s.sin(theta))+(E0+p/r**3)*s.sin(theta))
exact('ex10 spherical separatrix',Psi.subs(r,(2*p/E0)**s.Rational(1,3)))

exact('pr01 assembly and removal',q*q/a-(-3*q*q/a)-4*q*q/a)
close('pr02 central cube face flux',mp.quad(lambda yy:mp.quad(
    lambda zz:1/(1+yy*yy+zz*zz)**mp.mpf('1.5'),[-1,1]),[-1,1]),2*mp.pi/3)
A,B=s.symbols('A B',positive=True)
exact('pr03 screened continuous density',s.diff(A*s.exp(-B*r),r)/r**2+A*B*s.exp(-B*r)/r**2)
exact('pr03 screened net charge',4*s.pi*eps*A-s.integrate(4*s.pi*eps*A*B*s.exp(-B*r),(r,0,s.oo)))
exact('pr04 harmonic quadratic potential',s.diff(A*(x*x+y*y-2*z*z),x,2)+s.diff(A*(x*x+y*y-2*z*z),y,2)+s.diff(A*(x*x+y*y-2*z*z),z,2))
exact('pr05 arc projection',s.integrate(s.cos(theta),(theta,-a,a))-2*s.sin(a))
exact('pr06 graded total charge',s.integrate(4*s.pi*rho*(1-r*r/R**2)*r*r,(r,0,R))-8*s.pi*rho*R**3/15)
phi6=rho*R**2/eps*(s.Rational(1,4)-r*r/(6*R*R)+r**4/(20*R**4))
exact('pr06 graded potential gradient',-s.diff(phi6,r)-rho/eps*(r/3-r**3/(5*R**2)))
exact('pr06 maximum field location',s.diff(r/3-r**3/(5*R**2),r).subs(r,s.sqrt(5)*R/3))
exact('pr06 maximum field value',(r/3-r**3/(5*R**2)).subs(r,s.sqrt(5)*R/3)-2*s.sqrt(5)*R/27)
phi7=rho/(3*eps)*(3*b*b/2-r*r/2-a**3/r)
exact('pr07 shell potential gradient',-s.diff(phi7,r)-rho*(r**3-a**3)/(3*eps*r*r))
exact('pr07 cavity potential boundary',phi7.subs(r,a)-rho*(b*b-a*a)/(2*eps))
exact('pr07 exterior potential boundary',phi7.subs(r,b)-rho*(b**3-a**3)/(3*eps*b))
exact('pr08 slab potential boundary',-rho*a*a/(2*eps)-(-rho*a*(a-a/2)/eps))
exact('pr09 cylinder gradient',-s.diff(rho*(R*R-r*r)/(4*eps),r)-rho*r/(2*eps))
exact('pr10 crossed plane field x',-s.diff(-A*(x-y),x)-A)
exact('pr10 crossed plane field y',-s.diff(-A*(x-y),y)+A)
phi11=q/(z-a)+q/(z+a)-2*q/z
exact('pr11 exact quadrupole axial potential',phi11-2*q*a*a/(z*(z*z-a*a)))
exact('pr11 leading quadrupole',s.limit(z**3*phi11,z,s.oo)-2*q*a*a)
exact('pr12 origin shift',3*q*a-q*a-2*q*a)
exact('pr13 ring small oscillation curvature',s.diff(-q*Q/s.sqrt(R*R+z*z),z,2).subs(z,0)-q*Q/R**3)
exact('pr14 uniform sphere interior field energy',s.integrate((Q*r/R**3)**2*r*r/2,(r,0,R))-Q*Q/(10*R))
exact('pr14 uniform sphere exterior field energy',s.integrate((Q/r**2)**2*r*r/2,(r,R,s.oo))-Q*Q/(2*R))
exact('pr15 pressure growth factor',(R/(R/2))**4-16)
beta=s.symbols('beta',positive=True)
phi16=beta*(r*r-R*R)/(2*eps)
exact('pr16 radial polarization gradient',-s.diff(phi16,r)+beta*r/eps)
exact('pr16 potential energy equals full field energy',s.integrate(-3*beta*phi16*4*s.pi*r*r/2,(r,0,R))-2*s.pi*beta*beta*R**5/(5*eps))
exact('pr18 parallel dipole force',-s.diff(-2*p*p/r**3,r)+6*p*p/r**4)
for delta in [mp.mpf('0.1'),mp.mpf('0.001')]:
    close('pr19 opposite sectors common cutoff',-mp.quad(lambda rr:1/rr,[delta,3])+mp.quad(lambda rr:1/rr,[delta,2]),mp.log(mp.mpf(2)/3))
exact('pr20 paired infinite-line potential',s.limit(s.asinh(L/a)-s.asinh(L/b),L,s.oo)-s.log(b/a))
for angle in [mp.mpf('0.3'),mp.mpf('0.8'),mp.mpf('1.3')]:
    tangent=mp.tan(angle)
    projected=3*mp.quad(lambda f:(tangent/(2*mp.cos(f-mp.pi/3)))**2/
                       (1+(tangent/(2*mp.cos(f-mp.pi/3)))**2)/2,[0,2*mp.pi/3])
    edge=mp.acos((3*mp.cos(angle)**2-1)/2)
    close('pr21 trihedral projected area versus Stokes boundary',projected,
          3*mp.sqrt(3)*edge*mp.sin(angle)**2/(4*mp.sin(edge)))
t,omega,v,r0=s.symbols('t omega v r0',positive=True)
sx=r0*s.cos(omega*t);sy=v*s.sin(omega*t)/omega
exact('pr22 relative x equation',s.diff(sx,t,2)+omega*omega*sx)
exact('pr22 relative y equation',s.diff(sy,t,2)+omega*omega*sy)
xq=r0*(1+s.cos(omega*t))/2;yq=v*(t+s.sin(omega*t)/omega)/2
xc=r0*(1-s.cos(omega*t))/2;yc=v*(t-s.sin(omega*t)/omega)/2
exact('pr22 center of mass x',(xq+xc)/2-r0/2)
exact('pr22 center of mass y',(yq+yc)/2-v*t/2)

# Independent Hessian computation catches the inherited sign error in pr23.
phi23=-E0*x-p*y/(x*x+y*y+z*z)**s.Rational(3,2)
point={x:r0*s.sqrt(s.Rational(2,3)),y:r0/s.sqrt(3),z:0,p:E0*r0**3/s.sqrt(2)}
for coordinate in (x,y,z):
    exact('pr23 zero first derivative '+str(coordinate),s.diff(phi23,coordinate).subs(point,simultaneous=True))
exact('pr23 potential at first-quadrant zero',phi23.subs(point,simultaneous=True)+3*E0*r0/s.sqrt(6))
H=s.hessian(phi23,(x,y,z)).subs(point,simultaneous=True)
expected=E0/(s.sqrt(6)*r0)*s.Matrix([[-7,-2*s.sqrt(2),0],[-2*s.sqrt(2),4,0],[0,0,3]])
for i,j in [(0,0),(0,1),(1,1),(2,2)]:exact('pr23 Hessian '+str((i,j)),H[i,j]-expected[i,j])
exact('pr23 trace is zero',s.trace(H))
eigplus=3*(-1+s.sqrt(17))/2;eigminus=3*(-1-s.sqrt(17))/2
exact('pr23 planar eigenvalues sum',eigplus+eigminus+3)
exact('pr23 planar eigenvalues product',eigplus*eigminus+36)
exact('pr23 field line exponent',eigminus/eigplus+(s.sqrt(17)+1)/(s.sqrt(17)-1))
exact('pr24 hemisphere angular projection',s.integrate(s.cos(theta)*s.sin(theta),(theta,0,s.pi/2))-s.Rational(1,2))
exact('pr24 solid hemisphere potential',s.integrate(rho*r/(2*eps),(r,0,R))-rho*R*R/(4*eps))

epsilon=mp.mpf('8.8541878188e-12');ke=1/(4*mp.pi*epsilon)
close('pr09 SI cylinder volts',mp.mpf('1e-6')*mp.mpf('.02')**2/(4*epsilon),mp.mpf('11.2940906660768'),1e-14)
close('pr14 SI sphere joules',3*ke*mp.mpf('5e-9')**2/(5*mp.mpf('.05')),mp.mpf('2.6962655358512393e-6'),1e-19)
close('pr17 SI cavity field',mp.mpf('2e4')+mp.mpf('3e-7')/(3*epsilon),mp.mpf('31294.0906660768'),1e-14)
nu,ecc=s.symbols('nu ecc',real=True)
primitive=s.integrate((1+ecc*s.cos(nu))**2,nu)
exact('pr25 radiation angular primitive',s.diff(primitive,nu)-(1+ecc*s.cos(nu))**2)
for ee in [mp.mpf('1.2'),mp.mpf('2'),mp.mpf('8')]:
    end=mp.acos(-1/ee)
    close('pr25 hyperbolic radiation quadrature',mp.quad(lambda n:(1+ee*mp.cos(n))**2,[-end,end]),
          (2+ee*ee)*end+3*mp.sqrt(ee*ee-1))
close('pr25 straight-line radiation integral',mp.quad(lambda t:1/(1+t*t)**2,[-mp.inf,mp.inf]),mp.pi/2)
close('pr25 induced-sphere impulse integral',mp.quad(lambda t:1/(1+t*t)**3,[-mp.inf,mp.inf]),3*mp.pi/8)
exact('pr25 induced-sphere force',-s.diff(-Q**2*R**3/(2*r**4),r)+2*Q**2*R**3/r**5)
result=dict(status='passed',count=len(checks),checks=checks,
            limits='Independent formulas and numerical integrals; layout and source completeness are checked separately.')
(HERE/'physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(f'{len(checks)} independent physics checks passed')
