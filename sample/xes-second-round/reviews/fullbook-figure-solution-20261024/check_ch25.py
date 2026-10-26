"""Independent aperture integrals, measured plot data, spectra and source integrity."""
from pathlib import Path
import sys,re,json,math
import numpy as np
from scipy.integrate import quad
from scipy.special import j1,jn_zeros,fresnel
from scipy.optimize import brentq
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
checks=[]
def ck(n,v):
 checks.append(dict(name=n,passed=bool(v)))
 if not v:print('FAILED',n)
def eq(n,a,b,tol=1e-8):
 ck(n,np.max(np.abs(np.asarray(a,dtype=complex)-np.asarray(b,dtype=complex)))<tol)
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
  for f in list(re.finditer(r'\\DFfig\b',body))[::-1]:
   stop=f.end()
   for _ in range(3):stop=ge(body,stop)
   body=body[:f.start()]+body[stop:]
  body=re.sub(r'\\FullTwentyFiveBindNextFigure\{[^}]+\}','',body)
  out.append(re.sub(r'\s+','',body))
 return out
for name,n in [('ch25-examples.tex',10),('ch25-practice.tex',24)]:
 p=B/'chapters'/name;a=qs((R/'previous'/p.relative_to(W)).read_text());b=qs(p.read_text())
 ck(name+' retained question count',len(a)==len(b)==n)
 for j,(u,v)in enumerate(zip(a,b),1):ck(name+' complete original question '+str(j),u==v)
for mode,n in [('lecture',68),('training',24)]:
 w=work_for('25',mode);meta=json.loads((w/'artifact.json').read_text())
 ck(mode+' completed build',meta['status']!='building')
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c25:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 ck(mode+' unique actual q/s figure anchors',len(labs)==n and len({v[3]for v in labs})==n and all(v[1].startswith('25.')for v in labs))
 ck(mode+' resolved references','undefined references'not in log and'multiply defined'not in log)
 if mode=='lecture':
  flags=set(re.findall(r'REVIEW25ORDER\s+([0-9./-]+)',log))
  ck('actual TikZ evaluated all order candidates',len(flags)==46)
  for flag in flags:
   d,lam,inc,ratio,m,gone=map(float,flag.split('/'))
   expected=ratio>0 and m!=0 and abs(m*ratio-round(m*ratio))<1e-10
   ck('actual TikZ missing-order flag '+flag,bool(gone)==expected)
ck('no source control characters',all(not any(ord(c)<32 and c not in'\n\t\r'for c in p.read_text())for p in(B/'chapters').glob('ch25*.tex')))
pi=np.pi
def cq(fun,a,b):
 return quad(lambda x:complex(fun(x)).real,a,b,epsabs=2e-11)[0]+1j*quad(lambda x:complex(fun(x)).imag,a,b,epsabs=2e-11)[0]
def sinc(u):return np.sinc(np.asarray(u)/pi)
def airy(v):
 v=np.asarray(v);return (2*j1(v)/np.where(abs(v)<1e-14,1,v))**2+(abs(v)<1e-14)
for q in [0,.17,1,2.4,pi,5.8,9.3]:
 uniform=cq(lambda x:np.exp(-1j*q*x),-.5,.5)
 eq('direct uniform slit integral '+str(q),uniform,sinc(q/2))
 split=cq(lambda x:np.exp(-1j*q*x),-.5,0)-cq(lambda x:np.exp(-1j*q*x),0,.5)
 expected=0 if q==0 else 2j*(1-np.cos(q/2))/q
 eq('direct half phase aperture '+str(q),split,expected)
 tri=cq(lambda x:(1-2*abs(x))*np.exp(-1j*q*x),-.5,.5)
 eq('direct triangular amplitude aperture '+str(q),tri,.5*sinc(q/4)**2)
 translated=cq(lambda x:np.exp(-1j*q*x),.2,1.2)
 eq('actual aperture translation phase '+str(q),translated,np.exp(-1j*q*.7)*sinc(q/2))
 for K in [-1.2,.63]:
  tilted=cq(lambda x:np.exp(1j*K*x-1j*q*x),-.5,.5)
  eq('direct continuous tilt integral '+str((q,K)),tilted,sinc((q-K)/2))
