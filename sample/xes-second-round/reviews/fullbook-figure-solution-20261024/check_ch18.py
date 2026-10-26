"""Independent electromechanical, graph, image, transient and source checks."""
from pathlib import Path
import json,re,sys,math,itertools
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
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
 t=re.sub(r'\\FullEighteenBindNextFigure\{[^}]+\}|\\label\{[^}]+\}','',t)
 t=re.sub(r'\\(?:ChEighteen|FullEighteen)[A-Za-z]+\b','',t)
 return re.sub(r'\s+','',t)
def qs(t):
 out={};ex=0
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=ge(body,0)
  if m[1]=='examplebox':ex+=1;k=f'ex:{ex:02}'
  else:k=re.search(r'\\label\{r2ch18:([^}]+)\}',body)[1]
  out[k]=(body[:p],clean(body[p:]))
 return out
before={};after={}
for name in ['ch18-examples.tex','ch18-practice.tex']:
 p=B/'chapters'/name;before.update(qs((R/'previous'/p.relative_to(W)).read_text()));after.update(qs(p.read_text()))
check('all original twenty-two questions',set(before)==set(after)and len(before)==22)
for k,v in before.items():check(k+' original wording and subquestions',v==after[k])
for mode,n in [('lecture',44),('training',14)]:
 w=work_for('18',mode);assert json.loads((w/'artifact.json').read_text())['status']!='building'
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c18:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' unique actual q/s anchors',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('18.')for x in labs))
 check(mode+' resolved references','undefined references'not in log and 'multiply defined'not in log)
pi=math.pi
for v in [.2,1,3]:
 close('rod mechanical and Joule power '+str(v),(2*1.5*v/3)*2*1.5*v,(2*1.5*v/3)**2*3)
t,eta,beta=s.symbols('t eta beta',positive=True)
Phi=pi*(1+eta*t)**2*s.exp(-beta*t)
check('expanding decaying field product derivative',s.simplify(-s.diff(Phi,t)-Phi*(beta-2*eta/(1+eta*t)))==0)
for et,be in [(1,1),(1,2),(1,3)]:
 tt=2/be-1/et
 check('changing loop zero allowed '+str(be),(tt>=0)==(be<=2*et))
 if tt>=0:close('changing loop zero value '+str(be),be-2*et/(1+et*tt),0)
for r in [.3,1,2]:close('solenoid circulation '+str(r),2*pi*r*(-min(r*r,1)/(2*r)),-pi*min(r*r,1))
close('open disk potential integral',quad(lambda u:.8*1.3*u,0,1.7)[0],.8*1.3*1.7**2/2)
for T in [.2,1,3]:
 cur=lambda u:1-math.exp(-u)
 Ws=quad(cur,0,T)[0];Q=quad(lambda u:cur(u)**2,0,T)[0];WB=.5*cur(T)**2
 close('RL source integral '+str(T),Ws,T-1+math.exp(-T))
 close('RL heat integral '+str(T),Q,T-2*(1-math.exp(-T))+.5*(1-math.exp(-2*T)))
 close('RL energy all times '+str(T),Ws,Q+WB)
 close('pulse heat after off '+str(T),quad(lambda u:cur(T)**2*math.exp(-2*u),0,np.inf)[0],WB)
 close('pulse total heat source '+str(T),Q+WB,Ws)
for z in [3,7]:
 M=lambda zz:pi*.2**2*.3**2/(2*zz**3)
 close('mutual motion derivative '+str(z),-(M(z+1e-5)-M(z-1e-5))/2e-5,3*pi*.2**2*.3**2/(2*z**4),1e-10)
for tau,U0,Ef in [(1,.2,1),(.4,2,.5)]:
 for t0 in [0,.3,2]:
  U=Ef+(U0-Ef)*math.exp(-t0/tau);Ud=-(U0-Ef)*math.exp(-t0/tau)/tau
  close('Thevenin capacitor equation '+str((tau,t0)),tau*Ud+U,Ef)
close('accelerated cylinder electric radial integral',quad(lambda r:.5*(r/2)**2*2*pi*r,0,1)[0],pi/16)
close('accelerated cylinder magnetic radial integral',quad(lambda r:.5*2*pi*r,0,1)[0],pi/2)
close('accelerated cylinder field energy ratio',(pi/16)/(pi/2),1/8)
chi,E,w,v=s.symbols('chi E w v',real=True)
LL=(E*E+chi*((E+w)**2+v))/2
red=s.simplify(LL.subs(E,-chi*w/(1+chi)))
check('polarization constraint elimination',s.simplify(red-(chi*v+chi*w*w/(1+chi))/2)==0)
close('disk area moment x squared',quad(lambda r:r**3,0,1)[0]*quad(lambda a:math.cos(a)**2,0,2*pi)[0]/pi,1/4)
for kap,bet,ang in [(1,0,.4),(1,10,.7),(2,0,.5),(2,3,.6),(5,100,.9),(1.01,.3,.2)]:
 A=bet*(kap-1)/kap;D=1.5+A*math.sin(ang)**2+bet*(kap-1)/4;acc=math.sin(ang)/D;fr=(.5+bet*(kap-1)/4)*acc;N=math.cos(ang)-A*acc*math.sin(ang)*math.cos(ang)
 close('rolling tangential momentum '+str((kap,bet)),(1+A*math.sin(ang)**2)*acc,math.sin(ang)-fr)
 close('rolling normal momentum '+str((kap,bet)),N-math.cos(ang),-A*acc*math.sin(ang)*math.cos(ang))
 close('rolling minimum friction '+str((kap,bet)),fr/N,math.tan(ang)*(2+bet*(kap-1))/(6+bet*(kap-1)))
 check('rolling positive normal '+str((kap,bet)),N>0)
 if kap==1 or bet==0:close('rolling ordinary disk '+str((kap,bet)),acc,2*math.sin(ang)/3)
