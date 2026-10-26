"""Independent numerical checks; finite differences/constraints, not full proof."""
from math import *
from pathlib import Path
import json
checks=[]
def check(name, actual, expected, tol=2e-5):
    if isinstance(actual,(list,tuple)):
        error=max(abs(a-b)/(1+abs(b)) for a,b in zip(actual,expected))
    else:error=abs(actual-expected)/(1+abs(expected))
    assert error<tol,(name,actual,expected,error)
    checks.append(dict(check=name,relative_error=error,tolerance=tol))
def d(f,t,h=1e-5):return (f(t+h)-f(t-h))/(2*h)
def dd(f,t,h=1e-4):return (f(t+h)-2*f(t)+f(t-h))/h**2
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def scale(a,s):return tuple(x*s for x in a)
# E1: recover water-relative velocity along the independently parametrized curved path.
u,k,D=4,1.1,5;Vy=sqrt(u*u-(k*D/2)**2);T=D/Vy
xp=lambda t:k/(2*Vy)*(Vy*t)*(Vy*t-D)
for t in [0,T/3,T]:
    check('E1 constant water-relative speed '+str(t),hypot(d(xp,t)-k*Vy*t,Vy),u)
check('E1 endpoint and excursion',(xp(T),xp(T/2)),(0,-k*D*D/(8*Vy)))
# E4: prescribed interception endpoint and speed.
u,v,L=5,3,7;T=L/sqrt(u*u-v*v)
check('E4 interception',(hypot(L/T,v),v*T),(u,5.25))
# E2: independently differentiate the coordinate trajectory.
u,O,t=2.3,1.2,.7
check('E2 acceleration',dd(lambda t:.5*O*u*t*t,t),O*u)
# E3: recover x(t) from arc length by bisection and differentiate Cartesian position.
ell,b,c=2.7,.4,1.1
def arc(x):q=x/ell;return ell/2*(q*sqrt(1+q*q)+asinh(q))
def xpos(t):
    lo,hi=0,10
    for _ in range(70):
        mid=(lo+hi)/2
        if arc(mid)<b*t*t+c*t:lo=mid
        else:hi=mid
    return (lo+hi)/2
t=.8;x=xpos(t);q=x/ell;z=sqrt(1+q*q);an=(2*b*t+c)**2/(ell*z**3)
check('E3 Cartesian acceleration from implicit arc length',(dd(xpos,t),dd(lambda t:xpos(t)**2/(2*ell),t)),((2*b-an*q)/z,(2*b*q+an)/z))
# E5: rotating slot Cartesian second derivative.
u,O,t=1.7,1.3,.8;th=O*t
check('E5 rotating slot',(dd(lambda t:u*t*cos(O*t),t),dd(lambda t:u*t*sin(O*t),t)),(-O*O*u*t*cos(th)-2*O*u*sin(th),-O*O*u*t*sin(th)+2*O*u*cos(th)))
# E6 and E7: exact geometric positions differentiated twice.
l,u,t=6,1.4,1.2;y=sqrt(l*l-(u*t)**2)
check('E6 ladder acceleration',dd(lambda t:sqrt(l*l-(u*t)**2),t),-u*u*l*l/y**3)
h=2.2
check('E7 hoist acceleration',dd(lambda t:10-sqrt((u*t)**2+h*h),t),-u*u*h*h/((u*t)**2+h*h)**1.5)
# E8: track the SAME painted point near t=0 with accelerating wheel centre.
R,U,A=2,3,.7
for sign in [-1,1]:
    def xx(t):return U*t+.5*A*t*t+sign*R*sin((U*t+.5*A*t*t)/R)
    def yy(t):return R+sign*R*cos((U*t+.5*A*t*t)/R)
    check('E8 material point '+str(sign),(d(xx,0),d(yy,0),dd(xx,0),dd(yy,0)),((1+sign)*U,0,(1+sign)*A,-sign*U*U/R))
# E9: optimize actual angle samples, compare analytical envelope.
v0,g,x=7,9.8,2.3;p=v0*v0/(g*x);ym=v0*v0/(2*g)-g*x*x/(2*v0*v0)
f=lambda p:x*p-g*x*x/(2*v0*v0)*(1+p*p)
check('E9 envelope tangency',(f(p),d(f,p)),(ym,0));assert all(f(k/100)<=ym+1e-8 for k in range(1,1200))
# E9: finite angular interval: brute-force feasible heights vs piecewise extrema.
p1,p2=1,2
for x in [.2,1,1.4,2,2.2]:
    f=lambda p:x*p-x*x*(1+p*p)/4
    pb=p2 if x<1 else 2/x if x<=2 else p1
    values=[f(p1+(p2-p1)*i/10000) for i in range(10001)]
    check('E9 limited-angle maximum '+str(x),max(values),f(pb),1e-7)
    check('E9 limited-angle minimum '+str(x),min(values),min(f(p1),f(p2)),1e-7)