for x,y in [(0,0),(.7,-1.1),(3,2),(8,-5)]:
 Ax=cq(lambda u:np.exp(-1j*x*u),-1.5,1.5)
 Ay=cq(lambda u:np.exp(-1j*y*u),-.5,.5)
 eq('actual rectangular double integral '+str((x,y)),Ax*Ay,3*sinc(1.5*x)*sinc(.5*y))
for q in [.2,2,3.8317,6.4]:
 direct=quad(lambda rr:rr*cq(lambda ph:np.exp(-1j*q*rr*np.cos(ph)),0,2*pi).real,0,1,epsabs=1e-10)[0]
 eq('actual polar circular integral '+str(q),direct,2*pi*j1(q)/q)
uHalf=brentq(lambda u:sinc(u)**2-.5,.1,2)
uSide=brentq(lambda u:u*np.cos(u)-np.sin(u),pi+.1,2*pi-.1)
uPhase=brentq(lambda u:u*np.cos(u/2)-np.sin(u/2),pi/2,pi)
eq('slit half intensity root',uHalf,1.39155737825)
eq('slit side maximum root',uSide,4.49340945791)
eq('first side peak intensity',sinc(uSide)**2,.04719044923)
eq('phase split first peak root',uPhase,2.331122370414)
eq('phase split first peak height',4*np.sin(uPhase/2)**4/uPhase**2,.525061614)
eq('example two first null full width mm',2*500e-9*.5/.0002*1000,2.5)
eq('example two full half maximum mm',2*uHalf/pi*500e-9*.5/.0002*1000,1.107366176724)
eq('example half phase thickness um',500e-9/(2*.5)*1e6,.5)
eq('example split peak position mm',uPhase*500e-9*.2/(pi*.0001)*1000,.7420192964)
eq('Fresnel quadratic phase at rim',pi*(.0005)**2/(500e-9),pi/2)
eq('Fresnel dropped quartic phase',2*pi/500e-9*(.0005)**4/8,9.817477042e-8,1e-16)
eq('finite source effective distance',1/(1/.5+1/.5),.25)
eq('finite source aperture half band number',(.00075)**2/(500e-9*.25),4.5)
eq('finite aperture measured intensity',abs(1-np.exp(4.5j*pi))**2,2)
eq('plane first null exact coordinate',2*.05/np.sqrt(1-.05**2),.100125234864)
eq('plane first null relative bias',1-np.sqrt(1-.05**2),.001250782228)
eq('rectangle widths mm',[2*600e-9*.2/.0003*1000,2*600e-9*.2/.0001*1000],[.8,2.4])
v1=jn_zeros(1,1)[0]
eq('actual Bessel first root',v1,3.8317059702075)
eq('actual Airy coefficient',v1/pi,1.21966989127)
eq('example circular focal radius um',v1/pi*550e-9*.12/.006*1e6,13.416368804)
eq('example two source physical separation mm',20*v1/pi*550e-9/.006*1000,2.2360614673)
eq('example detector sampling max um',550e-9*.12/(2*.006)*1e6,5.5)
eq('practice five angular radius',v1/pi*650e-9/.05,1.585570858651e-5,1e-14)
eq('practice five focal radius um',v1/pi*650e-9*.5/.05*1e6,7.927854293)
eq('incoherent cutoff frequency',.008/(500e-9*.08),200000)
eq('sampling max um',500e-9*.08/(2*.008)*1e6,2.5)
eq('needed focal distance m',2*.008*4e-6/500e-9,.128)
def orders(d,lam,i,ratio):
 cand=[m for m in range(-60,61)if abs(np.sin(i*pi/180)+m*lam/d)<1-1e-12]
 return [m for m in cand if m==0 or ratio==0 or abs(np.sin(pi*m*ratio))>1e-9]
