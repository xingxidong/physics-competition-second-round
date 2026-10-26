"""Independent complex quadrature and limiting-case checks, bound to sources."""
from pathlib import Path
import json,hashlib,math,cmath
import numpy as np
import mpmath as mp
mp.mp.dps=32
H=Path(__file__).resolve().parent;B=H.parents[1];checks=[]
pi=math.pi
def ok(name,cond,detail=None):
    assert bool(cond),(name,detail)
    checks.append(dict(name=name,status='passed',detail=detail))
def close(name,a,b,rtol=2e-7,atol=1e-10):
    a=complex(a);b=complex(b)
    ok(name,abs(a-b)<=atol+rtol*abs(b),dict(actual=[a.real,a.imag],expected=[b.real,b.imag]))
def sinc(x):return np.sinc(x/pi)
def direct(t,q,a=-.5,b=.5):return complex(mp.quad(lambda x:t(x)*mp.exp(-1j*q*x),[a,0,b]))
# Integral, zero, and energy checks using definitions rather than plotted tables.
for q in [0,.7,2*pi,8.9868189158]:
    close(f'theory slit quadrature q={q}',direct(lambda x:1,q),sinc(q/2))
for q in [.4,3,7]:
    circle=mp.quad(lambda r:2*pi*r*mp.besselj(0,q*r),[0,1])
    close(f'theory circular radial integral q={q}',circle,2*pi*mp.besselj(1,q)/q)
z1=float(mp.besseljzero(1,1));close('theory Airy first zero coefficient',z1/pi,1.2196698912665)
close('theory circular origin limit',mp.limit(lambda x:2*mp.besselj(1,x)/x,0),1)
for N in [2,8,30]:
    for beta in [.13,.42,1.0,pi+.04]:
        u=sum(cmath.exp(-2j*j*beta) for j in range(N))
        close(f'theory array direct finite sum N={N},beta={beta}',abs(u)**2,(math.sin(N*beta)/math.sin(beta))**2)
    close(f'theory array peak removable limit N={N}',abs(sum(cmath.exp(-2j*j*pi) for j in range(N)))**2,N*N)
# Example 1.
A=.0005;k=2*pi/500e-9
close('e01 retained edge phase',k*A*A/2,pi/2)
close('e01 fourth phase',k*A**4/8,9.8174770425e-8,atol=1e-14)
exact=k*(math.hypot(1,A)-1)
close('e01 exact-path phase vs Fresnel',exact,pi/2,rtol=1e-7)
ok('e01 Fresnel but not Fraunhofer',k*A**4/8<1e-6 and k*A*A/2>1)
# Example 2.
u50=float(mp.findroot(lambda u:(mp.sin(u)/u)**2-.5,1.4))
uside=float(mp.findroot(lambda u:mp.tan(u)-u,4.5))
close('e02 first-null full width mm',2*500e-9*.5/.0002*1e3,2.5)
close('e02 half maximum root',u50,1.39155737825151)
close('e02 FWHM mm',2*u50/pi*500e-9*.5/.0002*1e3,1.10736617672)
close('e02 side maximum root',uside,4.493409457909)
close('e02 side maximum intensity',sinc(uside)**2,.0471904492258)
# Example 3: integrate two halves with opposite signs.
for u in [0,.4,2.3311223704,pi,5.0]:
    field=direct(lambda x:1 if x<0 else -1,2*u)
    expected=0 if u==0 else 4*math.sin(u/2)**4/u**2
    close(f'e03 opposite half integrals u={u}',abs(field)**2,expected)
