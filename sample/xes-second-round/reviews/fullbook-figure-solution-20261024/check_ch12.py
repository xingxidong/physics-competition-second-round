"""Independent phase-boundary, mass/energy, root, curve and caption-anchor checks."""
from pathlib import Path
import math,re,json,sys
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
  end=t.index('\\end{'+m[1]+'}',m.end());body=t[m.end():end];p=group_end(body,0)
  label=re.search(r'\\label\{([^}]+)\}',body[p:]);assert label
  wording=body[p:].strip()
  for macro in [r'\rTwoTwelveCompression',r'\FullTwelveCompressionQ']:wording=wording.replace(macro,'')
  out[label[1]]=(body[:p],wording.strip())
 return out
before={};after={}
for p in (B/'chapters').glob('ch12*.tex'):
 old=R0/'previous'/p.relative_to(W)
 if old.exists():before.update(questions(old.read_text()))
 after.update(questions(p.read_text()))
check('all twenty-six original questions retained',len(before)==26 and set(before)==set(after))
for lab,(title,body)in before.items():check(lab+' original wording retained',title==after[lab][0]and body in after[lab][1])
for mode,n in [('lecture',52),('training',18)]:
 work=work_for('12',mode);aux=(work/'main.aux').read_text();log=(work/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c12:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 check(mode+' all labels bind unique figure anchors',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('12.')for x in labs))
 check(mode+' references resolve','undefined references'not in log and 'multiply defined'not in log)
R=8.31446;M=.018;kB=1.380649e-23
cw=4180;ci=2100;Lf=334000
tf=brentq(lambda t:.5*cw*(40-t)-.2*ci*10-.2*Lf-.2*cw*t,0,40)
close('calorimetry positive final temperature',tf,12600/(.7*cw))
check('calorimetry stage boundary',.5*cw*40>.2*ci*10+.2*Lf)
for q,x in [(4.2,.42),(71.,7.1),(83.6,8.36)]:close(f'calorimetry common axis Q={q}',q/10,x)
vl=18e-6;vg=R*350/50000;x1=(.01-vl)/(vg-vl);x2=(.02-vl)/(vg-vl)
for vv,xx in [(.01,x1),(.02,x2)]:close(f'piston lever recovers volume {vv}',(1-xx)*vl+xx*vg,vv)
dn=2*(x2-x1);Q=40000*dn;work=50000*.02
close('piston vaporization from direct volume difference',dn,.02/(vg-vl))
close('piston energy closes',dn*(40000-50000*(vg-vl)),Q-work,1e-8)
close('piston actual drawn liquid ratio',.435895/.55,(1-x2)/(1-x1),1e-8)
close('piston drawn total volume ratio',3.2/1.6,2)
sat=lambda T:3000*math.exp(-44000/R*(1/T-1/300))
for phi,tdp,tdv in [(.6,291.5569625,291.0725025),(.5,288.6574461,288.0170537)]:
 p0=phi*3000;tp=brentq(lambda T:sat(T)-p0,275,300);tv=brentq(lambda T:sat(T)-p0*T/300,275,300)
 close(f'dew phi={phi} constant pressure root',tp,tdp,1e-7)
 close(f'dew phi={phi} constant volume root',tv,tdv,1e-7)
 check(f'dew phi={phi} order and actual pre-condensation constraint',275<tv<tp<300 and sat(tp)>p0*tp/300)
td=brentq(lambda t:sat(t)-1800*t/300,275,300)
m0=M*1800*.02/(R*300);mf=M*sat(280)*.02/(R*280)
close('dew condensed water mass',1000*(m0-mf),.12820,.00001)
close('dew remaining vapor pressure',sat(280),850.97,.01)
Ft=lambda t:-44000/R*(1/t-1/300)-math.log(.6*t/300)
Dt=lambda t:44000/(R*t*t)-1/t
t1=291-Ft(291)/Dt(291);t2=t1-Ft(t1)/Dt(t1)
close('dew explicit first Newton iteration',t1,291.0724838708,1e-9)
close('dew explicit second Newton iteration',t2,td,1e-9)
close('ice pressure melting shift',273.15*(-1.65e-6)/6010*2e6,-.14998252911813645)
Tb=lambda p:(1/373.15-R/40650*math.log(p/101325))**-1
close('cooker mountain absolute pressure',53000+142000,195000)
close('cooker mountain boiling temperature',Tb(195000),392.78,.01)
close('cooker unpressurized boiling temperature',Tb(53000),355.6,.1)
tau=.85;p=lambda x:8*tau/(3*x-1)-3/x**2
dp=lambda x:-24*tau/(3*x-1)**2+6/x**3
spin=[brentq(dp,.334,1),brentq(dp,1,8)]
close('spinodal true minimum pressure',p(spin[0]),.04962960899844,1e-10)
check('corrected Maxwell and stability axes include complete lower lobe',0<p(spin[0])<.1)
def roots(P):return sorted(z.real for z in np.roots([3*P,-(P+8*tau),9,-3])if abs(z.imag)<1e-9)
def area(P):
 xs=roots(P);return quad(lambda x:p(x)-P,xs[0],xs[-1],epsabs=1e-12)[0]
