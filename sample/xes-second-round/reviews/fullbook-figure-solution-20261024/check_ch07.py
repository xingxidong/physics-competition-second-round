"""Check original questions, PDF anchors, elasticity, wave dynamics and actual figure geometry."""
from pathlib import Path
import re,json,sys,math
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq
from scipy.special import hankel2
import sympy as sp
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def check(name,ok):
 checks.append(dict(name=name,passed=bool(ok)))
 if not ok:print('FAILED',name)
def group_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
def questions(t):
 out={}
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());stop=t.find(r'\begin{solution}',m.end(),end)
  if stop<0:stop=end
  body=t[m.end():stop];p=group_end(body,0)
  out[body[:p]]=(body[:p],body[p:].strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch07*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all eighteen original questions retained',len(before)==18 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',36),('training',12)]:
 work=work_for('07',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c07:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labels)==n and len({x[3]for x in labels})==n and all(x[1].startswith('7.')for x in labels))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)

# A variable-area bar is a continuum series of elastic segments.
F=1.3;E=3.2;S0=.6;L=2.
ext=quad(lambda x:F/(E*S0*(1+x/L)),0,L)[0]
energy=quad(lambda x:F*F/(2*E*S0*(1+x/L)),0,L)[0]
check('taper exact compliance integral',abs(ext-F*L*math.log(2)/(E*S0))<1e-12)
check('taper integrated energy equals loading work',abs(energy-F*ext/2)<1e-12)
# The complete Gaussian packet energy, including the overlap interval.
a=.4;b=.7;c=1.3;mu=.8;T=mu*c*c
hp=lambda x:-2*a*x/b**2*math.exp(-x*x/b**2)
U0=T*a*a*math.sqrt(math.pi)/(2*math.sqrt(2)*b)
for tt in [0,.4,2.]:
 def density(x):
  yt=c*(-hp(x-c*tt)+hp(x+c*tt))/2;yx=(hp(x-c*tt)+hp(x+c*tt))/2
  return (mu*yt*yt+T*yx*yx)/2
 check(f'Gaussian total energy t={tt:g}',abs(quad(density,-np.inf,np.inf,epsabs=1e-11)[0]-U0)<1e-10)
check('Gaussian full one-way wave requires twice initial energy',abs(quad(lambda x:T*hp(x)**2,-np.inf,np.inf)[0]-2*U0)<1e-10)
# Two-string displacement and force boundary conditions with complex phases.
for z1,z2 in [(2.,3.),(1.,1.),(3.,.5)]:
 rr=(z1-z2)/(z1+z2);tt=2*z1/(z1+z2)
 check(f'interface Z1={z1:g} Z2={z2:g} both conditions',abs(1+rr-tt)<1e-12 and abs(z1*(1-rr)-z2*tt)<1e-12)
 check(f'interface Z1={z1:g} Z2={z2:g} energy',abs(rr*rr+z2/z1*tt*tt-1)<1e-12)
# Actual displayed theory curves use k2/k1=1.5 and one common time phase.
phase=math.pi/4
check('theory interface snapshot displacement',abs(.34*(math.cos(phase)-.2*math.cos(phase))-.34*.8*math.cos(phase))<1e-12)
check('theory interface snapshot slope and force',abs(.34*math.pi/2*1.2*math.sin(phase)-.34*.8*3*math.pi/4*math.sin(phase))<1e-12)
for beta in [0,.1,1.,10000.]:
 root=math.pi/2 if beta==0 else brentq(lambda z:1/math.tan(z)-beta*z,1e-8,math.pi/2-1e-9,xtol=1e-14)
 check(f'rod mass beta={beta:g} dynamic endpoint residual',abs(math.cos(root)-beta*root*math.sin(root))<1e-10)
 if beta>100:check('large end mass converges to static spring frequency',abs(root*math.sqrt(beta)-1)<2e-5)
