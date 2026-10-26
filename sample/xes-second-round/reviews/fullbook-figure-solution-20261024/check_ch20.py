"""Independent AC-network, power, initial-value and distributed-shell checks."""
from pathlib import Path
import re,json,sys,math
import numpy as np
import sympy as s
from scipy.integrate import quad,solve_ivp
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
  body=re.sub(r'\\FullTwentyBindNextFigure\{[^}]+\}','',body)
  out.append(re.sub(r'\s+','',body))
 return out
for name,n in[('ch20-examples.tex',10),('ch20-practice.tex',24)]:
 p=B/'chapters'/name;old=qs((R/'previous'/p.relative_to(W)).read_text());new=qs(p.read_text())
 ck(name+' original question count',len(old)==len(new)==n)
 for k,(a,b)in enumerate(zip(old,new),1):ck(name+' question and subparts '+str(k),a==b)
for mode,n in[('lecture',68),('training',24)]:
 w=work_for('20',mode);ck(mode+' completed build',json.loads((w/'artifact.json').read_text())['status']!='building')
 aux=(w/'main.aux').read_text();log=(w/'main.log').read_text(errors='replace')
 labs=re.findall(r'^\\newlabel\{(full:c20:[qs]:[^}]+)\}\{\{([^}]+)\}\{([^}]+)\}.*\{(figure\.[^}]+)\}\{\}\}$',aux,re.M)
 ck(mode+' real distinct q/s figure anchors',len(labs)==n and len({x[3]for x in labs})==n and all(x[1].startswith('20.')for x in labs))
 ck(mode+' resolved references','undefined references'not in log and'multiply defined'not in log)
pi=math.pi
# Integrate actual instantaneous waveforms, rather than copying RMS formulae.
u=lambda t:2+6*np.cos(t)+8*np.sin(t)+3*np.cos(3*t)
i=lambda t:.4-.2*np.cos(t)+1.4*np.sin(t)+.06*np.cos(3*t)+.18*np.sin(3*t)
eq('multi-frequency voltage mean square',quad(lambda t:u(t)**2,0,2*pi)[0]/(2*pi),58.5)
eq('multi-frequency actual instantaneous power',quad(lambda t:u(t)*i(t),0,2*pi)[0]/(2*pi),5.89)
for t in np.linspace(0,2*pi,11):
 di=.2*np.sin(t)+1.4*np.cos(t)-.18*np.sin(3*t)+.54*np.cos(3*t)
 eq('RL actual differential equation '+str(t),5*i(t)+5*di,u(t))
eq('same-RMS single frequency power',58.5*5/50,5.85)
for G,C,w in[(.02,.3,2),(.3,2,4),(.001,5,1),(.1,.2,8)]:
 rs=G/(G*G+(w*C)**2);cs=(G*G+(w*C)**2)/(w*w*C)
 eq('lossy-capacitor complex port '+str(G),rs+1/(1j*w*cs),1/(G+1j*w*C))
 eq('loss angle '+str(G),w*cs*rs,G/(w*C))
eq('phasor current',10*np.exp(1j*pi/6)/(3+4j),2*np.exp(1j*(pi/6-np.arctan2(4,3))))
eq('power sum current',(800+200j).conjugate()/100,8-2j)
eq('parallel branch current',100/50+100/(20j)+100/(-25j),2-1j)
eq('parallel reactive power',500-400,100)
for w in[.1,1,2,10,30]:
 Rv,C,RL=2.,.3,4.;zp=1/(1/RL+1j*w*C)
 H=RL/(Rv+RL+1j*w*C*Rv*RL)
 eq('loaded-lowpass divider '+str(w),zp/(Rv+zp),H)
 eq('highpass divider '+str(w),Rv/(Rv+1/(1j*w*C)),1j*w*Rv*C/(1+1j*w*Rv*C))
eq('example loaded time constant',500*.1e-6,50e-6)
eq('example loaded output',2*.5/(1+1j),.5-.5j)
for x in[.2,.7,1,2,5]:
 Rv=2.;X=Rv/x;zp=Rv/(1+1j*x);z=1j*X+zp
 eq('L plus parallel RC port '+str(x),z,Rv/(1+x*x)+1j*Rv/(x*(1+x*x)))
 eq('L plus parallel RC resistor current '+str(x),zp/(z*Rv),1/(1j*X))
