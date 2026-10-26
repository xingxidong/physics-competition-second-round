from pathlib import Path
import json,hashlib
import numpy as np
import sympy as s
import mpmath as mp
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.linalg import expm
R=Path(__file__).resolve().parent;B=R.parents[1];mp.mp.dps=35
checks=[]
def ck(name,test,details=None):
    checks.append(dict(name=name,passed=bool(test),details=details))
def close(a,b,tol=1e-8):return abs(float(a)-float(b))<=tol*max(1,abs(float(b)))
U,V,N,k,m,h,T,p=s.symbols('U V N k m h T p',positive=True)
S=N*k*(s.log(V/N*(4*s.pi*m*U/(3*N*h*h))**s.Rational(3,2))+s.Rational(5,2))
ck('ST_temperature',s.simplify(s.diff(S,U)-3*N*k/(2*U))==0)
ck('ST_pressure',s.simplify(s.diff(S,V)-N*k/V)==0)
ck('ST_chemical_potential',s.simplify(s.diff(S,N)-k*s.log(V/N*(4*s.pi*m*U/(3*N*h*h))**s.Rational(3,2)))==0)
lam=s.symbols('lam',positive=True)
ck('ST_extensivity',s.simplify(S.subs({U:lam*U,V:lam*V,N:lam*N},simultaneous=True)-lam*S)==0)
aa,bb,cc,dd=s.symbols('aa bb cc dd',nonzero=True)
ck('response_ratio',s.simplify((aa-bb**2/dd)/aa-(dd-bb**2/aa)/dd)==0)
a,b,v=s.symbols('a b v',positive=True);pv=k*T/(v-b)-a/v**2
crit={v:3*b,T:8*a/(27*b*k)}
ck('vdW_critical_slope',s.simplify(s.diff(pv,v).subs(crit))==0)
ck('vdW_critical_curvature',s.simplify(s.diff(pv,v,2).subs(crit))==0)
ck('vdW_pc',s.simplify(pv.subs(crit)-a/(27*b*b))==0)
ck('vdW_internal_energy',s.simplify(T*s.diff(pv,T)-pv-a/v**2)==0)
A,c,Tc,r=s.symbols('A c Tc r',positive=True)
gamma=c*(Tc-T)
ck('surface_energy_and_work',s.simplify(A*(gamma-T*s.diff(gamma,T))-A*c*Tc)==0)
gamma=c*Tc*(1-T/Tc)**r
ck('surface_excess_heat',s.simplify(-A*T*s.diff(gamma,T,2)+A*c*r*(r-1)*T/Tc*(1-T/Tc)**(r-2))==0)
# Independent height quadratures and derivatives; k=m=H=N=1, f=3.
def zbar(g,t):
    norm=mp.quad(lambda z:mp.exp(-g*z/t),[0,1])
    return mp.quad(lambda z:z*mp.exp(-g*z/t),[0,1])/norm
def Cnum(g,t):
    norm=mp.quad(lambda z:mp.exp(-g*z/t),[0,1])
    z1=zbar(g,t);z2=mp.quad(lambda z:z*z*mp.exp(-g*z/t),[0,1])/norm
    return mp.mpf('1.5')+(g/t)**2*(z2-z1*z1)
for g in [.05,.5,2,8]:
    t=mp.mpf('1.2');x=g/t
    exact=mp.mpf('2.5')-(x/(2*mp.sinh(x/2)))**2
    ck('gravity_heat_from_variance_'+str(g),close(Cnum(g,t),exact,1e-12))
    d=mp.diff(lambda gg:Cnum(gg,t),mp.mpf(g))
    ck('gravity_Maxwell_height_'+str(g),close(d,-t*mp.diff(lambda tt:zbar(g,tt),t,2),1e-11))
    ck('gravity_monotone_'+str(g),d>0)
ck('gravity_zero_field',close(Cnum(mp.mpf('0'),mp.mpf('1')),1.5))
ck('gravity_strong_field',close(Cnum(mp.mpf('60'),mp.mpf('1')),2.5,1e-12))
# Counterexample cycle from the inconsistent assumptions exceeds Carnot.
ck('ball_inconsistent_cycle',2*.01/(1+.01)>1e-4/(1+1e-4))
g,M=s.symbols('g M',positive=True)
Rfun=s.Function('R')(T);Kfun=s.Function('K')(T);F=-T*s.log(T)+M*g*Rfun-(M*g)**2/(2*Kfun)
ck('ball_weak_field_coefficient',s.simplify(s.diff(-T*s.diff(F,T,2),g).subs(g,0)+M*T*s.diff(Rfun,T,2))==0)
H,H0,mu0=s.symbols('H H0 mu0',positive=True)
hc=H0*(1-T*T/Tc**2);dg=-mu0*(hc*hc-H*H)/2
ds=-s.diff(dg,T);dC=T*s.diff(ds,T)
ck('superconductor_entropy',s.simplify(ds-mu0*hc*s.diff(hc,T))==0)
ck('superconductor_jump',s.simplify(dC.subs(T,Tc)-4*mu0*H0**2/Tc)==0)
ck('superconductor_latent_endpoint',s.simplify((T*ds).subs(T,Tc))==0)
# Weiss with k=qJ=mu_s=n=1: Tc=1.
for t in [1.2,2,4]:
    field=1e-6
    mval=brentq(lambda mm:mm-np.tanh((field+mm)/t),-1,1,xtol=1e-15)
    ck('Weiss_susceptibility_'+str(t),close(mval/field,1/(t-1),1e-7))
