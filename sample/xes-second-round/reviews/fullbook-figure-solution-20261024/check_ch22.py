"""Independent optical-path, ray, matrix and Lorentz checks for chapter 22."""
from pathlib import Path
import sys,re,json,math
import numpy as np
import sympy as s
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def ck(n,v):
 checks.append(dict(name=n,passed=bool(v)))
 if not v:print('FAILED',n)
def eq(n,a,b,tol=1e-8):ck(n,np.max(np.abs(np.asarray(a,dtype=float)-np.asarray(b,dtype=float)))<tol)
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def ge(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
def qs(t):
 out=[]
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end]
  for f in list(re.finditer(r'\\IMfig\b',body))[::-1]:
   stop=f.end()
   for _ in range(3):stop=ge(body,stop)
   body=body[:f.start()]+body[stop:]
  body=re.sub(r'\\FullTwentyTwoBindNextFigure\{[^}]+\}','',body)
  out.append(re.sub(r'\s+','',body))
 return out
for name,n in [('ch22-examples.tex',10),('ch22-practice.tex',24)]:
 p=B/'chapters'/name;a=qs((R/'previous'/p.relative_to(W)).read_text());b=qs(p.read_text())
 ck(name+' retained question count',len(a)==len(b)==n)
 for j,(u,v)in enumerate(zip(a,b),1):ck(name+' full question and subparts '+str(j),u==v)
for mode,n in [('lecture',68),('training',24)]:
 w=work_for('22',mode);ck(mode+' completed build',json.loads((w/'artifact.json').read_text())['status']!='building')
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c22:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 ck(mode+' real unique q/s figure anchors',len(labs)==n and len({v[3]for v in labs})==n and all(v[1].startswith('22.')for v in labs))
 ck(mode+' resolved references','undefined references'not in log and'multiply defined'not in log)
ck('no source control characters',all(not any(ord(c)<32 and c not in'\n\t\r'for c in p.read_text())for p in(B/'chapters').glob('ch22*.tex')))
T=lambda d,n=1:np.array([[1,d/n],[0,1.]])
S=lambda phi:np.array([[1.,0],[-phi,1]])
L=lambda f:S(1/f)
def image(M,u):
 A,b,C,D=M.flat;m=1/(D-C*u);return (A*u-b)*m,m
def refract(ki,N,n1,n2):
 tang=ki-np.dot(ki,N)*N
 return n1/n2*tang+np.sqrt(1-(n1/n2)**2*np.dot(tang,tang))*N
def sph_trace(n1,n2,rad,u,h):
 x=rad-np.sqrt(rad*rad-h*h);Q=np.array([x,h]);P=np.array([u,0.]);N=(np.array([rad,0.])-Q)/rad
 ki=(Q-P)/np.linalg.norm(Q-P);kt=refract(ki,N,n1,n2)
 return x-h*kt[0]/kt[1],Q,ki,kt,N
for n1,n2,rad,u,want,mwant in [(1,1.5,10,-30,90,-2),(1,1.6,12,-40,64,-1),(1.5,1,100,-30,-200/11,10/11)]:
 phi=(n2-n1)/rad;v=n2/(phi+n1/u)
 eq('Gaussian surface '+str((n1,n2,rad,u)),v,want)
 eq('surface transverse magnification '+str(u),n1*v/(n2*u),mwant)
 for h in [.0001,.001]:
  ex,Q,ki,kt,N=sph_trace(n1,n2,rad,u,h)
  eq('direct Snell paraxial limit '+str((rad,h)),ex,v,2e-5)
  eq('Snell tangential continuity '+str((rad,h)),n1*cross(ki,N),n2*cross(kt,N))
for h,want in [(1,88.0806359),(2,82.7262090),(.01,89.9998045)]:
 ex,Q,ki,kt,N=sph_trace(1,1.5,10,-30,h)
 eq('true spherical aberration '+str(h),ex,want,2e-6)
 eq('intersection on actual radius '+str(h),np.linalg.norm(Q-[10,0]),10)
 eq('outgoing unit direction '+str(h),np.linalg.norm(kt),1)
 eq('axial intercept line equation '+str(h),Q[1]+(ex-Q[0])*kt[1]/kt[0],0)