# Cube: independently integrate actual rod velocities, then solve eight-node KCL.
coords={'A':(0,0,0),'B':(1,0,0),'C':(1,1,0),'D':(0,1,0),'E':(0,0,1),'F':(1,0,1),'G':(1,1,1),'H':(0,1,1)}
names=list(coords);base=np.array(list(coords.values()),float)-.5;nn=np.ones(3)/np.sqrt(3);parallel=np.outer(base@nn,nn);perp=base-parallel
edges=[(i,j)for i,j in itertools.combinations(range(8),2)if np.sum(abs(base[i]-base[j]))==1]
inc=np.zeros((8,12))
for e,(i,j)in enumerate(edges):inc[i,e]=1;inc[j,e]=-1
Lap=inc@inc.T
check('cube actual twelve edges',len(edges)==12)
def deform(theta):return np.sqrt(1.5)*math.sin(theta)*perp+np.sqrt(3)*math.cos(theta)*parallel
def deriv(theta):return np.sqrt(1.5)*math.cos(theta)*perp-np.sqrt(3)*math.sin(theta)*parallel
theta0=math.acos(1/math.sqrt(3))
for label,end in [('stretch',0),('compress',pi/2)]:
 rr0=deform(theta0);rr=deform(end);raw=[];eff=[]
 for ei,(i,j)in enumerate(edges):
  fun=lambda th:.5*np.cross(deform(th)[j]-deform(th)[i],deriv(th)[i]+deriv(th)[j])[2]
  raw.append(quad(fun,theta0,end)[0]);eff.append(-.5*(np.cross(rr[j]*0+rr[i],rr[j])[2]-np.cross(rr0[i],rr0[j])[2]))
  close('cube rod length '+label+str(ei),np.linalg.norm(rr[j]-rr[i]),1)
 raw=np.array(raw);eff=np.array(eff);V=np.zeros(8);V[1:]=np.linalg.solve(Lap[1:,1:],-(inc@raw)[1:]);Q=inc.T@V+raw
 check('cube integrated KCL '+label,np.max(abs(inc@Q))<1e-11)
 check('cube effective drives divergence free '+label,np.max(abs(inc@eff))<1e-11)
 for e in range(12):close('cube direct network vs endpoint '+label+str(e),Q[e],eff[e])
 def directed(a,b):
  i,j=names.index(a),names.index(b)
  if(i,j)in edges:return Q[edges.index((i,j))]
  return-Q[edges.index((j,i))]
 for a,b,target in [('A','E',0),('E','F',.25 if label=='stretch'else 0),('F','G',.25)]:close('cube requested charge '+label+a+b,directed(a,b),target)
# Every editable stage coordinate is compared with the actual affine projection.
stage=(B/'chapters/ch18-cube-stages.tex').read_text();blocks=stage.split(r'\begin{scope}')[1:]
ex=np.array([1,-1,0])/np.sqrt(2);ey=np.array([1,1,-2])/np.sqrt(6)
for bi,th in enumerate([theta0,0,pi/2]):
 rr=deform(th)
 for key,X,Y in re.findall(r'\\coordinate\(([A-H])\)at\((-?[\d.]+),(-?[\d.]+)\)',blocks[bi]):
  rv=rr[names.index(key)];expected=1.6*np.array([rv@ex+.6*(rv@ey),.9*(rv@nn)+.4*(rv@ey)])
  check('drawn cube stage '+str(bi)+key,np.max(abs(expected-[float(X),float(Y)]))<5.1e-8)
def dipfield(point,source,mz):
 dr=np.array(point)-np.array(source);rr=np.linalg.norm(dr);mv=np.array([0,0,mz]);return(3*np.dot(mv,dr)*dr/rr**5-mv/rr**3)/(4*pi)
aa=2.;zz=.9
for xx in [0,.4,1.3,3]:
 p=[xx,0,0];actual=dipfield(p,[0,0,zz],-1);images=dipfield(p,[0,0,-zz],1)+dipfield(p,[0,0,-aa],-1);initial=dipfield(p,[0,0,aa],-1)
 close('frozen plane normal boundary '+str(xx),(actual+images)[2],initial[2])
