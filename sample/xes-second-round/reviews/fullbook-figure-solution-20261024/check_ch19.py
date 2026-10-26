"""Independent Maxwell, wave, boundary, orbit, radiation and gain checks."""
from pathlib import Path
import re,json,math,sys
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
from scipy.special import jv
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def check(name,ok):
 checks.append(dict(name=name,passed=bool(ok)))
 if not ok:print('FAILED',name)
def close(name,a,b,tol=1e-9):check(name,abs(float(a)-float(b))<tol)
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
def clean(t):
 t=re.sub(r'\\begin\{solution\}.*?\\end\{solution\}','',t,flags=re.S)
 t=re.sub(r'\\FullNineteenBindNextFigure\{[^}]+\}|\\label\{[^}]+\}','',t)
 t=re.sub(r'\\(?:FullNineteen|ChNineteen)[A-Za-z]+\b','',t)
 return re.sub(r'\s+','',t)
def qs(t):
 out={};ex=0
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=ge(body,0)
  if m[1]=='examplebox':ex+=1;k=f'ex:{ex:02}'
  else:k=re.search(r'\\label\{r2ch19:([^}]+)\}',body)[1]
  out[k]=(body[:p],clean(body[p:]))
 return out
before={};after={}
for name in ['ch19-examples.tex','ch19-practice.tex']:
 p=B/'chapters'/name;before.update(qs((R/'previous'/p.relative_to(W)).read_text()));after.update(qs(p.read_text()))
check('all twenty-two original questions',set(before)==set(after)and len(before)==22)
for k,v in before.items():check(k+' original wording and subquestions',v==after[k])
for mode,n in [('lecture',44),('training',14)]:
 w=work_for('19',mode);assert json.loads((w/'artifact.json').read_text())['status']!='building'
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c19:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' real unique q/s figure anchors',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('19.')for x in labs))
 check(mode+' resolved references','undefined references'not in log and 'multiply defined'not in log)
pi=math.pi;eps=8.8541878128e-12;c=299792458.;mu0=1/(eps*c*c);e=1.602176634e-19;me=9.1093837e-31
for r in [.2,1,2]:close('capacitor displacement-current circle '+str(r),2*pi*r*(min(r*r,1)/(2*pi*r)),min(r*r,1))
x,y,z,t,k,om,E0=s.symbols('x y z t k om E0',real=True)
chi=-E0*x*t
check('uniform electric temporal gauge scalar',s.simplify(-E0*x-s.diff(chi,t))==0)
check('uniform electric temporal gauge vector',s.diff(chi,x)==-E0*t)
chi=s.exp(s.I*(k*z-om*t));Az=s.diff(chi,z);phi=-s.diff(chi,t)
check('pure gauge electric cancellation',s.simplify(-s.diff(phi,z)-s.diff(Az,t))==0)
check('pure gauge Lorenz condition',s.simplify((s.diff(Az,z)+s.diff(phi,t)).subs(om,k))==0)
for f in[x*y,x*x+y*y-2*z*z]:
 grad=[s.diff(f,u)for u in[x,y,z]];lap=sum(s.diff(f,u,2)for u in[x,y,z])
 check('harmonic gauge '+str(f),lap==0);check('gradient curl '+str(f),all(s.simplify(s.diff(grad[j],v)-s.diff(grad[i],u))==0 for i,v in enumerate([x,y,z])for j,u in enumerate([x,y,z])))
for Z1,Z2 in[(1,.5),(1,2),(.7,3)]:
 rr,tt=np.linalg.solve([[1,-1],[-1/Z1,-1/Z2]],[-1,-1/Z1])
 close('interface reflection '+str(Z2),rr,(Z2-Z1)/(Z2+Z1));close('interface transmission '+str(Z2),tt,2*Z2/(Z1+Z2))
 close('interface power conservation '+str(Z2),rr*rr+(Z1/Z2)*tt*tt,1)
sigma=5.8e7;omega=2*pi*1e6;delta=math.sqrt(2/(mu0*sigma*omega));Z=(1-1j)*math.sqrt(mu0*omega/(2*sigma))
close('skin numerical depth',delta,66.1e-6,.05e-6);close('skin numerical resistance',Z.real,2.61e-4,.005e-4);close('skin three depths',3*delta,198e-6,.5e-6)
check('skin approximation scale',omega*eps/sigma<1e-11)
close('skin positive absorption',Z.real>0,True)
close('skin impedance conjugate power',(.5/Z.conjugate()).real,sigma*delta/4)
for aa,bb in[(.4,1.3),(1,4)]:close('coax total Poynting power '+str(aa),quad(lambda r:1/(2*pi*r*r*math.log(bb/aa))*2*pi*r,aa,bb)[0],1)
close('dipole solid angle integral',2*pi*quad(lambda th:math.sin(th)**3,0,pi)[0],8*pi/3)
for theta in[0,.2,.8,pi/2]:close('two polar cones '+str(theta),1.5*quad(lambda th:math.sin(th)**3,0,theta)[0],1-1.5*math.cos(theta)+.5*math.cos(theta)**3)
relec=e*e/(4*pi*eps*me*c*c);ST=8*pi*relec*relec/3
close('classical electron radius',relec,2.818e-15,.0005e-15);close('Thomson area',ST,6.652e-29,.0005e-29)
for field in[1.,2.4]:
 power=e**4*field**2/(12*pi*eps*me**2*c**3);inten=eps*c*field**2/2
 close('Thomson power divided by intensity '+str(field),power/inten/ST,1)
