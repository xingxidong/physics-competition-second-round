"""Independent boundary, ray-ODE, variational and guided-mode verification."""
from pathlib import Path
import sys,re,json,math
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def ck(n,v):
 checks.append(dict(name=n,passed=bool(v)))
 if not v:print('FAILED',n)
def eq(n,a,b,tol=1e-8):ck(n,abs(complex(a)-complex(b))<tol)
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
  for f in list(re.finditer(r'\\OCfigure\b',body))[::-1]:
   stop=f.end()
   for _ in range(3):stop=ge(body,stop)
   body=body[:f.start()]+body[stop:]
  body=re.sub(r'\\FullTwentyOneBindNextFigure\{[^}]+\}','',body)
  out.append(re.sub(r'\s+','',body))
 return out
for name,n in[('ch21-examples.tex',10),('ch21-practice.tex',24)]:
 p=B/'chapters'/name;a=qs((R/'previous'/p.relative_to(W)).read_text());b=qs(p.read_text())
 ck(name+' retained question count',len(a)==len(b)==n)
 for j,(u,v)in enumerate(zip(a,b),1):ck(name+' full question and subparts '+str(j),u==v)
for mode,n in[('lecture',68),('training',24)]:
 w=work_for('21',mode);ck(mode+' completed build',json.loads((w/'artifact.json').read_text())['status']!='building')
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c21:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 ck(mode+' real unique q/s figure anchors',len(labs)==n and len({v[3]for v in labs})==n and all(v[1].startswith('21.')for v in labs))
 ck(mode+' resolved references','undefined references'not in log and'multiply defined'not in log)
 ck(mode+' no source control characters',all(not any(ord(c)<32 and c not in'\n\t\r'for c in p.read_text())for p in(B/'chapters').glob('ch21*.tex')))
pi=math.pi
def fres(n1,n2,i):
 c=np.cos(i);st=n1/n2*np.sin(i);ct=np.sqrt(1-st*st+0j)
 rs=(n1*c-n2*ct)/(n1*c+n2*ct);rp=(n2*c-n1*ct)/(n2*c+n1*ct)
 ts=2*n1*c/(n1*c+n2*ct);tp=2*n1*c/(n2*c+n1*ct)
 return rs,rp,ts,tp,ct
for n1,n2 in[(1,1.5),(1.5,1),(1.2,1.8),(1.3,1.3),(4/3,1.5)]:
 for i in np.deg2rad([0,15,30,45,60,80]):
  rs,rp,ts,tp,ct=fres(n1,n2,i)
  eq('s electric boundary '+str((n1,n2,i)),1+rs,ts)
  eq('p magnetic boundary '+str((n1,n2,i)),n1*(1+rp),n2*tp)
  eq('s magnetic boundary '+str((n1,n2,i)),n1*np.cos(i)*(1-rs),n2*ct*ts)
  eq('p electric boundary '+str((n1,n2,i)),np.cos(i)*(1-rp),ct*tp)
  if abs(ct.imag)<1e-12:
   fac=n2*ct.real/(n1*np.cos(i))
   eq('s actual normal energy '+str((n1,n2,i)),abs(rs)**2+fac*abs(ts)**2,1)
   eq('p actual normal energy '+str((n1,n2,i)),abs(rp)**2+fac*abs(tp)**2,1)
  else:
   eq('TIR s unit modulus '+str(i),abs(rs),1);eq('TIR p unit modulus '+str(i),abs(rp),1)
eq('phase-plane norm',np.linalg.norm([1.2,1.6]),2)
eq('phase-wavefront orthogonality',np.dot([1.2,1.6],[4,-3]),0)
eq('wavelength in medium',600/2,300)
for lam,pos in[(380,9.579784),(750,9.875061)]:eq('visible color band logarithmic coordinate '+str(lam),np.log10(lam*1e-9)+16,pos,5e-7)
for y in[0,1,2,3.5]:eq('mechanics two plots same n '+str(y),(.6+.3*y)**2/2,abs(-(.6+.3*y)**2/2))
root=brentq(lambda x:x/np.hypot(x,3)-1.5*(5-x)/np.hypot(5-x,4),0,5)
eq('Fermat intersection',root,2.90580,5e-6)
eq('Fermat weighted path',np.hypot(root,3)+1.5*np.hypot(5-root,4),10.94914,5e-6)
for x in[-5,0,root,5,10]:ck('Fermat strictly convex '+str(x),9/(x*x+9)**1.5+24/((5-x)**2+16)**1.5>0)
rs,rp,ts,tp,ct=fres(1,1.5,pi/4)
eq('45-degree exact rp equals rs squared',rp,rs*rs)
eq('example natural reflectance',(abs(rs)**2+abs(rp)**2)/2,.0502399,5e-8)
eq('two layers water angle',np.arcsin(1.5*np.sin(pi/4)/(4/3))*180/pi,52.70204685,1e-6)
ck('second layer forbidden propagating ray',1.5*np.sin(pi/4)>1)
for A,n in[(pi/3,1.5),(40*pi/180,1.6)]:
 r=A/2;inc=np.arcsin(n*np.sin(r));delta=2*inc-A
 f=lambda a:np.arcsin(n*np.sin(a))+np.arcsin(n*np.sin(A-a))-A
 ck('prism minimum actual nearby rays '+str(A),f(r-.001)>delta and f(r+.001)>delta)
 eps=1e-6;dnum=(2*np.arcsin((n+eps)*np.sin(r))-2*np.arcsin((n-eps)*np.sin(r)))/(2*eps)
 eq('prism n derivative '+str(A),dnum,2*np.sin(r)/np.sqrt(1-n*n*np.sin(r)**2),1e-8)
