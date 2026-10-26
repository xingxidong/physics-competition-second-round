from pathlib import Path
import math as m,json
R=Path('/Users/dongxingxi/Documents/物理竞赛一轮资料/sample/xes-second-round/reviews/ch01-solutions-expanded-20261004')
checks=[]
def near(name,a,b,tol=3e-5):
 if not isinstance(a,(tuple,list)):a,b=[a],[b]
 err=max(abs(x-y)/(1+abs(y)) for x,y in zip(a,b));assert err<tol,(name,a,b,err)
 checks.append({'check':name,'relative_error':err,'tolerance':tol})
def deriv(f,t,h=1e-5):return (f(t+h)-f(t-h))/(2*h)
def dd(f,t,h=1e-4):return (f(t+h)-2*f(t)+f(t-h))/h**2
# The moving basis result is compared with derivatives of fixed Cartesian coordinates.
# e=(-sin theta, cos theta), n=(cos theta,sin theta).
a=.7;th=lambda t:.3*t+.2*t*t;b=lambda t:1.4+.5*t+.1*t*t
pos=lambda t:(-b(t)*m.sin(th(t))+a*m.cos(th(t)),b(t)*m.cos(th(t))+a*m.sin(th(t)))
for t in [0,.4,1.3]:
 O=.3+.4*t;Od=.4;bd=.5+.2*t;B=b(t);T=th(t)
 an=-2*bd*O-B*Od-a*O*O;ae=.2+a*Od-B*O*O
 near('练1.16 moving basis acceleration '+str(t),[dd(lambda z:pos(z)[i],t) for i in range(2)],[an*m.cos(T)-ae*m.sin(T),an*m.sin(T)+ae*m.cos(T)])
# Non-slip contact, using independent geometry of circle and tangent.
for ph in [.25,.6,1.05]:
 r=1.3;v=2.2;t=(m.cos(ph),m.sin(ph));OP=(-r*m.sin(ph),r*m.cos(ph))
 om=-v/r;vp=(v-om*OP[1],om*OP[0]);phd=v/r*(1/m.cos(ph)-1)
 Adot=v+r/2/m.sin(ph/2)**2*phd;AP=r/m.tan(ph/2)
 vr=(Adot-phd*AP*t[1],phd*AP*t[0])
 near('练1.13 both components of contact velocity '+str(ph),vp,vr)
 # Ground-centre distance, AP tangent, and two equal tangent lengths.
 O=(AP,r);P=(AP*t[0],AP*t[1])
 near('练1.13 half-angle tangent geometry '+str(ph),[(P[0]-O[0])*t[0]+(P[1]-O[1])*t[1],m.dist(P,O)],[0,r])
# Landing formulas independently differentiated, and spatial relation checked.
for t in [0,.3,2,5]:
 be=.2;v0=3;v=lambda t:v0/(1+be*v0*t);x=lambda t:m.log1p(be*v0*t)/be
 near('练1.9 time and position equations '+str(t),[deriv(v,t),deriv(x,t),v0*m.exp(-be*x(t))],[-be*v(t)**2,v(t),v(t)])
# Resonant integral with direct ODE and initial data.
tau=.7;k=12;g=9.8
v=lambda t:k*t*m.exp(-t/tau)-g*tau*(1-m.exp(-t/tau))
y=lambda t:k*tau*tau*(1-(1+t/tau)*m.exp(-t/tau))-g*tau*(t-tau*(1-m.exp(-t/tau)))
for t in [0,.2,.8]:near('练1.9 resonant branch '+str(t),[deriv(v,t),deriv(y,t)],[k*m.exp(-t/tau)-v(t)/tau-g,v(t)])
# Restricted angle boundary, including branch switches and equal-angle case.
for p1,p2 in [(.4,1.7),(1,2),(1.2,1.2)]:
 for x in [.2,1,2/(p1+p2),3,6]:
  f=lambda p:x*p-.5*x*x*(1+p*p)
  best=min(p2,max(p1,1/x));xmin=2/(p1+p2)
  lower=f(p1) if x<=xmin else f(p2)
  vals=[f(p1+(p2-p1)*i/20000) for i in range(20001)]
  near('例1.3 bounded-angle extrema '+str((p1,p2,x)),[max(vals),min(vals)],[f(best),lower],1e-7)
# Drawing: actual chosen points fit circles and directions.
A=(0,0);O=(2.07846,1.2);P=(1.03923,1.8)
near('rolling drawing tangent',[(P[0]-O[0])*.5+(P[1]-O[1])*m.sqrt(3)/2,m.dist(P,O)],[0,1.2])
# New explicit position-only acceleration matches speed-time identity.
ell,b0,c=2.7,.4,1.1
for x in [0,.8,2.5]:
 q=x/ell;s=ell/2*(q*m.sqrt(1+q*q)+m.asinh(q));t=(m.sqrt(c*c+4*b0*s)-c)/(2*b0)
 near('例1.5 arc inversion '+str(x),[b0*t*t+c*t,(2*b0*t+c)**2],[s,c*c+4*b0*s])
(R/'expansion_checks.json').write_text(json.dumps({'status':'passed','checks':checks},ensure_ascii=False,indent=2)+'\n')
print(len(checks),'expansion checks passed')