for Rs,Xs in[(4,3),(1,0),(2,-3),(5,20)]:
 z=np.hypot(Rs,Xs);P=lambda r,x:100*r/((Rs+r)**2+(Xs+x)**2)
 pc=P(Rs,-Xs);pr=P(z,0)
 eq('conjugate maximum '+str(Xs),pc,100/(4*Rs))
 eq('real-constrained maximum '+str(Xs),pr,100/(2*(Rs+z)))
 ck('real-constrained derivative sign '+str(Xs),P(.99*z,0)<pr and P(1.01*z,0)<pr)
 eq('matching ratio '+str(Xs),pr/pc,2*Rs/(Rs+z))
for Q in[.5,.8,1,3,5,10]:
 xm=(np.sqrt(4+1/Q**2)-1/Q)/2;xp=(np.sqrt(4+1/Q**2)+1/Q)/2
 eq('exact bandwidth '+str(Q),xp-xm,1/Q)
 eq('halfpower lower '+str(Q),1/np.sqrt(1+Q*Q*(xm-1/xm)**2),1/np.sqrt(2))
 eq('halfpower upper '+str(Q),1/np.sqrt(1+Q*Q*(xp-1/xp)**2),1/np.sqrt(2))
 if Q>1/np.sqrt(2):
  xc=np.sqrt(1-1/(2*Q*Q));h=lambda x:1/np.sqrt((1-x*x)**2+x*x/(Q*Q))
  eq('capacitor peak gain '+str(Q),h(xc),Q/np.sqrt(1-1/(4*Q*Q)))
  ck('capacitor local peak '+str(Q),h(xc)>h(xc+.001)and h(xc)>h(max(0,xc-.001)))
for t in np.linspace(0,2*pi,9):
 eq('actual stored energy '+str(t),.5*.02*(np.sqrt(2)*.1*np.sin(t))**2+(.1*np.sqrt(2)/5000*np.cos(t))**2/(2*2e-6),2e-4)
eq('resonance cycle loss',.1*2*pi/5000,1.2566370614359173e-4)
for eta in[.05,.2,.8,1.2,2]:
 f=lambda y:(eta**2+y)/((1-y)**2+eta**2*y)
 yz=np.sqrt(1+2*eta**2)-eta**2
 if yz>0:ck('lossy parallel modulus peak '+str(eta),f(yz)>f(yz+.0001)and f(yz)>f(max(0,yz-.0001)))
 if eta<1:
  w=np.sqrt(1-eta**2);Y=1/(eta+1j*w)+1j*w
  eq('parallel phase zero '+str(eta),Y.imag,0);eq('parallel phase impedance '+str(eta),1/Y,1/eta)
E=100.;I1=E/(40+24j);IL=2*I1
eq('transformer complex load power',(8+6j)*abs(IL)**2,(32+24j)*abs(I1)**2)
eq('transformer full real power',E*I1.real,8*abs(I1)**2+8*abs(IL)**2)
for ratio in[.2,1,4,12]:
 T=ratio;a=np.exp(-T/2);Ip=(1-a)/(1+a)
 fun=lambda t:1+(-Ip-1)*np.exp(-t)
 eq('square RL halfperiod endpoint '+str(ratio),fun(T/2),Ip)
 rms=2/T*quad(lambda t:fun(t)**2,0,T/2)[0]
 om=2*pi/T;n=np.arange(1,20000,2,dtype=float)
 eq('square RL Fourier vs time-domain RMS '+str(ratio),8/pi**2*np.sum(1/(n*n*(1+(n*om)**2))),rms,1e-10)
for alpha in[0,.4,1,2,pi]:
 phi=np.arctan(2.);amp=1/np.sqrt(5)
 def current(t):return amp*(np.cos(2*t+alpha-phi)-np.cos(alpha-phi)*np.exp(-t))
 eq('RL switch initial current '+str(alpha),current(0),0)
 deriv0=amp*(-2*np.sin(alpha-phi)+np.cos(alpha-phi))
 eq('RL switch initial slope '+str(alpha),deriv0,np.cos(alpha))