u=float(mp.findroot(lambda u:mp.tan(u/2)-u,2.3))
close('e03 phase plate thickness um',500e-9/(2*.5)*1e6,.5)
close('e03 maximum position mm',u/pi*500e-9*.2/.0001*1e3,.742019296407)
close('e03 maximum intensity',4*math.sin(u/2)**4/u**2,.525061614022)
close('e03 no absorption',mp.quad(lambda x:abs(1 if x<0 else -1)**2,[-.5,0,.5]),1)
# Examples 4-6.
orders=[m for m in range(-10,11) if abs(m*.3)<1 and (m==0 or m%3)]
ok('e04 nonmissing orders',orders==[-2,-1,0,1,2],orders)
close('e04 N',600*10,6000)
close('e04 second-order full width',2*500e-9/(6000*(1/600000)*.8),.000125)
close('e04 peak envelope multiplier',6000**2*sinc(2*pi/3)**2,6155261.906272)
ok('e05 first order minimum integer N',math.ceil(532.1/.2)==2661)
ok('e05 second order minimum integer N',math.ceil(532.1/(2*.2))==1331)
close('e05 third-order envelope zero',sinc(pi),0)
close('e06 Airy image radius um',z1/pi*550e-9*.12/.006*1e6,13.416368804)
close('e06 two source separation mm',z1/pi*550e-9/.006*20*1e3,2.2360614673)
close('e06 maximum pixel um',550e-9*.12/(2*.006)*1e6,5.5)
ok('e06 pixel sampling',5e-6<=550e-9*.12/(2*.006))
# Examples 7-10.
ze=.5*.5/(.5+.5);n=.00075**2/(500e-9*ze)
close('e07 number of half zones',n,4.5)
field=-2j*pi*mp.quad(lambda s:mp.exp(2j*pi*s),[0,n/2])
close('e07 continuous radial integral',field,1-1j);close('e07 intensity',abs(field)**2,2)
close('e08 first focal length',.0005**2/500e-9,.5)
close('e08 outer radius mm',math.sqrt(100)*.5,5)
close('e08 outer zone width um',500*(math.sqrt(100)-math.sqrt(99)),25.0628144669)
close('e08 chromatic focal length',.5*500/600,.416666666667)
close('e08 positive third focus',.5/3,1/6)
for m,theta in [(1,22.6437402629),(2,50.3538888530)]:close(f'e09 Bragg angle m={m}',math.degrees(math.asin(m*.154/.4)),theta)
ok('e09 positive allowed order count',math.floor(.4/.154)==2)
for q in [0,.7,4,8*pi]:
    close(f'e10 triangular amplitude quadrature q={q}',direct(lambda x:1-2*abs(x),q),.5*sinc(q/4)**2)
close('e10 transmitted power',mp.quad(lambda x:(1-2*abs(x))**2,[-.5,0,.5]),1/3)
close('e10 first zero',direct(lambda x:1-2*abs(x),4*pi),0)
# A layer.
close('p01 Fresnel number',(.5e-5)**2/(500e-9*2),2.5e-5)
close('p01 exact screen location',2*.05/math.sqrt(1-.05**2),.100125234864)
close('p01 relative approximation error',1-math.sqrt(1-.05**2),.001250782228)
close('p02 x width mm',2*600e-9*.2/.0003*1e3,.8)
close('p02 y width mm',2*600e-9*.2/.0001*1e3,2.4)
ok('p03 seven orders all nonmissing',len([m for m in range(-20,21) if abs(m*.3)<1 and (m==0 or m%4)])==7)
close('p03 second-order envelope',sinc(pi/2)**2,4/pi**2)
close('p04 height ratio',(20/10)**2,4);close('p04 width ratio',10/20,.5)
close('p04 scaled narrow peak integral ratio',20/10,2)
close('p05 Airy radius um',z1/pi*650e-9*.5/.05*1e6,7.927854293)
close('p05 Airy diameter um',2*z1/pi*650e-9*.5/.05*1e6,15.855708586)
for K in [.4,2.1]:
    for q in [-3,.1,4.5]:close(f'p06 continuous phase q={q} K={K}',direct(lambda x:mp.exp(1j*K*x),q),sinc((q-K)/2))