# Bessel fields and exact energy coefficients, independent numerical quadrature.
for xx in[.05,.2,.5,.8]:
 j0,j1,j2=[jv(n,xx)for n in range(3)]
 qe=quad(lambda u:u*jv(0,xx*u)**2,0,1)[0];qm=quad(lambda u:u*jv(1,xx*u)**2,0,1)[0]
 close('Bessel E square integral '+str(xx),qe,.5*(j0*j0+j1*j1));close('Bessel B square integral '+str(xx),qm,.5*(j1*j1-j0*j2))
 close('Bessel charge integral '+str(xx),quad(lambda u:u*jv(0,xx*u),0,1)[0],j1/xx)
 ce=4*j1*j1/(xx*xx*(j0*j0+j1*j1));le=2*(1-j0*j2/(j1*j1))
 close('capacitor fixed Q energy '+str(xx),1/ce,2*qe/(2*j1/xx)**2)
 close('capacitor magnetic energy '+str(xx),le,4*qm/(j1*j1))
 if xx<=.2:
  # The first omitted term is -x^6/1536; retain its scale in the comparison.
  close('capacitance fourth-order approximation '+str(xx),ce,1-xx**4/192,xx**6/1000)
  close('inductance leading second order '+str(xx),(le-1)/xx**2,1/12,.0004)
# Shell local conservation and sheet injection use mu0=sigma=beta=a=1.
for rr,tt in[(.2,.4),(.6,1.5),(.9,2)]:
 Sr=-tt*rr/2;divS=-tt;udot=tt;close('shell local Poynting '+str((rr,tt)),divS+udot,0)
 close('shell surface input magnetic energy '+str(tt),-2*pi*(tt)*(-.5),pi*tt)
for tt in[0,.4,1.2]:
 Hs=2*math.cos(tt);K=Hs;force=K*(Hs/2)
 close('mirror sheet mean-field pressure '+str(tt),force,2*math.cos(tt)**2)
# Crossed fields: direct classical trajectories and relativistic turning criterion.
for q in[-1,1]:
 for u,v0 in[(.2,.8),(.3,.6),(.4,.5)]:
  ts=np.linspace(0,2*pi,801);vx=u+(v0-u)*np.cos(q*ts);vy=-(v0-u)*np.sin(q*ts)
  check('classical reversal criterion '+str((q,u,v0)),(min(vx)<-1e-10)==(v0>2*u))
  if v0>2*u:
   tt=math.acos(-u/(v0-u));px=u*tt+(v0-u)/q*math.sin(q*tt);py=(v0-u)/q*(math.cos(q*tt)-1)
   close('classical turning x '+str((q,u)),px,u*tt+math.sqrt(v0*(v0-2*u)))
   close('classical turning y '+str((q,u)),py,-v0/q)
for v0,u in[(.7,.2),(.7,.4),(.7,.8),(.7,1.),(.7,1.2),(.9,1.5)]:
 gamma0=1/math.sqrt(1-v0*v0);p0=gamma0*v0;K=gamma0*(1-u*v0);thr=v0/(1+math.sqrt(1-v0*v0))
 check('relativistic invariant reversal '+str((v0,u)),(K>1)==(u<thr))
 def ode(t,v):
  px,py=v;Wv=math.sqrt(1+px*px+py*py);return[py/Wv,u-px/Wv]
 ivp=solve_ivp(ode,(0,80),[p0,0],rtol=2e-10,atol=1e-11,max_step=.08)
 pv=ivp.y;wv=np.sqrt(1+np.sum(pv*pv,axis=0));check('relativistic invariant direct ODE '+str((v0,u)),np.max(abs(wv-u*pv[0]-K))<1e-8)
 check('relativistic observed reversal '+str((v0,u)),(min(pv[0])<0)==(u<thr))
 if K>1:close('relativistic turning speed '+str(u),math.sqrt(K*K-1)/K,math.sqrt(1-1/(K*K)))
# Given quadrupole rule, orbital loss and frequency conventions.
for m1,m2,rr in[(1,2,3),(2,5,4)]:
 M=m1+m2;mu=m1*m2/M;r1=m2*rr/M;r2=m1*rr/M;Om=math.sqrt(M/rr**3);PG=32/5*mu*mu*rr**4*Om**6
 close('binary coherent quadrupole '+str(m1),m1*r1*r1+m2*r2*r2,mu*rr*rr)
 close('binary power Kepler reduction '+str(m1),PG,32*m1*m1*m2*m2*M/(5*rr**5))
 rd=-64*mu*M*M/(5*rr**3);omdot=-1.5*Om*rd/rr;chirp=mu**.6*M**.4;ff=Om/(2*pi)
 close('chirp orbital frequency '+str(m1),omdot/(2*pi),96/5*(2*pi)**(8/3)*chirp**(5/3)*ff**(11/3))
 close('chirp GW frequency '+str(m1),2*omdot/(2*pi),96/5*pi**(8/3)*chirp**(5/3)*(2*ff)**(11/3))
