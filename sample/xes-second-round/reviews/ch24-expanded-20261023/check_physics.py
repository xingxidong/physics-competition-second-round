"""Independent algebra, matrix, spectral quadrature, ray and numerical checks."""
from pathlib import Path
import hashlib,json,math
import numpy as np
import sympy as sp
H=Path(__file__).resolve().parent;B=H.parents[1];checks=[]
pi=math.pi;c=299792458
def ok(name,condition,detail=None):
    assert bool(condition),(name,detail)
    checks.append(dict(name=name,status='passed',detail=detail))
def close(name,a,b,rtol=2e-8,atol=1e-12):
    a=complex(a);b=complex(b)
    ok(name,abs(a-b)<=atol+rtol*abs(b),dict(actual=[a.real,a.imag],expected=[b.real,b.imag]))
def zero(name,expr):ok(name,sp.simplify(expr)==0,str(sp.simplify(expr)))
def arr(name,a,b):close(name,np.linalg.norm(np.asarray(a)-np.asarray(b)),0,atol=2e-12)
def visibility(r):return 2*math.sqrt(r)/(1+r)
def P(t):
    e=np.array([math.cos(t),math.sin(t)])
    return np.outer(e,e)
def W(a,d):
    f=np.array([math.cos(a),math.sin(a)]);s=np.array([-math.sin(a),math.cos(a)])
    return np.outer(f,f)+np.exp(1j*d)*np.outer(s,s)
# Fundamental differential and optical identities
r,k=sp.symbols('r k',positive=True,real=True)
u=sp.exp(sp.I*k*r)/r
zero('spherical wave exact source-free radial equation',sp.diff(u,r,2)+2*sp.diff(u,r)/r+k*k*u)
u=sp.exp(sp.I*k*r)/sp.sqrt(r)
zero('cylindrical inverse-square-root is asymptotic, residual 1/(4r^2)',(sp.diff(u,r,2)+sp.diff(u,r)/r+k*k*u)/u-1/(4*r*r))
t,n,ang=sp.symbols('t n ang',positive=True,real=True)
zero('film projection gives cosine',2*n*t/sp.cos(ang)-2*n*t*sp.tan(ang)*sp.sin(ang)-2*n*t*sp.cos(ang))
for a in [0,.12,.4,1.0]:
    m=P(a);arr(f'polarizer projector {a}',m@m,m);arr(f'waveplate unitary {a}',W(a,.7).conj().T@W(a,.7),np.eye(2))
    arr(f'half wave direction {a}',P(2*a)@W(a,pi)@np.array([1,0]),W(a,pi)@np.array([1,0]))