eq('example four surviving grating orders',orders(1/600*1000,.5,0,1/3),[-2,-1,0,1,2])
eq('practice three all nonzero orders',orders(2,.6,0,.25),list(range(-3,4)))
eq('practice nine signed oblique orders',orders(2,.5,20,0),list(range(-5,3)))
eq('practice ten with missing eighths',orders(8,.5,0,3/8),[m for m in range(-15,16)if abs(m)!=8])
eq('example grating actual first null full angular width',2*500e-9/(6000*(1/600000)*.8),.000125)
eq('example grating second order height',6000**2*sinc(2*pi/3)**2,6155261.906271,1e-5)
eq('first order required integer lines',math.ceil(532.1/.2),2661)
eq('second order required integer lines',math.ceil(532.1/.2/2),1331)
eq('practice common angle sine',[3*.4/2,2*.6/2],[.6,.6])
eq('practice common angle envelopes',[sinc(3*pi/4)**2,sinc(pi/2)**2],[8/(9*pi*pi),4/(pi*pi)])
eq('practice half fill still third order',sinc(3*pi/2)**2,4/(9*pi*pi))
eq('practice half fill second order disappears',sinc(pi)**2,0)
eq('practice twelfth minimum wavelength nm',500/(2*7200),.034722222222)
eq('practice twelfth single side half width',500e-9/(7200/600000*.8),5.2083333333e-5)
for N in [2,5,8,10,20]:
 for beta in [.13,pi,.5*pi,1.21*pi]:
  direct=abs(sum(np.exp(-2j*j*beta)for j in range(N)))**2
  form=N*N if abs(np.sin(beta))<1e-12 else (np.sin(N*beta)/np.sin(beta))**2
  eq('array independent finite path sum '+str((N,beta)),direct,form)
 for ell in range(1,N):
  beta=ell*pi/N;eq('actual adjacent main peaks zero '+str((N,ell)),abs(sum(np.exp(-2j*j*beta)for j in range(N)))**2,0)
for q in [0,.6,3,9]:
 bar=cq(lambda x:np.exp(-1j*q*x),-5,-.5)+cq(lambda x:np.exp(-1j*q*x),.5,5)
 eq('finite illuminated opaque bar direct integration '+str(q),bar,10*sinc(5*q)-sinc(q/2))
eq('finite opaque bar axis intensity ratio',9**2,81)
eq('amplitude weighting integrated power',quad(lambda x:(1-2*abs(x))**2,-.5,.5)[0],1/3)
eq('zoneplate first focal length m',(.0005)**2/500e-9,.5)
eq('zoneplate outer band radius mm',.5*np.sqrt(100),5)
eq('zoneplate outer band exact width um',.5*(np.sqrt(100)-np.sqrt(99))*1000,25.0628144669)
eq('zoneplate changed wavelength first focus',500*.5/600,5/12)
eq('zoneplate finite conjugate',1/(1/.2-1/.8),4/15)
eq('zoneplate precise wavelength interval nm',[500/(1+.0025),500/(1-.0025)],[498.75311720698,501.25313283208])
def ann(a,b):return -2j*pi*cq(lambda u:np.exp(2j*pi*u),a,b)
masks=[ann(0,.5)+ann(.75,1),ann(1,1.25),.5,ann(0,.5)+.5*ann(.5,1),1-ann(.5,.75),.75+.25*ann(.5,1)]
eq('six masks from continuous radial integrals',masks,[1-1j,1-1j,.5,1,2-1j,.25])
eq('six masks intensities',np.abs(masks)**2,[2,2,.25,1,5,1/16])
for M in [2,4,8]:
 for delta in [0,pi/3,pi/2,pi,1.4*pi]:
  for u in [0,.31,pi,5.7]:
   numerical=sum(cq(lambda y,j=j:np.exp(1j*j*delta-1j*u*y),j,j+1)for j in range(M))/M
   algebra=sinc(u/2)*np.exp(-1j*u/2)*sum(np.exp(1j*j*(delta-u))for j in range(M))/M
   eq('phase cells direct all piecewise integrals '+str((M,delta,u)),numerical,algebra)
  def I(x):return abs(sinc(x/2)*sum(np.exp(1j*j*(delta-x))for j in range(M))/M)**2
  asym=max(abs(I(u)-I(-u))for u in np.linspace(.1,8.2,31))
  ck('actual phase cell symmetry criterion '+str((M,delta)),(asym<1e-9)==(abs(np.sin(delta))<1e-9))