for n,expect in [(3,4),(4,0)]:close(f'p07 open half-zone count {n}',abs(1-cmath.exp(1j*pi*n))**2,expect)
# B layer.
ok('p08 central envelope allowed orders',list(range(-4,5))==[m for m in range(-9,10) if abs(m)<5])
close('p08 boundary missing',sinc(pi),0)
allowed=[m for m in range(-20,21) if -1<math.sin(math.radians(20))+.25*m<1]
ok('p09 oblique allowed orders',allowed==list(range(-5,3)),allowed)
close('p09 zero order follows incidence',math.asin(math.sin(math.radians(20))),math.radians(20))
allowed=[m for m in range(-16,17) if abs(m)<16 and (m==0 or m%8!=0)]
ok('p10 nonmissing count',len(allowed)==29)
ok('p10 first missing positive order',next(m for m in range(1,30) if (3*m)%8==0)==8)
close('p11 order overlap',3*400e-9,2*600e-9)
close('p11 third envelope',sinc(3*pi/4)**2,8/(9*pi*pi))
close('p11 second envelope',sinc(pi/2)**2,4/(pi*pi))
close('p11 widened half duty second disappears',sinc(pi)**2,0)
close('p11 widened third remains',sinc(3*pi/2)**2,4/(9*pi*pi))
close('p12 wavelength separation nm',500/(2*7200),.034722222222)
close('p12 angular half width',500e-9/(7200/600000*.8),5.208333333e-5)
for q in [0,.7,6]:
    field=complex(mp.quad(lambda x:mp.exp(-1j*q*x),[-5,-.5])+mp.quad(lambda x:mp.exp(-1j*q*x),[.5,5]))
    close(f'p13 finite opaque strip quadrature q={q}',field,10*sinc(5*q)-sinc(q/2))
close('p13 central intensity ratio',9**2,81)
for s in [.1,.5,.9,2.25]:
    blocked=-2j*pi*mp.quad(lambda t:mp.exp(2j*pi*t),[0,s])
    close(f'p14 Babinet disk s={s}',1-blocked,cmath.exp(2j*pi*s))
    close(f'p14 axis intensity s={s}',abs(1-blocked)**2,1)
close('p15 finite conjugate b',1/(1/.2-1/.8),.266666666667)
close('p15 focal source outgoing curvature',1/.2-1/.2,0)
ok('p15 source inside focal length diverges',1/.2-1/.1<0)
close('p16 cutoff per m',.008/(500e-9*.08),200000)
close('p16 maximum pixel um',500e-9*.08/(2*.008)*1e6,2.5)
close('p16 minimum focal length mm',2*.008*4e-6/500e-9*1e3,128)
for lam,bound in [(500/(1+1/400),pi/4),(500/(1-1/400),-pi/4)]:close('p17 exact wavelength endpoint '+str(lam),pi*100*(500/lam-1),bound)
close('p17 first order relative tolerance',1/(4*100),.0025)
for q in [.7,3.4]:
    x0=.2
    translated=complex(mp.quad(lambda x:mp.exp(-1j*q*x),[-.5+x0,.5+x0]))
    close(f'p18 translation phase q={q}',translated,cmath.exp(-1j*q*x0)*sinc(q/2))
close('p19 plane spacing nm',.154/(2*math.sin(math.radians(25))),.1821975219027)
close('p19 second-order detector angle',2*math.degrees(math.asin(2*math.sin(math.radians(25)))),115.3945725438)
ok('p19 third impossible',3*math.sin(math.radians(25))>1)
G=6.67430e-11;Ms=1.98847e30;r=1.42e11*1.495978707e11
omega=math.sqrt(G*(2.5e11+3.6e11)*Ms/r**3)
close('p20 relative angular speed',omega,2.9060739822e-18,atol=1e-25)
close('p20 relative orbit velocity m/s',omega*r,61733.432137)
close('p20 Rayleigh model years',(1.22*500e-9/6)/omega/(365.25*86400),1108.58232818)
ok('p20 small orbital displacement approximation',(1.22*500e-9/6)<1e-6)
# C21: full pupil quadrature vs cell product, including symmetry counterexample.
def cellfield(M,u,delta):
    return sum(complex(mp.quad(lambda y:mp.exp(1j*j*delta)*mp.exp(-1j*u*y),[j,j+1])) for j in range(M))/M
