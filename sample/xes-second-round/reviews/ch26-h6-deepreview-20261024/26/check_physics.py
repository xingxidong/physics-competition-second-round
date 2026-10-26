"""Independent algebra, limits, quadratures and numerical problem checks."""
from pathlib import Path
import math,json,hashlib
import numpy as np
import mpmath as mp
H=Path(__file__).resolve().parent;B=H.parents[2]
checks=[]
def close(name,a,b,rtol=1e-8,atol=1e-14):
 assert abs(a-b)<=atol+rtol*abs(b),(name,a,b)
 checks.append(dict(name=name,status='passed'))
c=3e8;ep=8.8541878128e-12;e=1.602176634e-19;m=9.1093837e-31
for er,ei in [(3,4),(4,.4),(1,2),(-2,.1),(.2,7)]:
 n=math.sqrt((math.hypot(er,ei)+er)/2);k=math.sqrt((math.hypot(er,ei)-er)/2)
 close(f'nk real {er}',n*n-k*k,er);close(f'nk imag {ei}',2*n*k,ei)
for w in [.1,.5,.98,1,1.02,1.8,3]:
 g=.12;f=.12;chi=f/(1-w*w-1j*g*w);D=(1-w*w)**2+(g*w)**2
 close(f'Lorentz real {w}',chi.real,f*(1-w*w)/D)
 close(f'Lorentz imag {w}',chi.imag,f*g*w/D)
 close(f'power balance {w}',w*chi.imag,g*w*w*f/D)
 drive=1.;response=drive/(1-w*w-1j*g*w)
 close(f'driven power from complex phase {w}',w*response.imag,g*w*w*abs(response)**2)
close('static susceptibility',(.2**2)/1,.04)
close('linewidth half left',1/(1+4*(-.5)**2),.5);close('linewidth half right',1/(1+4*.5**2),.5)
close('Lorentz area',float(mp.quad(lambda x:1/(x*x+.5**2),[-mp.inf,mp.inf])),2*math.pi)
close('dipole angular integral',float(mp.quad(lambda x:2*mp.pi*mp.sin(x)**3,[0,mp.pi])),8*math.pi/3)
close('natural angular integral',float(mp.quad(lambda x:mp.pi*(1+mp.cos(x)**2)*mp.sin(x),[0,mp.pi])),8*math.pi/3)
close('e01 thickness',math.log(10)*600e-9/(4*math.pi),109.9403398e-9,rtol=1e-7)
close('e02 kz',2*math.pi*1e10/c*math.sqrt(1-.75**2),138.5312,rtol=1e-6)
close('e02 cutoff length',1/(math.pi/.02*math.sqrt(1-(5/7.5)**2)),.0085411505,rtol=1e-7)
close('e03 n',math.sqrt((math.sqrt(5)+1)/2),1.27201965,rtol=1e-7)
close('e03 kappa',math.sqrt((math.sqrt(5)-1)/2),.786151378,rtol=1e-7)
close('e04 n',1.5+.004/.5**2,1.516);close('e04 ng',1.5+.012/.5**2,1.548)
close('e04 delay',.548*.1/c,.1826666667e-9)
close('e06 colors',(650/450)**4,4.353147386,rtol=1e-8)
close('e06 polarization',(.75/1.25),.6)
for tau in [.01,.2,2]:
 pre=lambda t:mp.e**(t/tau)*(1-mp.e**(-1/tau))
 mid=lambda t:1-mp.e**((t-1)/tau)
 close(f'pulse continuity start {tau}',float(pre(0)),float(mid(0)))
 close(f'pulse continuity end {tau}',float(mid(1)),0)
 close(f'pulse impulse {tau}',float(mp.quad(pre,[-mp.inf,0])+mp.quad(mid,[0,1])),1)
close('p02 half length',math.log(2)/.3,2.310490602,rtol=1e-8)
n=math.sqrt((math.hypot(4,.4)+4)/2);k=.4/(2*n)
close('p03 depth',500e-9/(4*math.pi*k),398.3832e-9,rtol=2e-6)
close('p04 polarizability ratio',1/(1-.5**2),4/3)
close('p05 direction ratio',math.sin(math.pi/6)**2,.25)
close('p07 frequency linewidth',4e13/(2*math.pi),6.366197724e12,rtol=1e-9)
for mn,nu in [((1,0),5e9),((2,0),10e9),((0,1),15e9),((1,1),math.sqrt(250)*1e9)]:
 close(f'p08 mode {mn}',c/2*math.hypot(mn[0]/.03,mn[1]/.01),nu)