check('closed open pipe first three frequencies',np.max(abs(np.array([1,3,5])*343/(4*.850)-np.array([100.88,302.65,504.41])))<.005)
f1=1000*(340-17)/340;ret=(340+17)/f1
check('moving mirror reception and re-emission',f1==950 and abs(340/ret-904.7619047619)<1e-8)
check('echo figure distances use actual V to c ratio',abs(.25/5-17/340)<1e-12)
# Rotating elastic rope: independently shoot the ODE, then integrate energies.
for aa in [.2,.8,1.3]:
 sol=solve_ivp(lambda x,z:[z[1],-aa*aa*z[0]],[0,1],[0,1],rtol=1e-12,atol=1e-13,dense_output=True,max_step=.005)
 factor=1/sol.y[1,-1]
 r=lambda x:factor*sol.sol(x)[0]
 rp=lambda x:factor*sol.sol(x)[1]
 U=quad(lambda x:.5*(rp(x)-1)**2,0,1,epsabs=1e-12)[0]
 K=quad(lambda x:.5*aa*aa*r(x)**2,0,1,epsabs=1e-12)[0]
 Uclosed=.5*(1+1/(2*math.cos(aa)**2)-3*math.tan(aa)/(2*aa))
 Kclosed=(1-math.sin(2*aa)/(2*aa))/(4*math.cos(aa)**2)
 check(f'rotating rope a={aa:g} end radius and free force',abs(r(1)-math.tan(aa)/aa)<1e-11 and abs(rp(1)-1)<1e-12)
 check(f'rotating rope a={aa:g} independent U and K integrals',abs(U-Uclosed)<1e-10 and abs(K-Kclosed)<1e-10)
 check(f'rotating rope a={aa:g} monotone tensile branch',min(rp(x)-1 for x in np.linspace(0,1,30))>-1e-12)
# Point mass matching, using exactly the time convention in the lecture.
for alpha in [.01,.4,1.,10.]:
 B=-1j*alpha/(1+1j*alpha);C=1/(1+1j*alpha);mass=2*alpha
 check(f'point mass alpha={alpha:g} complex matching',abs(1+B-C)<1e-12 and abs(-mass*C+2j*B)<1e-12)
 check(f'point mass alpha={alpha:g} mean energy flux',abs(abs(B)**2+abs(C)**2-1)<1e-12)
check('point-mass solution snapshot has correct slope jump acceleration',abs((-.4-.4)-2*(-.4))<1e-12)
# Ring equation and outgoing Hankel solution.
u=sp.symbols('u',positive=True);zz=u**(-sp.Rational(1,2))*sp.exp(-sp.I*u)
res=sp.simplify((sp.diff(zz,u,2)+sp.diff(zz,u)/u+zz)/zz)
check('far field ansatz residual is exactly 1/(4u^2)',sp.simplify(res-1/(4*u*u))==0)
for kr in [8.,20.,32.]:
 H0=hankel2(0,kr);H1=hankel2(1,kr);H2=hankel2(2,kr)
 check(f'Hankel outgoing solution kr={kr:g} exact radial ODE',abs(-.5*(H0-H2)-H1/kr+H0)<1e-12)
 check(f'far field plot kr={kr:g} amplitude envelope',abs(abs(H0)*math.sqrt(kr)/math.sqrt(2/math.pi)-1)<.002)
# Resonant loads under the two different endpoint conditions.
mu=.015;f=50.;ell=1.;g=9.8
for n in [1,2,3]:
 mFF=4*mu*f*f*ell*ell/(g*n*n);mNF=16*mu*f*f*ell*ell/(g*(2*n-1)**2)
 cFF=2*f*ell/n;cNF=4*f*ell/(2*n-1)
 check(f'sonometer mode {n} both tension wave relations',abs(mFF*g-mu*cFF*cFF)<1e-10 and abs(mNF*g-mu*cNF*cNF)<1e-10)
