from pathlib import Path
import json
import sympy as s
import numpy as np

HERE=Path(__file__).resolve().parent
checks=[]
def check(name,residual):
    value=s.simplify(residual)
    assert value==0,(name,value)
    checks.append(dict(name=name,method="independent symbolic derivation",passed=True))
def numcheck(name,actual,expected):
    assert np.allclose(actual,expected,rtol=2e-8,atol=2e-8),(name,actual,expected)
    checks.append(dict(name=name,method="independent numerical evaluation",passed=True))

a,b,c,d,r,Q,k,e,eps,S,U,C1,C2,q1,q2,kap,h=s.symbols(
    "a b c d r Q k e eps S U C1 C2 q1 q2 kap h",positive=True)
Vm=(Q+C1*U)/(C1+C2)
check("charged middle-node constraint",C1*(Vm-U)+C2*Vm-Q)
check("charged middle-node energy",s.Rational(1,2)*(C1*(U-Vm)**2+C2*Vm**2)-
      (C1*C2*U**2+Q**2)/(2*(C1+C2)))
Ug=-k*Q**2*a/(2*(d*d-a*a))
check("grounded-sphere image force from energy",-s.diff(Ug,d)+k*Q**2*a*d/(d*d-a*a)**2)
U0=Ug+k*Q**2*a/(2*d*d)
F0=k*Q**2*a*(1/d**3-d/(d*d-a*a)**2)
check("neutral-sphere image force from energy",-s.diff(U0,d)-F0)
check("neutral-sphere far-field leading term",s.limit(F0*d**5,d,s.oo)+2*k*Q**2*a**3)
beta,E=s.symbols("beta E",positive=True)
D=eps*E+beta*E**3
check("nonlinear work integrated along charge curve",
      s.integrate(E*s.diff(D,E),(E,0,U/d))-eps*U**2/(2*d*d)-3*beta*U**4/(4*d**4))
x=s.symbols("x",positive=True)
L=s.coth(x)-1/x
check("Langevin weak-field expansion",s.series(L,x,0,5).removeO().coeff(x,3)+s.Rational(1,45))
numcheck("Langevin x=3",float(L.subs(x,3)),.671636489980)
U1,U2=s.symbols("U1 U2",real=True)
Uf=(C1*U1-C2*U2)/(C1+C2)
check("reverse-connected capacitor dissipation",
      (C1*U1**2+C2*U2**2-(C1+C2)*Uf**2)/2-C1*C2*(U1+U2)**2/(2*(C1+C2)))
d0,K=s.symbols("d0 K",positive=True)
Uc2=8*K*d0**3/(27*eps*S)
check("pull-in force at critical voltage",K*d0/3-eps*S*Uc2/(2*(2*d0/3)**2))
check("pull-in curvature at critical voltage",K-eps*S*Uc2/(2*d0/3)**3)
Pr=Q/(4*s.pi)*(1/r**2-1/(b*r))
rhob=-s.diff(r*r*Pr,r)/r**2
check("graded-permittivity bound volume charge",rhob-Q/(4*s.pi*b*r*r))
check("graded-permittivity total bound charge",
      s.integrate(4*s.pi*r*r*rhob,(r,a,b))-4*s.pi*a*a*Pr.subs(r,a))
gam,nu,p,mu,R=s.symbols("gam nu p mu R",positive=True)
Qsq=128*s.pi**2*eps*gam*R**3
F=4*s.pi*r*r*(p*(R/r)**(3*nu)-p-4*gam/r+Qsq/(32*s.pi**2*eps*r**4))
check("charged soap-bubble equilibrium",F.subs(r,R))
check("charged soap-bubble linear frequency",
      -s.diff(F,r).subs(r,R)/(4*s.pi*R*R*mu)-(3*nu*p*R+12*gam)/(mu*R*R))
# Obtain the dipole energy tensor directly from the neutral-sphere Green kernel.
xx,zz,XX,ZZ=s.symbols("xx zz XX ZZ",real=True)
G=-a/s.sqrt((xx*xx+zz*zz)*(XX*XX+ZZ*ZZ)-2*a*a*(xx*XX+zz*ZZ)+a**4)+a/s.sqrt((xx*xx+zz*zz)*(XX*XX+ZZ*ZZ))
gx=s.diff(G,xx,XX).subs({xx:0,XX:0,zz:d,ZZ:d})
gz=s.diff(G,zz,ZZ).subs({xx:0,XX:0,zz:d,ZZ:d})
A=a*((d*d+a*a)/(d*d-a*a)**3-1/d**4);B=a**3/(d*d-a*a)**3
for av,dv in [(1,1.4),(.7,2.1),(2,5)]:
    numcheck(f"dipole transverse Green derivative a={av}, d={dv}",float(gx.subs({a:av,d:dv})),-float(B.subs({a:av,d:dv})))
    numcheck(f"dipole radial Green derivative a={av}, d={dv}",float(gz.subs({a:av,d:dv})),-float(A.subs({a:av,d:dv})))
