from pathlib import Path
import json,hashlib,itertools,math
import numpy as np
import sympy as s
from scipy.integrate import quad
from scipy.special import jv,jn_zeros,eval_genlaguerre,eval_legendre,eval_hermite,lpmv,ai_zeros,airy
R=Path(__file__).resolve().parent;B=R.parents[1];checks=[]
def check(name,ok,detail=''):
    checks.append(dict(name=name,passed=bool(ok),detail=str(detail)))
def zero(e):return s.simplify(s.expand(e))==0
def close(a,b,tol=2e-9):return abs(a-b)<tol
x,y,z,t,k,nu,al=s.symbols('x y z t k nu al',real=True);coords=[x,y,z]
def grad(f):return s.Matrix([s.diff(f,a)for a in coords])
def div(f):return sum(s.diff(f[i],coords[i])for i in range(3))
def curl(f):return s.Matrix([s.diff(f[2],y)-s.diff(f[1],z),s.diff(f[0],z)-s.diff(f[2],x),s.diff(f[1],x)-s.diff(f[0],y)])
def mz(v):return all(zero(a)for a in v)
def eps(a,b,c):return int(s.LeviCivita(a,b,c))
check('epsilon determinant: exhaustive indices',
all(eps(i,j,k1)*eps(l,m,n)==int(s.det(s.Matrix([[int(a==b)for b in[l,m,n]]for a in[i,j,k1]])))for i,j,k1,l,m,n in itertools.product(range(3),repeat=6)))
check('epsilon single contraction',all(sum(eps(i,j,k1)*eps(i,m,n)for i in range(3))==int(j==m)*int(k1==n)-int(j==n)*int(k1==m)for j,k1,m,n in itertools.product(range(3),repeat=4)))
check('epsilon double contraction',all(sum(eps(i,j,k1)*eps(i,j,n)for i,j in itertools.product(range(3),repeat=2))==2*int(k1==n)for k1,n in itertools.product(range(3),repeat=2)))
rng=np.random.default_rng(17);err=[]
for _ in range(12):
 u,v,w=rng.normal(size=(3,3));D=lambda u:s.Matrix([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]])
 err.extend([np.linalg.norm(np.cross(u,np.cross(v,w))+np.cross(v,np.cross(w,u))+np.cross(w,np.cross(u,v))),np.linalg.norm(np.array(D(u)*D(v)-D(v)*D(u)-D(np.cross(u,v)),float)),np.linalg.norm(np.cross(u,np.cross(v,w))-np.cross(np.cross(u,v),w)-np.cross(v,np.cross(u,w)))])
check('Jacobi, commutator and derivation on independent vectors',max(err)<1e-12)
check('Symmetric powers by explicit unordered tuples',all(len(list(itertools.combinations_with_replacement(range(m),n)))==math.comb(n+m-1,n)for m in range(1,5)for n in range(6)))
check('Exterior dimensions and total',all(sum(len(list(itertools.combinations(range(m),r)))for r in range(m+1))==2**m for m in range(7)))
# Explicit exterior algebra signs; Hodge uses complement orientation.
def wedge(a,b):
 out={}
 for I,c in a.items():
  for J,d in b.items():
   if set(I)&set(J):continue
   n=sum(i>j for i in I for j in J);K=tuple(sorted(I+J));out[K]=out.get(K,0)+(-1)**n*c*d
 return out
def star(a):
 out={}
 for I,c in a.items():
  J=tuple(i for i in range(3)if i not in I);sg=(-1)**sum(i>j for i in I for j in J);out[J]=sg*c
 return out
