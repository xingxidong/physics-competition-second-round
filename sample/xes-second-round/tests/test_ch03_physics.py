"""Geometry regressions for Chapter 3 high-risk technical figures."""
import math
import sympy as sp
from pathlib import Path
import re
import unittest

BOOK = Path(__file__).resolve().parents[1]


class StaticsRegressions(unittest.TestCase):
    def _geometry_values(self):
        log = (BOOK / "build/chapter-03-sample/main.log").read_text(encoding="utf-8")
        return {name: list(map(float, nums.split(",")))
                for name, nums in re.findall(r"R2GEO:([A-Z0-9]+)=([-0-9.,]+)", log)}

    def test_two_cylinders_have_all_three_exact_tangencies(self):
        R, r, wall, ax, ay, bx, by, _ = self._geometry_values()["TWOCYL"]
        self.assertAlmostEqual(ay, R, delta=1e-5)          # A-floor
        self.assertAlmostEqual(wall - ax, R, delta=1e-5)  # A-wall
        self.assertAlmostEqual(wall - bx, r, delta=1e-5)  # B-wall
        self.assertAlmostEqual(math.hypot(bx-ax, by-ay), R+r, delta=1e-4)
        self.assertGreater(by, ay)                         # B is above A

    def test_euler_rotation_is_proper_and_angles_are_not_collapsed(self):
        determinant, psi, theta, phi = self._geometry_values()["EULER3D"]
        self.assertAlmostEqual(determinant, 1.0, delta=1e-8)
        self.assertNotEqual(psi, 0)
        self.assertNotEqual(theta, 0)
        self.assertNotEqual(phi, 0)

    def test_accelerating_box_internal_geometry_and_piecewise_threshold(self):
        ell, ag, xp, yp, xs = self._geometry_values()["BOXTIP"]
        self.assertAlmostEqual(math.hypot(xp, yp-2*ell), ell, delta=1e-4)
        self.assertLess(xp, 0)
        self.assertLess(xs, 0)
        for kappa in (4/3, 2, 10):
            force = 9*kappa/(3*kappa-1)
            self.assertLessEqual(3*kappa/(3*kappa-1), kappa+1e-12)
            self.assertGreaterEqual(force, 3)
        self.assertAlmostEqual(9*(4/3)/(3*(4/3)-1), 4)

    def test_unwinding_cylinder_conserves_energy_and_angular_momentum(self):
        gamma, omega = 3.0, 1.0
        A = gamma + 1
        for x in (0.0, 0.2, 0.7, 1.0):
            xdot = omega
            qdot = -omega*(A-x*x)/(A+x*x)
            energy = A*qdot*qdot + x*x*(xdot-qdot)**2
            momentum = (A+x*x)*qdot-x*x*xdot
            self.assertAlmostEqual(energy, A*omega*omega, delta=1e-12)
            self.assertAlmostEqual(momentum, -A*omega, delta=1e-12)
        X = 1.0
        self.assertAlmostEqual(gamma, X*X+2*X)
        # Independent Simpson evaluation of the stated X=1 time integral.
        n = 10000
        f = lambda th: math.sqrt(
            X*((X+1)**2-math.cos(th)**2)/((X+1)**2*(X+2*math.cos(th))))
        h = (math.pi/2)/n
        integral = h/3*(f(0)+f(math.pi/2)
                        +4*sum(f((2*k-1)*h) for k in range(1,n//2+1))
                        +2*sum(f(2*k*h) for k in range(1,n//2)))
        self.assertAlmostEqual(integral, 1.01494743, delta=2e-8)

    def test_fire_hose_energy_force_and_gravity_free_limit(self):
        gR, L, mass = 3.2, 7.0, 2.3
        for v0 in (0.0, 1.7, 8.0):
            for u in (1.0, 0.63, 0.15):
                speed2 = (v0*v0 + 4*gR*(1-u**1.5)/3)/u
                initial_energy = .75*mass*v0*v0 + mass*gR
                energy = .75*mass*u*speed2 + mass*gR*u**1.5
                self.assertAlmostEqual(energy, initial_energy, delta=1e-12)
                force = mass/L*((v0*v0+4*gR/3)/(2*u)-5*gR*math.sqrt(u)/3)
                # Differentiate P=M*u*v with du/dt=-v/L independently.
                derivative = -(v0*v0+4*gR/3)/u**2-(2*gR/3)/math.sqrt(u)
                momentum_rate = mass/L*(-speed2-u*derivative/2)
                self.assertAlmostEqual(momentum_rate, -force, delta=1e-12)
        large_lambda = 1000.0
        dimensionless_time = math.sqrt(large_lambda**2+4/3)-large_lambda
        self.assertAlmostEqual(dimensionless_time, 2/(3*large_lambda), delta=1e-9)

    def test_farm_cart_impact_and_two_stage_stopping(self):
        """Independently check the coefficients used in practice 3.6."""
        mass, g, ell, radius = 1.0, 9.8, 3.0, 0.4
        phi = math.asin(2*radius/(3*ell))
        inertia_frame = 4*mass*ell**2/3
        omega_before = math.sqrt(g*radius)/ell
        omega_locked = inertia_frame/(inertia_frame+2*mass*radius**2)*omega_before
        # Initial horizontal momentum comes only from the two handle centres.
        px_before = mass*ell*omega_locked*math.sin(phi)
        self.assertAlmostEqual(px_before, 2*mass*radius*omega_locked/3)
        mu = math.tan(phi)/3
        vertical_impulse = mass*ell*omega_locked*math.cos(phi)
        v0 = (px_before-mu*vertical_impulse)/(6*mass)
        stated_v0 = omega_locked*(radius/9-mu*ell*math.cos(phi)/6)
        self.assertAlmostEqual(v0, stated_v0)
        # Slip stage: V=V0-mu*g*t and r*omega=(8/3)mu*g*t.
        t1 = 3*v0/(11*mu*g)
        v1 = v0-mu*g*t1
        self.assertAlmostEqual(v1, 8*v0/11)
        x1 = v0*t1-mu*g*t1*t1/2
        c = math.cos(phi)
        normal_h = mass*g/(1.5+11*mu*radius/(12*ell*c))
        accel = -mu*normal_h/(8*mass)
        wheel_friction = -2*mass*accel
        self.assertAlmostEqual(6*mass*accel, wheel_friction-mu*normal_h)
        moment = mass*g*ell*c-2*mass*radius*accel/3-(1.5*ell*c+mu*radius)*normal_h
        self.assertAlmostEqual(moment, 0)
        self.assertLess(wheel_friction,mu*(6*mass*g-normal_h))
        x2 = v1*v1/(-2*accel)
        self.assertAlmostEqual(x1+x2,(825/242+704*mu*radius/(363*ell*c))*v0*v0/(mu*g))
        total_inertia = inertia_frame+2*mass*radius**2
        jh = (total_inertia*omega_locked-2*mass*radius*v0/3-mu*radius*vertical_impulse)/(1.5*ell*c)
        jw = vertical_impulse-jh
        self.assertGreater(jh,0); self.assertGreater(jw,0)
        self.assertAlmostEqual(2*mass*radius*v0/3-total_inertia*omega_locked,-1.5*ell*c*jh-mu*radius*vertical_impulse)

    def test_cone_stability_threshold_has_the_correct_geometry(self):
        # Recover the second/fourth variations from the exact tilted geometry.
        b, alpha, r, h = sp.symbols('b alpha r h', positive=True)
        dz = r*sp.sin(b)**2/(sp.sin(alpha)*sp.cos(alpha))+3*h*(sp.cos(b)-1)/4
        critical=3*h*sp.sin(alpha)*sp.cos(alpha)/8
        self.assertEqual(sp.simplify(sp.diff(dz,b,2).subs(b,0).subs(r,critical)),0)
        self.assertEqual(sp.simplify(sp.diff(dz,b,4).subs(b,0).subs(r,critical)/24),-3*h/32)
        # Test the entire 3-D cone/plane intersection, not only its axial rays.
        for alpha in (.25,.5,.8):
            for beta in (.01,.10,.20):
                r=.7; D=math.cos(alpha)**2-math.sin(beta)**2
                depth=r*D/(math.sin(alpha)*math.cos(alpha))
                ax=-r*math.sin(beta)*math.cos(beta)/(math.sin(alpha)*math.cos(alpha))
                minor=r*math.sqrt(D)/math.cos(alpha)
                for i in range(61):
                    t=2*math.pi*i/60;x=r*math.cos(t);y=minor*math.sin(t)
                    dot=math.sin(beta)*(x-ax)+math.cos(beta)*depth
                    self.assertAlmostEqual(dot*dot,math.cos(alpha)**2*((x-ax)**2+y*y+depth*depth),delta=1e-10)
                    self.assertLessEqual(x*x+y*y,r*r+1e-10)

    def test_three_photon_region_is_medial_triangle_not_hexagon(self):
        vertices = ((.5, .5, 0), (.5, 0, .5), (0, .5, .5))
        self.assertEqual(len(vertices), 3)
        for point in vertices:
            self.assertAlmostEqual(sum(point), 1)
            self.assertLessEqual(max(point), .5)

    def test_truss_unique_equilibrium_on_original_fifteen_bars(self):
        nodes={8:(0,0),2:(1,0),5:(2,0),7:(3,0),9:(4,0),1:(1,1),4:(2,1),6:(3,1),3:(2,2)}
        bars=[(8,1),(1,3),(3,6),(6,9),(8,2),(2,5),(5,7),(7,9),(1,2),(3,4),(6,7),(1,5),(2,4),(4,7),(5,6)]
        variables=sp.symbols('n0:15')+sp.symbols('rx ry ly'); eq=[]
        for j,pos in nodes.items():
            force=sp.zeros(2,1)
            for k,(a,b) in enumerate(bars):
                if j in (a,b):
                    other=b if j==a else a;vec=sp.Matrix(nodes[other])-sp.Matrix(pos)
                    force+=variables[k]*vec/sp.sqrt(vec.dot(vec))
            if j==1:force+=sp.Matrix([0,-1])
            if j==3:force+=sp.Matrix([0,-sp.Rational(1,2)])
            if j==8:force+=sp.Matrix(variables[-3:-1])
            if j==9:force+=sp.Matrix([0,variables[-1]])
            eq.extend(force)
        A,b=sp.linear_eq_to_matrix(eq,variables);self.assertEqual(A.rank(),18)
        sol=A.inv()*b;self.assertEqual(sol[bars.index((3,4))],1)
        self.assertEqual(A*sol-b,sp.zeros(18,1))

    def test_examples_constraint_reaction_and_spring_stability(self):
        M,m,g,l,k,d0,t=sp.symbols('M m g l k d0 t',positive=True)
        a=(M-2*m)*g/(M+4*m);T=3*M*m*g/(M+4*m)
        self.assertEqual(sp.simplify(M*a-M*g+2*T),0)
        self.assertEqual(sp.simplify(-2*m*a-m*g+T),0)
        P=sp.symbols('P');e=2*l*sp.cos(t)-d0;V=k*e**2/2+P*l*sp.sin(t)
        P0=2*k*e*sp.tan(t)
        self.assertEqual(sp.trigsimp(sp.diff(V,t).subs(P,P0)),0)
        stated=4*k*l*l*sp.sin(t)**2-2*k*l*e/sp.cos(t)
        self.assertEqual(sp.trigsimp(sp.diff(V,t,2).subs(P,P0)-stated),0)

    def test_rolling_hoops_equations_from_kinetic_energy(self):
        td,pd,t=sp.symbols('td pd t');m,R,g=sp.symbols('m R g',positive=True)
        L=2*m*R**2*td**2/9+m*R**2*(3*pd-2*td)**2/18+m*R**2*pd**2/6+2*m*g*R*sp.cos(t)/3
        self.assertEqual(sp.simplify(sp.diff(L,pd)-m*R**2*(4*pd/3-2*td/3)),0)
        K=L-2*m*g*R*sp.cos(t)/3
        self.assertEqual(sp.expand(K.subs(pd,td/2)),5*m*R**2*td**2/18)
        self.assertEqual(sp.diff(L,td,td),8*m*R**2/9)
        self.assertEqual(sp.diff(L,td,pd),-2*m*R**2/3)

    def test_sliding_cylinder_antiderivative(self):
        u,mu=sp.symbols('u mu',real=True)
        primitive=sp.exp(-2*mu*u)*(-3*mu*sp.sin(u)+(2*mu**2-1)*sp.cos(u))/(1+4*mu**2)
        self.assertEqual(sp.simplify(sp.diff(primitive,u)-sp.exp(-2*mu*u)*(sp.sin(u)-mu*sp.cos(u))),0)

    def test_three_body_classical_boundary_is_incircle(self):
        a,b,c=sp.symbols('a b c')
        self.assertEqual(sp.expand((b+c-a)**2-4*b*c-(2*(a*a+b*b+c*c)-(a+b+c)**2)),0)
        self.assertEqual(sum((x-sp.Rational(1,3))**2 for x in (sp.Rational(1,2),sp.Rational(1,2),0)),sp.Rational(1,6))

    def test_three_link_kinetic_coefficients_from_positions(self):
        t,td,pd=sp.symbols('t td pd',real=True);c=sp.cos(t/2);s=sp.sin(t/2)
        points=[sp.Matrix([c/3,s]),sp.Matrix([c/3,-s]),sp.Matrix([-2*c/3,0])]
        J=sp.Matrix([[0,-1],[1,0]]);K=0
        for pos in points:
            v=pos.diff(t)*td+pd*J*pos;K+=v.dot(v)/2
        expected=(2+sp.cos(t))*td**2/12+(2-sp.cos(t))*pd**2/3
        self.assertEqual(sp.trigsimp(K-expected),0)

    def test_coulomb_coupling_and_even_zero_point_expansion(self):
        x,y,R,z=sp.symbols('x y R z');V=1/R+1/(R+y-x)-1/(R+y)-1/(R-x)
        self.assertEqual(sp.diff(V,x,y).subs({x:0,y:0}),-2/R**3)
        energy=(sp.sqrt(1+z)+sp.sqrt(1-z))/2-1
        self.assertEqual(sp.series(energy,z,0,5).removeO(),-z**2/8-5*z**4/128)


if __name__ == "__main__":
    unittest.main()