Ps=brentq(area,.4,.6,xtol=1e-14);xs=roots(Ps)
close('Maxwell pressure from independent quadrature root',Ps,.50449164978749,1e-12)
for name,a,b in zip(['liquid','middle','gas'],xs,[.55336046,1.14530521,3.12763929]):close('Maxwell '+name+' endpoint',a,b,1e-8)
close('Maxwell equal chemical potential area',area(Ps),0,1e-12)
check('Maxwell stable outer roots unstable middle',dp(xs[0])<0<dp(xs[1])and dp(xs[-1])<0)
close('Maxwell lever at mean reduced volume one',(1-xs[0])/(xs[-1]-xs[0]),.17350,.00001)
close('Maxwell bracket lower signed area',area(.4),.332750801940,1e-10)
close('Maxwell bracket upper signed area',area(.6),-.199473537101,1e-10)
rr=roots(.5);P1=.5+area(.5)/(rr[-1]-rr[0]);rr=roots(P1);P2=P1+area(P1)/(rr[-1]-rr[0])
close('Maxwell explicit first Newton iteration',P1,.50445085949284,1e-12)
close('Maxwell explicit second Newton iteration',P2,.50449164638495,1e-12)
aMinus=-quad(lambda x:p(x)-Ps,xs[0],xs[1])[0];aPlus=quad(lambda x:p(x)-Ps,xs[1],xs[2])[0]
close('Maxwell two filled lobes independently equal',aMinus,aPlus,1e-12)
S=1.01;sig=.072;vliq=18e-6;T=300;dg=R*T*math.log(S)/vliq;rstar=2*sig/dg;Gstar=16*math.pi*sig**3/(3*dg**2)
close('nucleation critical radius',rstar,104.4e-9,.1e-9)
close('nucleation barrier',Gstar,3.289e-15,.001e-15)
close('nucleation second derivative',8*math.pi*sig-8*math.pi*rstar*dg,-8*math.pi*sig)
for z in [0,.4,1,1.5,1.8]:close(f'nucleation universal plotted curve r/r*={z}',(4*math.pi*(z*rstar)**2*sig-4*math.pi*(z*rstar)**3*dg/3)/Gstar,3*z*z-2*z**3)
close('nucleation Kelvin equality at critical radius',math.exp(2*sig*vliq/(rstar*R*T)),S)
Tt=(3754-3063)/(23.03-19.49);pt=math.exp(23.03-3754/Tt)
close('triple temperature',Tt,195.20,.01)
close('triple pressure mmHg',pt,44.62,.01)
close('triple two vapor pressure lines',23.03-3754/Tt,19.49-3063/Tt)
close('triple enthalpy path closure',R*3754-R*3063,R*691,1e-10)
nu=.5;vv=R*300/1e5;work=1e5*nu*(vv-20e-6)
close('vaporization exact liquid-volume boundary work',work,1246.169,1e-5)
close('vaporization entropy',nu*40000/300,66.66666666666667)
dm=(.2*cw*50-.4*ci*20)/Lf
close('ice mixture melting mass',dm,.0748502994,1e-10)
close('ice mixture total mass',.4-dm+.2+dm,.6)
msat=M*40000*.001/(R*350)
close('limited water saturation mass g',1000*msat,.247417,.000001)
check('limited water two different phase branches',.0001<msat<.0005)
close('limited water unsaturated pressure',(.0001/M)*R*350/.001,16167.00555556,1e-6)
close('pure compression initial condensation volume L',1.8*10/3,6)
close('pure compression condensed mass g',1000*M*(1800*.01-3000*.003)/(R*300),.0649471,.0000001)
close('humid compression condensation volume L',1.2*20/3,8)
close('humid compression final total pressure kPa',98.8*5+3,497)
close('humid compression condensed mass g',1000*M*(1200*.02-3000*.004)/(R*300),.0865961,.0000001)
pv=2340-.000660*100000*5
close('wet bulb water vapor pressure',pv,2010)
close('wet bulb relative humidity',pv/3170,.63407,.00001)
close('wet bulb incorrect dew approximation error percentage points',100*(2340-pv)/3170,10.4101,.0001)
pb=100000+1000*9.8*5+2*.060/.001
close('deep bubble liquid and curvature pressure',pb,149120)
close('deep bubble boiling temperature',Tb(pb),384.49,.01)
Ta=brentq(lambda t:97000*t/300+sat(t)-200000,300,400)
close('air plus vapor total-pressure root',Ta,368.8478568,1e-7)
close('air plus vapor actual dry partial pressure',97000*Ta/300,119260.807,.001)
close('pure vapor temperature at same total pressure',(1/300-R/44000*math.log(200000/3000))**-1,393.742,.001)
TH=373.15;TC=273.15;C=4180
Wmax=quad(lambda t:C*(1-TC/t),TC,TH)[0];Qc=C*(TH-TC)-Wmax
close('finite hot water maximum work',Wmax,61815.06460144,1e-7)
close('finite hot water reversible entropy closure',C*math.log(TC/TH)+Qc/TC,0,1e-9)
close('finite hot water ice melting mass',Qc/Lf,1.06642,.00001)
close('normal melting pressure slope',10000/(500*1e-6),2e7)
close('normal melting temperature increase',4e6/(2e7),.2)
ell=R*math.log(4)/(1/300-1/330);ps315=2000*math.exp(ell/R*(1/300-1/315))
close('two vapor points effective latent heat',ell,38036.8,.1)
close('intermediate saturation pressure kPa',ps315/1000,4.134,.001)
close('saturation fit stable exponent algebra',4574.771392/300*(315-300)/315,(ell/R)*(1/300-1/315),1e-9)
close('helium effective latent heat',R*math.log(760)/(1/1.2-1/4.2),92.656,.001)
slope=44000*3000/(R*300**2);corr=18e-6*(1-300*.00025)*slope
close('latent heat derivative pressure correction',-40-corr,-40.002937,1e-6)
a=.364;b=4.27e-5;vc=3*b;tc=8*a/(27*R*b);pc=a/(27*b*b)
close('critical temperature',tc,303.784,.001)
close('critical pressure MPa',pc/1e6,7.39404,.00001)
close('critical first derivative',-R*tc/(vc-b)**2+2*a/vc**3,0,1e-3)
close('critical second derivative normalized',(2*R*tc/(vc-b)**3-6*a/vc**4)*vc*vc/pc,0,1e-12)
close('critical compression factor',pc*vc/(R*tc),3/8)
close('two mole critical total volume',2*vc,.0002562)
wrong=roots(.6)
for i,(z,expect)in enumerate(zip(wrong,[.5456325,1.4311708,2.1343079])):close('wrong pressure cubic root '+str(i),z,expect,1e-7)
check('wrong pressure outer roots stable but unequal chemical potential',dp(wrong[0])<0<dp(wrong[1])and dp(wrong[2])<0 and area(.6)<0)
KelvinC=2*.072*18e-6/(R*300)
for rad,expect in [(10e-9,1.10951),(100e-9,1.01045)]:close('Kelvin droplet radius '+str(rad),math.exp(KelvinC/rad),expect,.00001)
close('droplets Q/S true radius ratio',1.6/.16,100/10)
factor=math.exp(18e-6*9.9e6/(R*300))
close('Poynting pressure shift factor',factor,1.07406,.00001)
close('Poynting plotted exponent coefficient',.01443268715*4.95,18e-6*9.9e6/(R*300),1e-10)
report=dict(chapter='12',passed=sum(x['passed']for x in checks),total=len(checks),checks=checks)
(R0/'ch12-independent-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('passed',report['passed'],'of',report['total'],'checks');sys.exit(0 if all(x['passed']for x in checks)else 1)