for delta in [0,.4,pi/2,pi,1.7*pi]:
 for m in range(-7,8):
  direct=cq(lambda w:np.exp(-2j*pi*m*w),0,.5)+np.exp(1j*delta)*cq(lambda w:np.exp(-2j*pi*m*w),.5,1)
  form=(1+np.exp(1j*delta))/2 if m==0 else ((1-np.exp(1j*delta))/(1j*pi*m)if m%2 else 0)
  eq('binary phase actual Fourier coefficient '+str((delta,m)),direct,form)
 total=np.cos(delta/2)**2+2*4*np.sin(delta/2)**2/pi**2*(pi*pi/8)
 eq('binary phase Parseval power '+str(delta),total,1)
eq('amplitude zoneplate positive efficiency',1/pi**2,.101321183642)
eq('binary pi phase positive efficiency',4/pi**2,.405284734569)
for a in [22.6437,25,50.3539,57.697]:
 ki=np.array([np.cos(a*pi/180),-np.sin(a*pi/180)]);ko=ki*np.array([1,-1])
 upper=np.array([0.,0]);lower=np.array([0.,-1.2])
 incoming=lower-ki*np.dot(ki,lower);outgoing=lower-ko*np.dot(ko,lower)
 eq('Bragg common incoming wavefront '+str(a),np.dot(ki,incoming),0)
 eq('Bragg common outgoing wavefront '+str(a),np.dot(ko,outgoing),0)
 eq('Bragg exact two equal path segments '+str(a),np.linalg.norm(lower-incoming)+np.linalg.norm(lower-outgoing),2*1.2*np.sin(a*pi/180))
eq('example Bragg two angles',np.rad2deg(np.arcsin(np.array([1,2])*.154/(2*.2))),[22.6437402628851,50.35388885302628],1e-12)
d=.154/(2*np.sin(25*pi/180))
eq('inverse Bragg spacing nm',d,.182197528902,1e-8)
eq('inverse Bragg second scattering angle',2*np.rad2deg(np.arcsin(.154/d)),115.39457,1e-3)
G=6.67430e-11;Ms=1.98847e30;AU=1.495978707e11
omega=np.sqrt(G*(2.5e11+3.6e11)*Ms/(1.42e11*AU)**3)
eq('two galaxy relative angular velocity',omega,2.90607e-18,1e-23)
years=(1.22*500e-9/6)/omega/(365.25*86400)
eq('model orbital detection years',years,1108.6,.6)
for fn in ['slit','airy','rayleigh','edge','phase-grating']:
 a=np.loadtxt(B/f'assets/ch25/{fn}.dat',skiprows=1);x=a[:,0]
 if fn=='slit':
  phase=np.divide(4*np.sin(x/2)**4,x*x,out=np.zeros_like(x),where=abs(x)>1e-14)
  expected=np.column_stack([sinc(x)**2,phase,sinc(x/2)**4])
 elif fn=='airy':expected=airy(x)[:,None]
 elif fn=='rayleigh':
  left=airy(x+v1/2);right=airy(x-v1/2);expected=np.column_stack([left,right,left+right])
 elif fn=='edge':
  ss,cc=fresnel(x);expected=np.column_stack([cc,ss,((.5+cc)**2+(.5+ss)**2)/2])
 else:
  expected=np.column_stack([abs(sinc(x/2)*sum(np.exp(1j*j*(delta-x))for j in range(8))/8)**2 for delta in [0,pi/2,pi]])
 for j in range(expected.shape[1]):eq(fn+' all actual printed data column '+str(j),a[:,j+1],expected[:,j],3e-9)
for v,I in [(-1,.0410761),(0,.25),(1,1.259229),(2,.843997)]:
 ss,cc=fresnel(v);eq('edge stated intensity '+str(v),((.5+cc)**2+(.5+ss)**2)/2,I,6e-7)
out={'chapter':'25','checks':len(checks),'passed':sum(c['passed']for c in checks),'failed':[c for c in checks if not c['passed']]}
(R/'25').mkdir(exist_ok=True);(R/'25/independent_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False))
if out['failed']:sys.exit(1)
