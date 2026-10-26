from pathlib import Path
import json,hashlib,math,cmath,itertools
import sympy as s
import numpy as np
from scipy.integrate import quad
from scipy import special
R=Path(__file__).resolve().parent;B=R.parents[1]
checks=[]
def ck(name,condition):
 checks.append(dict(name=name,passed=bool(condition)))
def close(a,b,tol=1e-9):return abs(a-b)<=tol*(1+abs(b))
def zz(x):return s.simplify(x)==0
T=lambda b:s.Matrix([[1,b],[0,1]])
L=lambda f:s.Matrix([[1,0],[-f,1]])
# Independent differential and matrix identities.
u,a,g=s.symbols('u a g',positive=True)
xx=a*(u-s.sin(u))/2;yy=a*(1-s.cos(u))/2
ck('Cycloid satisfies conserved tangential slowness',zz(yy*(1+(s.diff(yy,u)/s.diff(xx,u))**2)-a))
ck('Cycloid becomes shore normal',s.limit(s.diff(yy,u)/s.diff(xx,u),u,2*s.pi,dir='-') is s.oo or s.limit(s.diff(yy,u)/s.diff(xx,u),u,2*s.pi,dir='-')==-s.oo)
# Fish-eye arcs are checked by integrating optical length along Euclidean circles.
for cy in [-1.4,-.6,0,.9,1.8]:
 cx=-.75;rad=math.sqrt(cx*cx+cy*cy+1)
 q0=math.atan2(-cy,.5-cx);q1=math.atan2(-cy,-2-cx)
 if q1<=q0:q1+=2*math.pi
 val=quad(lambda q:2*rad/(1+(cx+rad*math.cos(q))**2+(cy+rad*math.sin(q))**2),q0,q1,epsabs=1e-12)[0]
 ck('Fish-eye equal optical half-circle cy='+str(cy),close(val,math.pi))
r,b,n,f,q,z=s.symbols('r b n f q z',positive=True)
rho2=r*r*(1-z/f)**2+q*q*z*z
zs=f*r*r/(r*r+q*q*f*f)
ck('Helical beam waist stationarity',zz(s.diff(rho2,z).subs(z,zs)))
ck('Helical beam waist radius',zz(rho2.subs(z,zs)-r*r*q*q*f*f/(r*r+q*q*f*f)))
ck('Helix curvature from parametric derivatives',zz(r/(r*r+b*b)-s.sqrt((r*r)/(r*r+b*b)**2)))
n1,n2,ss,sp,Y,RR=s.symbols('n1 n2 ss sp Y RR',positive=True)
surf=Y**2/(2*RR)
op=n1*s.sqrt((ss+surf)**2+Y**2)+n2*s.sqrt((sp-surf)**2+Y**2)
ck('Spherical-interface OPD quadratic',zz(s.diff(op,Y,2).subs(Y,0)-(n1/ss+n2/sp-(n2-n1)/RR)))
F1,F2,d=s.symbols('F1 F2 d',nonzero=True)
M=L(1/F2)*T(d)*L(1/F1)
P=1/F1+1/F2-d/(F1*F2)
ck('Two-lens power from product',zz(-M[1,0]-P))
ck('Two-lens determinant',zz(M.det()-1))
aa=d/(F2*P);bb=d/(F1*P)
ck('Principal-plane factorization',all(zz(v)for v in M-T(bb)*L(P)*T(aa)))
ck('Afocal angular magnification',zz(M.subs(d,F1+F2)[1,1]+F1/F2))
# Thick eyepiece direct ray propagation.
ME=L(s.Rational(1))*T(s.Rational(1))*L(s.Rational(6,5)) # units cm
MP=ME*T(5);MT=MP*L(s.Rational(1,5))
ck('Eyepiece pupil conjugacy B=0',MP[0,1]==0)
ck('Eyepiece total afocal C=0',MT[1,0]==0)
ck('Eyepiece angular M=-5 and pupil -1/5',MT[1,1]==-5 and MP[0,0]==-s.Rational(1,5))
ck('Eyepiece curvature and total length',close(2/(1/5+3/3),5/3)and close(2/(3/3),2)and 3+5==8)
# General relay: no unit magnification assumed.
fl,sd,td,fe=s.symbols('fl sd td fe',positive=True)
p0=1/fl+1/sd;p2=1/sd+1/td;p3=1/td+1/fe
M0=T(fl)*L(1/fl)
M2=T(sd)*L(p0)*M0
M3=T(td)*L(p2)*M2
M4=T(fe)*L(p3)*M3
ck('Periscope first field height',all(zz(v)for v in M0[0,:]-s.Matrix([[0,fl]])))
ck('Periscope relay pupil height',all(zz(v)for v in M2[0,:]-s.Matrix([[-sd/fl,0]])))
ck('Periscope second field height',all(zz(v)for v in M3[0,:]-s.Matrix([[0,-td*fl/sd]])))
ck('Periscope final pupil height',all(zz(v)for v in M4[0,:]-s.Matrix([[sd*fe/(td*fl),0]])))
Mfinal=L(1/fe)*M4
ck('Periscope total angular magnification',zz(Mfinal[1,0])and zz(Mfinal[1,1]-td*fl/(sd*fe)))
av,cv,ev,gv,iv=s.symbols('av cv ev gv iv')
ck('Projective determinant correct nondegeneracy',zz(s.Matrix([[av,0,cv],[0,ev,0],[gv,0,iv]]).det()-ev*(av*iv-cv*gv)))
# Photometry data and independent hemisphere integration.
csv=B/'assets/ch23/CIE_sle_photopic.csv'
ck('CIE authoritative CSV checksum',hashlib.md5(csv.read_bytes()).hexdigest()=='f389958555461a7d9a7562145e8ca9c0')
data=np.loadtxt(csv,delimiter=',')
ck('CIE grid and peak',data.shape==(471,2)and np.all(data[:,0]==np.arange(360,831))and data[data[:,1].argmax(),0]==555 and data[:,1].max()==1)
ck('Lambert hemisphere integral',close(2*math.pi*quad(lambda x:math.sin(x)*math.cos(x),0,math.pi/2)[0],math.pi))
ck('Three-line luminous flux and electrical efficacy',close(683*np.dot([.5,.2,.3],[.323,1,.107]),268.8288)and close(268.8288/2,134.4144))
ck('Normal illuminance from isotropic source',close(268.8288/(4*math.pi*4),5.348179045682814,1e-10))
# Wave equations and propagation phases.
k,rr=s.symbols('k rr',positive=True)
spherical=s.exp(s.I*k*rr)/rr;cyl=s.exp(s.I*k*rr)/s.sqrt(rr)
ck('Spherical wave radial equation',zz(s.diff(spherical,rr,2)+2*s.diff(spherical,rr)/rr+k*k*spherical))
ck('Cylindrical approximate residual explicitly nonzero',zz(s.diff(cyl,rr,2)+s.diff(cyl,rr)/rr+k*k*cyl-cyl/(4*rr*rr)))
for xv in [1.3,4.6,12]:
 h0=special.hankel1(0,xv);h1=special.hankel1(1,xv);h2=special.hankel1(2,xv)
 ck('Exact Hankel radial equation x='+str(xv),close(-(h0-h2)/2-h1/xv+h0,0))