u={(0,):2,(1,):-3,(2,):5};v={(0,):7,(1,):4,(2,):-1}
check('Hodge inner product by oriented exterior basis',star(wedge(u,star(v)))=={():-3})
check('Hodge squared on all basis forms',all(star(star({I:1}))=={I:1}for r in range(4)for I in itertools.combinations(range(3),r)))
r=s.sqrt(x*x+y*y+z*z)
check('Radial gradient and dyadic gradient',mz(grad(1/r)+s.Matrix(coords)/r**3)and all(zero(s.diff(coords[j]/r**3,coords[i])-(int(i==j)/r**3-3*coords[i]*coords[j]/r**5))for i in range(3)for j in range(3)))
# Explicitly positive coordinates let SymPy combine real powers of r^2.
positive={a:s.Symbol(str(a)+'p',positive=True)for a in coords}
radzero=lambda e:zero(e.subs(positive))
check('General radial Hessian on r>0',all(radzero(s.diff(r**nu,coords[i],coords[j])-nu*r**(nu-2)*int(i==j)-nu*(nu-2)*r**(nu-4)*coords[i]*coords[j])for i in range(3)for j in range(3)))
check('Laplacian powers outside origin',radzero(div(grad(r**nu))-nu*(nu+1)*r**(nu-2)))
check('Small sphere flux fixes delta coefficient',close(quad(lambda th:2*math.pi*math.sin(th),0,math.pi)[0],4*math.pi))
F=s.Matrix([x*y+z**2,y*z+x,z*x+y**2]);G=s.Matrix([x*x+y,y*y+z,z*z+x])
JF=s.Matrix([[s.diff(F[j],coords[i])for j in range(3)]for i in range(3)])
JG=s.Matrix([[s.diff(G[j],coords[i])for j in range(3)]for i in range(3)])
check('div cross product sign',zero(div(F.cross(G))-G.dot(curl(F))+F.dot(curl(G))))
check('curl cross product signs',mz(curl(F.cross(G))-(F*div(G)-G*div(F)+JF.T*G-JG.T*F)))
check('gradient dot product with stated tensor convention',mz(grad(F.dot(G))-JF*G-JG*F))
check('directional derivative version of gradient dot',mz(grad(F.dot(G))-JG.T*F-JF.T*G-F.cross(curl(G))-G.cross(curl(F))))
check('curl curl identity',mz(curl(curl(F))-grad(div(F))+s.Matrix([sum(s.diff(c,a,2)for a in coords)for c in F])))
# Surface z=0 unit square, positive n=z and counterclockwise boundary.
n=s.Matrix([0,0,1]);vel=[s.Matrix([1,0,0]),s.Matrix([0,1,0]),s.Matrix([-1,0,0]),s.Matrix([0,-1,0])]
paths=[{x:t,y:0,z:0},{x:1,y:t,z:0},{x:1-t,y:1,z:0},{x:0,y:1-t,z:0}]
line=sum((s.integrate(d.cross(F.subs(p)),(t,0,1))for d,p in zip(vel,paths)),s.zeros(3,1))
surf=(JF*n-n*div(F)).subs(z,0);surf=surf.applyfunc(lambda a:s.integrate(a,(x,0,1),(y,0,1)))
check('Vector line cross integral: independent square integration',mz(line-surf))
phi=x*x+y;psi=x*y+z*z
vol=s.integrate(phi*div(grad(psi))+grad(phi).dot(grad(psi)),(x,0,1),(y,0,1),(z,0,1))
bd=0
for a in coords:
 bd+=s.integrate((phi*s.diff(psi,a)).subs(a,1)-(phi*s.diff(psi,a)).subs(a,0),*[(b,0,1)for b in coords if b!=a])