for dt in [.001,.0001]:
    t=1-dt
    mm=brentq(lambda mm:mm-np.tanh(mm/t),1e-7,1)
    ck('Weiss_critical_exponent_'+str(dt),close(mm*mm/(3*dt),1,dt*2))
phi=s.symbols('phi',real=True);bbn,cn=s.symbols('bbn cn',positive=True)
coex=(bbn**2/(4*cn))*phi**2-bbn*phi**4+cn*phi**6
ck('Landau_global_equal_minima',s.factor(coex-cn*phi**2*(phi**2-bbn/(2*cn))**2)==0)
ck('Landau_nonzero_stationary',s.simplify(s.diff(coex,phi).subs(phi,s.sqrt(bbn/(2*cn))))==0)
# Hamiltonian phase flow for a coupled nonseparable quadratic H.
J=np.block([[np.zeros((2,2)),np.eye(2)],[-np.eye(2),np.zeros((2,2))]])
K=np.array([[3,.2,.3,0],[.2,2,0,.1],[.3,0,2,.4],[0,.1,.4,1.5]])
flow=expm(.8*J@K)
ck('Liouville_volume',close(np.linalg.det(flow),1,1e-12))
ck('Hamiltonian_symplectic',np.max(np.abs(flow.T@J@flow-J))<1e-12)
ck('fine_grained_Gaussian_entropy',close(np.linalg.slogdet(flow@flow.T)[1],0,1e-12))
for probs in [[.1,.2,.3,.4],[0,.1,.1,.8]]:
    arr=np.array(probs);nz=arr[arr>0];entropy=-np.sum(nz*np.log(nz))
    ck('shell_entropy_bound_'+str(probs),entropy<=np.log(4))
# Independent cumulative momentum-ball counting followed by differentiation.
sphere={1:2.,2:2*np.pi,3:4*np.pi}
for d in [1,2,3]:
    volume=2.3;mass=1.4;eps=1.7
    for rel in [False,True]:
        mom=lambda en:en if rel else np.sqrt(2*mass*en)
        count=lambda en:volume*sphere[d]*mom(en)**d/(d*(2*np.pi)**d)
        step=1e-5
        deriv=(count(eps+step)-count(eps-step))/(2*step)
        if rel:formula={1:volume/np.pi,2:volume*eps/(2*np.pi),3:volume*eps**2/(2*np.pi**2)}[d]
        else:formula={1:volume/np.pi*np.sqrt(mass/(2*eps)),2:mass*volume/(2*np.pi),3:volume*(2*mass)**1.5*np.sqrt(eps)/(4*np.pi**2)}[d]
        ck(f'DOS_d{d}_rel{rel}',close(deriv,formula,1e-9))
for temp in [.4,2.]:
    gauss=quad(lambda pp:np.exp(-pp*pp/(2*1.3*temp)),-np.inf,np.inf)[0]
    ck('classical_Gaussian_'+str(temp),close(gauss,np.sqrt(2*np.pi*1.3*temp)))
    ur=4*np.pi*quad(lambda pp:pp*pp*np.exp(-pp/temp),0,np.inf)[0]/(2*np.pi)**3
    ck('ultrarel_partition_'+str(temp),close(ur,temp**3/np.pi**2))
# Direct oscillator spectrum moments, omega=hbar=k=1.
for temp in [.2,1,5]:
    levels=np.arange(1000)+.5;weights=np.exp(-(levels-levels[0])/temp);weights/=sum(weights)
    U0=np.dot(weights,levels);C0=(np.dot(weights,levels**2)-U0**2)/temp**2
    x=1/temp
    ck('oscillator_energy_'+str(temp),close(U0,.5+1/np.expm1(x)))
    ck('oscillator_heat_variance_'+str(temp),close(C0,x*x*np.exp(x)/np.expm1(x)**2))