# Examples: independently evaluate complex fields and matrix projections
close('e01 direct complex superposition',abs(3+2*np.exp(1j*pi/3))**2,19)
close('e01 max',abs(3+2)**2,25);close('e01 min',abs(3-2)**2,1);close('e01 visibility',visibility(4/9),12/13)
close('e02 period',600e-9*1.8/.0003,.0036);close('e02 shift',1.8*.5*12e-6/.0003,.036)
close('e02 center order',-.5*12e-6/600e-9,-10)
exact_opd=math.hypot(1.8,.036+.00015)-math.hypot(1.8,.036-.00015)
ok('e02 paraxial phase error small',abs((exact_opd-6e-6)*2*pi/600e-9)<.02)
dv=2*.2*.5*.01
close('e03 source separation',dv,.002);close('e03 period',600e-9/dv,.0003);close('e03 common width',2*.8*.5*.01,.008)
ok('e03 illuminated bright count',len([m for m in range(-100,101) if abs(m*.0003)<.004])==27)
close('e04 quarter film thickness',550/(4*1.38),99.63768116)
close('e04 exact residual R',((1.5-1.38**2)/(1.5+1.38**2))**2,.0141104586418)
close('e04 optimal index',math.sqrt(1.5),1.224744871)
close('e05 center is bright',2*.15e-6/600e-9,.5)
close('e05 first dark mm',math.sqrt(600e-9-.3e-6)*1e3,.5477225575)
close('e05 sixth dark mm',math.sqrt(6*600e-9-.3e-6)*1e3,1.816590212)
close('e05 square radius difference',6*600e-9-.3e-6-(600e-9-.3e-6),3e-6)
close('e06 periods',2*6e-6/600e-9,20);close('e06 final order',1000-2*6e-6/600e-9,980)
close('e06 fifth angle',math.acos(975/980),.101058252496)
v=W(pi/6,pi/2)@np.array([1,0]);expected=np.array([3+1j,math.sqrt(3)*(1-1j)])/4
arr('e07 Jones output',v,expected);close('e07 x intensity',abs(v[0])**2,5/8);close('e07 y intensity',abs(v[1])**2,3/8)
C=v[0]*v[1].conjugate();close('e07 C',C,math.sqrt(3)/8+1j*math.sqrt(3)/4)
close('e07 major axis',.5*math.atan2(2*C.real,abs(v[0])**2-abs(v[1])**2),pi/6)
close('e07 component phase deg',np.angle(v[1]/v[0])*180/pi,-63.434948823)
J=np.array([[3,1-1j],[1+1j,2]],complex)
arr('e08 eigenvalues',np.linalg.eigvalsh(J),[1,4]);close('e08 degree',math.sqrt(1-4*np.linalg.det(J).real/np.trace(J).real**2),.6)
for a,e in [(0,3),(pi/2,2)]:
    close(f'e08 linear projection {a}',np.trace(P(a)@J),e)
Q=np.diag([1,np.exp(-1j*pi/4)]);J2=Q@J@Q.conj().T;close('e08 phase compensation',J2[0,1],math.sqrt(2))
close('e08 linear min',(5-math.sqrt(5))/2,1.38196601125)
for ph in [0,pi/3,pi]:
    field=np.array([1,np.exp(1j*ph)]);close(f'e09 orthogonal total {ph}',np.vdot(field,field),2)
    close(f'e09 common analyzer {ph}',np.linalg.norm(P(pi/4)@field)**2,1+math.cos(ph))
close('e10 visibility',math.exp(-pi*.002e-9*.03/(600e-9)**2),.5923848472)
close('e10 1/e length',(600e-9)**2/(pi*.002e-9),.057295779513)
F=4*.9/(1-.9)**2;finesse=pi/(2*math.asin(1/math.sqrt(F)))
close('e11 F',F,360);close('e11 FSR GHz',c/.01/1e9,29.9792458)
close('e11 finesse',finesse,29.789955883);close('e11 FWHM GHz',c/.01/finesse/1e9,1.0063541523)
close('e12 jitter rad',math.sqrt(-2*math.log(.8)),.6680472308)
close('e12 optical path nm',600*math.sqrt(-2*math.log(.8))/(2*pi),63.793811404)
close('e12 read phase',.02/1.6,.0125);close('e12 mirror nm',600*.0125/(4*pi),.59683103659)
# A and B practice numeric outcomes
close('p01 period',500e-9*2/.0004,.0025);close('p01 zero',-500e-9*2/(4*.0004),-.000625)
close('p01 center',2+2*math.cos(pi/2),2)
close('p02 exact period mm',600e-9/(2*math.sin(.0005))*1e3,.600000025)
close('p03 ratio',((1-math.sqrt(1-.6**2))/.6)**2,1/9)
close('p04 bright nm',600/(4*1.33),112.781954887);close('p04 nonzero dark nm',600/(2*1.33),225.563909774)
close('p05 angle',20e-6/.02,.001);close('p05 beta',500e-9/(2*.001),.00025);close('p05 dark lines',round(2*20e-6/500e-9)+1,81)
close('p06 natural train',.5*math.cos(pi/6)**2*math.cos(pi/3)**2,3/32)
close('p06 optimum',.5*math.cos(pi/4)**4,1/8)
close('p07 thickness um',550e-9/(4*.009)*1e6,15.277777778)
v=W(0,pi/2)@np.array([1,1])/math.sqrt(2);arr('p07 circular vector',v,np.array([1,1j])/math.sqrt(2))
close('p07 analyzer60',np.linalg.norm(P(pi/3)@v)**2,.5)
close('p08 wavelength nm',.0004*.025/(10*2)*1e9,500)
close('p08 uncertainty nm',500*math.sqrt(.004**2+.001**2+.001**2),2.12132034356)
close('p09 bare R',((3.4-1)/(3.4+1))**2,.297520661157)
close('p09 index',math.sqrt(3.4),1.84390889146);close('p09 thickness nm',930/(4*math.sqrt(3.4)),126.090828607)
rs=(3.4-math.sqrt(3.4))/(3.4+math.sqrt(3.4));ra=(math.sqrt(3.4)-1)/(math.sqrt(3.4)+1)
close('p09 matching reflected amplitudes',rs,ra)
possible=[]
for m in range(21,100):
    lower=max(20/m,10/(m-20));upper=min(21/m,11/(m-20),1)
    if lower<upper:possible.append(m)