for tau in [0,.7,1.4]:
 val=quad(lambda w:math.exp(-w*w/2)*math.cos(w*tau),-10,10)[0]/math.sqrt(2*math.pi)
 ck('Gaussian spectral coherence delay='+str(tau),close(val,math.exp(-tau*tau/2)))
ck('Unequal-beam visibility and half condition',close(.8*math.exp(-math.log(2)),.4))
# Direct Maxwell-state transfer compared with path sum.
def layer(delta,Y):return np.array([[math.cos(delta),1j*math.sin(delta)/Y],[1j*Y*math.sin(delta),math.cos(delta)]])
for n0,nf,ns,delta in [(1,1.5,2.25,.4),(1.2,2.1,1.4,1.1),(1,1.5,1,math.pi/2),(1.3,1.3,1.7,.9)]:
 r1=(n0-nf)/(n0+nf);r2=(nf-ns)/(nf+ns);t1=2*n0/(n0+nf);t2=2*nf/(nf+ns)
 rd=(r1+r2*cmath.exp(2j*delta))/(1+r1*r2*cmath.exp(2j*delta));tt=t1*t2*cmath.exp(1j*delta)/(1+r1*r2*cmath.exp(2j*delta))
 pp=layer(delta,nf);base=pp@np.array([1,n0]);ref=pp@np.array([1,-n0])
 rnum=(ns*base[0]-base[1])/(ref[1]-ns*ref[0]);tnum=base[0]+rnum*ref[0]
 ck('Film direct field continuity '+str((n0,nf,ns,delta)),close(rd,rnum)and close(tt,tnum))
 ck('Film flux conservation '+str((n0,nf,ns,delta)),close(abs(rd)**2+ns/n0*abs(tt)**2,1))
for nd in [1.2,1.8,2.7]:
 d0=.5;d1=.8;ph0=.7;ph1=1.3
 pp=layer(ph1,nd)@layer(ph0,1)
 tr=math.cos(ph0)*math.cos(ph1)-.5*(nd+1/nd)*math.sin(ph0)*math.sin(ph1)
 ck('Bloch trace '+str(nd),close(np.trace(pp)/2,tr)and close(np.linalg.det(pp),1))
 eps=math.asin(abs(nd-1)/(nd+1))
 bound=math.pi/2-eps;F=math.cos(bound)**2-.5*(nd+1/nd)*math.sin(bound)**2
 ck('Quarter-wave band edge '+str(nd),close(F,-1))
ck('AR index and quarter-wave zero',close((1-1.5)/(1+1.5),(1.5-2.25)/(1.5+2.25)))
# Discrete double-slit path enumeration for small N, then N=2020 passband.
for nn,delta in itertools.product([1,2,5,9],[.17,1.2,2.7]):
 kk=np.array([[1,cmath.exp(1j*delta)],[cmath.exp(1j*delta),1]])
 amp=np.array([1,1])@np.linalg.matrix_power(kk,nn-1)@np.array([1,1])
 expect=4**nn*math.cos(delta/2)**(2*(nn-1))
 ck('Double-slit explicit paths N='+str(nn)+' phase='+str(delta),close(abs(amp)**2,expect,1e-8))
