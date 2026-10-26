"""Re-run existing calculations without replacing historical evidence; audit new derivations."""
from pathlib import Path
import contextlib,io,json,math,runpy
from unittest.mock import patch
import numpy as np
from scipy.integrate import quad
import sympy as s
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
old_dates={11:'20261008',12:'20261010',13:'20261011',14:'20261011'}
old={};checks=[]
def close(name,actual,expected,tol=1e-9):
    assert math.isfinite(float(actual)) and abs(float(actual)-float(expected))<=tol*max(1,abs(float(expected))),(name,actual,expected)
    checks.append(dict(name=name,actual=float(actual),expected=float(expected),passed=True))
def exact(name,actual,expected=0):
    assert s.simplify(actual-expected)==0,(name,actual,expected)
    checks.append(dict(name=name,passed=True))
for n,date in old_dates.items():
    directory=BOOK/f'reviews/ch{n:02d}-expanded-{date}'
    dest=HERE/f'ch{n:02d}';dest.mkdir(exist_ok=True)
    original_write=Path.write_text
    def redirect(path,data,*args,**kwargs):
        assert path.parent==directory and path.name in ['physics_checks.json','physics_numbers.json'],path
        return original_write(dest/path.name,data,*args,**kwargs)
    stdout=io.StringIO()
    with patch.object(Path,'write_text',redirect),contextlib.redirect_stdout(stdout):
        runpy.run_path(str(directory/'check_physics.py'),run_name='__main__')
    old[str(n)]=json.loads((dest/'physics_checks.json').read_text())['count']
# Wave derivative and energy averaging, including the phase in the stated problem.
A,w,theta,t,qa,K,m=s.symbols('A omega theta t qa K m',real=True)
u=A*s.cos(theta-w*t);velocity=s.diff(u,t)
exact('wave velocity sign',velocity,A*w*s.sin(theta-w*t))
exact('kinetic period average',s.integrate(m*A**2*w**2*s.sin(theta)**2/2,(theta,0,2*s.pi))/(2*s.pi),m*A**2*w**2/4)
relative=A*(s.cos(theta+qa)-s.cos(theta))
exact('bond period average',s.trigsimp(s.integrate(K*relative**2/2,(theta,0,2*s.pi))/(2*s.pi)),K*A**2*s.sin(qa/2)**2)
# Gamma definitions and the variable change use arbitrary positive parameters.
for z in [1/3,.5,1,4/3,1.5,2.5]:
    integral=quad(lambda x:x**(z-1)*math.exp(-x),0,np.inf,epsabs=2e-10)[0]
    close(f'Gamma integral s={z}',integral,math.gamma(z),2e-8)
    next_integral=quad(lambda x:x**z*math.exp(-x),0,np.inf)[0]
    close(f'Gamma recurrence s={z}',next_integral,z*integral,2e-8)
a=1.7
for j in range(5):
    val=quad(lambda v:v**j*math.exp(-a*v*v),0,np.inf)[0]
    close(f'Gaussian moment j={j}',val,.5*a**(-(j+1)/2)*math.gamma((j+1)/2))
close('Maxwell tail after integration by parts',quad(lambda x:4/math.sqrt(math.pi)*x*x*math.exp(-x*x),2,np.inf)[0],math.erfc(2)+4/math.sqrt(math.pi)*math.exp(-4))
# The nonquadratic potential calculation does not depend on Gamma notation.
for beta,a in [(.73,1.9),(2.1,.4)]:
    den=quad(lambda q:math.exp(-beta*a*q**3),0,np.inf)[0]
    num=quad(lambda q:a*q**3*math.exp(-beta*a*q**3),0,np.inf)[0]
    close(f'cubic-potential normalized mean beta={beta}',num/den,1/(3*beta))
    close(f'cubic-potential derivative boundary beta={beta}',quad(lambda q:(1-3*beta*a*q**3)*math.exp(-beta*a*q**3),0,np.inf)[0],0)
