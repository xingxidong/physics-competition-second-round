"""Independent state, integral, geometry, original-question and real-anchor checks."""
from pathlib import Path
import re,json,sys,math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
R0=Path(__file__).resolve().parent;B=R0.parents[1];W=B.parents[1]
sys.path.insert(0,str(R0));from build_scope import work_for
checks=[]
def check(name,ok):
 checks.append(dict(name=name,passed=bool(ok)))
 if not ok:print('FAILED',name)
def close(name,a,b,tol=1e-9):check(name,abs(a-b)<tol)
def group_end(t,i):
 while t[i].isspace():i+=1
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else -1
  i+=1
 return i
def questions(t):
 out={}
 for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}',t):
  end=t.index('\\end{'+m[1]+'}',m.end());stop=t.find(r'\begin{solution}',m.end(),end)
  if stop<0:stop=end
  body=t[m.end():stop];p=group_end(body,0);out[body[:p]]=(body[:p],body[p:].strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch10*.tex'):
 old=R0/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all thirty original questions retained',len(before)==30 and set(before)==set(after))
for title,(_,body)in before.items():check(title+' original wording retained',body in after[title][1])
for mode,n in [('lecture',60),('training',20)]:
 work=work_for('10',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labels=re.findall(r'^\\newlabel\{(full:c10:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labels)==n and len({x[3]for x in labels})==n and all(x[1].startswith('10.')for x in labels))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
R=8.31446261815324;gamma=1.4
for gam,vb,vd in [(5/3,8,8),(7/5,2,32)]:
 close(f'Carnot gamma={gam} BC adiabatic',4*vb**(gam-1),64**(gam-1))
 close(f'Carnot gamma={gam} DA adiabatic',vd**(gam-1),4)
 close(f'Carnot gamma={gam} isothermal entropy closure',math.log(vb)+math.log(vd/64),0)
close('Carnot two gases work ratio',math.log(2)/math.log(8),1/3)
T1=300;T2=300*16**.4;T3=2*T2;T4=T3/8**.4
QH=3.5*R*(T3-T2);QL=2.5*R*(T4-T1)
close('Diesel fourth temperature',T4,300*2**1.4)
close('Diesel integrated energy and boundary work',quad(lambda v:R*T1*16**.4*v**(-1.4),16,1)[0]+R*T2+quad(lambda v:R*T3*2**.4*v**(-1.4),2,16)[0],QH-QL,1e-8)
close('Diesel numerical efficiency',1-QL/QH,.6138,.0001)
close('Diesel diagram final point',16**.4*math.exp(-.4*(math.log(16)-math.log(2))),2**.4)
x=brentq(lambda x:-300+1200/x**2,1,4)
close('Brayton independent stationary ratio',x**3.5,2**3.5)
close('Brayton maximum work',3.5*R*(1500-300*x-1200/x),1050*R)
check('Brayton interior maximum exceeds both zero endpoints',1<x<4 and -2400/x**3<0)
for c1,c2,t1,t2,target in [(1000,2000,600,300,377.976315),(400,600,500,300,368.01096)]:
 tr=brentq(lambda t:c1*math.log(t/t1)+c2*math.log(t/t2),t2,t1)
 td=(c1*t1+c2*t2)/(c1+c2)
 close(f'finite bodies {c1}/{c2} reversible temperature',tr,target,.00002)
 check(f'finite bodies {c1}/{c2} work and direct entropy signs',tr<td and c1*math.log(td/t1)+c2*math.log(td/t2)>0)
close('available work integrated variable efficiency',quad(lambda t:1000*(1-300/t),300,600)[0],1000*(300-300*math.log(2)),1e-8)
mix=R*math.log(3)+2*R*math.log(1.5)
close('mixing independent work integrals',quad(lambda v:R*300/v,1,3)[0]+quad(lambda v:2*R*300/v,2,3)[0],300*mix,1e-9)
check('semipermeable membrane left passes A right passes B',r'透过 $A$\\阻挡 $B$'in(B/'chapters/ch10-diagrams.tex').read_text()and r'透过 $B$\\阻挡 $A$'in(B/'chapters/ch10-diagrams.tex').read_text())
a=.36;b=4.3e-5;cv=1.5*R;ti=300;v1=.01;v2=.02;tf=ti+a/cv*(1/v2-1/v1)
close('vdW independent energy closure',cv*(tf-ti)-a*(1/v2-1/v1),0)
close('vdW entropy from two reversible integrations',quad(lambda t:cv/t,ti,tf)[0]+quad(lambda v:R/(v-b),v1,v2)[0],5.7209,.0001)
area=2*.1*.02;win=.03*area;heat=-300*(-1e-4)*area
close('film force and two-face area work',2*.03*.1*.02,win)
close('film surface internal energy from heat plus work',area*(.03-300*(-1e-4)),heat+win)
check('reaction one-to-one minimum',abs(math.log(2*(1/3)/(2/3)))<1e-12 and 1/(1/3)+1/(2/3)>0)
istar=brentq(lambda i:15-2*i,0,15);qc=15*istar-istar**2-10;power=istar*(1+2*istar);qh=qc+power
close('cooler maximum current',istar,7.5)
close('cooler maximum heat',qc,46.25)
close('cooler entropy production',qh/320-qc/300,.3653645833333333)
for u in [0,.3,1,1.8,2.1]:close(f'cooler actual diagram u={u}',-.5+2.8125*(2*u)-.703125*(2*u)**2,.05*(-10+112.5*u-56.25*u*u))
close('impossible cycle entropy',-1000/500+500/300,-1/3)
close('practice Carnot volume ratio',2**3.5/(2**2.5),2)
rp=8;vr=rp**(1/gamma);eta=1-gamma*(vr-1)/(rp-1)
close('Lenoir numerical efficiency',eta,.31673,.00001)
close('Lenoir drawn adiabatic endpoint',4/4.416358**1.4,.5,1e-7)
for eps in [1e-3,1e-4]:
 et=1-gamma*((1+eps)**(1/gamma)-1)/eps
 close(f'Lenoir small amplitude eps={eps}',et/eps,(gamma-1)/(2*gamma),.0001)
etaO=1-10**(-.4);etaD=1-(2**gamma-1)/(gamma*10**.4)
check('Otto versus Diesel actual efficiencies',abs(etaO-.60189)<1e-5 and abs(etaD-.53393)<1e-5 and etaO>etaD)
W=300*R*math.log(2);Qh=600*R*math.log(2)
close('Stirling perfect regenerative efficiency',W/Qh,.5)
close('Stirling diagram same monatomic heat capacity',2.1/1.4,1.5)
close('Stirling no regenerator efficiency',W/(Qh+450*R),.24015,.00001)
q=lambda x:14-6*x
close('line path split heat gain',quad(q,1,7/3)[0],16/3)
close('line path split heat loss',-quad(q,7/3,3)[0],4/3)
close('line path work equals net heat',quad(lambda x:4-x,1,3)[0],quad(q,1,3)[0])
check('line entropy maximum after temperature maximum',2<7/3<3)
close('variable Cv entropy independent integration',quad(lambda t:R*(1.5+t/600)/t,300,600)[0]+R*math.log(2),R*(2.5*math.log(2)+.5))
vf=brentq(lambda v:2.5*(v/2-1)+.5*(v-1),1,3)
close('sudden load final volume',vf,12/7)
close('sudden load entropy',2.5*R*math.log(vf/2)+R*math.log(vf),1.27727,1e-5)
for th,tc in [(600,300),(301,300),(1000,100)]:
 tr=((math.sqrt(th)+math.sqrt(tc))/2)**2;td=((th**1.5+tc**1.5)/2)**(2/3)
 close(f'sqrt heat capacity entropy closure {th}',2*math.sqrt(tr),math.sqrt(th)+math.sqrt(tc))
 check(f'sqrt heat capacity ordered means {th}',tc<tr<td<th)
 close(f'sqrt heat capacity maximum work {th}',(2/3)*(th**1.5+tc**1.5-2*tr**1.5),.5*(math.sqrt(th)+math.sqrt(tc))*(math.sqrt(th)-math.sqrt(tc))**2,1e-9)
ds=1000/200*quad(lambda t:math.log(400/t),300,500)[0];tr=math.exp(quad(math.log,300,500)[0]/200)
close('rod direct entropy from spatial integral',ds,10.6180,.0001)
close('rod reversible temperature',tr,395.77526,.0001)
close('rod maximum work',1000*(400-tr),4224.74,.01)
close('distinguishable mixing maximum work',2*R*300*math.log(2),3457.89,.01)
for T,V in [(2,3),(4,.7)]:
 aa=.2;c=3;U=lambda t,v:c*t+aa*t*t*math.log(v)
 F=lambda t,v:U(t,v)-t*(c*math.log(t)+2*aa*t*math.log(v))
 eps=1e-5
 close(f'nonlinear state equation restored T={T}',-(F(T,V+eps)-F(T,V-eps))/(2*eps),aa*T*T/V,1e-8)
cp=1000;cvv=cp-300*.001*(2e-4)**2/5e-10
close('response heat capacity difference',cp-cvv,24)
close('response isentropic compressibility',5e-10*cvv/cp,4.88e-10,1e-20)
for T,y in [(300,.1),(500,.4)]:
 k=4;T0=300;C=20;f=lambda t:C*t-t*C*math.log(t)+.5*k*(1+t/T0)*y*y
 eps=1e-3;s=-(f(T+eps)-f(T-eps))/(2*eps)
 close(f'rubber F+TS recovered U T={T}',f(T)+T*s,C*T+.5*k*y*y,1e-4)
 close(f'rubber work heat energy T={T}',.5*k*(1+T/T0)*y*y-k*T*y*y/(2*T0),.5*k*y*y)
for h in [.01,1,100]:
 xx=2*h/(2*h+1+math.sqrt(1+4*h));close(f'dimer physical root h={h}',xx/(1-xx)**2,h,1e-9)
theta=brentq(lambda x:200*(260+x)/x-10*x,1,200)
close('heat pump independent steady heat balance',theta,82.8011,.0001)
check('heat pump stable',-200*260/theta**2-10<0)
close('triangle actual heat integral',quad(lambda s:600-60*s,0,5)[0],2250)
close('conduction local to global entropy production',quad(lambda x:.01*80000/(400-200*x)**2,0,.5)[0],4*(1/300-1/400))
LA=np.array([[4,1],[1,2]]);LB=np.array([[4,3],[3,1]]);X=np.array([.1,-.2])
close('transport matrix applied force',X@LA@X,.08)
check('transport matrix eigenvalue feasibility',min(np.linalg.eigvalsh(LA))>0 and min(np.linalg.eigvalsh(LB))<0)
close('transport negative direction',np.array([1,-3])@LB@np.array([1,-3]),-5)
for angle in [0,.3,1,2,3]:
 xx=math.sqrt(18/7)*math.cos(angle);yy=-xx/2+math.sqrt(4.5)*math.sin(angle)
 close(f'transport ellipse exact level angle={angle}',np.array([xx,yy])@LA@np.array([xx,yy]),9)
close('area mapping determinant',np.linalg.det([[1.8,.5],[.2,29/18]]),2.8)
for v in [1,1.8,3.5]:
 p=1.5/math.sqrt(v);T=p*v;S=1.75*math.log(v)
 close(f'polytrope matching pV and TS v={v}',S,1.5*math.log(T/1.5)+math.log(v))
close('finite two-isotherm two-isochore PV area',quad(lambda v:3/v-2/v,1.5,3)[0],math.log(2))
close('same cycle TS area including isochores',3*math.log(2)-2*math.log(2)+quad(lambda T:1.5,2,3)[0]+quad(lambda T:1.5,3,2)[0],math.log(2))
report=dict(chapter='10',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R0/'ch10-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
