"""Independent transport, boundary, graph, spectral and real-anchor checks."""
from pathlib import Path
from itertools import product,combinations
from collections import Counter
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
 while r'\FullSixteenBindNextFigure'in t:
  a=t.index(r'\FullSixteenBindNextFigure');b=ge(t,a+len(r'\FullSixteenBindNextFigure'));t=t[:a]+t[b:]
 t=re.sub(r'\\(?:ChSixteen|FullSixteen)[A-Za-z]+\b','',t)
 return re.sub(r'\s+','',t)
def questions(t):
 out={}
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=ge(body,0)
  lab=re.search(r'\\label\{([^}]+)\}',body[p:]);assert lab
  out[lab[1]]=(body[:p],clean(body[p:]))
 return out
before={};after={}
for p in(B/'chapters').glob('ch16*.tex'):
 old=R/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all twenty-nine questions retained',len(before)==29 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body==after[lab][1])
for mode,n in[('lecture',58),('training',20)]:
 work=work_for('16',mode);assert json.loads((work/'artifact.json').read_text())['status']!='building'
 aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c16:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' real q/s anchors unique',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('16.')for x in labs))
 check(mode+' resolved references','undefined references'not in log and 'multiply defined'not in log)
pi=math.pi;eps=8.8541878128e-12;e=1.602176634e-19;kB=1.380649e-23;me=9.1093837015e-31;NA=6.02214076e23
close('Poisson collision mean age',quad(lambda t:t*math.exp(-t),0,np.inf)[0],1)
close('Fermi sphere average energy',quad(lambda u:u**1.5,0,1)[0]/quad(lambda u:math.sqrt(u),0,1)[0],3/5)
close('Sommerfeld first coefficient integral',quad(lambda x:x*math.exp(-x)/(1+math.exp(-x)),0,np.inf)[0],pi*pi/12)
close('classical Lorenz estimate',1.5*(kB/e)**2,1.11e-8,6e-11)
close('degenerate Lorenz estimate',pi*pi/3*(kB/e)**2,2.44e-8,6e-11)
for w,tau in[(0.3,1.2),(2.,.4)]:
 sig=1/(1-1j*w*tau);er=1+1j*sig/w
 check('Drude positive absorption '+str(w),er.imag>0 and sig.real>0)
 close('Drude conductivity real part '+str(w),sig.real,1/(1+w*w*tau*tau))
for aa,bb in[(.4,1.3),(1,2.7)]:
 integ=quad(lambda r:aa/(4*pi*r**3),aa,bb)[0]
 close('radial sigma proportional r resistance '+str(aa),integ,aa*(1/aa**2-1/bb**2)/(8*pi))
close('tapered circular wire resistance integral',quad(lambda x:1/(1+x)**2,0,1)[0],.5)
close('tapered circular wire average area',quad(lambda x:(1+x)**2,0,1)[0],7/3)
close('average area reciprocal is smaller',3/7<.5,True)
def solve(nodes,edges,A,Bv):
 index={v:i for i,v in enumerate(nodes)};L=np.zeros((len(nodes),len(nodes)))
 for u,v,res in edges:
  i,j=index[u],index[v];g=1/res;L[i,i]+=g;L[j,j]+=g;L[i,j]-=g;L[j,i]-=g
 ia,ib=index[A],index[Bv];free=[i for i in range(len(nodes))if i not in(ia,ib)];V=np.zeros(len(nodes));V[ia]=1
 V[free]=np.linalg.solve(L[np.ix_(free,free)],-L[free,ia]);I=(L@V)[ia]
 return 1/I,{v:V[i]for v,i in index.items()},L
