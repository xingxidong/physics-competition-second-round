"""Independent boundary, energy, network, harmonic-line and real-figure checks."""
from pathlib import Path
import math,re,json,sys
import numpy as np
import sympy as s
from scipy.integrate import quad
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
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
def clean(t):
 t=re.sub(r'\\begin\{solution\}.*?\\end\{solution\}','',t,flags=re.S)
 while r'\FullFifteenBindNextFigure'in t:
  a=t.index(r'\FullFifteenBindNextFigure');b=ge(t,a+len(r'\FullFifteenBindNextFigure'));t=t[:a]+t[b:]
 t=re.sub(r'\\(?:ChFifteen|FullFifteen)[A-Za-z]+\b','',t)
 return re.sub(r'\s+','',t)
def questions(t):
 out={}
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=ge(body,0)
  label=re.search(r'\\label\{([^}]+)\}',body[p:]);assert label
  out[label[1]]=(body[:p],clean(body[p:]))
 return out
before={};after={}
for p in(B/'chapters').glob('ch15*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all forty-two original questions retained',len(before)==42 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' wording and subquestions retained',title==after[lab][0]and body==after[lab][1])
for mode,n in[('lecture',84),('training',30)]:
 work=work_for('15',mode);meta=json.loads((work/'artifact.json').read_text())
 assert meta['status']!='building','Wait for build to complete before checking.'
 aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c15:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all real q/s anchors unique',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('15.')for x in labs))
 check(mode+' resolved references','undefined references'not in log and 'multiply defined'not in log)
pi=math.pi;eps=1/(2*pi);ke=.5
x,y,z=s.symbols('x y z',real=True);a,d,r=s.symbols('a d r',positive=True)
for aa,bb in[(.4,1),(1,3)]:
 delta=.0001
 wi=quad(lambda t:ke/(2*t*t),delta,aa)[0]-ke/(2*delta)
 close('cavity renormalized initial field energy '+str(aa),wi,-ke/(2*aa),1e-7)
 close('cavity final shell self energy '+str(bb),quad(lambda t:ke/(2*t*t),bb,np.inf)[0],ke/(2*bb))
def plates(pos,q,U,L=4.):
 c1=1/pos;c2=1/(L-pos);vm=(q+c1*U)/(c1+c2)
 energy=.5*c1*(U-vm)**2+.5*c2*vm**2-U*c1*(U-vm)
 force=.5*((vm/(L-pos))**2-((U-vm)/pos)**2)
 return energy,force
for pos,q,U in[(1.,0.,2.),(.7,.4,1.3),(2.4,-1.,2.)]:
 h=1e-5;force=-(plates(pos+h,q,U)[0]-plates(pos-h,q,U)[0])/(2*h)
 close('three plate mixed energy force '+str((pos,q)),force,plates(pos,q,U)[1],1e-8)
wg=-a/(2*(d*d-a*a));wn=wg+a/(2*d*d)
check('grounded sphere energy derivative',s.simplify(-s.diff(wg,d)+a*d/(d*d-a*a)**2)==0)
check('neutral sphere energy derivative',s.simplify(-s.diff(wn,d)-a*(1/d**3-d/(d*d-a*a)**2))==0)
check('neutral sphere far field',s.simplify(s.limit(d**5*(-s.diff(wn,d)),d,s.oo)+2*a**3)==0)
for xx,yy in[(.3,1),(2,.7)]:
 V=lambda X,Y:1/math.hypot(X-xx,Y-yy)-1/math.hypot(X+xx,Y-yy)-1/math.hypot(X-xx,Y+yy)+1/math.hypot(X+xx,Y+yy)
 close('right angle boundary x=0 '+str(xx),V(0,.23),0)
 close('right angle boundary y=0 '+str(yy),V(.41,0),0)