# Independent radial field-energy and assembly integrals.
r,R,Q,ke,rho,eps=s.symbols('r R Q k_e rho epsilon_0',positive=True)
inside=s.integrate((ke*Q*r/R**3)**2*r**2/(2*ke),(r,0,R))
outside=s.integrate((ke*Q/r**2)**2*r**2/(2*ke),(r,R,s.oo))
assembly=s.integrate(ke*(Q*r**3/R**3)/r*(3*Q*r**2/R**3),(r,0,R))
exact('uniform-ball inner field energy',inside,ke*Q**2/(10*R));exact('uniform-ball outer field energy',outside,ke*Q**2/(2*R))
exact('uniform-ball assembly equals whole-space field energy',assembly,inside+outside)
Er=rho/eps*(r/3-r**3/(5*R**2));phi=rho*R**2/eps*(s.Rational(1,4)-r**2/(6*R**2)+r**4/(20*R**4))
exact('decreasing-density potential derivative',-s.diff(phi,r),Er)
exact('decreasing-density maximum location',s.diff(Er,r).subs(r,s.sqrt(5)*R/3))
exact('decreasing-density maximum value',Er.subs(r,s.sqrt(5)*R/3),2*s.sqrt(5)*rho*R/(27*eps))
# Compute the full 3D Hessian and its principal directions from the potential.
x,y,z,E0,r0=s.symbols('x y z E0 r0',real=True,positive=True)
Phi=-E0*x-(E0*r0**3/s.sqrt(2))*y/(x*x+y*y+z*z)**s.Rational(3,2)
point={x:s.sqrt(s.Rational(2,3))*r0,y:r0/s.sqrt(3),z:0}
c=E0/(s.sqrt(6)*r0);D=s.Matrix([[-7,-2*s.sqrt(2),0],[-2*s.sqrt(2),4,0],[0,0,3]])
H=s.hessian(Phi,(x,y,z)).subs(point).applyfunc(s.simplify)
for i in range(3):
    exact(f'zero-point gradient component {i}',s.diff(Phi,(x,y,z)[i]).subs(point))
    for j in range(3):exact(f'zero-point Hessian {i}{j}',H[i,j],c*D[i,j])
exact('zero-point potential constant',Phi.subs(point),-3*E0*r0/s.sqrt(6))
mu=s.symbols('mu');exact('planar characteristic polynomial',(D[:2,:2]-mu*s.eye(2)).det(),mu**2+3*mu-36)
su=-(11+3*s.sqrt(17))/(4*s.sqrt(2));sv=(3*s.sqrt(17)-11)/(4*s.sqrt(2))
for slope,eigen,name in [(su,3*(-1+s.sqrt(17))/2,'u'),(sv,3*(-1-s.sqrt(17))/2,'v')]:
    residual=(D[:2,:2]-eigen*s.eye(2))*s.Matrix([1,slope])
    for i in range(2):exact(f'{name} principal-axis eigenvector {i}',residual[i])
exact('principal-axis orthogonality',su*sv,-1)
close('principal-axis angle in degrees',math.degrees(math.atan(float(sv))),13.61,.0002)
ratio=(-1-s.sqrt(17))/(-1+s.sqrt(17));exact('field-line exponent',ratio,-(s.sqrt(17)+1)/(s.sqrt(17)-1))
# Great-circle boundary parametrization: quadrature of n cross dn gives the vector area.
alpha=.4
u0=np.array([math.sin(alpha),0,math.cos(alpha)])
u1=np.array([math.sin(alpha)*math.cos(2*math.pi/3),math.sin(alpha)*math.sin(2*math.pi/3),math.cos(alpha)])
beta=math.acos(float(np.dot(u0,u1)));bvec=(u1-u0*math.cos(beta))/math.sin(beta)
for i in range(3):
    val=quad(lambda t:np.cross(u0*math.cos(t)+bvec*math.sin(t),-u0*math.sin(t)+bvec*math.cos(t))[i],0,beta)[0]
    close(f'great-circle cross-product integral component {i}',val,(beta*np.cross(u0,u1)/math.sin(beta))[i])
result=dict(status='passed',existing_check_counts=old,existing_checks=sum(old.values()),new_targeted_checks=len(checks),checks=checks,limits='定点核验新增公式及变化的物理关系；不以复算数量证明全章零错误。')
(HERE/'math_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('Existing checks:',result['existing_checks'],'; new targeted checks:',len(checks))