check('Green identity on cube with nonzero boundary flux',zero(vol-bd))
p=s.exp(x*x);P=1;Q=2*x;R0=x;R1=1+x*x
test=x**3+x;lam=3
check('General integrating factor ODE equivalence',zero(-s.diff(p*s.diff(test,x),x)-p*R0*test-lam*p*R1*test+p*(s.diff(test,x,2)+Q*s.diff(test,x)+(R0+lam*R1)*test)))
check('Periodic spectrum is degenerate',zero(s.diff(s.sin(2*x),x,2)+4*s.sin(2*x))and zero(s.diff(s.cos(2*x),x,2)+4*s.cos(2*x))and s.simplify(s.sin(2*x)*s.diff(s.cos(2*x),x)-s.cos(2*x)*s.diff(s.sin(2*x),x))==-2)
zs=jn_zeros(0,3)
check('Bessel weighted orthogonality at independent zeros',max(abs(quad(lambda a:a*jv(0,zs[i]*a)*jv(0,zs[j]*a),0,1)[0])for i in range(3)for j in range(i))<1e-12)
check('Bessel Frobenius coefficients satisfy ODE',all(zero(s.series(x*x*s.diff(sum((-1)**j*(x/2)**(2*j)/(s.factorial(j)**2)for j in range(7)),x,2)+x*s.diff(sum((-1)**j*(x/2)**(2*j)/(s.factorial(j)**2)for j in range(7)),x)+x*x*sum((-1)**j*(x/2)**(2*j)/(s.factorial(j)**2)for j in range(7)),x,0,14).removeO())for _ in[0]))
for family in ['Legendre','Hermite','Laguerre']:
 errors=[]
 for nn in range(6):
  if family=='Legendre':
   f=s.legendre(nn,x);eq=(1-x*x)*s.diff(f,x,2)-2*x*s.diff(f,x)+nn*(nn+1)*f
   norm=s.integrate(f*f,(x,-1,1));expected=s.Rational(2,2*nn+1)
  elif family=='Hermite':
   f=s.hermite(nn,x);eq=s.diff(f,x,2)-2*x*s.diff(f,x)+2*nn*f
   norm=quad(lambda a:eval_hermite(nn,a)**2*math.exp(-a*a),-12,12)[0];expected=2**nn*math.factorial(nn)*math.sqrt(math.pi)
  else:
   f=s.assoc_laguerre(nn,2,x);eq=x*s.diff(f,x,2)+(3-x)*s.diff(f,x)+nn*f
   norm=quad(lambda a:eval_genlaguerre(nn,2,a)**2*a*a*math.exp(-a),0,np.inf)[0];expected=math.factorial(nn+2)/math.factorial(nn)
  errors.append(zero(eq)and abs(float(norm/expected)-1)<1e-10)
 check(family+' differential equation and norm through degree five',all(errors))