ok('p10 integer ambiguity',possible==list(range(39,45)),possible)
close('p10 boundary-bright initial',20*20/(20-10),40)
close('p10 fifth angle deg',math.degrees(math.acos(15/20)),41.4096221093)
close('p10 resolution nm',632.8/16,39.55);close('p10 range scale m',(632.8e-9)**2/(1e-12)/2,.20021792)
close('p11 separation',2*.2*.001,.0004);close('p11 beta',500e-9/.0004,.00125)
close('p12 first d',2*.1*.5*.02,.002);close('p12 first beta',500e-9/(.002),.00025)
close('p12 new beta',500e-9*1.1/.004,.0001375);close('p12 width',2*.9*.01,.018)
close('p13 v',1/(1/.1-1/.15),.3);close('p13 image separation',.0005*(1+.3/.15),.0015)
close('p13 beta',600e-9*.6/.0015,.00024)
RR=((.0022)**2-(.0012)**2)/(5*500e-9);t0=(4*500e-9-(.0012)**2/RR)/2
close('p14 R',RR,1.36);close('p14 gap um',t0*1e6,.470588235294);close('p14 liquid square gap mm2',5*500e-9*RR/(4/3)*1e6,2.55)
b=2*pi*1.5*100/450;rr=(-.2-.2*np.exp(2j*b))/(1+.04*np.exp(2j*b))
close('p15 450nm R',abs(rr)**2,.04159733777)
close('p16 x semiaxis mm',math.sqrt(.1*500e-9)*1e3,.22360679775)
close('p16 y semiaxis mm',math.sqrt(.4*500e-9)*1e3,.44721359550)
close('p17 index change',100*632.8e-9/(2*.05),.0006328);close('p17 single pass periods',.05*.0006328/632.8e-9,50)
F=80;close('p18 finesse',pi/(2*math.asin(1/math.sqrt(F))),14.0202550645)
close('p18 FSR GHz',c/(2*1.5*.001)/1e9,99.9308193333)
close('p18 order',2*1.5*.001/600e-9,5000)
close('p19 Vmax',visibility(.25),.8);close('p19 first zero',c/(2e9),.149896229);close('p19 revival',c/1e9,.299792458)
close('p20 source visible',np.sinc(.001*.00025/(500e-9)),2/pi)
close('p20 first zero d',500e-9/.001,.0005);close('p20 recorded',np.sinc(.5)**2,4/pi**2)
v=W(pi/8,pi)@np.array([1,0]);close('p21 H then P',np.linalg.norm(P(pi/2)@v)**2,.5)
close('p21 reverse zero',np.linalg.norm(W(pi/8,pi)@P(pi/2)@np.array([1,0]))**2,0)
a=math.atan(2);close('p22 angle deg',math.degrees(a),63.434948823)
close('p22 average',4*math.cos(a)**2+math.sin(a)**2,8/5);close('p22 matched amplitudes',2*math.cos(a),math.sin(a))
close('p22 at45 V',visibility(.25),.8)
J=np.array([[2,1j],[-1j,2]]);arr('p23 eigen',np.linalg.eigvalsh(J),[1,3])
Jp=W(0,pi/2)@J@W(0,pi/2).conj().T;arr('p23 transformed',Jp,[[2,1],[1,2]])
close('p23 linear max',np.trace(P(pi/4)@Jp),3);close('p23 linear min',np.trace(P(3*pi/4)@Jp),1)
J=np.array([[1.5,-1j*math.sqrt(3)/4],[1j*math.sqrt(3)/4,1]])
wp=np.diag([1j,1]);Jp=wp@J@wp.conj().T
close('p24 gamma',J[1,0]/math.sqrt(1.5),1j/(2*math.sqrt(2)))
close('p24 output max',np.trace(P(pi/6)@Jp),1.75);close('p24 min',np.trace(P(2*pi/3)@Jp),.75)
close('p24 degree',math.sqrt(1-4*np.linalg.det(J).real/2.5**2),.4)
# C joint conditions and difficult original questions
close('p25 amplitude-polarization factor',visibility(.25)*.5,.4)
close('p25 first zero OPD',c/(4e9),.0749481145)
close('p25 nominal revival',.4*math.exp(-pi*.01),.387628970522)
tm=(1-math.atan(.01)/pi)/2e9
close('p25 shifted peak ns',tm*1e9,.498408503618)
close('p25 derivative vanishes',-20e6-2e9*math.tan(pi*2e9*tm),0,atol=3e-5)
La=600*601;close('p26 synthetic nm',La,360600);close('p26 length nm',La*10/601,6000)
close('p26 coarse sigma nm',La*math.sqrt(2)*.001/(2*pi),81.163515902)
close('p26 fine sigma nm',600*.001/(2*pi),.095492965855)
ok('p26 three-sigma index condition',3*La*math.sqrt(2)*.001/(2*pi)<300)
th,ph,R=sp.symbols('th ph R',real=True)
nr=sp.Matrix([sp.cos(th)*sp.cos(ph),sp.cos(th)*sp.sin(ph),sp.sin(th)]);ki=sp.Matrix([0,0,-1]);ei=sp.Matrix([0,1,0])
kr=ki-2*ki.dot(nr)*nr;er=-ei+2*ei.dot(nr)*nr
zero('p27 reflected unit',kr.dot(kr)-1);zero('p27 electric transverse',kr.dot(er));zero('p27 electric unit',er.dot(er)-1)
zero('p27 polarization overlap',ei.dot(er)-(-1+2*sp.cos(th)**2*sp.sin(ph)**2))
rho=R*sp.cos(th)/sp.cos(2*th);opd=R*sp.sin(th)*(1/sp.cos(2*th)-1)
zero('p27 radial phase derivative',sp.diff(opd,th)-sp.sin(2*th)*sp.diff(rho,th))
close('p27 illustrated landing x',2*math.cos(pi/6)/math.cos(pi/3),3.46410161514)
close('p27 illustrated reflection point radius',math.hypot(1.73205080757,1),2)
for N in [1,2,3,5,8,2020]:
    kap=.017;T=np.array([[1,np.exp(1j*kap)],[np.exp(1j*kap),1]])/2
    A=np.ones(2)@np.linalg.matrix_power(T,N-1)@np.ones(2)/2
    close(f'p28 normalized transfer intensity N={N}',abs(A)**2,math.cos(kap/2)**(2*N-2))