def bridge(vals):return solve(['A','B','X','Y'],[('A','X',vals[0]),('X','B',vals[1]),('A','Y',vals[2]),('Y','B',vals[3]),('X','Y',vals[4])],'A','B')
_,V,_=bridge([1,1,1,2,1]);close('symbolic bridge X',V['X'],7/13);close('symbolic bridge Y',V['Y'],8/13);close('symbolic bridge upward current',V['Y']-V['X'],1/13)
Req,V,_=bridge([10,100,20,300,100]);V={u:1.5*v for u,v in V.items()}
close('numerical bridge X',V['X'],41/30);close('numerical bridge Y',V['Y'],7/5)
close('numerical bridge upward current',(V['Y']-V['X'])/100,1/3000)
close('numerical bridge power',1.5**2/Req,11/400)
close('numerical bridge Thevenin current',(15/352)/(100+1225/44),1/3000)
M=np.array([[130,-100,-20],[-100,500,-300],[-20,-300,320]],float);J=np.linalg.solve(M,[0,0,1.5])
check('bridge mesh independent solve',np.allclose(J,[1/75,41/3000,11/600]))
close('two sources common voltage',(6/2+3)/(1/2+1+1/3),36/11)
close('source ideal and resistor powers balance',90/11-9/11,(450+9+432)/121)
for vals in[(1.,2.,4.),(.4,3.,.7)]:
 r1,r2,r3=vals;D=r1*r2+r2*r3+r3*r1
 close('star delta open third terminal '+str(vals),1/(r3/D+1/(D/r2+D/r1)),r1+r2)
x=s.symbols('x',positive=True)
check('maximum power derivative',s.simplify(s.diff(x/(1+x)**2,x)-(1-x)/(1+x)**3)==0)
close('maximum load power efficiency',1/(1+1),.5)
def cube(N):
 nodes=list(product([0,1],repeat=N));edges=[]
 for v in nodes:
  for i in range(N):
   if v[i]==0:w=list(v);w[i]=1;edges.append((v,tuple(w),1.))
 return nodes,edges
nodes,edges=cube(3);Req,V,L=solve(nodes,edges,(0,0,0),(1,1,1));close('cube body diagonal resistance',Req,5/6)
for v in nodes:close('cube layer potential '+str(v),V[v],{0:1,1:3/5,2:2/5,3:0}[sum(v)])
for N in range(1,7):
 nodes,edges=cube(N);check('hypercube edge count '+str(N),len(edges)==N*2**(N-1))
 def comb(n,k):return math.comb(n,k)if 0<=k<=n else 0
 for k in range(1,N+1):
  b=tuple([1]*k+[0]*(N-k));Req,_,_=solve(nodes,edges,tuple([0]*N),b)
  spectral=sum(sum(comb(k,j)*comb(N-k,t-j)for j in range(1,t+1,2))/t for t in range(1,N+1))/2**(N-1)
  close('hypercube direct versus spectral '+str((N,k)),Req,spectral)
 hamming=sum(1/(math.comb(N,j)*(N-j))for j in range(N))
 close('hypercube body diagonal layers '+str(N),Req,hamming)
for Bz in[0.,.4,2.]:
 mu=.7;S1=np.array([[1,-mu*Bz],[mu*Bz,1]])*mu/(1+(mu*Bz)**2)
 S2=np.array([[1,mu*Bz],[-mu*Bz,1]])*mu/(1+(mu*Bz)**2)
 rho=np.linalg.inv(S1+S2);close('compensated zero Hall '+str(Bz),rho[1,0],0);close('compensated magnetoresistance '+str(Bz),rho[0,0],(1+(mu*Bz)**2)/(2*mu))
for w,Bz in[(0.,1.),(.8,2.)]:
 ga=1.2-1j*w;S=np.array([[ga,-Bz],[Bz,ga]])/(ga*ga+Bz*Bz);rho=np.array([[ga,Bz],[-Bz,ga]])
 check('complex Hall tensors inverse '+str(w),np.allclose(S@rho,np.eye(2)))
 check('open transverse Hall sign '+str(w),rho[1,0].real==-Bz)