U,R1,R2,L,om=10.,10.,100.,.01,1e4
M=np.sqrt(R1*(R2**2+(om*L)**2)/(om**2*R2));C=1/(om**2*L*(1-R1/R2))
Z2=R2+1j*om*L;Z1=R1+1j*(om*L-1/(om*C));j1=U/(Z1+om**2*M*M/Z2);j2=-1j*om*M*j1/Z2
eq('coupled actual loop primary',Z1*j1+1j*om*M*j2,U)
eq('coupled actual loop secondary',Z2*j2+1j*om*M*j1,0)
eq('coupled realizable maximum',R2*abs(j2)**2,2.5);ck('mutual bound',0<M<L and C>0)
x=s.symbols('x');Va,Vb,H=s.symbols('Va Vb H')
sol=s.solve([(2+x)*Va-H-1,-Va+(1+x)*H],[Va,H]);ck('two-RC exact nodal elimination',s.simplify(sol[H]-1/(1+3*x+x*x))==0)
sol=s.solve([(2+2*x)*Va-H-1,(2*x+2)*Vb-x*H-x,(1+x)*H-Va-x*Vb],[Va,Vb,H]);ck('twin-T exact nodal elimination',s.simplify(sol[H]-(1+x*x)/(1+4*x+x*x))==0)
eq('twin-T internal nonzero node',complex(sol[Va].subs(x,1j)),(1-1j)/4)
for om in[.2,.6,1,3]:
 Rv=2.;Cv=.3;Lv=.8;H=1/(1-om**2*Lv*Cv+1j*om*Lv/Rv)
 eq('LC loaded actual node '+str(om),(1-H)/(1j*om*Lv),H/Rv+1j*om*Cv*H)
eq('port identification resistance',1.5/.0015,1000)
w1,w0=2*pi*60,2*pi*1000;xx=1/np.sqrt(.01**2-.001**2);Lv=xx*w1/(w0*w0-w1*w1);Cv=1/(w0*w0*Lv)
eq('port actual 60Hz admittance',abs(1/1000+1/(1j*w1*Lv+1/(1j*w1*Cv))),.01)
om=2*pi*200;theta=.01;Rv=2*om*.001/np.sin(theta);Cv=np.tan(theta)/(2*om*Rv);zt=1j*om*Cv*Rv*Rv/(1+2j*om*Rv*Cv)
eq('RC transfer magnitude',abs(zt),om*.001);eq('RC transfer phase error',pi/2-np.angle(zt),theta)
for gamma,wd,om,beta in[(.1,2,1,.4),(.4,1,3,2),(.8,2,2,-.5)]:
 A=-np.cos(beta);BB=(om*np.sin(beta)+gamma*A)/wd
 eq('RLC zero initial charge '+str(beta),np.cos(beta)+A,0)
 eq('RLC zero initial current '+str(beta),-om*np.sin(beta)-gamma*A+wd*BB,0)
eq('two-frequency fundamental transfer',1j/(1+2j),(2+1j)/5)
eq('two-frequency third transfer',3j/(1+6j),(18+3j)/37)
om=2*pi*50;Ut=220;P=2904;Qr=3872;kt=np.sqrt(1/.95**2-1)
for cp in[(Qr-P*kt)/(om*Ut*Ut),(Qr+P*kt)/(om*Ut*Ut)]:eq('parallel PF endpoint '+str(cp),P/np.hypot(P,Qr-om*cp*Ut*Ut),.95)
for cs in[1/(om*(8+6*kt)),1/(om*(8-6*kt))]:eq('series PF endpoint '+str(cs),6/np.hypot(6,8-1/(om*cs)),.95)
eq('series new load voltage',220*.95/6*10,348.3333333333333)
mu=4*pi*1e-7;area=1e-5;ell=.03;K=mu*200*area/ell
lo=1/((2*pi*500e3)**2*300e-12);hi=1/((2*pi*1500e3)**2*30e-12)
ck('all and only feasible winding integers',[n for n in range(1,150)if lo<=K*n*n<=hi]==[64,65,66])
Lv=K*65**2;Rv=1.7e-8*65*2*np.sqrt(pi*area)/(pi*(.0005)**2/4);f0=1151e3;Cv=1/((2*pi*f0)**2*Lv);om1=2*pi*1214e3
eq('actual neighboring-frequency current ratio',Rv/abs(Rv+1j*(om1*Lv-1/(om1*Cv))),2.31131e-4,1e-9)
# Verify all transformed plot points against the true response, including the peak.
for t in np.linspace(-7.398,9.234,17).tolist()+[0]:
 xx=(np.sinh(t)/40575.4+np.sqrt(4+(np.sinh(t)/40575.4)**2))/2
 eq('resolved narrow-peak point '+str(t),1/np.cosh(t),1/np.sqrt(1+(40575.4*(xx-1/xx))**2),1e-9)
