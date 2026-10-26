"""Independent symbolic checks for the explanations expanded in this revision."""
from pathlib import Path
import hashlib
import json
import sympy as s

R=Path(__file__).resolve().parent
B=R.parents[1]
checks=[]
def equal(name,a,b):
    ok=s.simplify(s.trigsimp(a-b))==0
    checks.append({'name':name,'passed':bool(ok)})

I1,I2,I3,w=s.symbols('I1 I2 I3 w',positive=True)
x,y,z=s.symbols('x y z',real=True)
omega=s.Matrix([x,y,z]);inertia=s.diag(I1,I2,I3)
euler=-inertia.inv()*omega.cross(inertia*omega)
linear=euler.jacobian(omega)
for axis,indices,frequency in [
    (0,(1,2),(I3-I1)*(I2-I1)*w*w/(I2*I3)),
    (2,(0,1),(I3-I2)*(I3-I1)*w*w/(I1*I2)),
    (1,(0,2),-(I3-I2)*(I2-I1)*w*w/(I1*I3))]:
    state=[0,0,0];state[axis]=w
    mat=linear.subs(dict(zip((x,y,z),state))).extract(indices,indices)
    equal('Euler linearization axis '+str(axis+1),(mat*mat)[0,0],-frequency)

I,J,a,b,c,j,spin,m,g,d=s.symbols('I J a b c j spin m g d',real=True)
th=s.symbols('theta',real=True)
kin=I*(a*a+b*b*s.sin(th)**2)/2+J*(c+b*s.cos(th))**2/2
lag=kin-m*g*d*s.cos(th)
mom=s.solve([s.diff(lag,b)-j,s.diff(lag,c)-spin],[b,c],dict=True)[0]
equal('Conserved momentum gives precession speed',mom[b],(j-spin*s.cos(th))/(I*s.sin(th)**2))
equal('Conserved momentum gives spin speed',mom[c],spin/J-mom[b]*s.cos(th))
potential=(j-spin*s.cos(th))**2/(2*I*s.sin(th)**2)+m*g*d*s.cos(th)
routh=(lag-j*b-spin*c).subs(mom)
equal('Routh transform agrees with reduced dynamics',routh,I*a*a/2-potential-spin*spin/(2*J))
equal('Full energy agrees with one dimensional integral',
      (kin+m*g*d*s.cos(th)).subs(mom),I*a*a/2+potential+spin*spin/(2*J))
upright=s.trigsimp(potential.subs(j,spin))
equal('Upright centrifugal term has finite limit',s.limit(upright,th,0),m*g*d)
equal('Upright quadratic coefficient',s.limit((upright-m*g*d)/th**2,th,0),spin**2/(8*I)-m*g*d/2)

q=s.symbols('q',nonnegative=True)
roots=s.solve((1-q)/(1+q)-s.Rational(1,3),q)
checks.append({'name':'Rayleigh degree has one squared cosine root','passed':roots==[s.Rational(1,2)]})
for angle in [s.pi/4,3*s.pi/4]:
    equal('Rayleigh polarization at '+str(angle),s.sin(angle)**2/(1+s.cos(angle)**2),s.Rational(1,3))
    equal('Rayleigh angular intensity at '+str(angle),(1+s.cos(angle)**2)/2,s.Rational(3,4))

k,q,hbar,m=s.symbols('k q hbar m',positive=True)
r,t=s.symbols('r t',real=True)
boundary=s.solve([1+r-t,k*(1-r)-q*t],[r,t],dict=True)[0]
equal('Step reflection amplitude',boundary[r],(k-q)/(k+q))
equal('Step transmission amplitude',boundary[t],2*k/(k+q))
position=s.symbols('x',real=True)
psi=s.exp(s.I*k*position)+boundary[r]*s.exp(-s.I*k*position)
current=s.simplify(hbar/m*s.im(s.conjugate(psi)*s.diff(psi,position)))
equal('Incident-reflected interference cancels in current',current,hbar*k/m*(1-boundary[r]**2))
equal('Left current equals transmitted current',current,hbar*q/m*boundary[t]**2)
equal('Vanishing right group velocity gives zero transmission',s.limit(q/k*boundary[t]**2,q,0),0)
report={'status':'passed'if all(c['passed']for c in checks)else'failed','checks':checks,
        'source_sha256':{name:hashlib.sha256((B/name).read_bytes()).hexdigest()for name in
        ['advanced/h1-rigid.tex','chapters/ch26-solutions.tex','chapters/ch28-solutions.tex']}}
(R/'added-math.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report['status'],len(checks),'symbolic checks')
assert report['status']=='passed'