K=1600;eps=math.acos(2**(-1/4038))/pi
ok('p28 visible orders',[m for m in range(1,10) if 380<=K/m<=780]==[3,4])
for m,lo,hi in [(3,532.286911467484,534.383877621109),(4,399.411098838404,400.590640305406)]:
    close(f'p28 lower band m{m}',K/(m+eps),lo);close(f'p28 upper band m{m}',K/(m-eps),hi)
    close(f'p28 half intensity m{m}',abs(math.cos(pi*eps))**4038,.5)
close('p28 period400 mm',400e-9*.05/.0004*1e3,.05)
close('p28 period533 mm',(1600/3)*1e-9*.05/.0004*1e3,1/15)
close('p28 shared maximum mm',4*.05,3/15)
f=.3/(2*(1.5-1));theta=pi/360;pitch=500e-9/theta;a=30;b=f*a/(a-f)
close('p29 lens focal',f,.3);close('p29 pitch um',pitch*1e6,57.2957795131)
close('p29 image distance',b,.30303030303)
ok('p29 lower bound excludes52',2*f*theta/52>.0001)
ok('p29 construction53',2*b*theta/53<=.0001)
close('p29 width mm',2*b*theta/53*1e3,.0997901230414)
mu=2*pi/(500e-9)*(.005*theta)*pitch/2
close('p29 phase depth',mu,pi/200)
nodes,weights=np.polynomial.legendre.leggauss(160)
# integrate both linear halves to avoid cusp quadrature error
coeff=0j
for left,right in [(-.5,0),(0,.5)]:
    x=(right-left)/2*nodes+(right+left)/2
    coeff+=sum(weights*np.exp(1j*mu*(1-2*np.abs(x)))*np.exp(-2j*pi*x))*(right-left)/2
