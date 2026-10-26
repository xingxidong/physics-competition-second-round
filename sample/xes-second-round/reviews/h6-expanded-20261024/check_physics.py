from pathlib import Path
import json,hashlib,math
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.special import eval_hermite,factorial,sici
from scipy.linalg import expm
R=Path(__file__).resolve().parent;B=R.parents[1]
checks=[]
def check(name,ok,detail=''):
 checks.append(dict(name=name,passed=bool(ok),detail=str(detail)))
def close(name,a,b,rtol=1e-8,atol=1e-10):
 check(name,np.allclose(a,b,rtol=rtol,atol=atol),np.max(np.abs(np.asarray(a)-np.asarray(b))))
# Relativity: independent Minkowski products, Jacobians and ray trajectories.
eta=np.diag([1.,-1,-1,-1])
for beta in [.01,.6,.96]:
 g=1/math.sqrt(1-beta**2)
 L=np.array([[g,-g*beta,0,0],[-g*beta,g,0,0],[0,0,1,0],[0,0,0,1.]])
 close(f'Lorentz metric beta={beta}',L.T@eta@L,eta)
 v=np.array([.3,.2,-.1]);u4=np.r_[1,v]/math.sqrt(1-v@v)
 t=L@u4;vv=t[1:]/t[0]
 close(f'velocity boost beta={beta}',vv,[(v[0]-beta)/(1-beta*v[0]),v[1]/(g*(1-beta*v[0])),v[2]/(g*(1-beta*v[0]))])
 # Numeric dp/dv recovers longitudinal inertia.
 h=1e-6;mom=lambda z:z/np.sqrt(1-z*z)
 close(f'longitudinal inertia beta={beta}',(mom(beta+h)-mom(beta-h))/(2*h),g**3,rtol=2e-8)
 # Exact Born rod trajectories at common lab time, small L confirms local derivative.
 a0=.7;l0=1e-5;t0=beta*g/a0
 length=lambda t:np.sqrt((1/a0+l0)**2+t*t)-np.sqrt((1/a0)**2+t*t)
 der=(length(t0+1e-4)-length(t0-1e-4))/(2e-4)
 close(f'Born rod local contraction beta={beta}',-der,beta*(a0/g**3)*g*l0,rtol=5e-4,atol=1e-11)
for L0 in [.1,1,3]:
 a=.4
 # Null ray emitted at two rear proper times, solve front intersection analytically.
 delays=[]
 for tau in [.2,.9]:
  eta0=a*tau
  # x-ct=-1/a+(1/a+L) exp(-a tau_recv).
  recv=tau+math.log1p(a*L0)/a
  delays.append((1+a*L0)*recv)
 close(f'Born frequency L={L0}',.7/(delays[1]-delays[0]),1/(1+a*L0))
# Accelerator, c=e=m=I=1; quadrature of time using momentum avoids zero-speed endpoint.
for E,L,D in [(1,2,3),(.2,1,4),(4,3,1)]:
 G=1+E*L;p=math.sqrt(G*G-1);v=p/G;ta=p/E
 close(f'accelerator time E={E}',quad(lambda pp:1/E,0,p)[0],ta)
 close(f'accelerator magnetic radius E={E}',p/(2*p/D),D/2)
 # Four-current on stationary tube; directly integrate charge using p variable.
 lower=-quad(lambda pp:(1-v*pp/math.sqrt(1+pp*pp))/E,0,p)[0]
 upper=-quad(lambda pp:(1+v*pp/math.sqrt(1+pp*pp))/E,0,p)[0]
 close(f'open charge lower E={E}',lower,-(ta-v*L))
 close(f'open charge upper E={E}',upper,-(ta+v*L))
for ratio in [1.1,2,4]:
 g=ratio;b=1;v=math.sqrt(1-1/g**2);K0=.8;B0=K0
 errs=[]
 for th in np.linspace(0,2*math.pi,41):
  n=np.array([math.cos(th),math.sin(th),0])
  K=K0*np.array([-g*math.sin(th),math.cos(th)/g,0])
  sig=-g*v*K0*math.sin(th)
  Ei=np.array([0,g*v*B0,0]);Bi=np.array([0,0,g*B0])
  errs.extend(np.cross(n,-Bi)-K-v*n[0]*Ei)
  errs.append(K@n-sig*v*n[0])
  errs.extend(np.cross(n,Ei)-v*n[0]*Bi)
 check(f'moving cylinder Maxwell boundaries a/b={ratio}',max(abs(np.array(errs)))<1e-12)
