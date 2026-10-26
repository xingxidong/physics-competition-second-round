from pathlib import Path
import json,hashlib,math
import numpy as np
import sympy as s
from scipy.integrate import quad
import mpmath as mp
R=Path(__file__).resolve().parent;B=R.parents[1]
checks=[]
def check(ch,name,ok):
    checks.append(dict(chapter=ch,name=name,passed=bool(ok)))
def close(ch,name,a,b,tol=2e-8):
    check(ch,name,np.allclose(a,b,rtol=tol,atol=tol))
# Local-field equations: eliminate the local field before comparing.
for N,alpha in [(.2,.4),(.7,.8),(1.1,.3)]:
    p=N*alpha/(1-N*alpha/3);eps=1+p
    close('26',f'local field N={N}',(eps-1)/(eps+2),N*alpha/3)
for sig in [-1,1]:
    ar,ai,w=0.7,0.4,1.3
    def E(t):return np.array([math.cos(w*t),sig*math.sin(w*t),0.])
    def P(t):return np.array([ar*math.cos(w*t)+ai*math.sin(w*t),sig*(ar*math.sin(w*t)-ai*math.cos(w*t)),0.])
    torque=quad(lambda t:np.cross(P(t),E(t))[2],0,2*math.pi/w)[0]*w/(2*math.pi)
    power=quad(lambda t:np.dot(np.array([-ar*w*math.sin(w*t)+ai*w*math.cos(w*t),sig*w*(ar*math.cos(w*t)+ai*math.sin(w*t)),0]),E(t)),0,2*math.pi/w)[0]*w/(2*math.pi)
    close('26',f'optical torque sign={sig}',torque,sig*ai)
    close('26',f'absorbed power sign={sig}',power,w*ai)
for beta in [0,.2,.6,.9]:
    g=1/math.sqrt(1-beta*beta)
    integral=2*math.pi*quad(lambda u:(g*(1-beta*u))**-3,-1,1)[0]
    close('27',f'full angular power beta={beta}',integral/g,4*math.pi)
x=s.symbols('x',real=True)
psi=s.sqrt(30)*x*(1-x)
close('28','polynomial well norm',float(s.integrate(psi**2,(x,0,1))),1)
close('28','polynomial derivative integral',float(s.integrate(s.diff(psi,x)**2,(x,0,1))),10)
close('28','sudden expansion first overlap',quad(lambda y:math.sqrt(2)*math.sin(math.pi*y/2)*math.sin(math.pi*y),0,1)[0]**2,32/(9*math.pi**2))
for a in [.3,2,6]:
    close('28',f'Gaussian area a={a}',quad(lambda t:math.sqrt(a/math.pi)*math.exp(-a*t*t),-np.inf,np.inf)[0],1)
I,D,C,J,v=s.symbols('I D C J v',nonzero=True,real=True)
u=(J-D*v)/I;T=I*u*u/2+D*u*v+C*v*v/2
check('H1','Routh reduction exact identity',s.simplify(T-J*u-((C-D*D/I)*v*v/2+J*D*v/I-J*J/(2*I)))==0)
for M,m,r,l,delta in [(3,1,2,.4,.3),(1,2,.6,2,1.1),(4,.3,1,3,2.4)]:
    inertia=(M+2*m)*r*r+2*m*l*l+4*m*r*l*math.cos(delta)
    coupling=2*m*(l*l+r*l*math.cos(delta))
    check('H1',f'reduced kinetic positivity {delta}',2*m*l*l-coupling**2/inertia>0)
for radius in [.4,1.2]:
    flow=quad(lambda q:2*math.pi*q*(radius*radius-q*q)/4,0,radius)[0]
    close('H1',f'Poiseuille radial flux R={radius}',flow,math.pi*radius**4/8)
mp.mp.dps=35
zeta32=mp.zeta(mp.mpf('1.5'))
def bose_state(z):
    b=mp.polylog(mp.mpf('1.5'),z);a=mp.polylog(mp.mpf('2.5'),z)
    t=(zeta32/b)**(mp.mpf(2)/3)
    return t,mp.mpf('1.5')*t*a/b
for z in [.1,.4,.8,.97]:
    zz=mp.mpf(z);dz=mp.mpf('1e-7')
    tp,up=bose_state(zz+dz);tm,um=bose_state(zz-dz)
    derivative=(up-um)/(tp-tm)
    a,b,c=[mp.polylog(mp.mpf(q),zz) for q in ['2.5','1.5','.5']]
    close('H2',f'BEC Cv from state curve z={z}',float(derivative),float(15*a/(4*b)-9*b/(4*c)),1e-7)
close('H2','BEC finite critical heat capacity',float(15*mp.zeta(mp.mpf('2.5'))/(4*zeta32)),1.925671675481954,1e-9)
close('H2','Sommerfeld second odd moment',quad(lambda t:t/(np.exp(t)+1),0,100)[0],math.pi**2/12)
for a in [3,.75,5,4]:
    close('H3' if a in [3,.75] else 'H4',f'normalized delta Gaussian a={a}',quad(lambda t:math.sqrt(a/math.pi)*math.exp(-a*t*t),-np.inf,np.inf)[0],1)
for n in range(1,5):
    p=s.legendre(n,x)
    close('H3',f'Legendre Rodrigues norm n={n}',float(s.integrate(p*p,(x,-1,1))),2/(2*n+1))