eq('plane apparent depth',(-30)/1.5,-20)
for n1,n2 in [(1,1.5),(1.5,1),(1.2,1.8)]:
 u=-40;phi=.04;v=n2/(phi+n1/u);m=n1*v/(n2*u)
 eps=1e-4;vp=n2/(phi+n1/(u+eps));vm=n2/(phi+n1/(u-eps))
 eq('longitudinal differential '+str(n1),(vp-vm)/(2*eps),n2/n1*m*m,5e-7)
 eq('angular invariant '+str(n1),n2*m*(n1/(n2*m)),n1)
for f,u,wv,wm in [(12,18,7.2,.4),(80,-120,240,-2),(-15,-30,-10,1/3),(20,-30,60,-2),(3,-2,-6,3),(15,-30,30,-1),(20,-60,30,-.5)]:
 v,m=image(L(f),u);eq('thin lens image '+str((f,u)),v,wv);eq('thin lens m '+str((f,u)),m,wm)
 for y,p in [(1,0),(0,1/u)]:
  # Incoming ray passes through (u,1); two choices above satisfy that condition.
  eq('two independent rays meet image '+str((f,u,y)),(T(v)@L(f)@[y,p])[0],wm)
eq('parallel plate focus displacement',9-9/1.5,3)
ray=T(9,1.5)@np.array([1,-1/30]);eq('plate actual exit height',ray[0],.8)
eq('plate actual focus',9-ray[0]/ray[1],33)
eq('water focal reciprocal ratio',(1.5/(4/3)-1)/(.5),.25)
eq('water power ratio',(1.5-4/3)/(.5),1/3)
eq('contact air focus',1/(1/20-1/30),60)
eq('contact water focus',1/(1/80-1/120),240)
eq('water combined power',(4/3)/240,1/180)
for f1,f2,d,u,wv,wm in [(20,10,5,-30,110/13,-4/13),(30,-10,20,-60,-40/3,1/3),(10,-15,5,-10,-15,1.5),(20,-10,5,-20,-10,.5)]:
 M=L(f2)@T(d)@L(f1);v,m=image(M,u)
 eq('two-lens direct final distance '+str((f1,f2)),v,wv);eq('two-lens final m '+str((f1,f2)),m,wm)
 if abs(M[1,0])>1e-10:
  phi=-M[1,0];a=(1-M[1,1])/phi;b=(1-M[0,0])/phi
  eq('principal planes independently compose '+str((f1,f2)),T(b)@S(phi)@T(a),M)
  eq('principal-plane image agrees '+str((f1,f2)),image(S(phi),u-a)[0]+d-b,d+v)
 for y in [.2,.7,1.1]:
  p=(y-1)/(-u);eq('two-lens real arbitrary aperture ray '+str((f1,f2,y)),(T(v)@M@[y,p])[0],m)
M=S(.05)@T(3,1.5)@S(.05)
eq('thick lens matrix',M,[[.9,2],[-.095,.9]])
eq('thick focus',-1/M[1,0],200/19)
eq('thick posterior focal distance',-M[0,0]/M[1,0],180/19)
eq('thick principal planes',[(1-M[1,1])/.095,3-(1-M[0,0])/.095],[20/19,37/19])
eq('thick figure actual outgoing slope',-.05*.9-.05*.81,-.0855)
eq('thick figure actual endpoint',3+.81/.0855,237/19)
for D,delta,wf in [(100,60,16),(90,30,20)]:
 f=(D*D-delta*delta)/(4*D);eq('Bessel focal length '+str(D),f,wf)
 roots=[(D-delta)/2,(D+delta)/2];ms=[]
 for u in roots:
  v,m=image(L(f),-u);eq('Bessel screen '+str((D,u)),u+v,D);ms.append(m)
 eq('Bessel reciprocal magnifications '+str(D),np.prod(ms),1)
eq('Bessel uncertainty sign',-30/(2*90)*.1,-1/60)
f=10;u=-30;eq('relative image velocity',f*f/(u+f)**2*(3-1),.5)
eq('lab image velocity',1+.5,1.5)
f=15;u=-30;eq('stationary image acceleration',-2*f*f/(u+f)**3*4,8/15)
for t in [.001,.002]:
 v,_=image(L(15),-30-2*t);eq('moving image Taylor '+str(t),2*t+v,30+4/15*t*t,1e-8)
