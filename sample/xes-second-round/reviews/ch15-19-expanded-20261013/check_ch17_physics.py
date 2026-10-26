from pathlib import Path
import json,math
import sympy as s
import numpy as np
from scipy.integrate import quad,solve_ivp
HERE=Path(__file__).resolve().parent
checks=[]
def symbolic(name,value):
    value=s.simplify(value)
    assert value==0,(name,value)
    checks.append(dict(name=name,method="independent symbolic derivation",passed=True))
def numeric(name,value,expected,tol=1e-9):
    assert np.allclose(value,expected,rtol=tol,atol=tol),(name,value,expected)
    checks.append(dict(name=name,method="independent numerical integration",passed=True))
x,y,z,R,a,b,mu,I,m,q,v0=s.symbols('x y z R a b mu I m q v0',positive=True)
# Cartesian curl and divergence of the magnetic dipole, away from the origin.
rv=s.Matrix([x,y,z]);r=s.sqrt(rv.dot(rv));mv=s.Matrix([0,0,m])
A=mv.cross(rv)/r**3
curl=lambda F:s.Matrix([s.diff(F[2],y)-s.diff(F[1],z),s.diff(F[0],z)-s.diff(F[2],x),s.diff(F[1],x)-s.diff(F[0],y)])
B=curl(A);expected=(3*mv.dot(rv)*rv/r**2-mv)/r**3
symbolic("dipole Cartesian curl",sum(v**2 for v in (B-expected).applyfunc(s.simplify)))
symbolic("dipole divergence outside source",sum(s.diff(B[i],t) for i,t in enumerate([x,y,z])))
B0=mu*I*R**2/(2*(R**2+z**2)**s.Rational(3,2))
Br=-x*s.diff(B0,z)/2
Bz=B0-x*x*s.diff(B0,z,2)/4
symbolic("near-axis divergence through leading order",(s.diff(x*Br,x)/x+s.diff(Bz,z)).subs(x,0))
symbolic("near-axis curl through first order",s.diff(s.diff(Br,z)-s.diff(Bz,x),x).subs(x,0))
symbolic("loop at z=R radial coefficient",Br.subs(z,R)-3*mu*I*x/(16*s.sqrt(2)*R**2))
symbolic("loop at z=R axial quadratic coefficient",Bz.subs(z,R)-mu*I/(4*s.sqrt(2)*R)*(1-9*x*x/(16*R**2)))
for aa,bb in [(1.,1.),(.4,1.7),(2.,.6)]:
    pts=[np.array([-bb,0,aa]),np.array([bb,0,aa]),np.array([0,bb,-aa]),np.array([0,-bb,-aa])]
    field=np.zeros(3)
    for P,Q in zip(pts,pts[1:]+pts[:1]):
        d=Q-P;cross=np.cross(P,Q)
        field+=cross*quad(lambda t:np.linalg.norm(P+t*d)**-3,0,1,epsabs=1e-12)[0]
    formula=2/math.sqrt(aa*aa+bb*bb)*(bb/aa+2*aa/bb)*np.array([-1,1,0])
    numeric(f"skew loop direct Biot-Savart a={aa},b={bb}",field,formula)
# Full circular-loop integration at several axial points.
for zz in [0.,.5,1.,3.]:
    integrand=lambda t:np.cross(np.array([-math.sin(t),math.cos(t),0]),np.array([-math.cos(t),-math.sin(t),zz]))/(1+zz*zz)**1.5
    f=np.array([quad(lambda t:integrand(t)[j],0,2*math.pi,epsabs=1e-11)[0] for j in range(3)])
    numeric(f"circle direct vector integral z={zz}",f,[0,0,2*math.pi/(1+zz*zz)**1.5])