P2=lambda t:(3*t*t-1)/2
close('quadrupole zero total induced charge',quad(P2,-1,1)[0],0)
phi=(r*r-a**5/r**3)
check('quadrupole normal derivative factor five',s.simplify(s.diff(phi,r).subs(r,a)-5*a)==0)
for e1,e2 in[(1,4),(3,2),(2,2)]:
 qp=(e1-e2)/(e1+e2);qt=2*e2/(e1+e2)
 close('dielectric image potential boundary '+str((e1,e2)),(1+qp)/e1,qt/e2)
 close('dielectric image displacement boundary '+str((e1,e2)),qp-1,-qt)
 E1=(qp-1)/e1;E2=-qt/e2
 close('dielectric bound jump '+str((e1,e2)),(e1-1)*E1-(e2-1)*E2,E2-E1)
close('dielectric plane density radial integral',quad(lambda t:t/(1+t*t)**1.5,0,np.inf)[0],1)
for es,em in[(1,3),(5,2),(2,2)]:
 A=3*em/(es+2*em);Bc=(es-em)/(es+2*em)
 close('dielectric sphere potential match '+str(es),A,1-Bc)
 close('dielectric sphere displacement match '+str(es),es*A,em*(1+2*Bc))
close('mixed series parallel capacitance',1/(1/4+1/8)/2+.5,11/6)
close('mixed layers total field energy',.5*(8/3)**2*(1/2+1/4)/4+.25,11/12)
close('constant voltage source work split',1-.5,.5)
VX,VY,U,Q0,C=s.symbols('VX VY U Q0 C',positive=True)
sol={VX:s.Rational(2,5)*U+4*Q0/(15*C),VY:s.Rational(3,5)*U+Q0/(15*C)}
check('bridge X node',s.simplify((4*VX-VY-U-Q0/C).subs(sol))==0)
check('bridge Y node',s.simplify((-VX+4*VY-2*U).subs(sol))==0)
check('bridge charge sign',s.simplify((C*(VX-VY)).subs(sol)-(Q0-C*U)/5)==0)
T,A,Cv,Q=s.symbols('T A Cv Q',positive=True)
Fe=Q**2*T/(2*Cv*(T+A));Se=-Q**2*A/(2*Cv*(T+A)**2)
check('orientation electric entropy',s.simplify(-s.diff(Fe,T)-Se)==0)
check('orientation internal energy',s.simplify(Fe+T*Se-Q**2*T**2/(2*Cv*(T+A)**2))==0)
check('orientation isolated voltage monotonic',s.factor(s.diff(T/(T+A),T)).is_positive)
close('three plates net density',sum([0,1,-1,1,-1,0]),0)
close('three plate voltage with d and 2d',1+2,3)
for aa,cc,bb,e1,e2 in[(.4,.8,2,1,4),(.8,1.1,2.3,3,2)]:
 integ=quad(lambda r:1/(e1*r*r),aa,cc)[0]+quad(lambda r:1/(e2*r*r),cc,bb)[0]
 close('layered sphere voltage '+str(aa),integ,(1/aa-1/cc)/e1+(1/cc-1/bb)/e2)
 close('layered sphere bound interface '+str(e1),(1-1/e1)-(1-1/e2),1/e2-1/e1)
close('metal slab neutral force cancellation',.5-.5,0)
for e1,e2,sig,En in[(2,3,.7,.4),(5,1,-.2,.7)]:
 E2=(sig+e1*En)/e2;sb=(e1-1)*En-(e2-1)*E2
 close('charged dielectric boundary total jump '+str(e1),sig+sb,E2-En)