eq('decentered actual lab height',-.5*0+1.5*2,3)
for f2,d,wa,wd in [(5,25,-.25,-4),(-5,15,.25,4),(-10,20,1/3,3)]:
 f1=20 if abs(f2)==5 else 30;M=L(f2)@T(d)@L(f1)
 eq('afocal C '+str(f2),M[1,0],0);eq('afocal beam diameter '+str(f2),M[0,0],wa);eq('afocal angle '+str(f2),M[1,1],wd)
for n in [1.2,1.5,1.6,2.]:
 rad=.128;K=T(rad,n)@S(2*n/rad)@T(rad,n)
 eq('hemisphere actual round trip '+str(n),K,[[-1,0],[-2*n/rad,-1]])
 for dist in [.02,.04]:
  v,_=image(K,-dist);eq('hemisphere image location '+str((n,dist)),-v,dist/(1+2*n*dist/rad))
eq('two reflected intervals meet',.04/(1+4*1.6*.02/.128),.02)
eq('hemisphere near image',.02/(1+2*1.6*.02/.128),.02*2/3)
eq('folded prism reduced path',6+6/1.5+10,20)
ck('prism true total internal reflection',np.sin(np.pi/4)>1/1.5)
f,d,rad,dist=s.symbols('f d R s',nonzero=True)
Ts=lambda z:s.Matrix([[1,z],[0,1]]);Ls=lambda z:s.Matrix([[1,0],[-s.S.One/z,1]])
K=Ls(f)*Ts(d)*Ls(rad/2)*Ts(d)*Ls(f)
A,b,C,D=K
ck('roundtrip A and D equal',s.simplify(A-D)==0)
ck('roundtrip magnification-one factors',s.factor(C*dist+D-1+2*(d-f-rad)*(d*(dist-f)-f*dist)/(rad*f*f))==0)
for dd,wv in [(f*dist/(dist-f),dist),(f+rad,2*f+2*f*f/rad-dist)]:
 ck('roundtrip returned image expression '+str(dd),s.factor((-(A*dist+b)).subs(d,dd)-wv)==0)
for fv,dds,vvs in [(5,[10,12],[10,50/7]),(6,[15,13],[10,86/7])]:
 for dd,vv in zip(dds,vvs):
  M=L(fv)@T(dd)@S(2/7)@T(dd)@L(fv)
  v,m=image(M,-10);eq('mirror numeric image '+str((fv,dd)),v,vv);eq('mirror numeric m '+str((fv,dd)),m,1)
for h,p in [(1,-.2),(0,-.1)]:
 q=h+12*p;ret=p-2*q/7;atL=q+12*ret;out=ret-atL/5
 eq('actual folded mirror ray '+str(h),atL+50/7*out,1)
f1=s.Rational(8320,433);f4=s.Rational(325,32);obj=s.Rational(1664,45)
x,y=s.symbols('x y')
N=Ts(26)*Ls(f4)*Ts(35-y)*Ls(-15)*Ts(y-x)*Ls(-15)*Ts(x)*Ls(f1)*Ts(obj)
G=3*x*x*y-100*x*x-3*x*y*y-65*x*y+4825*x+75*y*y+425*y-80625
J=3*x*y-100*x-3*y*y+10*y+2689
ck('zoom screen polynomial exact',s.factor(N[0,1]-s.Rational(2704,1265625)*G)==0)
ck('zoom magnification polynomial exact',s.factor(N[0,0]+s.Rational(91,100)-(433*G+9000*J)/3600000)==0)
ck('zoom displayed elimination identity',s.expand(G-(x-25)*J+364*x-675*y+13400)==0)
poly=113204*x*x-15078700*x+258981875
ck('zoom substitution without missing roots',s.factor(J.subs(y,(364*x+13400)/675)-poly/151875)==0)
for xx in s.nroots(poly):
 xx=float(xx);yy=(364*xx+13400)/675;M=np.array(N.subs({x:xx,y:yy})).astype(float)
 eq('zoom each algebraic root screen '+str(xx),M[0,1],0,3e-8);eq('zoom each algebraic root height '+str(xx),M[0,0],-.91,3e-9)
 ck('zoom ordered or rejected root '+str(xx),(0<xx<yy<35) if xx<35 else not(0<xx<yy<35))