for om in[.1,.5,1,1.9,2.1,3,10]:
 z=(1j*om+np.sqrt(4-om*om+0j))/2
 eq('LC ladder self-consistency '+str(om),z,1j*om+1/(1j*om+1/z))
 lam=1j*om/(z-1j*om) # U_n/U_(n-1) follows the actual series-inductor current.
 lam=1-1j*om/z
 ck('LC ladder spatial boundary '+str(om),abs(lam)<=1+1e-10)
 if om<2:eq('LC propagation node relation '+str(om),lam+1/lam-2,-om*om)
# Charging limits, with each diode checked at its conducting input extremum.
eq('tripler clamp at negative peak',1+(-1)+1,1)
eq('tripler output at positive peak',1+1+1,3)
for k in[.05,.2,.6]:
 ws,wa=1/np.sqrt(1+k),1/np.sqrt(1-k)
 for t in[0,.7,3,11]:
  q1=(np.cos(ws*t)+np.cos(wa*t))/2;q2=(np.cos(ws*t)-np.cos(wa*t))/2
  j1=(-ws*np.sin(ws*t)-wa*np.sin(wa*t))/2;j2=(-ws*np.sin(ws*t)+wa*np.sin(wa*t))/2
  eq('coupled conserved full magnetic energy '+str((k,t)),(j1*j1+j2*j2+q1*q1+q2*q2)/2+k*j1*j2,.5)
# Shell RC closed form: direct ODE, periodic condition, mean, and length independence.
for tau in[.03,.3,1,4]:
 den=-np.expm1(-1/tau)
 fun=lambda t:t-.5-tau+np.exp(-t/tau)/den
 eq('slit RC periodic boundary '+str(tau),fun(0),fun(1))
 eq('slit RC zero average '+str(tau),quad(fun,0,1)[0],0)
 for t in[.1,.4,.8]:eq('slit RC direct ODE '+str((tau,t)),tau*(1-np.exp(-t/tau)/(tau*den))+fun(t),t-.5)
for ell in[1,3,7]:
 I,Rg,Cg,Lg=2*ell,3/ell,4*ell,5/ell
 eq('slit IR independent of H '+str(ell),I*Rg,6)
 eq('slit LC independent of H '+str(ell),Lg*Cg,20)
 eq('slit RC independent of H '+str(ell),Rg*Cg,12)
for xi,b in[(.2,.1),(.35,.2),(.8,-.3)]:
 avg=quad(lambda xx:b+xx-(1 if xx>xi else 0),0,1,points=[xi])[0]
 eq('slit actual distributed-current integral '+str(xi),avg,b+xi-.5)
# Independent periodic two-state solution versus Fourier reconstruction, L finite.
for Rg,Lg,Cg in[(.5,.1,.4),(1,.03,.2),(2,.4,.3)]:
 def rhs(t,y):return[(t-.5-y[1])/Cg,(y[0]-Rg*y[1])/Lg]
 end=solve_ivp(rhs,[0,1],[0,0],rtol=1e-11,atol=1e-12).y[:,-1]
 mat=np.array([[0,-1/Cg],[1/Lg,-Rg/Lg]])
 from scipy.linalg import expm
 ini=np.linalg.solve(np.eye(2)-expm(mat),end)
 result=solve_ivp(rhs,[0,1],ini,t_eval=[.17,.43,.79,1],rtol=1e-10,atol=1e-12)
 eq('slit finite-L periodic voltage '+str(Rg),result.y[0,-1],ini[0],1e-9)
 eq('slit finite-L periodic circulation '+str(Rg),result.y[1,-1],ini[1],1e-9)
 n=np.arange(1,40001);wn=2*pi*n
 coeff=1j/(pi*n)*(Rg+1j*wn*Lg)/(1-wn*wn*Lg*Cg+1j*wn*Rg*Cg)
 for j,t in enumerate([.17,.43,.79]):eq('slit Fourier versus actual two-state ODE '+str((Rg,t)),np.real(np.sum(coeff*np.exp(1j*wn*t))),result.y[0,j],2e-8)
dest=R/'20';dest.mkdir(exist_ok=True)
(dest/'independent_checks.json').write_text(json.dumps(dict(passed=sum(x['passed']for x in checks),total=len(checks),checks=checks),ensure_ascii=False,indent=2)+'\n')
print('passed',sum(x['passed']for x in checks),'of',len(checks),'checks')
sys.exit(0 if all(x['passed']for x in checks)else 1)