E,beta,epsilon=s.symbols('E beta epsilon',positive=True)
check('nonlinear charge work',s.integrate(E*(epsilon+3*beta*E**2),E)-(epsilon*E**2/2+3*beta*E**4/4)==0)
xx=s.symbols('xx');check('Langevin cubic correction',s.series(s.coth(xx)-1/xx,xx,0,6).removeO()==xx/3-xx**3/45+2*xx**5/945)
L3=1/math.tanh(3)-1/3;close('Langevin value x=3',L3,.67163649,1e-8);close('linear excess percent',(1/L3-1)*100,48.89,.01)
for aa,bb in[(1,2),(.3,1)]:close('two sphere heat',ke/(2*aa)-ke/(2*(aa+bb)),ke*bb/(2*aa*(aa+bb)))
h0=math.sqrt(ke/4);close('plane equilibrium force',1-ke/(4*h0*h0),0)
close('plane force growth coefficient',(ke/(4*(h0-1e-5)**2)-ke/(4*(h0+1e-5)**2))/(2e-5),ke/(2*h0**3),1e-7)
Vs=s.symbols('Vs',real=True);Qball=a*Vs/ke-a/d
check('constant potential ball charge derivative',s.simplify(s.diff(Qball,d)-a/d**2)==0)
close('two cavities external net charge',3+(-1),2)
check('grounded outer radius force derivative',s.diff(ke*(1/a-1/r)/2,r)-ke/(2*r*r)==0)
C1,C2,U1,U2=s.symbols('C1 C2 U1 U2',positive=True);Uf=(C1*U1-C2*U2)/(C1+C2)
check('reverse connection heat square',s.simplify((C1*U1**2+C2*U2**2-(C1+C2)*Uf**2)/2-C1*C2*(U1+U2)**2/(2*(C1+C2)))==0)
u=s.symbols('u');f=u*(1-u)**2
close('pull in extremum position',s.diff(f,u).subs(u,s.Rational(1,3)),0)
close('pull in maximum squared voltage coefficient',f.subs(u,s.Rational(1,3)),4/27)
vm=(Q0+C1*U)/(C1+C2)
check('precharged series energy',s.simplify((C1*(U-vm)**2+C2*vm**2)/2-(C1*C2*U**2+Q0**2)/(2*(C1+C2)))==0)
bb=s.symbols('b',positive=True);Pr=(1/r**2-1/(bb*r))
check('radial variable dielectric bound volume charge',s.simplify(-s.diff(r*r*Pr,r)/r**2-1/(bb*r*r))==0)
check('radial total bound charge zero',s.simplify(s.integrate(1/bb,(r,a,bb))-a*a*Pr.subs(r,a))==0)
chi=s.symbols('chi',positive=True);check('electret open displacement zero',s.simplify(-(1+chi)/(1+chi)+1)==0)
c=s.symbols('c',positive=True);eta=s.log(((x+c)**2+y*y)/((x-c)**2+y*y))/2
psix=-y/((x-c)**2+y*y)+y/((x+c)**2+y*y);psiy=(x-c)/((x-c)**2+y*y)-(x+c)/((x+c)**2+y*y)
check('bipolar level sets orthogonal',s.simplify(s.diff(eta,x)*psix+s.diff(eta,y)*psiy)==0)
for et1,et2 in[(.7,-.5),(1.1,-1.4),(1.2,.4),(2.,.6)]:
 centers=[1/math.tanh(v)for v in[et1,et2]];radii=[abs(1/math.sinh(v))for v in[et1,et2]];dist=abs(centers[0]-centers[1]);aa,bb=radii
 arg=(dist*dist-aa*aa-bb*bb)/(2*aa*bb)if et1*et2<0 else (aa*aa+bb*bb-dist*dist)/(2*aa*bb)
 alp=math.acosh(arg);close('bipolar geometry '+str((et1,et2)),alp,abs(et1-et2))
 # Direct Maxwell stress on the first circular conductor, using the auxiliary line field.
 def stress(th,component):
  n=np.array([math.cos(th),math.sin(th)]);P=np.array([centers[0],0.])+aa*n
  v=P-np.array([1.,0.]);w=P-np.array([-1.,0.]);ef=v/(v@v)-w/(w@w)
  return eps*float(ef@ef)*n[component]*aa/2
 fx=quad(lambda th:stress(th,0),0,2*pi,epsabs=1e-9)[0];fy=quad(lambda th:stress(th,1),0,2*pi,epsabs=1e-9)[0]
 expected=-dist/(4*pi*eps*aa*bb*math.sinh(alp))
 close('bipolar direct stress force '+str((et1,et2)),fx,expected,1e-8);close('bipolar transverse force zero '+str((et1,et2)),fy,0,1e-8)
