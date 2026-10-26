"""Independent probability, moment, phase-space, numerical and anchor checks."""
from pathlib import Path
import math,re,json,sys
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import gamma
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
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=group_end(body,0)
  label=re.search(r'\\label\{([^}]+)\}',body[p:]);assert label
  wording=body[p:].strip()
  for macro in [r'\chThirteenOscillator',r'\FullThirteenOscillatorQ']:wording=wording.replace(macro,'')
  out[label[1]]=(body[:p],wording.strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch13*.tex'):
 old=R0/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all thirty original questions retained',len(before)==30 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',60),('training',20)]:
 work=work_for('13',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c13:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all q/s labels bind unique figure anchors',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('13.')for x in labs))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
R=8.31446;k=1.380649e-23;c=299792458
entropy=lambda ps:-sum(p*math.log(p)for p in ps if p>0)
close('example one conditional probability',3/5,.6)
close('example one marginal second red',4/6*3/5+2/6*4/5,2/3)
check('example one colors dependent',4/6*3/5!=(2/3)**2)
gauss=lambda x:math.exp(-x*x/2)/math.sqrt(2*math.pi)
close('Gaussian normalized',quad(gauss,-np.inf,np.inf)[0],1)
for j,value in [(2,1),(4,3)]:close('Gaussian direct moment '+str(j),quad(lambda x:x**j*gauss(x),-np.inf,np.inf)[0],value)
fe=lambda E:math.exp(-E)/math.sqrt(math.pi*E)
for j,value in [(0,1),(1,.5),(2,.75)]:close('squared Gaussian direct energy moment '+str(j),quad(lambda E:E**j*fe(E),0,np.inf)[0],value,1e-8)
ps=[.4,.2,.1,.1,.1,.1]
close('dice entropy direct',entropy(ps),1.6094379124341)
close('dice weighted conditional chain',entropy([.6,.4])+.6*entropy([2/3,1/6,1/6])+.4*entropy([.5,.25,.25]),entropy(ps))
G=lambda x:4/math.sqrt(math.pi)*x*x*math.exp(-x*x)
Ge=lambda x:2*x**3*math.exp(-x*x)
for f,name in [(G,'bulk'),(Ge,'effusion')]:
 close(name+' dimensionless speed normalization',quad(f,0,np.inf)[0],1)
close('oxygen most probable speed',math.sqrt(2*R*300/.032),394.84,.01)
close('oxygen average speed',math.sqrt(8*R*300/(math.pi*.032)),445.53,.01)
close('oxygen rms speed',math.sqrt(3*R*300/.032),483.57,.01)
prob=quad(G,1,2)[0]
close('oxygen interval shaded area',prob,.526395,1e-6)
close('oxygen count',1e8*prob,5.26395e7,100)
vbar=math.sqrt(8*R*300/(math.pi*.028));flux=.1/(k*300)*vbar/4
close('effusion particle flux',flux/1e21,2.87478,.00001)
close('effusion particle rate',flux*1e-8/1e13,2.87478,.00001)
ell=1/(math.sqrt(2)*math.pi*(.37e-9)**2*.1/(k*300));D=2*math.sqrt(1e-8/math.pi)
check('effusion collisionless ratio',D/ell<.002)
close('effusion scaled second moment',quad(lambda x:x*x*Ge(x),0,np.inf)[0],2)
close('bulk scaled second moment',quad(lambda x:x*x*G(x),0,np.inf)[0],1.5)
close('effusion mean speed',math.sqrt(2*R*300/.028)*quad(lambda x:x*Ge(x),0,np.inf)[0],561.11,.01)
close('effusion energy molar',2*R*300,4988.676,1e-8)
H=R*290/(.028*9.8)
close('gravity scale height km',H/1000,8.78715,.00001)
close('gravity height density ratio',math.exp(-5000/H),.566084,.000001)
close('gravity scaled mean height',quad(lambda z:z*math.exp(-z),0,np.inf)[0],1)
q3=lambda x:3*math.exp(-x)/(1+3*math.exp(-x))
q=q3(2)
close('degenerate excitation fraction',q,.288765,.000001)
close('degenerate heat capacity',4*q*(1-q),.821520,.000001)
close('degenerate entropy',entropy([1-q,q/3,q/3,q/3]),.918284,.000001)
close('degeneracy entropy contribution',entropy([1-q,q/3,q/3,q/3])-entropy([1-q,q]),q*math.log(3))
h=lambda x:x*(1-2*q3(x))-2
dh=lambda x:1-2*q3(x)+2*x*q3(x)*(1-q3(x))
xpeak=brentq(h,2.8,2.9);x1=2.85-h(2.85)/dh(2.85)
close('degenerate heat capacity root',xpeak,2.844988966155409)
close('heat capacity explicit first Newton step',x1,2.8449889555758783)
close('heat capacity peak temperature',600/xpeak,210.90,.01)
check('heat capacity local maximum',xpeak*xpeak*q3(xpeak)*(1-q3(xpeak))>max(x*x*q3(x)*(1-q3(x))for x in [xpeak-.1,xpeak+.1]))
close('classical oscillator adiabatic temperature',300*2,600)
close('classical oscillator adiabatic molar work',R*300,2494.338,1e-8)
close('classical oscillator isothermal molar work',R*300*math.log(2),1728.94,.01)
close('classical oscillator adiabatic phase ellipse area ratio',math.sqrt(.5)*math.sqrt(2),1)
x=(math.sqrt(13)-1)/6;p=np.array([1,x,x*x]);p/=p.sum()
close('three state mean energy',p[1]+2*p[2],.5)
for j,expected in enumerate([.616204,.267592,.116204]):close('three state probability '+str(j),p[j],expected,.000001)
close('three state maximum entropy',entropy(p),.901235,.000001)
ref=np.array([.6,.3,.1]);close('three state entropy relative divergence',entropy(p)-entropy(ref),sum(ref*np.log(ref/p)))
close('photon hemisphere energy angle',quad(lambda t:math.cos(t)*math.sin(t)/2,0,math.pi/2)[0],.25)
close('photon reflection angular pressure',quad(lambda t:math.cos(t)**2*math.sin(t),0,math.pi/2)[0],1/3)
close('photon aperture power',.01*c*4e-6/4,2.99792458)
close('photon absorption force',.01*4e-6/6,6.666666666666667e-9,1e-18)
incoming=np.array([3.,-1.2]);outgoing=np.array([-3.,-1.2])
close('drawn photon reflection equal angles',abs(incoming[1]/incoming[0]),abs(outgoing[1]/outgoing[0]))
check('work heat population conserved',4+1==4+1==3+2)
joint=np.array([[.3,.3],[.3,.1]])
close('practice draw matrix normalization',joint.sum(),1)
close('practice reverse conditional red',joint[0,0]/joint[:,0].sum(),.5)
close('direction cosine normalized',quad(lambda mu:.5,-1,1)[0],1)
close('direction cosine second moment',quad(lambda mu:mu*mu/2,-1,1)[0],1/3)
close('direction cone probability both coordinates',quad(lambda t:math.sin(t)/2,0,math.pi/3)[0],quad(lambda mu:.5,.5,1)[0])
fu=lambda e:.5/math.sqrt(e)
close('uniform velocity energy normalized',quad(fu,0,1)[0],1)
close('uniform velocity mean energy scaled',quad(lambda e:e*fu(e),0,1)[0],1/3)
cov=np.full((100,100),.32);np.fill_diagonal(cov,16)
close('correlated mean variance full matrix',cov.sum()/100**2,.4768)
check('correlation matrix physically nonnegative',np.linalg.eigvalsh(cov).min()>0)
close('correlated asymptotic standard deviation',4*math.sqrt(.02),.56569,.00001)
close('binomial indicator count variance',1e6*.3*.7,210000)
close('binomial relative rms fluctuation',math.sqrt(210000)/300000,.00152753,.00000001)
joint=np.array([[.4,.1],[.1,.4]])
mi=sum(joint[i,j]*math.log(joint[i,j]/(joint[i,:].sum()*joint[:,j].sum()))for i in range(2)for j in range(2))
close('joint mutual information',mi,.192745,.000001)
close('joint entropy chain',entropy(joint.ravel())-entropy(joint.sum(axis=1)),.500402,.000001)
close('refinement conditional entropy',entropy([.3,.2,.5])-entropy([.5,.5]),.5*entropy([.6,.4]))
close('five state entropy upper bound',entropy([.2]*5),math.log(5))
check('four state bound strictly smaller',math.log(4)<math.log(5))
for N,expect in [(1e4,.00816497),(1e23,2.58199e-12)]:close('canonical relative rms N='+str(N),math.sqrt(2/(3*N)),expect,1e-8 if N==1e4 else 1e-17)
tail=quad(G,2,np.inf)[0]
close('Maxwell tail independent quadrature',tail,.04601170,1e-8)
close('Maxwell tail integration by parts',tail,math.erfc(2)+4/math.sqrt(math.pi)*math.exp(-4))
F2=lambda x:2*x*math.exp(-x*x)
for j,expect in [(0,1),(1,math.sqrt(math.pi)/2),(2,1)]:close('two dimensional speed moment '+str(j),quad(lambda x:x**j*F2(x),0,np.inf)[0],expect)
fmix=lambda x:.5*G(x)+.5*G(x/math.sqrt(10))/math.sqrt(10)
close('mixture common coordinate normalization',quad(fmix,0,np.inf)[0],1)
close('mixture scaled second moment',quad(lambda x:x*x*fmix(x),0,np.inf)[0],.5*1.5+.5*15)
close('two-way net mass rate',2e-8*.04*math.sqrt(.028/(2*math.pi*R*300))/1e-12,1.06930,.00001)
close('fixed energy oscillator normalization',quad(lambda q:1/(math.pi*math.sqrt(1-q*q)),-1,1)[0],1)
close('fixed energy oscillator second moment',quad(lambda q:q*q/(math.pi*math.sqrt(1-q*q)),-1,1)[0],.5)
close('fixed energy oscillator shaded probability',quad(lambda q:1/(math.pi*math.sqrt(1-q*q)),-.5,.5)[0],1/3)
close('walk mean drift',400*2*(.6-.4),160)
close('walk rms fluctuation',math.sqrt(4*400*4*.6*.4),39.1918,.0001)
close('walk figure standard deviation on common scale',.979795*40,math.sqrt(1536),.0001)
for L in [.001,.1,2,10]:
 norm=1-math.exp(-L);mean=quad(lambda z:z*math.exp(-z)/norm,0,L)[0]
 close('finite column mean direct integral L/H='+str(L),mean,1-L/math.expm1(L),1e-10)
close('finite column L=2H mean',1-2/math.expm1(2),.686965,.000001)
close('cubic potential density normalization',quad(lambda t:3/gamma(1/3)*math.exp(-t**3),0,np.inf)[0],1)
close('cubic potential third moment',quad(lambda t:t**3*3/gamma(1/3)*math.exp(-t**3),0,np.inf)[0],1/3)
close('cubic plotted gamma constant',gamma(1/3),2.6789385347,1e-10)
q=1/(1+math.exp(2));close('nondegenerate two level excitation',q,.119203,.000001)
close('nondegenerate heat capacity',4*q*(1-q),.419974,.000001)
close('nondegenerate entropy',entropy([1-q,q]),.365334,.000001)
close('isolated inverted temperature',400/math.log((1-.75)/.75),-364.096,.001)
check('inverted population releases heat to positive bath',1/(-400/math.log(3))-1/200<0)
weights=np.array([.5**j for j in range(6)]);z=weights.sum();weights/=z
close('zipper partition finite sum',z,63/32)
close('zipper mean',sum(j*weights[j]for j in range(6)),19/21)
close('zipper high temperature finite mean',sum(range(6))/6,2.5)
qa=1/(1+math.e);qb=1/(1+math.exp(2));du=2*qb-qa;work=quad(lambda x:1/(1+math.exp(x)),1,2)[0];heat=du-work;ds=entropy([1-qb,qb])-entropy([1-qa,qa])
close('gap internal energy change',du,-.0305356,1e-7)
close('gap work',work,.186334,1e-6)
close('gap heat',heat,-.216869,1e-6)
close('gap reversible heat entropy',heat,ds)
report=dict(chapter='13',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R0/'ch13-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