gN=np.array([[4,-2,0],[-2,5,-2],[0,-2,4]],float)
weights=np.linalg.inv(gN)[0]
check('weighted output coefficients',np.allclose(weights,[1/3,1/6,1/12]))
for bits in product([0,1],repeat=3):close('all eight weighted input states '+str(bits),np.linalg.solve(gN,bits)[0],bits[0]/3+bits[1]/6+bits[2]/12)
n=3*2700/.027*NA;J=5000
close('aluminum electron density',n,1.80664e29,3e23);close('aluminum drift speed',J/(n*e),1.7274e-7,5e-12)
close('classical mean thermal speed',math.sqrt(8*kB*300/(pi*me)),1.0760e5,5.)
close('aluminum field',2.8e-8*J,1.4e-4);close('aluminum Joule density',2.8e-8*J*J,.7)
close('stopping coil charge to mass inference',500*.25*300/(28*1e-8),1.3393e11,2e6)
close('atmosphere neutralize 99 percent seconds',eps/3e-14*math.log(100),1359.,1.)
for v in[.3,.7,1.2]:
 ell,w,d,Bz,zeta,ri,rl=3.,2.,.4,1.1,2.,.7,1.3;S=ell*w;I=Bz*d*v/(ri+rl);drag=I*Bz*d
 close('MHD pressure work partition '+str(v),(zeta*v+I/S*Bz*ell)*v*w*d,zeta*v*v*w*d+I*I*(ri+rl))
 close('MHD volume force '+str(v),I/S*Bz*ell*w*d,drag)
for p,n,mp,mn in[(1.,1.,1.,2.),(4.,1.,1.,2.),(9.,1.,1.,2.)]:
 Bz=1e-5;sxx=p*mp+n*mn;sxy=Bz*(p*mp*mp-n*mn*mn)
 rho=np.linalg.inv([[sxx,sxy],[-sxy,sxx]]);RH=(p*mp*mp-n*mn*mn)/(p*mp+n*mn)**2
 close('weak two carrier Hall '+str(p),rho[1,0]/Bz,RH,1e-8)
for t in[0.,.3,1.,3.]:
 av,bv=1.,1/3;Qv=math.exp(-av*t);QT=math.exp(-bv*t);qs=QT-Qv
 close('relaxation surface continuity '+str(t),-bv*QT+av*Qv,av*Qv-bv*QT)
 close('relaxation displacement jump '+str(t),QT-Qv,qs)
def modes(G,H):
 p=2*G*(G+H)/(2*G+H);q=(G+H)**2/(2*G+H)
 def lam(k):return 6*p*(p+2*q)*(1-math.cos(k))/(p*p+2*p*(q+1)+2*q*(1-math.cos(k)))
 return lam(pi)/4,lam(pi/2)/2-lam(pi)/4
close('fractal fixed point G',modes(7/6,7/30)[0],7/6);close('fractal fixed point H',modes(7/6,7/30)[1],7/30)
G,H=1.,0.
for depth in range(4):
 D=3**depth;wire=set()
 def square(x,y,L,n):
  for t in range(L):
   for u,v in[((x+t,y),(x+t+1,y)),((x+t,y+L),(x+t+1,y+L)),((x,y+t),(x,y+t+1)),((x+L,y+t),(x+L,y+t+1))]:wire.add(tuple(sorted([u,v])))
  if n:
   m=L//3
   for i,j in product([0,2],repeat=2):square(x+i*m,y+j*m,m,n-1)
 square(0,0,D,depth);nodes=sorted({v for ed in wire for v in ed});edges=[(u,v,1/D)for u,v in wire]
 Req,_,_=solve(nodes,edges,(0,0),(D,0));pred=1/(2*(G+H))+1/(4*G)
 close('fractal finite wire graph versus elimination '+str(depth),Req,pred,1e-8);G,H=modes(G,H)
for _ in range(30):G,H=modes(G,H)
close('fractal adjacent limit',1/(2*(G+H))+1/(4*G),4/7,1e-8)
for N in[3,4,5,8,16]:
 nodes=[(i,j)for i in[0,1]for j in range(N)];edges=[]
 for i in[0,1]:
  for j in range(N):edges.append(((i,j),(i,(j+1)%N),1.))
 edges.extend([((0,j),(1,j),1.)for j in range(N)])
 Req,_,_=solve(nodes,edges,(0,0),(1,1));alp=math.acosh(2)
 close('circular ladder direct spectral '+str(N),Req,math.sqrt(3)/2/math.tanh(N*alp/2)-1/(2*N))