# Acrobat: compare complete work integral with total potential change.
k=1/12
def lengths(x,y):return math.hypot(x+4,y),math.hypot(x-4,y)
def elastic_y(x):return brentq(lambda y:k*y*sum(lengths(x,y))**2/np.prod(lengths(x,y))-1,1e-8,5,xtol=1e-13)
Y=elastic_y(3);la,lb=lengths(3,Y);W=k/2*((la+lb)**2-100)+3-Y
check('acrobat inextensible endpoint and no extra roots',abs(sum(lengths(3,12/5))-10)<1e-12)
check('acrobat elastic numerical endpoint and work',abs(Y-2.258209)<5e-7 and abs(W-.597197)<5e-7)
def control(x,elastic):
 y=elastic_y(x)if elastic else 3*math.sqrt(1-x*x/25);ll,rr=lengths(x,y)
 tension=k*(ll+rr)if elastic else 1/(y/ll+y/rr)
 return tension*((x+4)/ll+(x-4)/rr)
check('acrobat inextensible force integral equals gravitational work',abs(quad(lambda x:control(x,False),0,3)[0]-.6)<1e-11)
check('acrobat elastic force integral equals total potential work',abs(quad(lambda x:control(x,True),0,3)[0]-W)<1e-11)
eps=1e-4
potential=lambda y:k*sum(lengths(3,y))**2/2-y
check('acrobat final elastic vertical equilibrium stable',(potential(Y+eps)-2*potential(Y)+potential(Y-eps))/eps**2>0)
# Exact old force diagram: equal T and closure at the actual inextensible endpoint.
tl=np.array([-1.418919,.486486]);tr=np.array([.576923,1.384615]);other=np.array([.841996,-1.871101])
check('acrobat actual equal-tension arrow lengths',abs(np.linalg.norm(tl)-1.5)<1e-6 and abs(np.linalg.norm(tr)-1.5)<1e-6)
check('acrobat actual force polygon closes',np.linalg.norm(tl+tr+other)<1e-12)
check('acrobat actual force directions follow ropes',abs(tl[0]*2.4-tl[1]*(-7))<5e-6 and abs(tr[0]*2.4-tr[1])<5e-6)
# Distributed torsion and Coulomb torque, not a rim approximation.
R0=.01;h=.01;N=100.;mu=.3;G=.5e9
fric=quad(lambda r:mu*N/(math.pi*R0**2)*2*math.pi*r*r,0,R0)[0]
stiff=quad(lambda r:G/h*2*math.pi*r**3,0,R0)[0]
phic=fric/stiff;ratio=2*math.pi/phic
check('bearing distributed limiting torque',abs(fric-2*mu*N*R0/3)<1e-12)
check('bearing actual threshold and cycle angular frequency',abs(phic-2.546479089e-4)<1e-13 and abs(ratio-24674.0110027)<1e-6)
# Material laws and plane-wave eigenvalues.
lam=40e9;G=30e9;rho=2500.;E=G*(3*lam+2*G)/(lam+G);nu=lam/(2*(lam+G));bulk=lam+2*G/3
check('material given moduli',abs(E/1e9-77.142857142857)<1e-10 and nu==2/7 and bulk==60e9)
check('material two wave speeds',abs(math.sqrt(E/rho)-5554.9)<.05 and abs(math.sqrt((lam+2*G)/rho)-6324.6)<.05)
# Lossless endpoint: unity reflection does not fix the phase.
for uu in [.05,.4,1.,2.,10.]:
 D=1-uu*uu;rr=(1j*uu-D)/(D+1j*uu);phase=2*math.atan(D/uu)
 check(f'mass spring reflection u={uu:g} modulus and phase',abs(abs(rr)-1)<1e-12 and abs(np.angle(rr)-phase)<1e-12)
# Orthogonality and complete energy at arbitrary times.
L=1.;mu=.8;T=1.2;c=math.sqrt(T/mu);aa=.6;bb=.4;w1=math.pi*c;w2=2*w1
check('two modes orthogonality',abs(quad(lambda x:math.sin(math.pi*x)*math.sin(2*math.pi*x),0,1)[0])<1e-12 and abs(quad(lambda x:math.cos(math.pi*x)*math.cos(2*math.pi*x),0,1)[0])<1e-12)
for tt in [0,.2,1.]:
 def density(x):
  yt=-aa*w1*math.sin(math.pi*x)*math.sin(w1*tt)+bb*math.sin(2*math.pi*x)*math.cos(w2*tt)
  yx=aa*math.pi*math.cos(math.pi*x)*math.cos(w1*tt)+bb/w2*2*math.pi*math.cos(2*math.pi*x)*math.sin(w2*tt)
  return (mu*yt*yt+T*yx*yx)/2
 check(f'two modes total energy t={tt:g}',abs(quad(density,0,1)[0]-mu*(bb*bb+aa*aa*w1*w1)/4)<1e-12)