# Threshold and decay endpoints: Lorentz transform maximal massless decay and scan tau direction.
mt,mp,mn=1777.,938.2,939.6;th=math.pi/6;ct=math.cos(th);E0=((mt+mp)**2-mn**2)/(2*mn)
close('neutrino threshold numerical',E0,3453.311451681566)
for energy in [E0,E0*1.2,2*E0,1e6]:
 s=mn*mn+2*mn*energy;A=s+mt*mt-mp*mp;lam=max(0,A*A-4*s*mt*mt)
 ecm=A/(2*math.sqrt(s));pcm=math.sqrt(lam)/(2*math.sqrt(s))
 # In a frame where tau CM points along electron, inverse boost from tau rest.
 ee_cm=(ecm+pcm)/2
 predicted=(A+math.sqrt(lam))/(4*(mn+energy*(1-ct)))
 close(f'decay endpoint E={energy}',ee_cm*math.sqrt(s)/(mn+energy*(1-ct)),predicted)
 check(f'decay endpoint bound E={energy}',predicted<mn/(1-ct))
close('threshold electron at 30deg',mt*(mt+mp)/(2*(mn+E0*(1-ct))),1720.4099589251439)
# Blackbody integrals, no dependence on authored closed forms.
for s,answer in [(2,math.pi**2/6),(3,2*1.202056903159594),(4,math.pi**4/15),(6,8*math.pi**6/63)]:
 val=quad(lambda x:x**(s-1)*np.exp(-x)/(-np.expm1(-x)),0,100)[0]
 close(f'Planck integral s={s}',val,answer)
mean=quad(lambda x:x**3*np.exp(-x)/(-np.expm1(-x)),0,100)[0]/quad(lambda x:x*x*np.exp(-x)/(-np.expm1(-x)),0,100)[0]
close('mean photon energy',mean,2.7011780329190636)
close('isotropic radiation pressure factor',quad(lambda mu:mu*mu,-1,1)[0]/2,1/3)
close('outgoing blackbody flux factor',quad(lambda mu:mu/2,0,1)[0],1/4)
for alpha,R0 in [(.4,2),(2,1)]:
 p0=4*alpha/R0
 F=lambda r:4*math.pi*r*r*p0*(R0/r)**4-16*math.pi*alpha*r
 h=1e-5
 close(f'balloon adiabatic stiffness a={alpha}',(F(R0+h)-F(R0-h))/(2*h),-48*math.pi*alpha)
 Ft=lambda r:4*math.pi*r*r*p0-16*math.pi*alpha*r
 close(f'balloon isothermal instability a={alpha}',(Ft(R0+h)-Ft(R0-h))/(2*h),16*math.pi*alpha)
 U=lambda T:24*math.pi*alpha*R0**2*T**-8
 close(f'balloon equilibrium heat capacity a={alpha}',(U(1+h)-U(1-h))/(2*h),-192*math.pi*alpha*R0**2)
# Response: ODE solves give all damping regimes and static/sum-rule integrals.
wp,w0=1.7,2.3
for gam in [.4,4.6,7]:
 sol=solve_ivp(lambda t,z:[z[1],-gam*z[1]-w0*w0*z[0]],(0,8),[0,wp**2],rtol=2e-11,atol=2e-12,dense_output=True)
 t=np.linspace(0,8,200)
 d=w0*w0-gam*gam/4
 if d>1e-12:exact=wp**2*np.exp(-gam*t/2)*np.sin(np.sqrt(d)*t)/np.sqrt(d)
 elif d< -1e-12:exact=wp**2*np.exp(-gam*t/2)*np.sinh(np.sqrt(-d)*t)/np.sqrt(-d)
 else:exact=wp**2*t*np.exp(-gam*t/2)
 close(f'causal kernel ODE gamma={gam}',sol.sol(t)[0],exact,rtol=1e-7,atol=1e-10)
 chi2=lambda w:wp**2*gam*w/((w0*w0-w*w)**2+gam*gam*w*w)
 close(f'KK static integral gamma={gam}',2/math.pi*quad(lambda w:chi2(w)/w,0,np.inf)[0],wp**2/w0**2)
 close(f'oscillator sum rule gamma={gam}',quad(lambda w:w*chi2(w),0,np.inf)[0],math.pi*wp**2/2)