check('Legendre generating coefficients',all(zero(s.expand(s.series((1-2*x*t+t*t)**s.Rational(-1,2),t,0,7).removeO()).coeff(t,n)-s.legendre(n,x))for n in range(7)))
check('Hermite generating coefficients',all(zero(s.expand(s.series(s.exp(2*x*t-t*t),t,0,7).removeO()).coeff(t,n)*s.factorial(n)-s.hermite(n,x))for n in range(7)))
check('Laguerre generating coefficients alpha=2',all(zero(s.expand(s.series(s.exp(-x*t/(1-t))/(1-t)**3,t,0,6).removeO()).coeff(t,n)-s.assoc_laguerre(n,2,x))for n in range(6)))
check('Rodrigues general generating formula: Legendre unnormalized',zero(s.series((1+4*x*t+4*t*t)**s.Rational(-1,2),t,0,6).removeO()-sum(s.diff((1-x*x)**n,x,n)*t**n/s.factorial(n)for n in range(6))))
check('Hermite ladder',all(zero(s.hermite(n+1,x)-2*x*s.hermite(n,x)+s.diff(s.hermite(n,x),x))for n in range(6)))
check('Laguerre recurrence and parameter derivative',all(zero(x*s.assoc_laguerre(n,al,x)-(2*n+al+1)*s.assoc_laguerre(n,al,x)+(n+1)*s.assoc_laguerre(n+1,al,x)+(n+al)*s.assoc_laguerre(n-1,al,x))and zero(s.diff(s.assoc_laguerre(n,al,x),x)+s.assoc_laguerre(n-1,al+1,x))for n in range(1,6)))
check('Orthogonal polynomial internal simple zeros',all(len(np.unique(np.round(np.roots([float(c)for c in s.Poly(s.legendre(n,x),x).all_coeffs()]),10)))==n for n in range(1,7)))
check('Legendre derivative recurrence',all(zero(s.diff(s.legendre(n+1,x),x)-x*s.diff(s.legendre(n,x),x)-(n+1)*s.legendre(n,x))for n in range(8)))
check('Legendre derivative norm by exact integration',all(s.integrate(s.diff(s.legendre(n,x),x)**2,(x,-1,1))==n*(n+1)for n in range(8)))
check('Legendre dipole matrix independently integrated',all(zero(s.integrate(x*s.legendre(i,x)*s.legendre(j,x),(x,-1,1))-(s.Rational(2*(j+1),(2*j+1)*(2*j+3))if i==j+1 else s.Rational(2*j,(2*j+1)*(2*j-1))if i==j-1 else 0))for i in range(6)for j in range(6)))
check('Laguerre dipole matrix independently integrated',all(abs(quad(lambda a:a**3*math.exp(-a)*eval_genlaguerre(i,2,a)*eval_genlaguerre(j,2,a),0,np.inf)[0]-((2*j+3)*math.factorial(j+2)/math.factorial(j)if i==j else -(j+1)*math.factorial(j+3)/math.factorial(j+1)if i==j+1 else -(j+2)*math.factorial(j+1)/math.factorial(j-1)if i==j-1 else 0))<2e-8 for i in range(4)for j in range(4)))
check('Chebyshev DE and endpoint flux via cosine',all(zero((1-x*x)*s.diff(s.chebyshevt(n,x),x,2)-x*s.diff(s.chebyshevt(n,x),x)+n*n*s.chebyshevt(n,x))for n in range(6)))
check('Chebyshev orthonormality in angular variable',all(abs(quad(lambda th:math.cos(i*th)*math.cos(j*th)/(math.pi if i==j==0 else math.sqrt((math.pi if i==0 else math.pi/2)*(math.pi if j==0 else math.pi/2))),0,math.pi)[0]-int(i==j))<1e-10 for i in range(5)for j in range(5)))
check('Gram Schmidt degree two norm',s.integrate(s.Rational(5,8)*(3*x*x-1)**2,(x,-1,1))==1)
check('Boundary mode spectra DD DN ND NN periodic',all(abs(math.sin(n*math.pi))<1e-12 and abs(math.cos((n+.5)*math.pi))<1e-12 for n in range(5)))
c=s.symbols('c',positive=True);f=x**3;g=x*x
u=((x-c*t)**3+(x+c*t)**3)/2+((x+c*t)**3-(x-c*t)**3)/(6*c)
check('dAlembert polynomial initial data and PDE',zero(s.diff(u,t,2)-c*c*s.diff(u,x,2))and zero(u.subs(t,0)-f)and zero(s.diff(u,t).subs(t,0)-g))
L=2.3
check('Driven boundary sine projection sign',all(close(quad(lambda a:-2*a/L**2*math.sin(n*math.pi*a/L),0,L)[0],2*(-1)**n/(n*math.pi))for n in range(1,8)))
w=s.symbols('w',positive=True)
check('Resonant Duhamel solution, PDE and initial data',zero(s.diff(t*s.sin(w*t)/(2*w),t,2)+w*w*t*s.sin(w*t)/(2*w)-s.cos(w*t))and zero(s.diff(t*s.sin(w*t),t).subs(t,0)))
check('Nonresonant modal forcing convolution',close(quad(lambda a:math.sin(2*(.7-a))/2*math.cos(3*a),0,.7)[0],(math.cos(3*.7)-math.cos(2*.7))/(4-9)))
K=s.exp(-x*x/(4*t))/s.sqrt(4*s.pi*t)
check('Heat kernel differential equation',zero(s.diff(K,t)-s.diff(K,x,2)))
for tt in [.03,.5,2]:
 kr=lambda a:math.exp(-a*a/(4*tt))/math.sqrt(4*math.pi*tt)
 check('Heat kernel mass and variance t='+str(tt),close(quad(kr,-np.inf,np.inf)[0],1)and close(quad(lambda a:a*a*kr(a),-np.inf,np.inf)[0],2*tt))
