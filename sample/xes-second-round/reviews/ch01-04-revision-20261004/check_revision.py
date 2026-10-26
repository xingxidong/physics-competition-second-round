from pathlib import Path
import sympy as s,numpy as np,json,math
from scipy.optimize import minimize_scalar
from scipy.integrate import solve_ivp
H=Path(__file__).resolve().parent;B=H.parents[1];checks=[]
def ok(name,**data):checks.append(dict(name=name,status='passed',**data))
d=s.Matrix([-s.Rational(3,2),s.sqrt(3)/2,s.Rational(1,2)]);t=s.Matrix([0,s.Rational(1,2),s.sqrt(3)/2]);e=s.Matrix([0,0,1]);n=-d.cross(t)/s.sqrt(d.cross(t).dot(d.cross(t)))
C=s.Matrix([3,-s.sqrt(3),12])/13
assert d.cross(C-e)==s.zeros(3,1) and s.simplify(n.dot(n)-1)==0
N=s.simplify(C.dot(n));f=C-N*n
assert s.simplify(f.dot(f)/N**2-s.Rational(121,39))==0
nnum=np.array(n,dtype=float).ravel();dn=np.array(d,dtype=float).ravel()
fun=lambda lam:np.linalg.norm(np.array([0,0,1])+lam*dn-float(N)*nnum)/float(N)
z=minimize_scalar(fun,bracket=(-1,0,1))
assert abs(z.x+2/13)<1e-7 and abs(z.fun-11/math.sqrt(39))<1e-10
ok('hoop: vector balance, common normal, independent minimum search',minimum_friction=z.fun)
x,mu=s.symbols('x mu',positive=True);c=s.sqrt(1-x*x);r=3*x/2;I=s.Rational(4,3)+2*r*r;Jy=c;V=r/9-mu*c/6
JH=(I-s.Rational(2,3)*r*V-mu*r*Jy)/(s.Rational(3,2)*c)
assert s.simplify(1-JH/Jy-(1-35*x*x+8*mu*x*c)/(9*c*c))==0
JHs=(I-r*s.Rational(2,3)*r)/(s.Rational(3,2)*c)
assert s.simplify(1-JHs/Jy-(1-27*x*x)/(9*c*c))==0
for ss in np.linspace(.0001,1/6,200):
 cc=np.sqrt(1-ss*ss)
 for mm in np.linspace(0,ss/cc,40):assert 0<(1-35*ss*ss+8*mm*ss*cc)/(9*cc*cc)<1
ok('cart: impulsive angular balance and both normal impulses',geometries=200,friction_values_each=40)
a,mm=s.symbols('a mm',positive=True);az=s.sin(a)*(s.sin(a)-mm*s.cos(a));NN=s.cos(a)
assert s.trigsimp(az-(1-NN*s.cos(a)-mm*NN*s.sin(a)))==0
assert s.trigsimp(az/s.tan(a)-(NN*s.sin(a)-mm*NN*s.cos(a)))==0
ok('helix: simultaneous translation and rotation with friction; uniform normal')
K=2*np.eye(6)-np.roll(np.eye(6),1,axis=1)-np.roll(np.eye(6),-1,axis=1);j=np.arange(6)
U=np.array([np.ones(6),np.cos(j*np.pi/3),np.sin(j*np.pi/3),np.cos(2*j*np.pi/3),np.sin(2*j*np.pi/3),(-1.)**j])
assert np.allclose(U@U.T,np.diag([6,3,3,3,3,6]))
assert np.allclose(K@U.T,U.T*np.array([0,1,1,3,3,4]))
Dv=-np.eye(6)[[0,5,4,3,2,1]];De=-np.eye(6)[[1,0,5,4,3,2]];CC=np.eye(6)[[5,0,1,2,3,4]]
for op in (Dv,De,CC):assert np.allclose(K@op,op@K)
for u,vals in [(U[0],[1,-1,-1]),(U[-1],[-1,-1,1])]:
 for op,val in zip((CC,Dv,De),vals):assert np.allclose(op@u,val*u)
ok('six ring: all six equations for all six plotted vectors; orthogonality; symmetry table')
# Integrate the driven equation directly, compare to independently computed 1/3/5 harmonic response.
beta=.1;odd=[1,3,5];amps=np.array([(4/np.pi/n)/np.hypot(1-n*n,2*beta*n) for n in odd]);phases=np.array([np.arctan2(2*beta*n,1-n*n) for n in odd])
def ode(t,y):return [y[1],sum(4/np.pi/n*np.sin(n*t) for n in odd)-.2*y[1]-y[0]]
sol=solve_ivp(ode,[0,180],[0,0],rtol=1e-10,atol=1e-11,max_step=.025,dense_output=True)
times=np.linspace(160,180,301);exact=sum(A*np.sin(n*times-ph) for n,A,ph in zip(odd,amps,phases));err=max(abs(sol.sol(times)[0]-exact));assert err<1e-6
assert abs(amps[1]/amps[0]-.00831)<1e-7 and abs(amps[2]/amps[0]-.0016652)<1e-7
ok('periodic driving: time integration vs harmonic response and drawn curve',max_error=float(err),relative_amplitudes=(amps/amps[0]).tolist())
# Changes are assessed against this turn's snapshot, not Git's much earlier book draft.
before=json.loads((H/'before.json').read_text());changes=[]
for rel,old in before.items():
 p=B/rel;now=p.read_text()
 if old['text']!=now:changes.append(dict(file=rel,old_han=len(__import__('re').findall('[\u4e00-\u9fff]',old['text'])),new_han=len(__import__('re').findall('[\u4e00-\u9fff]',now))))
for row in changes:
 if any(word in row['file'] for word in ['background','theory','detail','solutions']):assert row['new_han']>=row['old_han'],row
(H/'revision_checks.json').write_text(json.dumps(dict(status='passed',checks=checks,changes=changes),ensure_ascii=False,indent=2)+'\n')
print('Passed',len(checks),'new physics groups;',len(changes),'changed files')