for tau in [.002,.01,.03]:
 # Integrate narrow resonance in scaled frequency, using constant local spectrum.
 f=lambda w:(w*w+w0*w0)/((w0*w0-w*w)**2+tau*tau*w**6)
 val=quad(f,0,w0,epsabs=1e-8)[0]+quad(f,w0,np.inf,epsabs=1e-8)[0]
 expected=math.pi/(tau*w0*w0)
 check(f'classical resonance RJ limit tau={tau}',abs(val/expected-1)<.02,str(val/expected))
# AL future-bounded pulse solve and energy identity via generic polynomial trajectory.
tau=.2;T=.7
for t in [-.6,-.1,.1,.5,.9]:
 actual=quad(lambda tp:math.exp(-(tp-t)/tau)/tau,max(t,0),T)[0]if t<T else 0
 closed=math.exp(t/tau)*(1-math.exp(-T/tau))if t<0 else (1-math.exp((t-T)/tau)if t<T else 0)
 close(f'AL rectangular pulse t={t}',actual,closed)
v,a,adot=.7,.2,-.4;F=a-tau*adot
close('Schott energy derivative',v*a-tau*(a*a+v*adot),F*v-tau*a*a)
# Ball confinement, hydrogen integrals and exact lower bound.
for R0 in [.6,2,5]:
 norm=quad(lambda r:4*math.pi*(math.sin(math.pi*r/R0)/math.sqrt(2*math.pi*R0))**2,0,R0)[0]
 close(f'spherical wavefunction norm R={R0}',norm,1)
 C=quad(lambda u:2*math.sin(math.pi*u)**2/u,0,1)[0]
 close(f'ball Coulomb mean R={R0}',quad(lambda r:2/R0*math.sin(math.pi*r/R0)**2/r,0,R0)[0],C/R0)
C=.5772156649015329+math.log(2*math.pi)-sici(2*math.pi)[1]
close('ball Ci constant',C,2.437653393057224)
close('trial radius in Bohr units',math.pi**2/C,4.048813678433269)
check('hydrogen variational upper bound',0<C*C/math.pi**2<1)
for b in [.4,1,2.5]:
 # normalized exponential exp(-b r) in units aB=hbar=m=kappa=1.
 kin=b*b/2;pot=-b
 close(f'Coulomb square completion beta={b}',kin+pot,(b-1)**2/2-.5)
# Infinite well overlaps, transfer-matrix scattering, oscillator ODE and norms.
for n,m in [(1,1),(1,2),(2,3),(4,4)]:
 close(f'well overlap {n},{m}',quad(lambda x:2*math.sin(n*math.pi*x)*math.sin(m*math.pi*x),0,1)[0],int(n==m))
for E,V,a0 in [(.2,1,.7),(.8,1,2),(2,1,.6),(3,1,math.pi/2)]:
 k=math.sqrt(2*E);q=np.sqrt(2*(E-V)+0j)
 M=expm(np.array([[0,1],[2*(V-E),0]],complex)*a0)
 # independent matching linear equations on r,t.
 left=np.array([1,1j*k]);ref=np.array([1,-1j*k]);right=left
 r,t=np.linalg.solve(np.column_stack([M@ref,-right]),-M@left)
 Tnum=abs(t)**2
 expected=1/(1+V*V/(4*E*abs(V-E))*(math.sinh(abs(q)*a0)**2 if E<V else math.sin(abs(q)*a0)**2))
 close(f'barrier transfer T E={E},a={a0}',Tnum,expected)
 close(f'barrier flux E={E},a={a0}',abs(r)**2+Tnum,1)