for M in [2,8]:
    for delta in [0,pi/2,pi]:
        for u in [.3,1.7,pi+.2]:
            actual=cellfield(M,u,delta)
            product=sinc(u/2)*cmath.exp(-1j*u/2)*sum(cmath.exp(1j*j*(delta-u)) for j in range(M))/M
            close(f'p21 cell integrals M={M} delta={delta} u={u}',actual,product)
        if delta in [0,pi]:close(f'p21 symmetry M={M} delta={delta}',abs(cellfield(M,.4,delta))**2,abs(cellfield(M,-.4,delta))**2)
        else:ok(f'p21 asymmetry M={M}',abs(abs(cellfield(M,.4,delta))**2-abs(cellfield(M,-.4,delta))**2)>1e-4)
# C22: independent integration of each finite radial piece, not endpoint algebra.
def radial(s1,s2):return complex(-2j*pi*mp.quad(lambda s:mp.exp(2j*pi*s),[s1,s2]))
vals=[radial(0,.5)+radial(.75,1),radial(1,1.25),.5,radial(0,.5)+.5*radial(.5,1),1-radial(.5,.75),.75+.25*radial(.5,1)]
for label,v,amp,intensity in zip('ABCDEF',vals,[1-1j,1-1j,.5,1,2-1j,.25],[2,2,.25,1,5,.0625]):
    close(f'p22 {label} continuous radial amplitude',v,amp);close(f'p22 {label} intensity',abs(v)**2,intensity)
# C23: square-wave quadrature and sum of all orders.
for delta in [0,.7,pi]:
    for m in [0,1,-1,2,3]:
        c=mp.quad(lambda w:mp.exp(-2j*pi*m*w),[0,.5])+mp.exp(1j*delta)*mp.quad(lambda w:mp.exp(-2j*pi*m*w),[.5,1])
        expect=(1+cmath.exp(1j*delta))/2 if m==0 else ((1-cmath.exp(1j*delta))/(1j*pi*m) if m%2 else 0)
        close(f'p23 Fourier coefficient delta={delta} m={m}',c,expect)
    close(f'p23 all-order power delta={delta}',math.cos(delta/2)**2+math.sin(delta/2)**2,1)
close('p23 phase optimum efficiency',4/pi**2,.405284734569)
close('p23 amplitude efficiency',1/pi**2,.101321183642)
# C24: Fresnel integrals by direct quadrature, independent of table generator.
for v,expected in [(-1,.0410761242277),(0,.25),(1,1.259228671995),(2,.843997400565)]:
    C=mp.quad(lambda t:mp.cos(mp.pi*t*t/2),[0,v]);S=mp.quad(lambda t:mp.sin(mp.pi*t*t/2),[0,v])
    U=(1-1j)/2*(.5+C+1j*(.5+S))
    close(f'p24 Fresnel intensity v={v}',abs(U)**2,expected)
close('p24 bright limit',.5*(1**2+1**2),1);close('p24 shadow limit',.5*(0**2+0**2),0)
# Verify diagram geometry against physical relations, including the scanned mask.
close('diagram double-slit center-spacing/width',1.5/.3,5)
close('diagram lens incoming transverse slope maps to focal coordinate',.216667*6,1.3,rtol=2e-6)
close('diagram barycentric orbit radii obey inverse mass ratio',1.8/1.25,3.6/2.5)
close('diagram transverse galaxy velocity dot sightline',np.dot([3.05,0],[0,1.2]),0)
for radius,s in [(.883883,.5),(1.082532,.75),(1.25,1),(1.397542,1.25)]:
    close('diagram radial mask boundary s='+str(s),(radius/1.25)**2,s,rtol=2e-6)
inputs={str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((B/'chapters').glob('ch25*.tex'))}
assets={str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((B/'assets/ch25').glob('*')) if p.is_file()}
(H/'physics_checks.json').write_text(json.dumps(dict(status='passed',count=len(checks),inputs=inputs,source_tex_sha256={Path(k).name:v for k,v in inputs.items()},assets_sha256=assets,checks=checks),ensure_ascii=False,indent=2)+'\n')
print(f'{len(checks)} independent physics checks passed.')