# Direct arc-length integration checks the optical path, not the invariant formula.
for a,X in[(.2,2),(1,3),(3,.5)]:
 path=quad(lambda x:np.sqrt(1+a*a*x*x/4)*np.sqrt(1+(a*x/2)**2),0,X)[0]
 eq('parabolic optical path '+str((a,X)),path,X+a*a*X**3/12)
 for x in[0,.3,1]:eq('parabolic horizontal invariant '+str((a,x)),np.sqrt(1+a*a*x*x/4)/np.sqrt(1+(a*x/2)**2),1)
for b in[.05,.3,.7,.95]:
 p=np.sqrt(1-b*b);sol=solve_ivp(lambda x,y:[y[1],-y[0]/p**2],[0,2],[b,0],rtol=1e-11,atol=1e-12,dense_output=True)
 xf=pi*p/2;eq('focus from actual second-order ODE '+str(b),sol.sol(xf)[0],0,2e-10)
 for x in[.2,.8,1.3]:
  y,v=sol.sol(x);eq('focusing invariant '+str((b,x)),np.sqrt(1-y*y)/np.sqrt(1+v*v),p,2e-9)
# Differentiate the complex reflection coefficient itself to avoid atan branch errors.
for m in[.4,2/3,.8]:
 for i in[(np.arcsin(m)+pi/2)/2,1.4]:
  if i<=np.arcsin(m):continue
  rs,rp,*_=fres(1,m,i);eps=1e-6
  a=fres(1,m,i+eps);b=fres(1,m,i-eps)
  ds=-np.imag((a[0]-b[0])/(2*eps)/rs)/np.cos(i)
  dp=-np.imag((a[1]-b[1])/(2*eps)/rp)/np.cos(i)
  q=np.sqrt(np.sin(i)**2-m*m)
  eq('GH s direct complex derivative '+str((m,i)),ds,2*np.tan(i)/q,1e-7)
  eq('GH p direct complex derivative '+str((m,i)),dp,2*np.tan(i)/q*m*m/(np.sin(i)**2-m*m*np.cos(i)**2),1e-7)
ds=2*np.tan(pi/3)/(2*pi*1.5/633e-9*np.sqrt(11)/6)
eq('numerical GH s micrometers',ds*1e6,.420899,5e-7)
eq('numerical GH p micrometers',ds*16/23*1e6,.292799,5e-7)
for L in[.8*pi,pi,1.2*pi]:
 eps=.001
 path=quad(lambda x:np.sqrt(1-eps**2*np.sin(pi*x/L)**2)*np.sqrt(1+(eps*pi/L*np.cos(pi*x/L))**2),0,L,epsabs=1e-13)[0]
 if L==pi:eq('degenerate quartic direct optical integral',(path/L-1)/eps**4,-1/8,3e-4)
 else:ck('second variation sign from direct integral '+str(L),(path-L)*(pi*pi/L**2-1)>0)
for ecc in[0,.2,.6,.9]:
 p=1-ecc*ecc
 def rr(phi):return p/(1+ecc*np.cos(phi))
 def dr(phi):return p*ecc*np.sin(phi)/(1+ecc*np.cos(phi))**2
 path=quad(lambda phi:np.sqrt(2/rr(phi)-1)*np.hypot(rr(phi),dr(phi)),0,2*pi,epsabs=1e-11)[0]
 eq('Kepler full arc-length optical integral '+str(ecc),path,2*pi)
 ck('Kepler full domain '+str(ecc),0<1-ecc<=1+ecc<2)