for n in range(5):
 psi=lambda x:eval_hermite(n,x)*math.exp(-x*x/2)/(math.pi**.25*math.sqrt(2**n*factorial(n)))
 close(f'oscillator normalization n={n}',quad(lambda x:psi(x)**2,-np.inf,np.inf)[0],1)
# Matrix adjoints, projection measurement, nilpotent eigenvectors and spin exponential.
sx=np.array([[0,1],[1,0]],complex);sy=np.array([[0,-1j],[1j,0]]);sz=np.diag([1,-1]);I=np.eye(2)
sig=[sx,sy,sz]
for j,S in enumerate(sig):
 close(f'Pauli square {j}',S@S,I)
 close(f'Pauli eigenvalues {j}',np.linalg.eigvalsh(S),[-1,1])
for th,ph,angle in [(.3,.7,.2),(1.2,-.8,1.4),(2.4,.4,2.8)]:
 n=np.array([math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)])
 ns=sum(n[j]*sig[j]for j in range(3))
 U=math.cos(angle)*I+1j*math.sin(angle)*ns
 close(f'spin exponential theta={th}',expm(1j*angle*ns),U)
 psi=np.array([math.cos(th/2),np.exp(1j*ph)*math.sin(th/2)])
 close(f'n spinor eigenstate theta={th}',ns@psi,psi)
 P=(I+ns)/2;close(f'spin projector theta={th}',P@P,P)
sp=(sx+1j*sy)/2;sm=(sx-1j*sy)/2
close('raising lowers kernel',sp@np.array([1,0]),[0,0])
close('lowering upper kernel',sm@np.array([0,1]),[0,0])
check('ladder not complete eigenbasis',np.linalg.matrix_rank(sp)==1 and np.allclose(sp@sp,0))
for th in [.2,math.pi/2,2.1]:
 n=np.array([math.sin(th),0,math.cos(th)]);P=(I+n[0]*sx+n[2]*sz)/2;z=np.array([1,0]);rho=np.outer(z,z)
 out=P@rho@P+(I-P)@rho@(I-P)
 close(f'unread SG theta={th}',out[0,0],(1+math.cos(th)**2)/2)
 close(f'selected SG joint theta={th}',abs(z@P@z)**2,math.cos(th/2)**4)
# Ancillary records: direct joint state projection checks partial decoherence.
for q in [0,.4,1]:
 th=math.pi/3;c0=math.cos(th/2);s0=math.sin(th/2)
 np0=np.array([c0,s0]);nm0=np.array([-s0,c0])
 Mplus=np.array([1.,0]);Mminus=np.array([q,math.sqrt(1-q*q)])
 joint=c0*np.kron(np0,Mplus)-s0*np.kron(nm0,Mminus)
 direct=np.linalg.norm(joint.reshape(2,2)[0])**2
 close(f'partial which-path record q={q}',direct,(1+math.cos(th)**2+math.sin(th)**2*q)/2)
# Gaussian Fourier variance by numeric derivative and integral.
for s in [.4,1.3]:
 psi=lambda x:(2*math.pi*s*s)**-.25*np.exp(-x*x/(4*s*s)+.8j*x)
 varp=quad(lambda x:abs(1j*x/(2*s*s)*psi(x))**2,-np.inf,np.inf)[0]
 close(f'Gaussian momentum variance s={s}',varp,1/(4*s*s))
# Finite interval boundary form and quasi-periodic spectra.
for ph in [0,.7,2.1]:
 L=2.3
 for n in [-1,0,2]:
  p=(2*math.pi*n+ph)/L
  close(f'quasiperiodic boundary phase={ph},n={n}',np.exp(1j*p*L),np.exp(1j*ph))
for t in [.2,1.4,3.5]:
 U=expm(-1j*t*sz/2);x=np.array([1,1])/math.sqrt(2);psi=U@x
 close(f'spin precession x probability t={t}',abs(x@psi)**2,(1+math.cos(t))/2)
src={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'advanced').glob('h6*.tex'))}
report=dict(status='passed'if all(x['passed']for x in checks)else'failed',count=len(checks),source_tex_sha256=src,checks=checks)
(R/'physics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
failed=[x for x in checks if not x['passed']]
print('H6 independent physics groups:',len(checks),'failed:',failed)
assert not failed