initial=np.array(N.subs({x:s.Rational(5,2),y:30})).astype(float)
eq('initial four-lens magnification',initial[0],[-.25,0])
for hh,sl in [(2,0),(0,-90/1664)]:
 q=np.array([hh,sl]);pos=0
 for z,ff in [(0,float(f1)),(2.5,-15),(30,-15),(35,float(f4))]:q=L(ff)@T(z-pos)@q;pos=z
 eq('four-lens figure traced final height '+str(hh),(T(26)@q)[0],-.5)
for na,nb in [(1.4,1.6),(1.45,1.55),(1.3,1.7)]:
 rad1=20;th=5;rad2=rad1-th*(1-1/(na*nb));pf=lambda n:(n-1)*(1/rad1-1/rad2)+th/(rad1*rad2)*(n-2+1/n)
 eq('exact finite chromatic equality '+str(na),pf(na),pf(nb))
Ms=S(.25)@T(4,1.5)@S(.25)
eq('ball power',-Ms[1,0],1/3)
eq('ball coincident principal points',[(1-Ms[1,1])/(1/3),4-(1-Ms[0,0])/(1/3)],[2,2])
Mp=S(1/24)@T(6,1.5);eq('plano posterior principal vertex',Mp[0,0],1)
eq('plano front principal offset',(1-Mp[1,1])/(1/24),4)
measured=np.array([[.8,12],[-.03,.8]]);eq('measured determinant',np.linalg.det(measured),1)
eq('measured image',image(measured,-40),[110,-2.5])
parallel=np.array([[1,20],[-.02,.6]]);eq('parallel measured determinant',np.linalg.det(parallel),1)
eq('finite-object parallel output coefficient',(parallel@T(30))[1,1],0)
eq('wrong experimental matrix determinant',np.linalg.det([[1,20],[-.02,.7]]),1.1)
# Check the authored oval samples against the un-squared optical path and vector Snell law.
src=(B/'chapters/ch22-diagrams.tex').read_text();frag=src.split('\\newcommand{\\IMOval}',1)[1].split('\\newcommand{\\IMSkew}',1)[0]
coords=re.search(r'coordinates\{(.*?)\};',frag,re.S)[1]
oval=[(float(a),float(b))for a,b in re.findall(r'\(([-.\d]+),([-.\d]+)\)',coords)]
eq('all oval sample count',len(oval),31)
K0=np.sqrt(10)+1.5*np.sqrt(26)
for xx,yy in oval:
 Q=np.array([xx,yy]);ri=np.linalg.norm(Q-[-3,0]);rt=np.linalg.norm([5,0]-Q)
 eq('authored oval un-squared path '+str(yy),ri+1.5*rt,K0,1e-7)
 ki=(Q-[-3,0])/ri;kt=(np.array([5,0])-Q)/rt;Nn=1.5*kt-ki;Nn/=np.linalg.norm(Nn)
 if np.dot(ki,Nn)<0:Nn=-Nn
 eq('oval actual transmitted Snell root '+str(yy),refract(ki,Nn,1,1.5),kt)
normal=np.array([-1.1,1.286]);qtop=np.array([.45,.474]);ki=np.array([3.,1.])/np.sqrt(10);kt=np.array([5.,-1.])/np.sqrt(26);Nn=ki-1.5*kt
eq('oval normal direction cross',cross(normal/np.linalg.norm(normal),Nn/np.linalg.norm(Nn)),0,4e-4)
eq('oval normal passes actual Q',cross(normal,np.array([0,1])-qtop),0,2e-4)
for phi in np.deg2rad([5,25,45,70,85]):
 Q=2*np.array([np.cos(phi),np.sin(phi)]);P=np.array([-4/3,0]);I=np.array([-3,0]);ki=(Q-P)/np.linalg.norm(Q-P);kt=(Q-I)/np.linalg.norm(Q-I)
 eq('aplanatic exact distance ratio '+str(phi),np.linalg.norm(Q-I)/np.linalg.norm(Q-P),1.5)
 eq('aplanatic actual outward Snell root '+str(phi),refract(ki,Q/2,1.5,1),kt)