for w in [1.1,2,4]:
 wp=1.;kk=math.sqrt(w*w-wp*wp);vp=w/kk;vg=kk/w
 close(f'plasma velocities {w}',vp*vg,1)
close('p10 fraction',4/(1+4),.8);close('p11 scaling',(2**6)/(2**3),8)
close('p12 inverse polarization',(1-1/3)/(1+1/3),.5)
for alpha0 in [.1,1,3]:
 b=.2;alpha=alpha0/(1-1j*b*alpha0)
 close(f'optical theorem {alpha0}',alpha.imag,b*abs(alpha)**2)
for a in [.01,.3,1.5]:
 A=math.sqrt(1+a);BB=a/(2*A);CC=a/(2*A)-a*a/(8*A**3)
 q=.001;exact=math.sqrt(1+a/(1-q));expansion=A+BB*q+CC*q*q
 close(f'Cauchy fourth order {a}',exact,expansion,rtol=1e-9)
close('Gaussian broadening',math.sqrt(1+1**2),math.sqrt(2))
close('spectrum change of variable',8*math.pi/3*(1/(2*math.pi))**3,1/(3*math.pi**2))
N=.0893/1.6735e-27;A=1.36e-4;BB=1.06e-18;w0=2*math.pi*c*math.sqrt(A/BB)
close('p16 frequency',w0,2.13509716865e16)
close('p16 effective charge mass',2*ep*A*w0*w0/(N*e),1.284153049e11,rtol=1e-8)
close('p16 resonance wavelength',2*math.pi*c/w0,88.284300116e-9,rtol=1e-8)
for n in [1.1,1.5,2]:
 b=(n*n-1)/(n*n+2);C=3/(n*n+2)
 close(f'sphere potential boundary {n}',C,1-b)
 close(f'sphere D boundary {n}',n*n*C,1+2*b)
for radius in [.001,.01]:
 M=.2;I=10.;lam=5e-7;Q=I*math.pi*radius**2;J=.4*M*radius**2;w=2*math.pi*c/lam
 h=2*math.pi*(Q/(M*c))/(Q/(J*w))
 close(f'helix pitch {radius}',h,8*math.pi**2*radius**2/(5*lam))
cc=299792458.;tau=e*e/(6*math.pi*ep*m*cc**3);re=e*e/(4*math.pi*ep*m*cc*cc)
close('electron tau',tau,6.27e-24,rtol=.002,atol=0)
close('Thomson cross section',8*math.pi/3*re*re,6.65e-29,rtol=.002,atol=0)
close('equilibrium spectrum coefficient',math.pi*e*e/(6*m*ep*tau),math.pi**2*cc**3)
tables=B/'assets/ch26'
v=np.genfromtxt(tables/'lorentz.dat',names=True);chi=.12/(1-v['w']**2-1j*.12*v['w']);nn=np.sqrt(1+chi)
for key,expected in [('er',(1+chi).real),('ei',chi.imag),('n',nn.real),('kappa',nn.imag)]:
 close('plot table '+key,float(np.max(np.abs(v[key]-expected))),0,atol=1e-8)
v=np.genfromtxt(tables/'line.dat',names=True)
close('line table normalization',float(np.max(np.abs(v['L']-1/(1+4*v['d']**2)))),0,atol=1e-9)
v=np.genfromtxt(tables/'angular.dat',names=True)
close('natural scattering table',float(np.max(np.abs(v['natural']-(1+np.cos(np.deg2rad(v['theta']))**2)/2))),0,atol=1e-9)
v=np.genfromtxt(tables/'pulse.dat',names=True);tt=v['t']
expected=np.where(tt<0,np.exp(tt/.2)*(1-np.exp(-5)),np.where(tt<1,1-np.exp((tt-1)/.2),0))
close('pulse table',float(np.max(np.abs(v['a']-expected))),0,atol=1e-9)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
record=dict(status='passed',count=len(checks),checks=checks,source_tex_sha256={p.name:sha(p) for p in sorted((B/'chapters').glob('ch26*.tex'))},assets_sha256={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch26').glob('*')) if p.is_file()},unresolved_findings=[])
(H/'physics_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print(len(checks),'independent physics checks passed.')