close('p29 first-order efficiency',abs(coeff)**2,4*mu*mu/pi**4,rtol=4e-5)
for N,angle in [(1000,pi),(1200,pi/180),(256,2*pi)]:
    close(f'p30 beat cycles N{N}',2*N*angle/(2*pi),N*angle/pi)
# Independent statistical integrations and ray geometry checks
nodes,weights=np.polynomial.hermite.hermgauss(60)
for sig in [.1,.3,.6680472308,1.0,1.5]:
    measured=sum(weights*np.exp(1j*math.sqrt(2)*sig*nodes))/math.sqrt(pi)
    close(f'Gaussian phase average sigma={sig}',measured,math.exp(-sig*sig/2))
xg,wg=np.polynomial.legendre.leggauss(100)
for u in [0,.2,.5,.8,1.0,1.3]:
    num=sum(wg*np.exp(1j*pi*u*xg))/2
    close(f'uniform source Fourier u={u}',num,np.sinc(u))
for sign,Q,A in [
    (-1,[-2.0063974410,-.11987205118],[-.56537385046,.01130747701]),
    (1,[-1.99040383846,-.27980807677],[.70671731307,.01413434626])]:
    q=np.array(Q);a0=np.array(A);s=np.array([-2,.2]);p=np.array([7,.7])
    n=np.array([-sign*.02,1]);n=n/np.linalg.norm(n);incoming=a0-s;incoming/=np.linalg.norm(incoming)
    reflected=incoming-2*np.dot(incoming,n)*n;out=p-a0;out/=np.linalg.norm(out)
    arr(f'figure mirror law sign{sign}',reflected,out)
    close(f'figure mirror virtual collinearity sign{sign}',np.linalg.det(np.stack([a0-q,p-a0])),0,atol=2e-9)
close('figure biprism upper virtual collinear',(.7-.9)/2,(0-.7)/7)
close('figure Lloyd reflected slope',1/3.2,1.5/4.8)
close('figure Billet upper no kink',(.7-1.1)/3,(.1666666666667-.7)/4)
for y0,yl,yf in [(.6,1.1,.75),(-.6,-.1,.75),(1,.5,-.75),(.2,-.3,-.75)]:
    close(f'figure equal-inclination lens ray {y0}',(yf-yl)/3,(yl-y0)/2-yl/3)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=dict(status='passed',count=len(checks),checks=checks,
    source_tex_sha256={p.name:sha(p) for p in sorted((B/'chapters').glob('ch24*.tex'))},assets_sha256={})
(H/'physics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(len(checks),'independent algebra, matrix, numerical, spectral and ray checks passed.')