for zz in [.5,1,1.5]:
 delta=1e-5;field=lambda h:(dipfield([0,0,h],[0,0,-zz],1)+dipfield([0,0,h],[0,0,-aa],-1))[2]
 force=-(field(zz+delta)-field(zz-delta))/(2*delta);exact=3/(2*pi)*(1/(16*zz**4)-1/(zz+aa)**4)
 close('frozen fixed-image force derivative '+str(zz),force,exact,2e-9)
 fp=3/(2*pi)*(-1/(4*zz**5)+4/(zz+aa)**5);check('frozen stable vertical oscillation '+str(zz),force>0 and fp<0)
for r0 in [.4,1,1.5,2]:
 Er=-math.log(2)if r0<=1 else-math.log(2/r0)
 close('coax acceleration field profile '+str(r0),Er/(-math.log(2)),1 if r0<=1 else math.log(2/r0)/math.log(2))
for L1,L2,M in[(2,3,.4),(4,1,1.5),(1,1,-.5)]:
 matrix=np.array([[L1,M],[M,L2]]);sl=L1+L2-2*M;dl=L1*L2-M*M;frac=np.linalg.solve(matrix,[1.,1.]);Leq=1/sum(frac);frac*=Leq
 close('parallel inductance matrix '+str(M),Leq,dl/sl);check('parallel fractions '+str(M),np.allclose(frac,[(L2-M)/sl,(L1-M)/sl]))
 close('parallel magnetic energy '+str(M),.5*frac@matrix@frac,.5*Leq)
 check('parallel matrix positive '+str(M),np.min(np.linalg.eigvalsh(matrix))>0)
close('same direction coax current inner',((1.2)-(1.2))/(1.2+.8+1.2-2*1.2),0)
for n,m in[(1,2),(2,3),(1,4),(3,4),(4,5)]:
 M=(m*m-n*n)/(m*m+n*n);wp=1/math.sqrt(1+M);wm=1/math.sqrt(1-M);T=pi*n/wp
 q1=(math.cos(wp*T)+math.cos(wm*T))/2;q2=(math.cos(wp*T)-math.cos(wm*T))/2
 close('transfer vanished q1 '+str((n,m)),q1,0);close('transfer signed q2 '+str((n,m)),q2,(-1)**n)
 close('transfer current one '+str((n,m)),(-wp*math.sin(wp*T)-wm*math.sin(wm*T))/2,0)
 for tt in [.3,T/3,T]:
  qp=math.cos(wp*tt);qm=math.cos(wm*tt);qv=np.array([(qp+qm)/2,(qp-qm)/2]);ip=-wp*math.sin(wp*tt);im=-wm*math.sin(wm*tt);iv=np.array([(ip+im)/2,(ip-im)/2])
  close('LC full conserved energy '+str((n,m,tt)),.5*qv@qv+.5*iv@np.array([[1,M],[M,1]])@iv,.5)
for Rs in[(1,1,1),(.7,2,3)]:
 R1,R2,R3=Rs;U0=R2/(R1+R2);Rp=1/(1/R2+1/R3);Uinf=Rp/(R1+Rp);tau=1/(1/R1+1/R2+1/R3)
 for tt in[0,.4,3]:
  U=Uinf+(U0-Uinf)*math.exp(-tt/tau);Ic=-(U0-Uinf)/tau*math.exp(-tt/tau)
  close('RC instantaneous KCL '+str((Rs,tt)),(1-U)/R1,U/R2+U/R3+Ic)
for rv in[.6,2.,3.]:
 def ode(t,u):return[1-u[1],u[0]-rv*u[1]]
 grid=np.linspace(0,10,41);sol=solve_ivp(ode,(0,10),[0,0],t_eval=grid,rtol=2e-11,atol=1e-12)
 gamma=rv/2;vinf=rv
 if rv==2:vexact=vinf+(-vinf+(1-gamma*vinf)*grid)*np.exp(-gamma*grid)
 else:
  root=np.sqrt(gamma*gamma-1+0j);lp=-gamma+root;lm=-gamma-root;A=(1+lm*vinf)/(lp-lm);Bv=(-1-lp*vinf)/(lp-lm);vexact=np.real(vinf+A*np.exp(lp*grid)+Bv*np.exp(lm*grid))
 check('rod full transient vs direct ODE '+str(rv),np.max(abs(sol.y[0]-vexact))<1e-9)
 for j in[2,10,30]:
  vv,ii=sol.y[:,j];dv,di=ode(grid[j],[vv,ii]);close('rod energy balance '+str((rv,j)),vv,vv*dv+ii*di+rv*ii*ii)
for LL in[(1,2,.3),(1,1,1)]:
 L1,L2,M=LL;close('series same direction energy '+str(LL),np.array([1,1])@np.array([[L1,M],[M,L2]])@np.array([1,1]),L1+L2+2*M)
 close('series opposite energy '+str(LL),np.array([1,-1])@np.array([[L1,M],[M,L2]])@np.array([1,-1]),L1+L2-2*M)
report={'chapter':'18','total':len(checks),'passed':sum(x['passed']for x in checks),'checks':checks}
(R/'ch18-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('passed',report['passed'],'of',report['total'],'checks')
raise SystemExit(0 if report['passed']==report['total']else 1)