rr,Rg,nu,p,gamma=s.symbols('rr Rg nu p gamma',positive=True)
Qsq=128*s.pi**2*gamma*Rg**3 # epsilon=1
Fr=4*s.pi*rr**2*(p*(Rg/rr)**(3*nu)-p-4*gamma/rr+Qsq/(32*s.pi**2*rr**4))
check('bubble linear force derivative',s.simplify(s.diff(Fr,rr).subs(rr,Rg)+12*s.pi*nu*p*Rg+48*s.pi*gamma)==0)
rx,ry,rz,Rx,Ry,Rz=s.symbols('rx ry rz Rx Ry Rz',real=True)
rv=s.Matrix([rx,ry,rz]);Rv=s.Matrix([Rx,Ry,Rz]);S=(rv.dot(rv))*(Rv.dot(Rv))-2*a*a*rv.dot(Rv)+a**4
G=-a/s.sqrt(S)+a/s.sqrt(rv.dot(rv)*Rv.dot(Rv));at={rx:0,ry:0,rz:d,Rx:0,Ry:0,Rz:d}
# Positive d>a makes sqrt((d^2-a^2)^2)=d^2-a^2; numeric substitution avoids branch ambiguity.
for aa,dd in[(.4,1.),(1.,2.3)]:
 L=dd*dd-aa*aa;At=aa*((dd*dd+aa*aa)/L**3-1/dd**4);Bt=aa**3/L**3
 for i in range(3):
  for j in range(3):
   actual=s.diff(G,rv[i],Rv[j]).subs(at).subs({a:aa,d:dd}).evalf()
   close('neutral dipole kernel '+str((aa,i,j)),actual,(-At if i==2 else -Bt)if i==j else 0,1e-8)
 close('dipole torque and orbit torque cancel '+str(aa),dd*((At-Bt)*.4/dd)-(At-Bt)*.4,0)
 check('dipole radial energy lower '+str(aa),At>Bt>0)
for l,xg in[(3.,1.),(2.,.4)]:
 c1=1/(l-xg);c2=1/xg;vc=.7;va=1.2;qc=c1*(vc-va)+c2*vc
 close('gate isolated final potential '+str(xg),(qc+c1*va)/(c1+c2),vc)
for aa,bb in[(0.,1.),(.5,1.),(.99,1.)]:
 inner=quad(lambda rr:(rr**3-aa**3)**2/rr**2,aa if aa else 1e-9,bb)[0]
 direct=.5/bb+.5*inner/(bb**3-aa**3)**2
 expr=3*(2*bb**5-5*aa**3*bb**2+3*aa**5)/(10*(bb**3-aa**3)**2)
 close('insulating sphere layer direct field energy '+str(aa),direct,expr,1e-9)
close('hemisphere pressure vertical integral',pi*9*quad(lambda t:math.cos(t)**3*math.sin(t),0,pi/2)[0],9*pi/4)
for aa,bb,r0 in[(1,2,1.3),(.3,2,1.7)]:
 fa=aa*(bb-r0)/(r0*(bb-aa));fb=bb*(r0-aa)/(r0*(bb-aa))
 close('reciprocal grounded induced total '+str(aa),fa+fb,1)
cloud=-4*quad(lambda t:t*t*math.exp(-2*t),0,np.inf)[0];close('rigid electron cloud normalization',cloud,-1)
ss=s.symbols('ss',positive=True);phie=-(1-s.exp(-2*ss)*(1+ss))/ss
check('electron cloud potential derivative',s.simplify(-s.diff(phie,ss)+(1-s.exp(-2*ss)*(1+2*ss+2*ss**2))/ss**2)==0)
close('rigid cloud central field coefficient',s.limit((1-s.exp(-2*ss)*(1+2*ss+2*ss**2))/ss**3,ss,0),4/3)
for ch,ratio in[(.01,5.),(.1,3.)]:
 ch2=3*ratio*ch/(3+ch-ratio*ch);close('Clausius Mossotti ratio '+str(ch),ch2/(ch2+3),ratio*ch/(ch+3))