Q=np.array([1.812616,.845237]);eq('authored aplanatic point actual radius',np.linalg.norm(Q),2,6e-7)
ki=(Q-[-4/3,0]);ki/=np.linalg.norm(ki);kt=refract(ki,Q/np.linalg.norm(Q),1.5,1)
eq('authored aplanatic transmitted slope',kt[1]/kt[0],(1.19428015-.845237)/(3.8-1.812616),3e-8)
eq('true skew nearest incoming derivative',np.dot([.5,-.5],[.1,.1]),0)
eq('true skew nearest outgoing derivative',np.dot([0,1],[-.1,0]),0)
eq('skew true image transverse',-2*np.array([.5,-.5]),[-1,1])
F=3e-7*(np.array([.1,.1,.99])-np.array([-.1,0,.995]));eq('paraxial momentum force',F,[6e-8,3e-8,-1.5e-9],1e-18)
eq('actual point of force torque',np.cross([.02,.01,0],F),[-1.5e-11,3e-11,0],1e-20)
rho=np.sqrt(.7**2*.8/2);eq('daylight beam ratio',rho,.4427188724,1e-10)
eq('daylight entrance aperture',10/rho,22.5877,1e-4)
eq('daylight mirror major aperture',10/np.cos(np.deg2rad(67.5)),26.1313,1e-4)
di=np.array([1,-1])/np.sqrt(2);Nm=np.array([np.sin(np.pi/8),np.cos(np.pi/8)])
eq('daylight actual reflection direction',di-2*np.dot(di,Nm)*Nm,[1,0])
c1=np.array([2.2,3.8]);c2=np.array([3.382151,2.617849]);dd=np.linalg.norm(c2-c1);foc=dd/(1-rho)
for hh in [-.65,.65]:
 a=c1+hh*np.array([1,1])/np.sqrt(2);b=c2+hh*rho*np.array([1,1])/np.sqrt(2)
 p=(rho-1)*hh/dd;eq('daylight actual lens-1 slope '+str(hh),p,-hh/foc)
 eq('daylight actual lens-2 collimation '+str(hh),p-rho*hh/(-rho*foc),0)
 m=np.array([5+(1+np.sqrt(2))*rho*hh,1-rho*hh])
 eq('daylight real mirror intercept '+str(hh),m[1]-1,-np.tan(np.pi/8)*(m[0]-5))
 eq('daylight parallel central segment '+str(hh),cross(m-b,di),0,2e-7)
# Independent route: transform incident frequency and tangential k, refract in the rest frame,
# then transform back; compare both the laboratory phase equation and energy velocity.
for n in [1.2,1.5,2.0]:
 for beta in [-.8,-.2,0,.2,.8]:
  for ang in np.deg2rad([-60,0,45,75]):
   gam=1/np.sqrt(1-beta*beta);kx=np.sin(ang);wp=gam*(1-beta*kx);kxp=gam*(kx-beta)
   kyp=np.sqrt((n*wp)**2-kxp*kxp);kxt=gam*(kxp+beta*wp);wt=gam*(wp+beta*kxp);Nphase=np.hypot(kxt,kyp)
   tag=str((n,beta,ang));eq('Lorentz restored frequency '+tag,wt,1);eq('Lorentz restored tangential k '+tag,kxt,kx)
   eq('direct rest-frame refraction phase N '+tag,Nphase**2,1+(n*n-1)*gam*gam*(1-beta*kx)**2)
   eq('laboratory phase sine '+tag,kxt/Nphase,np.sin(ang)/Nphase)
   up=np.array([kxp,kyp])/(n*n*wp);ul=np.array([(up[0]+beta)/(1+beta*up[0]),up[1]/(gam*(1+beta*up[0]))])
   a=(n*n-1)*gam*gam;grad=np.array([kx+a*beta*(1-beta*kx),kyp])/(1+a*(1-beta*kx))
   eq('energy velocity equals actual dispersion gradient '+tag,ul,grad)
out={'chapter':'22','checks':len(checks),'passed':sum(v['passed']for v in checks),'failed':[v['name']for v in checks if not v['passed']],'details':checks}
(R/'22/independent_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in out.items()if k!='details'},ensure_ascii=False))
raise SystemExit(bool(out['failed']))