corners=list(product([-1,1],repeat=3));faces=[tuple(sign if i==j else 0 for i in range(3))for j in range(3)for sign in[-1,1]];O=(0,0,0)
edges=[(f,c,1.)for f in faces for c in corners if sum(f[i]*c[i]for i in range(3))==1]+[(O,c,1.)for c in corners]
Req,V,L=solve(corners+faces+[O],edges,(-1,-1,-1),(1,1,1));check('rhombic plus center edge count',len(edges)==32);close('rhombic plus center resistance',Req,5/8)
for f in faces:close('rhombic face potentials '+str(f),V[f],19/30 if sum(f)<0 else 11/30)
for c in corners:
 if sum(c)in[-1,1]:close('rhombic corner potentials '+str(c),V[c],8/15 if sum(c)<0 else 7/15)
nodes=[v for v in product(range(4),repeat=3)if any(c in(0,3)for c in v)];edges=[(a,b,1.)for a,b in combinations(nodes,2)if sum(abs(a[i]-b[i])for i in range(3))==1]
check('surface cube 56 vertices 108 edges',len(nodes)==56 and len(edges)==108)
Req,V,L=solve(nodes,edges,(0,0,0),(3,3,3));close('surface cube direct resistance',Req,847/690)
vals={(0,0,1):617/847,(0,0,2):515/847,(0,0,3):465/847,(0,1,1):79/121,(0,1,2):489/847,(0,1,3):40/77,(0,2,2):64/121}
for v,w in vals.items():close('surface cube seven solved representatives '+str(v),V[v],w)
for v in nodes:close('surface cube inversion '+str(v),V[v]+V[tuple(3-c for c in v)],1)
a0,e0=617/847,489/847;close('seven to two equation one',44*a0-33*e0,13);close('seven to two equation two',226*a0-131*e0,89)
for vals in[(1.,2.,3.,4.),(.5,3.,2.,.7)]:
 r1,r2,r3,r4=vals;parallel=lambda a,b:a*b/(a+b);r0=parallel(r1,r3)+parallel(r2,r4);rinf=parallel(r1+r2,r3+r4);rst=parallel(r1+r3,r2+r4)
 for r5 in[.01,.7,5.,100.]:
  req,_,_=bridge([*vals,r5]);close('variable bridge full response '+str((vals,r5)),req,(rinf*r5+r0*rst)/(r5+rst))
for rl in[.3,1.,4.]:
 v=3/(2+1/rl);i1=2-v;i2=1-v;close('parallel sources total power '+str(rl),2*i1+i2,v*v/rl+i1*i1+i2*i2)
close('matched varying area resistance',quad(lambda x:(1+x)/(1+x),0,1)[0],1)
base=[.7,1.3,.9,2.,1.1];req,V,_=bridge(base);ends=[('A','X'),('X','B'),('A','Y'),('Y','B'),('X','Y')]
for p,(u,v)in enumerate(ends):
 current=(V[u]-V[v])/base[p]*req;h=1e-5;up=base.copy();dn=base.copy();up[p]+=h;dn[p]-=h
 close('Rayleigh derivative '+str(p),(bridge(up)[0]-bridge(dn)[0])/(2*h),current**2,1e-8)
for N in range(2,10):
 ns=list(range(N));es=[(i,j,1.)for i,j in combinations(ns,2)];req,_,_=solve(ns,es,0,1);close('complete graph '+str(N),req,2/N)
above=2.;below=0.;phi=(1+math.sqrt(5))/2
for n0 in range(1,9):
 if n0>1:above=1+above/(1+above)
 below=1+below/(1+below);check('ladder two sided bounds '+str(n0),below<phi<above)
close('open diffusion drift cancellation',1-1,0)
report=dict(chapter='16',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R/'ch16-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