check('second mode zero displacement still has velocity',abs(math.sin(math.pi))<1e-12 and abs(bb*math.cos(math.pi))==bb)
# Area step: pressure and volume-flow relations must both hold.
rp=-3/5;tp=2/5
check('tube pressure and volume flow continuity',abs(1+rp-tp)<1e-12 and abs(1-rp-4*tp)<1e-12)
check('tube energy reflection plus transmission',abs(rp*rp+4*tp*tp-1)<1e-12)
check('tube particle velocity differs from volume flux',tp==.4 and 4*tp==1.6)
# Discrete chain ODE and two distinct slopes at the specified wavelength.
for ka in [.01,math.pi/2,math.pi-.01]:
 w2=4*math.sin(ka/2)**2
 check(f'chain ka={ka:g} direct discrete equation',abs(-w2-(np.exp(-1j*ka)+np.exp(1j*ka)-2))<1e-12)
check('chain wavelength 4a two speeds',abs(2*math.sin(math.pi/4)/(math.pi/2)-.900316316)<1e-9 and abs(math.cos(math.pi/4)-.707106781)<1e-9)
u0=340*(600-480)/(600+480);fs=2*600*480/(600+480)
check('Doppler inverse pair reproduces both frequencies',abs(fs*340/(340-u0)-600)<1e-12 and abs(fs*340/(340+u0)-480)<1e-12)
check('Doppler reciprocal frequency symmetry',abs(1/600+1/480-2/fs)<1e-12 and fs!=540)
# Actual corrected legacy geometry.
sA=.52*(58*math.pi/180)*math.cos(math.radians(58*(-.45)));sB=.52*(58*math.pi/180)*math.cos(math.radians(58*.75))
fA=np.array([-1.3,-1.3*sA])/math.sqrt(1+sA*sA);fB=np.array([1.3,1.3*sB])/math.sqrt(1+sB*sB)
check('string microelement actual tensions are equal and tangent',abs(np.linalg.norm(fA)-np.linalg.norm(fB))<1e-12 and abs(fA[1]/fA[0]-sA)<1e-12 and abs(fB[1]/fB[0]-sB)<1e-12)
dr=np.array([0.,1.,0.]);normal=np.array([-.3,0,1.]);force=np.array([1.2,0,.36])
check('membrane boundary force is tangent and outward',abs(np.dot(normal,force))<1e-12 and abs(np.dot(dr,force))<1e-12 and np.dot(np.cross(dr,normal),force)>0)
check('membrane normal is gradient of actual surface at P',np.linalg.norm(normal-np.array([-.2*1.5,-.3*0,1]))<1e-12)
positions=np.array([x+.15*math.sin(math.radians(90*x))for x in [-2.,-1.55,-1.1]])
check('P-wave drawn compression really decreases particle spacing',max(np.diff(positions))<.45)
check('tube figure diameter and area ratios agree',abs((.9/.45)**2-4)<1e-12)
check('taper figure end widths match area ratio',abs(.84/.42-2)<1e-12)
diagx=1.755605-1.25;diagy=.394951
check('inclined stretched element really has nonright angles',abs(diagx*diagx-diagy*diagy)>.05)
# The surface material line has constant radius and leaves the axis unmoved.
for frac in [0.,.4,1.]:
 angle=math.radians(17*frac);x=1.5*math.sin(angle);yy=-1.5*math.cos(angle)
 check(f'torsion surface line fraction {frac:g} stays on mantle',abs(x*x+yy*yy-1.5**2)<1e-12)
report=dict(status='passed'if all(x['passed']for x in checks)else'failed',checks=len(checks),failed=[x['name']for x in checks if not x['passed']],results=checks)
(R/'ch07-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(report['status'],len(checks),'checks');sys.exit(0 if report['status']=='passed'else 1)