U,eps,rr=s.symbols('U eps rr',positive=True)
WB=s.integrate((mu*I/(2*s.pi*rr))**2/(2*mu)*2*s.pi*rr,(rr,a,b))
WE=s.integrate(eps*(U/(rr*s.log(b/a)))**2/2*2*s.pi*rr,(rr,a,b))
symbolic("coax magnetic energy integral",WB-mu*I**2*s.log(b/a)/(4*s.pi))
symbolic("coax electric energy integral",WE-s.pi*eps*U**2/s.log(b/a))
symbolic("coax distributed LC identity",s.diff(WB,I,2)*s.diff(WE,U,2)-mu*eps)
Wi=s.integrate((mu*I*rr/(2*s.pi*a*a))**2/(2*mu)*2*s.pi*rr,(rr,0,a))
symbolic("solid wire internal inductance",s.diff(Wi,I,2)-mu/(8*s.pi))
# Verify boundary equations by solving the scalar-potential ansatz independently.
mui,muo,H0,h,D=s.symbols('mui muo H0 h D',positive=True)
sol=s.solve([h-H0+D/a**3,mui*h-muo*(H0+2*D/a**3)],(h,D))
symbolic("magnetic sphere interior boundary solution",sol[h]-3*muo*H0/(mui+2*muo))
symbolic("magnetic sphere dipole boundary solution",sol[D]-a**3*(mui-muo)*H0/(mui+2*muo))
symbolic("vacuum cavity boundary solution",sol[h].subs({mui:muo,muo:mui},simultaneous=True)-3*mui*H0/(muo+2*mui))
symbolic("sphere no-contrast limit",sol[D].subs(mui,muo))
theta=s.symbols('theta',real=True);Q,w=s.symbols('Q w',positive=True)
sigma=Q/(4*s.pi*a*a)
rotm=s.integrate(sigma*w*a*a*s.sin(theta)*s.pi*a*a*s.sin(theta)**2,(theta,0,s.pi))
symbolic("rotating shell magnetic moment from latitude rings",rotm-Q*w*a*a/3)
# Direct center field of shell as rings, no use of magnetization boundary formula.
center=s.integrate(mu*(sigma*w*a*a*s.sin(theta))*(a*s.sin(theta))**2/(2*a**3),(theta,0,s.pi))
symbolic("rotating shell center field from Biot-Savart",center-mu*Q*w/(6*s.pi*a))
p,py,E=s.symbols('p py E',positive=True)
K=p*p/(2*m)+v0*p
symbolic("quasiparticle velocity",s.diff(K,p)-(p/m+v0))
P=-m*v0+s.sqrt(m*m*v0*v0+2*m*(K.subs(p,py)+q*E*x))
symbolic("quasiparticle energy inversion",K.subs(p,P)-K.subs(p,py)-q*E*x)
t,om,V=s.symbols('t om V',positive=True)
xt=V/om*(s.cos(om*t)-1);yt=V/om*s.sin(om*t)
symbolic("magnetic barrier x equation",s.diff(xt,t,2)+om*s.diff(yt,t))
symbolic("magnetic barrier y equation",s.diff(yt,t,2)-om*s.diff(xt,t))
# Relativistic coax radial stability from conserved Hamiltonian, not force derivative.
rad=s.symbols('rad',positive=True)
H=s.sqrt(1/rad**2+(s.Rational(4,3)+s.log(rad))**2)-s.log(rad)/5
symbolic("coax helix stationary radial Hamiltonian",s.diff(H,rad).subs(rad,1))
symbolic("coax radial Hessian frequency",s.diff(H,rad,2).subs(rad,1)*s.Rational(3,5)-s.Rational(666,625))
# Integrate the original cylindrical momentum ODE; extract radial oscillation.
def rhs(t,Y):
    r,pr,pt,pz=Y;p=math.sqrt(pr*pr+pt*pt+pz*pz);vr=pr/p;vz=pz/p
    return [vr,(.2-vz+pt*pt/p)/r,-vr*pt/r,vr/r]
ode=solve_ivp(rhs,[0,35],[1.0001,0,1/1.0001,4/3+math.log(1.0001)],rtol=1e-11,atol=1e-13,max_step=.025,dense_output=True)
ts=np.linspace(0,35,35001);radvals=ode.sol(ts)[0]
maxima=np.where((radvals[1:-1]>radvals[:-2])&(radvals[1:-1]>radvals[2:]))[0]+1
period=float(np.mean(np.diff(ts[maxima])))
numeric("coax nonlinear ODE small-oscillation period",period,2*math.pi/(math.sqrt(666)/25),3e-4)
numeric("coax stability versus helix-time ratio",5/math.sqrt(74),(2*math.pi/(math.sqrt(666)/25))/(2*math.pi/(3/5)))
f=(1+(x-s.Rational(1,2))**2)**s.Rational(-3,2)+(1+(x+s.Rational(1,2))**2)**s.Rational(-3,2)
symbolic("Helmholtz central second derivative",s.diff(f,x,2).subs(x,0))
symbolic("Helmholtz fourth-order coefficient",s.diff(f,x,4).subs(x,0)/24/f.subs(x,0)+s.Rational(144,125))
numeric("coax load from force cancellation",4*math.pi*1e-7*299792458/5,75.346062692)
th=s.symbols('th',positive=True)
symbolic("uniform split-ring center cancellation",I*(2*s.pi-th)*th/(2*s.pi)-I*th*(2*s.pi-th)/(2*s.pi))
C=s.symbols('C',real=True)
symbolic("inhomogeneous magnetization Ampere equation",-s.diff(mu*C*rr**2,rr)-mu*(-2*C*rr))
L,Psi=s.symbols('L Psi',positive=True)
symbolic("constant-flux energy force",-s.diff(Psi**2/(2*L),L)-Psi**2/(2*L**2))
lc,g,S,N=s.symbols('lc g S N',positive=True)
rel=(lc-g)/(mui*S)+g/(muo*S);flux=N*I/rel;Bg=flux/S
symbolic("gap magnetic energy versus inductance",Bg**2*S*((lc-g)/mui+g/muo)/2-N*N/rel*I*I/2)
Omega0,kgrav=s.symbols('Omega0 kgrav',real=True)
symbolic("given gravitomagnetic-model angular correction",s.diff((Omega0-kgrav/2)**2+kgrav*(Omega0-kgrav/2)-Omega0**2,kgrav).subs(kgrav,0))
result=dict(status="passed",count=len(checks),checks=checks,coax_numerical_period=period)
(HERE/'ch17_physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(len(checks),"independent checks passed")