phi=2*pi/3;rr=.64/(1+.6*np.cos(phi));eq('Kepler actual radial guide endpoint',rr,.9142857142857)
phi=4*pi/3;b=.004*180/pi;rr=.25*np.exp(b*phi)
tangent=rr*np.array([b*np.cos(phi)-np.sin(phi),b*np.sin(phi)+np.cos(phi)])
eq('log spiral tangent vs drawn angle',np.arctan2(tangent[1],tangent[0])%(2*pi),(phi+np.arctan(pi/.72))%(2*pi))
R0,h=6e6,1.7;xmax=R0*np.arccosh(1+h/R0)
eq('runway numerical range',xmax,4516.64,.005)
eq('runway exact height',R0*2*np.sinh(xmax/R0/2)**2,h,1e-8)
for p in[.2,.5,.8,.99]:
 distance=quad(lambda y:p/np.sqrt((1+y)**2-p*p),0,.1)[0]
 ck('runway horizontal launch maximum '+str(p),distance<np.arccosh(1.1))
eq('normal transmission rate',1.8/1.2*.8**2,.96)
eq('analyzer bright dark',.25/.04,6.25)
eq('evanescent decay wavevector',np.sqrt(2*np.sin(pi/3)**2-1),1/np.sqrt(2))
eq('turning ray max height',(1.2-.6*np.sqrt(3))/.3,4-2*np.sqrt(3))
eq('mirror intersection',-3+5*(2/3),1/3)
# Reciprocal-index circular ray: verify its true tangent and exit matching.
for ang in np.linspace(.01,np.arcsin(5/13),6):
 xx=13*(1-np.cos(ang));yy=13*np.sin(ang);n=1.2/(1-xx/13)
 eq('reciprocal ray y invariant '+str(ang),n*np.cos(ang),1.2)
eq('reciprocal exit angle',1.3*5/13,.5)
F=lambda p:p/np.sqrt(1-p*p)+p/np.sqrt(2.25-p*p)+2*p/np.sqrt(1.44-p*p)
p=brentq(lambda p:F(p)-4,0,.999999)
eq('two free interface invariant',p,.82392369,5e-9)
eq('two free interface first point',p/np.sqrt(1-p*p),1.45389552,5e-9)
eq('two free interface second point',p/np.sqrt(1-p*p)+p/np.sqrt(2.25-p*p),2.11121757,5e-9)
angles=[]
for n in[1.329,1.343]:
 ii=np.arcsin(np.sqrt((4-n*n)/3));r=np.arcsin(np.sin(ii)/n);D=pi+2*ii-4*r
 eq('rainbow stationary derivative '+str(n),2-4*np.cos(ii)/(n*np.cos(r)),0)
 angles.append((pi-D)*180/pi)
eq('rainbow red-violet angular width',angles[0]-angles[1],2.01749,5e-6)
Rf=.04;series=sum((1-Rf)**2*Rf**(2*j)for j in range(10))
eq('slab actual power series',series,12/13)
eq('slab reflected independent series',Rf+sum((1-Rf)**2*Rf**(2*j+1)for j in range(10)),1/13)
H=8.314462618*300/(.029*9.8);rho=H/((6.4e6-H)*.0003)
eq('circular atmosphere density ratio',rho,4.57748,5e-6)
rs,rp,*_=fres(1,1.5,pi/6);eq('window analyzer ratio',abs(rs/rp)**2,2.289,.0005)
rs,rp,*_=fres(np.sqrt(3),1,pi/4)
eq('conjugate ellipse s phase',np.angle(rs),-pi/3)
eq('conjugate ellipse p phase',np.angle(rp),-2*pi/3)
for a,bamp in[(1,.5),(.3,2),(2,1)]:
 inc=np.array([a,bamp*np.exp(1j*pi/6)]);out=np.array([rs,rp])*inc
 ck('conjugate ellipse arbitrary ratio '+str(a),np.allclose(out,np.exp(-1j*pi/3)*inc.conjugate()))
for beta in[.1,.3,.7,1.2]:
 cv=np.cos(beta);xv=cv*np.arccosh(1/cv);yv=1-cv
 f=lambda x:1-cv*np.cosh((x-xv)/cv)
 eq('returning ray initial height '+str(beta),f(0),0)
 eq('returning ray initial slope '+str(beta),np.sinh(xv/cv),np.tan(beta))
 eq('returning ray final height '+str(beta),f(2*xv),0)
 eq('returning ray turning height '+str(beta),f(xv),yv)