check('E9 plotted first junction',(2-1.25,1-1/4),(.75,.75))
check('E9 plotted second junction',(1-4/4,2-.5*4),(0,0))
# New exercises n01-n10.
ell,tau,t=2,3,1
check('n01 acceleration',dd(lambda t:ell*(3*(t/tau)**2-2*t/tau),t),6*ell/tau**2)
R,a0,t=2.2,1.3,1.1;th=a0*t*t/(2*R)
ax=dd(lambda t:R*cos(a0*t*t/(2*R)),t);ay=dd(lambda t:R*sin(a0*t*t/(2*R)),t)
check('n02 tangent and normal projection',(-ax*sin(th)+ay*cos(th),-ax*cos(th)-ay*sin(th)),(a0,a0*a0*t*t/R))
H,U,w,g=6,2,5,9.8;T=sqrt(2*H/g)
check('n03 landing and relative separation',(H-.5*g*T*T,U*T-(U-w)*T),(0,w*T))
L,H,u,v=5,3,1.2,.7;T=(u*L+v*H)/(u*u+v*v);r=(L-u*T,H-v*T)
check('n04 perpendicular closest vector',u*r[0]+v*r[1],0);check('n04 minimum distance',hypot(*r),abs(v*L-u*H)/hypot(u,v))
h,O,t=2,1.1,.4
check('n05 light spot acceleration',dd(lambda t:h*tan(O*t),t),2*h*O*O*tan(O*t)/cos(O*t)**2)
c,h,t=3,2,1.4;x=sqrt(c*c*t*t-h*h)
check('n06 moving intersection acceleration',dd(lambda t:sqrt(c*c*t*t-h*h),t),-c*c*h*h/x**3)
V,w,T=6,2,4
for a in [0,.4,1.1,pi/2]:
    wp=w*cos(a);wt=w*sin(a);s=sqrt(V*V-wt*wt);D=T*(V*V-w*w)/(2*s)
    check('n07 travel time angle '+str(a),D/(s+wp)+D/(s-wp),T)
R,O=2.1,1.2
for th in [.2,1.1,pi,5.8]:
    t=th/O;vx=d(lambda t:R*(O*t-sin(O*t)),t);vy=d(lambda t:R*(1-cos(O*t)),t)
    ax=dd(lambda t:R*(O*t-sin(O*t)),t);ay=dd(lambda t:R*(1-cos(O*t)),t)
    speed=hypot(vx,vy);rho=speed**3/abs(vx*ay-vy*ax)
    check('n08 curvature theta '+str(th),rho,4*R*sin(th/2),5e-5)
a,b,O,t=2.3,1.1,1.3,.8;th=O*t
check('n09 double rotation acceleration',(dd(lambda t:a*cos(O*t)+b*cos(2*O*t),t),dd(lambda t:a*sin(O*t)+b*sin(2*O*t),t)),(-O*O*(a*cos(th)+4*b*cos(2*th)),-O*O*(a*sin(th)+4*b*sin(2*th))))
# n10: independent coordinates imposed by lengths for nonconstant endpoint velocities.
yA=lambda t:2+t*t;yB=lambda t:3+sin(t);yP=lambda t:(20-yA(t))/2;yQ=lambda t:(30+yP(t)-yB(t))/2;t=.7
check('n10 two constraints',(dd(yP,t),dd(yQ,t)),(-1,-.5+.5*sin(t)))
# Existing high-risk geometry: tangent rod using exact moving circle and tangent angle.
R=4*sqrt(3);om=1.5;dist=2*R
# O is LEFT of C. Initial C=(0,0); O1=(dist,0).
def theta(t):
    qx=-R+R*cos(om*t)-dist;qy=R*sin(om*t)
    # continuous polar angle near pi, minus tangent offset asin(R/|q|)
    alpha=pi+atan(qy/qx)
    return alpha-asin(R/hypot(qx,qy))
check('o12 tangent angle derivatives',(d(theta,0),dd(theta,0)),(-.75,9*sqrt(3)/16))
check('o12 material D acceleration',(dd(lambda t:-4*cos(theta(t)),0),dd(lambda t:-4*sin(theta(t)),0)),(0,4.5))
# Rolling cone: vector acceleration independently assembled for both branches.
for sig in [-1,1]:
    W=(0,2*sig,2);beta=(-4*sig*(1-sig),0,0);ab=(0,0,1)
    check('o08 cone branch '+str(sig),add((0,-2,0),add(cross(beta,ab),cross(W,cross(W,ab)))),(0,-6+8*sig,-4))
# Screw-axis consistency from stated point data.
W=(1,-1,2);VA=(2,1,-3);r0=(1/6,7/6,1/2)
check('o09 screw-axis velocity',add(VA,cross(W,r0)),scale(W,-5/6))
# New figure geometry.
check('spiral point on curve',(.015*120*cos(2*pi/3),.015*120*sin(2*pi/3)),(-.9,1.55885),1e-5)
check('closest-distance foot lies on trajectory',.8,1+.5*(-.4))
check('closest-distance perpendicular dot',(-.4)*2+.8,0)
result={'status':'passed','checks':checks,'scope':'Selected derivatives, geometric constraints and difficult retained problems; supplements manual derivations, not full-book acceptance.'}
(Path(__file__).parent/'ch01_regressions.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(f'{len(checks)} numerical checks passed')