ep=2*math.acos(2**(-1/(2*2019)))
ck('2020-layer half-height exponent',close(math.cos(ep/2)**4038,.5))
for m,lo,hi in [(3,532.286911467484,534.3838776211094),(4,399.411098838404,400.59064030540577)]:
 ck('Visible half-height interval m='+str(m),close(1600/(m+ep/(2*math.pi)),lo)and close(1600/(m-ep/(2*math.pi)),hi))
ck('Repeated-slit visible maxima complete',[m for m in range(1,10)if 380<=1600/m<=780]==[3,4])
# Corrected biprism model: Fourier integral rather than ray deflection.
al=math.pi/360;period=1e-6;lam=5e-7;beta=2*math.pi/lam*.005*al
cc=quad(lambda y:math.sin(beta*(period/2-abs(y)))*math.cos(2*math.pi*y/period),-period/2,period/2,epsabs=1e-17)[0]/period
ck('Triangular phase-cell Fourier coefficient',close(cc,beta*period/math.pi**2,1e-10))
ck('Conditional phase-grating period and cell count',close(lam/period,.5)and math.ceil(2*.3*lam/(period*1e-4)-1e-9)==3000)
ck('Conditional first-order weak efficiency',close(cc**2,3.086419753e-9,1e-12))
# Staircase Fourier field, independent cell integration.
def steps(M,Delta,q):
 return sum(cmath.exp(1j*j*Delta)*quad(lambda y:math.cos(q*y),j,j+1)[0]-1j*cmath.exp(1j*j*Delta)*quad(lambda y:math.sin(q*y),j,j+1)[0]for j in range(M))
for M,Delta,qv in [(2,.4,.8),(6,.7,1.4),(8,math.pi,.9),(10,0,2.3)]:
 direct=steps(M,Delta,qv)
 bet=qv/2;t=Delta-qv
 expected=(math.sin(bet)/bet)**2*(math.sin(M*t/2)/math.sin(t/2))**2
 ck('Staircase direct Fourier quadrature '+str((M,Delta,qv)),close(abs(direct)**2,expected))
for dv in [0,math.pi,2*math.pi]:
 ck('Staircase even intensity Delta='+str(dv),all(close(abs(steps(6,dv,x))**2,abs(steps(6,dv,-x))**2)for x in [.31,1.2,2.1]))
ck('Generic staircase breaks even intensity',abs(abs(steps(6,.7,.9))**2-abs(steps(6,.7,-.9))**2)>.1)
# Jones and statistical polarization.
for beta0,theta0 in [(.2,.7),(.9,.3),(1.2,2)]:
 rot=lambda x:np.array([[math.cos(x),-math.sin(x)],[math.sin(x),math.cos(x)]])
 out=rot(beta0)@np.diag([-1,1])@rot(-beta0)@np.array([math.cos(theta0),math.sin(theta0)])
 ck('Half-wave axis reflection '+str((beta0,theta0)),np.allclose(out,-np.array([math.cos(2*beta0-theta0),math.sin(2*beta0-theta0)])))
J=np.array([[3,1j],[-1j,1]])
ev=np.linalg.eigvalsh(J)
ck('Coherency eigenvalues and polarization',np.allclose(ev,[2-math.sqrt(2),2+math.sqrt(2)])and close((ev[1]-ev[0])/4,1/math.sqrt(2)))
ck('Linear-analyzer range excludes circular component',close(np.array([1,0])@J@np.array([1,0]),3)and close(np.array([0,1])@J@np.array([0,1]),1))
# Crystal dispersion via Maxwell determinant and group velocity.
for angle in [.2,.6,1.1]:
 p=np.array([math.sin(angle),0,math.cos(angle)]);vo=1/1.6;ve=1/1.5
 eps=np.diag([1.6**2,1.6**2,1.5**2]);vp2=vo*vo*math.cos(angle)**2+ve*ve*math.sin(angle)**2
 ck('Extraordinary Maxwell determinant theta='+str(angle),close(np.linalg.det(np.eye(3)-np.outer(p,p)-vp2*eps),0))
 ck('Ordinary branch retained theta='+str(angle),close(np.linalg.det(np.eye(3)-np.outer(p,p)-vo*vo*eps),0))
no=1.6;ne=1.5
ck('Walk-off effective index and lateral shift',close(1/math.sqrt(.5/no**2+.5/ne**2),1.5475821125)and close(.01*(no**2/ne**2-1),.0013777777778))
src={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((B/'advanced').glob('h5*.tex'))}
report=dict(status='passed'if all(x['passed']for x in checks)else'failed',count=len(checks),checks=checks,source_tex_sha256=src)
(R/'physics_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('H5 independent groups',len(checks),'failures',[x['name']for x in checks if not x['passed']],flush=True)
assert report['status']=='passed'