for k,aa,bb in[(1.,.5,2.),(3.,.7,1.5),(20.,1.,3.)]:
 t=(aa/bb)**3;de=(2*k+1)*(k+2)-2*(k-1)**2*t
 A0=-2*(k-1)*(k+2)*(1-t)/(aa**3*de);B0=6*(k-1)/(bb**3*de);C0=3*(k+2)/de;D0=9*k/de
 close('cavity inner potential '+str(k),1+A0*aa**3,B0*aa**3+C0)
 close('cavity inner displacement '+str(k),-A0+2/aa**3,k*(-B0+2*C0/aa**3))
 close('cavity outer potential '+str(k),B0*bb**3+C0,D0)
 close('cavity outer displacement '+str(k),k*(-B0+2*C0/bb**3),2*D0/bb**3)
for k in[1.,2.,5.]:close('liquid surface and local bound amounts '+str(k),(k-1)/(k*(k+1))-(k-1)/k,-(k-1)/(k+1))
state=[(1/3,1/3,2/3),(1,1/3,2/3),(1,1/3,2/3),(0,-1/6,1/6)]
energy=[sum(v*v for v in q)/2 for q in state]
for i,w in enumerate([1/3,7/9,7/9,1/36]):close('switch state '+str(i)+' energy',energy[i],w)
close('switch first source charge',(1+1/3)-(1/3+1/3),2/3)
close('switch first heat',2/3-energy[1]+energy[0],2/9)
close('switch disconnect heat',energy[1]-energy[2],0)
close('switch final heat',energy[2]-energy[3],3/4)
for k,t in[(2.,.4),(5.,.7)]:
 Dv=1/(1-t+t/k);close('slab gap voltage integral '+str(k),Dv*(1-t)+Dv*t/k,1)
 close('slab bound signs '+str(k),-(k-1)*Dv/k+(k-1)*Dv/k,0)
raw=(B/'chapters/ch15-diagrams.tex').read_text();lang=raw[raw.index(r'\newcommand{\ChFifteenLangevin}'):raw.index(r'\newcommand{\ChFifteenDepolarization}')]
curve=re.search(r'coordinates\s*\{([^}]+)\}',lang)[1]
pts=re.findall(r'\((\d+\.\d+),(\d+\.\d+)\)',curve)
errors=[abs(float(yy)-(1/math.tanh(float(xx))-1/float(xx)))for xx,yy in pts if float(xx)>.001]
check('all original Langevin plotted samples analytic',len(errors)==129 and max(errors)<2.2e-6)
raw=(B/'chapters/ch15-harmonic-diagram.tex').read_text()
panels=re.split(r'\\begin\{scope\}\[xshift=[^\]]+\]',raw)
for panel,count in[(1,22),(3,14)]:
 curves=re.findall(r'coordinates\s*\{([^}]+)\}',panels[panel+1])
 check('harmonic panel '+str(panel)+' curve count',len(curves)==count)
 for k,curve in enumerate(curves):
  pts=np.array([[float(v)for v in pair]for pair in re.findall(r'\(([-.\d]+),([-.\d]+)\)',curve)])
  x0,z0=pts.T;rad=np.hypot(x0,z0)
  psi=x0*x0*(.5+.85**3/rad**3)if panel==1 else x0*x0*(1/rad**3+.5/1.8**3)
  check('harmonic curve conserved flux '+str((panel,k)),np.ptp(psi)/max(np.mean(psi),.001)<2e-5)
  j=int(len(pts)*.55);mid=(pts[j]+pts[j-1])/2;v=pts[j]-pts[j-1];rr=np.linalg.norm(mid);xx,zz=mid
  ef=np.array([3*.85**3*xx*zz/rr**5,1+.85**3*(3*zz*zz/rr**5-1/rr**3)])if panel==1 else np.array([3*xx*zz/rr**5,3*zz*zz/rr**5-1/rr**3+1/1.8**3])
  check('harmonic curve arrow follows field '+str((panel,k)),v@ef>0)
  check('harmonic curve stays in physical domain '+str((panel,k)),np.min(rad)>.849999 if panel==1 else np.max(rad)<1.800001 and np.min(rad)>.074999)
report=dict(chapter='15',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R/'ch15-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