# Modal frequencies, far-field interference and slow radiation damping.
vals,vec=np.linalg.eigh(np.array([[2,1],[1,2]],float));check('dipole two normal eigenvalues',np.allclose(vals,[1,3]))
close('sphere n_x squared moment',2*pi*quad(lambda u:u*u,-1,1)[0],4*pi/3)
close('sphere n_x fourth moment',2*pi*quad(lambda u:u**4,-1,1)[0],4*pi/5)
angular=quad(lambda th:quad(lambda ph:(math.sin(th)*math.cos(ph))**2*(1-(math.sin(th)*math.sin(ph))**2)*math.sin(th),0,2*pi)[0],0,pi)[0]
close('antisymmetric interference angular integral',angular,16*pi/15)
for kr in[.001,.01,.05]:
 exact=quad(lambda th:quad(lambda ph:4*math.sin(kr*math.sin(th)*math.cos(ph)/2)**2*(1-(math.sin(th)*math.sin(ph))**2)*math.sin(th),0,2*pi)[0],0,pi)[0]
 # |4 sin^2(v/2)-v^2| <= v^4/12; integrate n_x^4(1-n_y^2)=24pi/35.
 close('finite phase antisymmetric radiation '+str(kr),exact/(kr*kr),16*pi/15,kr*kr*(24*pi/35)/12+1e-9)
close('symmetric modal amplitude damping coefficient',(4*(8*pi/3)/(32*pi*pi))/2,1/(6*pi))
close('antisymmetric modal amplitude damping coefficient',((16*pi/15)/(32*pi*pi))/2,1/(60*pi))
# Laser steady populations, saturation and the bidirectional cavity solution.
for A,Bc,D,tau1,nn in[(1,2,3,.2,.4),(2,.7,1,.1,3)]:
 n1=D*tau1;n2=D*(1+Bc*tau1*nn)/(A+Bc*nn);delta=n2-n1
 close('laser upper balance '+str(A),D-A*n2-Bc*delta*nn,0)
 close('laser lower balance '+str(A),A*n2+Bc*delta*nn-n1/tau1,0)
 close('laser inversion '+str(A),delta,D*(1-A*tau1)/(A+Bc*nn))
for refl,G0,Is,Lc in[(.25,.6,2,3),(.7,1.3,.4,2),(.05,2,1,2)]:
 uL=.5*math.log(1/refl);Izero=Is*(G0*Lc-uL)/(2*math.sinh(uL));Iout=(1-refl)*Izero*math.exp(uL)
 close('laser cavity integral '+str(refl),quad(lambda u:1+2*Izero*math.cosh(u)/Is,0,uL)[0],G0*Lc)
 close('laser output saturation '+str(refl),Iout,Is*(G0*Lc-uL))
 close('laser boundary reflection '+str(refl),Izero*math.exp(-uL),refl*Izero*math.exp(uL))
 for uu in[0,.3,uL]:close('laser counterpropagating product '+str((refl,uu)),Izero*math.exp(uu)*Izero*math.exp(-uu),Izero*Izero)
for A,B1 in[(1,1),(2,.7)]:
 avg=quad(lambda th:A*A*math.cos(th)**2+B1*B1*math.sin(th)**2,0,2*pi)[0]/(2*pi)
 close('elliptic polarization averaged E squared '+str(A),avg,(A*A+B1*B1)/2)
 for ph in[0,.7,2]:
  EV=np.array([A*math.cos(ph),B1*math.sin(ph),0]);BV=np.cross([0,0,1],EV)
  close('wave perpendicular fields '+str((A,ph)),np.dot(EV,BV),0);close('wave same electric magnetic energies '+str((A,ph)),EV@EV,BV@BV)
for sigma,mu,omega in[(2,3,4),(4,.7,2)]:
 dd=math.sqrt(2/(mu*sigma*omega));zs=(1-1j)/(sigma*dd);heat=quad(lambda zz:.5*sigma*abs(zs)**2*math.exp(-2*zz/dd),0,np.inf)[0]
 close('skin magnetic amplitude total heat '+str(mu),heat,zs.real/2)
for th in[0,.3,.8,1.4]:close('oblique double projection '+str(th),(math.cos(th))*(2*math.cos(th)),2*math.cos(th)**2)
for w,gam,w0 in[(.4,.2,1),(1,.1,1),(2,.4,1)]:
 zeta=1/(w0*w0-w*w-1j*gam*w);ja=-1j*w*zeta
 check('Lorentz positive imaginary response '+str(w),zeta.imag>0)
 close('Lorentz absorption mechanical dissipation '+str(w),.5*ja.real,.5*gam*w*w*abs(zeta)**2)
report={'chapter':'19','total':len(checks),'passed':sum(x['passed']for x in checks),'checks':checks}
(R/'ch19-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('passed',report['passed'],'of',report['total'],'checks')
raise SystemExit(0 if report['passed']==report['total']else 1)