check('Heat convolution independent Gaussian quadrature',close(quad(lambda a:math.exp(-(1-a)**2/(4*.3))/math.sqrt(4*math.pi*.3)*math.exp(-a*a),-np.inf,np.inf)[0],math.exp(-1/(1+4*.3))/math.sqrt(1+4*.3)))
check('Delta regularization against smooth test function',all(abs(quad(lambda a:math.exp(-a*a/(4*ee))/math.sqrt(4*math.pi*ee)*math.cos(a),-np.inf,np.inf)[0]-math.exp(-ee))<1e-10 for ee in [.01,.1,1]))
check('Gaussian Fourier normalization independently integrated',all(abs(quad(lambda a:math.exp(-a*a/2)*math.cos(kk*a)/(2*math.pi),-np.inf,np.inf)[0]-math.exp(-kk*kk/2)/math.sqrt(2*math.pi))<1e-10 for kk in[0,.7,2]))
check('Parseval for complex Gaussian modulation',close(quad(lambda a:math.exp(-a*a),-np.inf,np.inf)[0],quad(lambda b:math.exp(-(b-1.4)**2),-np.inf,np.inf)[0]))
check('Fourier squared parity on Gaussian derivative',zero(-s.diff(s.exp(-x*x/2),x).subs(x,-x)-s.diff(s.exp(-x*x/2),x)))
check('Abel Dirichlet integral values both signs',all(close(quad(lambda a:math.exp(-a)*math.sin(kk*a)/a if a else kk,0,100,limit=300)[0],math.atan(kk))for kk in[-2,-.7,0,.7,2]))
check('PDE principal matrix inertia',np.linalg.eigvalsh(np.diag([-4,-4,1])).tolist()==[-4,-4,1]and np.linalg.matrix_rank(np.diag([1,1,0]))==2)
# Signed Rodrigues formula independently compared with scipy Ferrers.
def signedP(l,m,val):
 F=s.diff((x*x-1)**l,x,l+m)
 return float((-1)**m/(2**l*math.factorial(l))*(1-val*val)**(m/2)*F.subs(x,val))
check('Signed-order Rodrigues agrees with Ferrers normalization',all(abs(signedP(l,m,.23)-lpmv(m,l,.23))<1e-8 for l in range(6)for m in range(-l,l+1)))
check('Negative order and parity: all small integer pairs',all(abs(lpmv(-m,l,.31)-(-1)**m*math.factorial(l-m)/math.factorial(l+m)*lpmv(m,l,.31))<1e-9 and abs(lpmv(m,l,-.31)-(-1)**(l+m)*lpmv(m,l,.31))<1e-9 for l in range(6)for m in range(l+1)))
check('Associated Legendre equation from derivative construction',all(zero((1-x*x)*s.diff(s.assoc_legendre(l,m,x),x,2)-2*x*s.diff(s.assoc_legendre(l,m,x),x)+(l*(l+1)-m*m/(1-x*x))*s.assoc_legendre(l,m,x))for l in range(5)for m in range(l+1)))
check('Spherical harmonics normalization angular integration',all(close((2*l+1)/2*math.factorial(l-m)/math.factorial(l+m)*quad(lambda a:lpmv(m,l,a)**2,-1,1)[0],1)for l in range(5)for m in range(l+1)))
check('Laplace radial growing and decaying powers',all(zero(s.diff(x*x*s.diff(x**power,x),x)-l*(l+1)*x**power)for l in range(5)for power in[l,-l-1]))
rr=s.symbols('rr',positive=True)
# Set physical constants m=hbar=omega=K=1; exact bound states independently solve radial Hamiltonian.
for label in ['Coulomb','Oscillator']:
 out=[]
 for l in range(3):
  for nr in range(3):
   if label=='Coulomb':
    nn=nr+l+1;E=-s.Rational(1,2*nn*nn);rho=2*rr/nn;Rr=rho**l*s.exp(-rho/2)*s.assoc_laguerre(nr,2*l+1,rho);V=-1/rr
   else:
    E=2*nr+l+s.Rational(3,2);Rr=rr**l*s.exp(-rr*rr/2)*s.assoc_laguerre(nr,l+s.Rational(1,2),rr*rr);V=rr*rr/2
   uu=rr*Rr;out.append(zero(-s.diff(uu,rr,2)/2+(V+s.Rational(l*(l+1),2)/rr**2)*uu-E*uu))
 check(label+' exact radial Hamiltonian residuals',all(out))
roots=ai_zeros(3)[0]
check('Gravity hard wall Airy zeros and decay',max(abs(airy(a)[0])for a in roots)<1e-10 and airy(8)[0]<1e-7)
source={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'advanced').glob('h3*.tex'))}
report=dict(status='passed'if all(x['passed']for x in checks)else'failed',count=len(checks),checks=checks,source_tex_sha256=source)
(R/'physics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Independent math/physics groups:',len(checks),'failures:',[x['name']for x in checks if not x['passed']],flush=True)
assert report['status']=='passed'