# Build TE/TM fields from longitudinal potentials and differentiate Maxwell equations.
X,Y,Z=s.symbols('X Y Z',real=True)
kx,ky,beta,omega=s.symbols('kx ky beta omega',positive=True)
kc=kx*kx+ky*ky;phase=s.exp(s.I*beta*Z)
SH=s.cos(kx*X)*s.cos(ky*Y);SE=s.sin(kx*X)*s.sin(ky*Y)
TE_E=s.Matrix([s.I*omega*s.diff(SH,Y)/kc,-s.I*omega*s.diff(SH,X)/kc,0])*phase
TE_H=s.Matrix([s.I*beta*s.diff(SH,X)/kc,s.I*beta*s.diff(SH,Y)/kc,SH])*phase
TM_E=s.Matrix([s.I*beta*s.diff(SE,X)/kc,s.I*beta*s.diff(SE,Y)/kc,SE])*phase
TM_H=s.Matrix([-s.I*omega*s.diff(SE,Y)/kc,s.I*omega*s.diff(SE,X)/kc,0])*phase
coords=[X,Y,Z]
def curl(F):return s.Matrix([s.diff(F[2],Y)-s.diff(F[1],Z),s.diff(F[0],Z)-s.diff(F[2],X),s.diff(F[1],X)-s.diff(F[0],Y)])
def zero(q):return s.simplify(s.expand(q).subs(omega**2,beta**2+kc))==0
for name,E,H in [('TE',TE_E,TE_H),('TM',TM_E,TM_H)]:
    for j in range(3):
        check('H4',f'{name} Faraday component {j}',zero((curl(E)-s.I*omega*H)[j]))
        check('H4',f'{name} Ampere component {j}',zero((curl(H)+s.I*omega*E)[j]))
    for axis,k,tangent in [(X,kx,[1,2]),(Y,ky,[0,2])]:
        for edge,sign in [(0,1),(s.pi/k,-1)]:
            n=s.Matrix([sign,0,0]) if axis==X else s.Matrix([0,sign,0])
            Eb=E.subs(axis,edge);Hb=H.subs(axis,edge)
            check('H4',f'{name} tangential E axis={axis} edge={edge}',all(zero(Eb[j]) for j in tangent))
            sigma=n.dot(Eb);K=n.cross(Hb)
            continuity=-s.I*omega*sigma+sum(s.diff(K[j],coords[j]) for j in tangent)
            check('H4',f'{name} wall continuity axis={axis} edge={edge}',zero(continuity))
# Two-ray invariant is preserved by the determinant-one transfer matrix; y*nu is not.
for d,f in [(.2,.7),(1.2,-.4),(.6,2.)]:
    Mat=np.array([[1,d],[0,1.]])@np.array([[1.,0],[-1/f,1]])
    rays=np.array([[.2,.7],[.4,-.3]])
    close('H5',f'two-ray invariant {d}',np.linalg.det(Mat@rays),np.linalg.det(rays))
    ray=rays[:,0];out=Mat@ray
    check('H5',f'single ray product counterexample {d}',abs(out[0]*out[1]-ray[0]*ray[1])>1e-4)
for q in [.2,.6,1.2]:
    for delta in [.3,.8,1.6]:
        P=lambda n:np.array([[math.cos(delta),1j*math.sin(delta)/n],[1j*n*math.sin(delta),math.cos(delta)]])
        direct=np.trace(P(1)@P(2))/2
        close('H5',f'Bloch quarterwave trace {q},{delta}',direct,1-2.25*math.sin(delta)**2)
for chi in [.2,math.pi/2,math.pi,4.]:
    close('H5',f'Fresnel phasor circle chi={chi}',abs((1-np.exp(1j*chi))-1),1)
for angle in [.2,1.1,2.4]:
    speed=.6;g=1/math.sqrt(1-speed*speed);b=1.2;a=g*b
    sn,cs=math.sin(angle),math.cos(angle)
    ell=math.hypot(a*sn,b*cs)
    grad0=2*math.hypot(cs/a,sn/b);grad=2/b
    factor=grad0/grad
    close('H6',f'ellipse delta surface Jacobian theta={angle}',factor,ell/a)
    tangent=np.array([-a*sn,b*cs,0])/ell
    rho=g*speed*tangent[0]*factor
    current=np.array([g*tangent[0],tangent[1],0])*factor
    close('H6',f'boosted surface charge theta={angle}',rho,-g*speed*sn)
    close('H6',f'boosted surface current theta={angle}',current,[-g*sn,cs/g,0])
    close('H6',f'relative surface current theta={angle}',current-rho*np.array([speed,0,0]),np.array([-sn,cs,0])/g)
    normal=np.array([cs,sn,0]);Ein=np.array([0,g*speed,0]);Bin=np.array([0,0,g])
    close('H6',f'moving Ampere wall theta={angle}',np.cross(normal,-Bin),current+speed*cs*Ein)
    close('H6',f'moving Faraday wall theta={angle}',np.cross(normal,Ein),speed*cs*Bin)
for radius in [.4,1.5]:
    close('H6',f'blackbody angular pressure {radius}',quad(lambda th:2*math.pi*math.cos(th)**2*math.sin(th),0,math.pi)[0]/(4*math.pi),1/3)
    close('H6',f'blackbody hemisphere flux {radius}',quad(lambda th:2*math.pi*math.cos(th)*math.sin(th),0,math.pi/2)[0]/(4*math.pi),1/4)
source={}
for folder,pattern in [('chapters','ch2[678]*.tex'),('advanced','h[1-6]*.tex')]:
    for p in sorted((B/folder).glob(pattern)):source[str(p.relative_to(B))]=hashlib.sha256(p.read_bytes()).hexdigest()
report=dict(status='passed' if all(c['passed'] for c in checks) else 'failed',count=len(checks),by_chapter={k:sum(c['chapter']==k for c in checks) for k in ['26','27','28','H1','H2','H3','H4','H5','H6']},source_tex_sha256=source,checks=checks)
(R/'added_math_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
fail=[c for c in checks if not c['passed']]
print('Added independent checks:',len(checks),'failed:',fail)
assert not fail