na,nf,nc=1.,1.5,1.48;theta=np.arcsin(1.5*np.sin(9*pi/180))
eq('fiber drawn input Snell',na*np.sin(theta),nf*np.sin(9*pi/180))
ck('fiber drawn strict TIR',nf*np.cos(9*pi/180)>nc)
eq('fiber NA',np.sqrt(nf*nf-nc*nc),.244131112314674,.000000001)
rs,rp,*_=fres(1,1.5,np.arctan(1.5));eq('Brewster p zero',rp,0)
eq('Brewster slab s transfer',(1-abs(rs)**2)/(1+abs(rs)**2),72/97)
eq('Brewster output polarization',(1-72/97)/(1+72/97),25/169)
# Luneburg direct path, velocity, domain, and common incident wavefront.
for bamp in[-.9,-.5,0,.5,.9]:
 x0=-np.sqrt(1-bamp*bamp)
 def ray(u):return np.array([x0*np.cos(u)+np.sin(u),bamp*np.cos(u)])
 def vel(u):return np.array([-x0*np.sin(u)+np.cos(u),-bamp*np.sin(u)])
 for u in[0,.3,.9,pi/2]:
  rr=ray(u);v=vel(u);ck('Luneburg ray remains in sphere '+str((bamp,u)),rr@rr<=1+1e-12)
  eq('Luneburg zero auxiliary energy '+str((bamp,u)),v@v+rr@rr,2)
 path=quad(lambda u:np.sqrt(2-ray(u)@ray(u))*np.linalg.norm(vel(u)),0,pi/2)[0]
 eq('Luneburg common wavefront actual path '+str(bamp),path+1+x0,1+pi/2)
# Fish-eye actual inner circular arcs, including radial limit.
for center in[.2,.7,1.5,4.]:
 radius=np.sqrt(1+center*center);delta=2*np.arcsin(1/radius)
 # Inner arc lies below the positive-y center; parameterize around its bottom.
 def point(v):return np.array([radius*np.sin(v),center-radius*np.cos(v)])
 path=quad(lambda v:radius/(1+point(v)@point(v)),-delta/2,delta/2,epsabs=1e-11)[0]
 eq('fish-eye circular-arc optical length '+str(center),path,pi/2)
eq('fish-eye radial actual optical length',quad(lambda x:1/(1+x*x),-1,1)[0],pi/2)
n1,n0,n2,d=1.5,1.45,1.,1.
A=np.sqrt(n1*n1-n0*n0);BB=np.sqrt(n0*n0-n2*n2)
te=2*pi*d*A/np.arctan(BB/A);tm=2*pi*d*A/np.arctan(n1*n1*BB/(n2*n2*A))
eq('TE vacuum cutoff',te,1.97772,5e-6);eq('TM vacuum cutoff',tm,1.71186,5e-6)
for polar,cut in[('TE',te),('TM',tm)]:
 def phase(N):
  a=np.sqrt(n1*n1-N*N);b0=np.sqrt(N*N-n0*n0);b2=np.sqrt(N*N-n2*n2)
  return (np.arctan(b0/a)+np.arctan(b2/a))/a if polar=='TE'else(np.arctan(n1*n1*b0/(n0*n0*a))+np.arctan(n1*n1*b2/(n2*n2*a)))/a
 vals=[phase(N)for N in np.linspace(n0+1e-8,n1-1e-8,25)]
 ck(polar+' strict monotonicity',np.all(np.diff(vals)>0))
 for lam in[.3*cut,.7*cut,.99*cut]:
  N=brentq(lambda N:phase(N)-2*pi*d/lam,n0+1e-12,n1-1e-12)
  ck(polar+' actual bound root '+str(lam),n0<N<n1)
 ck(polar+' no root above cutoff',2*pi*d/(1.01*cut)<vals[0])
# Common-coordinate polarization and direct field squared give the same fringe.
for t1,t2 in[(0,0),(.2,.3),(.5,.8),(1.,.1)]:
 k1=np.array([0,np.sin(t1),np.cos(t1)]);k2=np.array([0,-np.sin(t2),np.cos(t2)]);ex=np.array([1,0,0])
 ep1=np.cross(k1,ex);ep2=np.cross(k2,ex);e1=(ex+1j*ep1)/np.sqrt(2);e2=(ex-1j*ep2)/np.sqrt(2)
 M=np.sin((t1+t2)/2)**2
 eq('noncollinear overlap '+str((t1,t2)),np.dot(e1,e2.conjugate()),M)
 for phase in[0,.7,pi]:
  E=np.sqrt(2)*e1+np.sqrt(3)*e2*np.exp(1j*phase)
  eq('direct vector fringe '+str((t1,t2,phase)),np.vdot(E,E),5+2*np.sqrt(6)*M*np.cos(phase))
dest=R/'21';dest.mkdir(exist_ok=True)
(dest/'independent_checks.json').write_text(json.dumps(dict(passed=sum(x['passed']for x in checks),total=len(checks),checks=checks),ensure_ascii=False,indent=2)+'\n')
print('passed',sum(x['passed']for x in checks),'of',len(checks),'checks')
sys.exit(0 if all(x['passed']for x in checks)else 1)