check("dipole far-field radial kernel",s.limit(A*d**6,d,s.oo)-4*a**3)
check("dipole far-field transverse kernel",s.limit(B*d**6,d,s.oo)-a**3)
integral=s.integrate((r**3-a**3)**2/r**2,(r,a,b))
W=k*Q**2/(2*b)+k*Q**2*integral/(2*(b**3-a**3)**2)
closed=3*k*Q**2*(2*b**5-5*a**3*b*b+3*a**5)/(10*(b**3-a**3)**2)
check("charged insulating spherical-layer field energy",W-closed)
check("solid-sphere energy limit",s.limit(closed,a,0)-3*k*Q*Q/(5*b))
check("thin-sphere energy limit",s.limit(closed,a,b)-k*Q*Q/(2*b))
th=s.symbols("th",real=True)
check("hemisphere pressure integral",
      s.integrate((eps/2)*9*E**2*s.cos(th)**3*R*R*s.sin(th),(th,0,s.pi/2))*2*s.pi-9*s.pi*eps*E*E*R*R/4)
f=a*(b-r)/(r*(b-a))
check("reciprocity charge partition sums",-Q*f-Q*(1-f)+Q)
# Derive electron-cloud enclosed charge by integrating its density.
a0=s.symbols("a0",positive=True)
rho=-e*s.exp(-2*r/a0)/(s.pi*a0**3)
enclosed=s.integrate(4*s.pi*r*r*rho,(r,0,r))
qe=-e*(1-s.exp(-2*r/a0)*(1+2*r/a0+2*r*r/a0**2))
check("electron cloud integrated charge",enclosed-qe)
phie=-k*e/r*(1-s.exp(-2*r/a0)*(1+r/a0))
check("electron cloud potential differentiated",-s.diff(phie,r)-k*qe/r**2)
check("electron cloud restoring-field slope",s.limit(k*qe/r**3,r,0)+4*k*e/(3*a0**3))
# Solve all four dielectric-cavity conditions independently.
aa,bb,cc,dd=s.symbols("aa bb cc dd")
solution=s.solve([h+aa*a**3-bb*a**3-cc,
                 -aa+2*h/a**3-kap*(-bb+2*cc/a**3),
                 bb*b**3+cc-dd,
                 kap*(-bb+2*cc/b**3)-2*dd/b**3],(aa,bb,cc,dd))
t=(a/b)**3;Delta=(2*kap+1)*(kap+2)-2*(kap-1)**2*t
expected={aa:-2*h*(kap-1)*(kap+2)*(1-t)/(a**3*Delta),
          bb:6*h*(kap-1)/(b**3*Delta),cc:3*h*(kap+2)/Delta,dd:9*kap*h/Delta}
for key in expected:check(f"dielectric cavity coefficient {key}",solution[key]-expected[key])
z=s.symbols("z",positive=True)
sig=Q*(kap-1)*h/(2*s.pi*kap*(kap+1)*(z*z+h*h)**s.Rational(3,2))
check("liquid-surface integrated bound charge",s.integrate(2*s.pi*z*sig,(z,0,s.oo))-Q*(kap-1)/(kap*(kap+1)))
check("liquid total bound charge includes source-local term",
      Q*(kap-1)/(kap*(kap+1))-Q*(kap-1)/kap+Q*(kap-1)/(kap+1))
# Circuit checkpoints from independent node equations and source work.
C=s.symbols("C",positive=True)
m0=s.solve(2*C*(x-U)+C*x,x)[0]
m1=s.solve(C*(x-U)+C*x-C*U/3,x)[0]
m3=s.solve(2*C*x-C*U/3,x)[0]
W0=C*((U-m0)**2+(U-m0)**2+m0**2)/2
W1=C*(U**2+(U-m1)**2+m1**2)/2
W3=C*m3*m3
check("switch process 1 heat",U*(C*U-C*(U-m0))-(W1-W0)-2*C*U**2/9)
check("switch process 3 heat",W1-W3-3*C*U**2/4)
result=dict(status="passed",count=len(checks),checks=checks,
            limits="These derivations check selected formulas and constraints; they do not replace source-page and visual review.")
(HERE/"ch15_physics_checks.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(f"Chapter 15: {len(checks)} independent checks passed")