ck('rotor_orientation_volume',close(quad(lambda theta:np.sin(theta),0,np.pi)[0]*(2*np.pi)**2,8*np.pi**2))
for x in [.05,1,4]:
    Z=quad(lambda u:np.exp(x*u),-1,1)[0]/2
    mean=quad(lambda u:u*np.exp(x*u),-1,1)[0]/(2*Z)
    ck('dipole_integral_'+str(x),close(mean,1/np.tanh(x)-1/x))
for ai in [.1,.7]:
    occ=np.arange(500);w=ai**occ;w/=sum(w)
    ck('Bose_geometric_occupation_'+str(ai),close(np.dot(occ,w),ai/(1-ai)))
    ck('Fermi_two_state_occupation_'+str(ai),close(ai/(1+ai),sum([0,ai])/(1+ai)))
# Fixed-N Fermi integrals, epsilon_F=1, N=1, C=3/2.
def ff(e,mu,t):
    u=(e-mu)/t
    return np.exp(-u)/(1+np.exp(-u))if u>=0 else 1/(1+np.exp(u))
for t in [.01,.02]:
    number=lambda mu:1.5*quad(lambda en:np.sqrt(en)*ff(en,mu,t),0,4,epsabs=1e-11,points=[mu])[0]
    chemical=brentq(lambda mu:number(mu)-1,.8,1.2)
    energy=1.5*quad(lambda en:en**1.5*ff(en,chemical,t),0,4,epsabs=1e-11,points=[chemical])[0]
    ck('Sommerfeld_fixedN_mu_'+str(t),close((chemical-1)/t**2,-np.pi**2/12,t*t*8))
    ck('Sommerfeld_fixedN_U_'+str(t),close((energy-.6)/t**2,np.pi**2/4,t*t*8))
zeta32=mp.zeta(mp.mpf('1.5'));zeta52=mp.zeta(mp.mpf('2.5'))
critical=mp.mpf(15)/4*zeta52/zeta32
ck('BEC_critical_heat',close(critical,1.925671675,1e-8))
for z in [mp.mpf('.2'),mp.mpf('.7')]:
    g32=mp.polylog(mp.mpf('1.5'),z);g52=mp.polylog(mp.mpf('2.5'),z);g12=mp.polylog(mp.mpf('.5'),z)
    t=(zeta32/g32)**(mp.mpf(2)/3)
    # Differentiate U/NkTc=3/2*t*g52/g32 along exact number constraint.
    t_z=lambda zz:(zeta32/mp.polylog(mp.mpf('1.5'),zz))**(mp.mpf(2)/3)
    u_z=lambda zz:mp.mpf('1.5')*t_z(zz)*mp.polylog(mp.mpf('2.5'),zz)/mp.polylog(mp.mpf('1.5'),zz)
    numeric=mp.diff(u_z,z)/mp.diff(t_z,z)
    formula=mp.mpf(15)/4*g52/g32-mp.mpf(9)/4*g32/g12
    ck('BEC_heat_number_constraint_'+str(z),close(numeric,formula,1e-11))
    integral=mp.quad(lambda ee:mp.sqrt(ee)/(mp.exp(ee)/z-1),[0,1,mp.inf])/mp.gamma(mp.mpf('1.5'))
    ck('BEC_polylog_integral_'+str(z),close(integral,g32,1e-12))
# Weak degeneracy from direct independent momentum energy integrals.
for eta in [1,-1]:
    for y in [.003,.008]:
        def density_z(z):
            return quad(lambda u:u**.5/(np.exp(u)/z+eta),0,100)[0]/float(mp.gamma(mp.mpf('1.5')))
        z=brentq(lambda zz:density_z(zz)-y,y*.8,y*1.2,xtol=1e-15)
        # U/(NT) = energy density integral / particle density.
        ener=quad(lambda u:u**1.5/(np.exp(u)/z+eta),0,100)[0]/float(mp.gamma(mp.mpf('1.5')))
        ratio=(2/3)*ener/y
        ck(f'weak_quantum_pressure_eta{eta}_y{y}',close((ratio-1)/y,eta/2**2.5,y*2))
        ck(f'weak_quantum_mu_eta{eta}_y{y}',close((np.log(z)-np.log(y))/y,eta/2**1.5,y*2))
        coeff=-eta*(2*np.pi)**1.5/2**2.5
        ck(f'weak_vdW_coefficient_eta{eta}_y{y}',close(coeff,-eta*np.pi**1.5/2))
report=dict(status='passed'if all(x['passed']for x in checks)else'failed',checks=checks,count=len(checks),
source_tex_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'advanced').glob('h2*.tex'))})
(R/'physics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Physics:',len(checks),'checks; failures:',[x['name']for x in checks if not x['passed']])
assert report['status']=='passed'

