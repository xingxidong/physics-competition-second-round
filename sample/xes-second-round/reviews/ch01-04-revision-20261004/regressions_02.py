"""Numerical residuals for added examples and selected expanded derivations."""
from pathlib import Path
import math,json,unittest
HERE=Path(__file__).resolve().parent
class ExpandedDynamics(unittest.TestCase):
 def test_suspended_ball(self):
  for a in (.01,2.,30.):
   m,g=2.3,9.8;th=math.atan(a/g);t=m*math.hypot(g,a)
   self.assertAlmostEqual(t*math.sin(th),m*a);self.assertAlmostEqual(t*math.cos(th),m*g)
 def test_block_board_impulse_work(self):
  for m,M in ((1.,3.),(7.,.4)):
   u,mu,g=4.,.2,9.8;t=M*u/(mu*g*(M+m));vm=u-mu*g*t;vb=mu*m*g*t/M
   xm=u*t-mu*g*t*t/2;xb=mu*m*g*t*t/(2*M)
   self.assertAlmostEqual(vm,vb);self.assertAlmostEqual(m*vm+M*vb,m*u)
   loss=(m*u*u-m*vm*vm-M*vb*vb)/2
   self.assertAlmostEqual(loss,mu*m*g*(xm-xb));self.assertAlmostEqual(loss,m*M*u*u/(2*(M+m)))
 def test_central_pull_work_by_quadrature(self):
  m,r0,r1,v0=2.,3.,1.2,4.;L=m*r0*v0;n=10000;dx=(r0-r1)/n
  work=sum(L*L/(m*(r1+(i+.5)*dx)**3)*dx for i in range(n))
  self.assertAlmostEqual(work,m*v0*v0*((r0/r1)**2-1)/2,delta=2e-6)
 def test_circular_track_contact(self):
  m,g,R=2.,9.8,1.3;v0=math.sqrt(5*g*R)
  for j in range(101):
   th=j*math.pi/100;v2=v0*v0-2*g*R*(1-math.cos(th));N=m*(v0*v0/R-2*g+3*g*math.cos(th))
   self.assertGreaterEqual(N,-1e-12);self.assertAlmostEqual(N-m*g*math.cos(th),m*v2/R)
  self.assertAlmostEqual(N,0,delta=1e-12)
 def test_quartic_time_average_independent_trajectory(self):
  # Integrate x''=-x^3 from x=1,v=0 until x crosses 0 (one quarter period).
  x,v,t,Tint,Vint=1.,0.,0.,0.,0.;h=0.0002
  while x>0:
   k1=(v,-x**3);k2=(v+h*k1[1]/2,-(x+h*k1[0]/2)**3)
   k3=(v+h*k2[1]/2,-(x+h*k2[0]/2)**3);k4=(v+h*k3[1],-(x+h*k3[0])**3)
   xn=x+h*(k1[0]+2*k2[0]+2*k3[0]+k4[0])/6;vn=v+h*(k1[1]+2*k2[1]+2*k3[1]+k4[1])/6
   dt=h if xn>=0 else h*x/(x-xn)
   Tint+=dt*(v*v+vn*vn)/4;Vint+=dt*(x**4+max(0,xn)**4)/8;t+=dt;x,v=xn,vn
  self.assertAlmostEqual(Tint/t,.25*2/3,delta=2e-8);self.assertAlmostEqual(Vint/t,.25/3,delta=2e-8)
 def test_hinged_rod_impulse_from_integrated_mass(self):
  for m,M in ((.2,6.),(3.,.5)):
   l,u=1.7,4.;w=m*u/((M/3+m)*l);n=10000;ds=l/n
   Pr=sum(M/l*w*(i+.5)*ds*ds for i in range(n))
   Lr=sum(M/l*w*((i+.5)*ds)**2*ds for i in range(n))
   self.assertAlmostEqual(Lr+m*l*l*w,m*u*l,delta=1e-7)
   J=Pr+m*l*w-m*u;self.assertAlmostEqual(J,m*u*M/(6*(M/3+m)))
   Kr=sum(.5*M/l*(w*(i+.5)*ds)**2*ds for i in range(n))
   self.assertAlmostEqual(.5*m*u*u-Kr-.5*m*(w*l)**2,.5*m*u*u*(M/3)/(M/3+m),delta=1e-7)
 def test_collision_matrix_rotation(self):
  for k in (2.,100.,1000.):
   x,y=.8,.6;xp=((1-k)*x+2*math.sqrt(k)*y)/(1+k);yp=(2*math.sqrt(k)*x+(k-1)*y)/(1+k)
   a=2*math.atan(1/math.sqrt(k));self.assertAlmostEqual(-xp,x*math.cos(a)-y*math.sin(a));self.assertAlmostEqual(yp,x*math.sin(a)+y*math.cos(a))
   self.assertAlmostEqual(xp*xp+yp*yp,x*x+y*y)
 def test_magnetic_characteristic_polynomial(self):
  m,I,J,qB=2.,3.,5.,9.;A=m*m;B=qB*qB-m*(I+J);C=I*J
  for z in ((-B+math.sqrt(B*B-4*A*C))/(2*A),(-B-math.sqrt(B*B-4*A*C))/(2*A)):
   self.assertLess(z,0);self.assertAlmostEqual((m*z-I)*(m*z-J)+qB*qB*z,0)
if __name__=='__main__':
 run=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(ExpandedDynamics))
 (HERE/'ch02_regressions.json').write_text(json.dumps(dict(status='passed' if run.wasSuccessful() else 'failed',new_numerical_tests=run.testsRun,scope='六道新增例题及碰撞矩阵、磁稳定特征方程；不以这些数值检查替代全部理论证明。'),ensure_ascii=False,indent=2)+'\n')
 assert run.wasSuccessful()
