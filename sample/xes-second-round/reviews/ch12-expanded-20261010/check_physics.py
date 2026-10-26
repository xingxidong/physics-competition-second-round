"""Numerical quadratures, conservation and equilibrium checks, independent of TeX."""
from pathlib import Path
import json, math
import numpy as np
from scipy.integrate import quad
from scipy.optimize import root, brentq
HERE=Path(__file__).resolve().parent
R=8.314462618;kB=1.380649e-23;checks=[]
def near(name,value,expected,rtol=3e-5,atol=1e-9):
 passed=math.isclose(float(value),float(expected),rel_tol=rtol,abs_tol=atol)
 checks.append(dict(name=name,value=float(value),expected=float(expected),passed=passed))
 assert passed,(name,value,expected)
def condition(name,passed):
 checks.append(dict(name=name,passed=bool(passed)));assert passed,name

# Ice calorimetry: final-state enthalpy independently balances initial enthalpy.
Tf=(.5*4180*40-.2*2100*10-.2*334000)/(.7*4180)
near('example1 temperature',Tf,4.30622)
near('example1 enthalpy conservation',.7*4180*Tf-(.5*4180*40-.2*334000-.2*2100*10),0)
condition('example1 phase assumption',0<Tf<40)
vg=R*350/50000;vl=18e-6
x1=(.02/2-vl)/(vg-vl);x2=(.04/2-vl)/(vg-vl);dn=2*(x2-x1)
near('example2 x1',x1,.1715614374);near('example2 x2',x2,.3434322423)
near('example2 volume conservation',dn*(vg-vl),.02)
near('example2 latent heat',dn*40000,13749.6644)
near('example2 internal energy',dn*40000-50000*.02,12749.6644)
condition('example2 both states coexist',0<x1<x2<1)
psat=lambda T:3000*math.exp(-44000/R*(1/T-1/300))
Td=brentq(lambda T:psat(T)-1800*T/300,280,300)
near('example3 rigid dewpoint',Td,291.07249957)
near('example3 coexist at dewpoint',psat(Td),1800*Td/300)
m0=.018*1800*.02/(R*300);mf=.018*psat(280)*.02/(R*280)
near('example3 initial water grams',m0*1000,.2597882869)
near('example3 final vapor grams',mf*1000,.1315897875)
near('example3 condensed grams',(m0-mf)*1000,.1281984994)
near('example3 saturation pressure at280',psat(280),850.9653979)
condition('example3 condensed quantity valid',0<mf<m0)
ice_slope=6010/(273.15*(18e-6-19.65e-6))
near('example4 inverse melting slope',ice_slope,-13334886.48)
near('example4 melting temperature shift',2e6/ice_slope,-.1499825291)
boil=lambda p:1/(1/373.15-R/40650*math.log(p/101325))
near('example5 mountain cooker K',boil(195000),392.7755373)
near('example5 open mountain K',boil(53000),355.5635967)
condition('example5 pressure comparison',boil(53000)<boil(195000)<boil(243000))

# Maxwell solved using numerical quadrature, not the antiderivative in the answer.
tau=.85;pressure=lambda x:8*tau/(3*x-1)-3/x**2
derivative=lambda x:-24*tau/(3*x-1)**2+6/x**3
def coexist(v):
 xl,xg,p=v
 return [pressure(xl)-p,pressure(xg)-p,quad(lambda x:pressure(x)-p,xl,xg)[0]]
res=root(coexist,[.55,3.1,.5]);condition('Maxwell root converges',res.success)
xl,xg,p=res.x
near('Maxwell liquid volume',xl,.5533604584)
near('Maxwell gas volume',xg,3.1276392924)
near('Maxwell coexistence pressure',p,.5044916498)
for i,e in enumerate(coexist(res.x)):near(f'Maxwell equation residual{i}',e,0,atol=2e-9)
roots=sorted(np.roots([3*p,-(p+8*tau),9,-3]))
near('Maxwell middle root',roots[1],1.1453052057)
condition('Maxwell slopes',derivative(xl)<0<derivative(roots[1]) and derivative(xg)<0)
fraction=(1-xl)/(xg-xl);near('Maxwell lever fraction',fraction,.1735008406)
near('Maxwell lever mean volume',(1-fraction)*xl+fraction*xg,1)
g=R*300*math.log(1.01)/18e-6;radius=2*.072/g
barrier=16*math.pi*.072**3/(3*g*g)
near('nucleation radius nm',radius*1e9,104.4340297)
near('nucleation barrier joules',barrier,3.28931282e-15,atol=1e-23)
near('nucleation thermal barrier',barrier/(kB*300),794146.526)
near('nucleation derivative zero',8*math.pi*radius*.072-4*math.pi*radius**2*g,0,atol=1e-18)
condition('nucleation second derivative negative',8*math.pi*.072-8*math.pi*radius*g<0)
near('nucleation Kelvin matches ambient',math.exp(2*.072*18e-6/(radius*R*300)),1.01)
Ttr=(3754-3063)/(23.03-19.49);ptr=math.exp(19.49-3063/Ttr)
near('triple point K',Ttr,195.1977401)
near('triple pressure mmHg',ptr,44.6216859)
near('triple two vapor pressures',ptr,math.exp(23.03-3754/Ttr))
near('triple vaporization heat',3063*R,25467.199)
near('triple sublimation heat',3754*R,31212.4927)
near('triple fusion heat',(3754-3063)*R,5745.29367)

# All practice numbers and branch conditions.
near('practice1 work',.5*1e5*(R*300/1e5-20e-6),1246.16939)
near('practice1 internal energy',20000-.5*1e5*(R*300/1e5-20e-6),18753.83061)
near('practice1 entropy',20000/300,66.6666667)
dm=(.2*4180*50-.4*2100*20)/334000
near('practice2 melted mass',dm,.0748502994)
near('practice2 ice mass',.4-dm,.3251497006)
near('practice2 liquid mass',.2+dm,.2748502994)
condition('practice2 two phases',0<dm<.4)
satmass=.018*40000*.001/(R*350)
near('practice3 saturation grams',satmass*1000,.2474174161)
near('practice3 small amount pressure',(1e-4/.018)*R*350/.001,16166.999535)
condition('practice3 phase branches',.0001<satmass<.0005)
near('practice4 onset volume L',1800*.01/3000*1000,6)
near('practice4 condensed grams',.018*(1800*.01-3000*.003)/(R*300)*1000,.0649470717)
near('practice5 onset volume L',1200*.02/3000*1000,8)
near('practice5 total pressure kPa',(98800*.02/.004+3000)/1000,497)
near('practice5 condensed grams',.018*(1200*.02-3000*.004)/(R*300)*1000,.0865960956)
dew_constant=1/(1/300-R/44000*math.log(.5))
dew_rigid=brentq(lambda T:psat(T)-1500*T/300,280,300)
near('practice6 constant-pressure dew K',dew_constant,288.6574426)
near('practice6 rigid dew equation',psat(dew_rigid),1500*dew_rigid/300)
condition('practice6 dew ordering',dew_rigid<dew_constant<300)
near('practice7 partial pressure',2340-.00066*1e5*5,2010)
near('practice7 relative humidity',2010/3170,.6340694006)
near('practice7 incorrect humidity percentage',(2340-2010)/3170*100,10.4100946)
near('practice8 hydrostatic pressure',1000*9.8*5,49000)
near('practice8 curvature pressure',2*.06/.001,120)
near('practice8 boiling K',boil(100000+49000+120),384.4896401)
airT=brentq(lambda T:97000*T/300+psat(T)-200000,300,400)
flushT=brentq(lambda T:psat(T)-200000,300,420)
near('practice9 air temperature K',airT,368.8478809)
near('practice9 dry partial pressure',97000*airT/300,119260.8148)
near('practice9 vapor partial pressure',psat(airT),80739.1852)
near('practice9 pressure sum',97000*airT/300+psat(airT),200000)
near('practice9 pure vapor temperature K',flushT,393.7417407)
condition('practice9 temperature ordering',300<airT<flushT)
W=4180*quad(lambda T:1-273.15/T,273.15,373.15)[0]
Qc=418000-W
near('practice10 max work',W,61815.0646)
near('practice10 ice mass',Qc/334000,1.0664219623)
near('practice10 total entropy',4180*math.log(273.15/373.15)+Qc/273.15,0,atol=1e-9)
near('practice11 slope',10000/(500*1e-6),2e7)
near('practice11 shift',4e6/(10000/(500*1e-6)),.2)
Leff=R*math.log(4)/(1/300-1/330)
near('practice12 mean latent heat',Leff,38036.76572)
near('practice12 pressure at315 kPa',2*math.exp(Leff/R*(1/300-1/315)),4.134231132)
near('practice13 helium mean latent heat',R*math.log(760)/(1/1.2-1/4.2),92.65616329)
slope=44000*3000/(R*300**2)
near('practice14 saturation slope',slope,176.3994531)
near('practice14 latent derivative',-40-18e-6*(1-300*2.5e-4)*slope,-40.00293705)
a=.364;b=4.27e-5;vc=3*b;Tc=8*a/(27*R*b);pc=a/(27*b*b)
near('practice15 critical volume',vc,.0001281)
near('practice15 critical temperature',Tc,303.7844548)
near('practice15 critical pressure',pc,7394041.256)
near('practice15 critical Z',pc*vc/(R*Tc),.375)
near('practice15 EOS at critical',R*Tc/(vc-b)-a/vc**2,pc)
near('practice15 first derivative dimensionless',(-R*Tc/(vc-b)**2+2*a/vc**3)*vc/pc,0,atol=1e-12)
near('practice15 second derivative dimensionless',(2*R*Tc/(vc-b)**3-6*a/vc**4)*vc**2/pc,0,atol=1e-12)
badp=.6;badroots=sorted(np.roots([3*badp,-(badp+8*tau),9,-3]))
for i,expected in enumerate([.5456325054,1.4311707511,2.1343078546]):near(f'practice16 root{i}',badroots[i],expected)
condition('practice16 mechanical slopes',derivative(badroots[0])<0<derivative(badroots[1]) and derivative(badroots[2])<0)
area=quad(lambda x:pressure(x)-badp,badroots[0],badroots[-1])[0]
near('practice16 signed area',area,-.1994735371)
condition('practice16 not in chemical equilibrium',abs(area)>.1)
for radius,expected in [(1e-8,1.1095064921),(1e-7,1.0104457109)]:
 near('practice17 Kelvin ratio '+str(radius),math.exp(2*.072*18e-6/(radius*R*300)),expected)
condition('practice17 ripening direction',1.0104457109<1.05<1.1095064921)
near('practice18 Poynting ratio',math.exp(18e-6*9.9e6/(R*300)),1.0740556162)
# Verify the original potential curve and its displayed quadratic approximation.
potential=lambda x:x**(-12)-2*x**(-6)
near('potential equilibrium depth',potential(1),-1)
h=1e-5
near('potential equilibrium derivative',(potential(1+h)-potential(1-h))/(2*h),0,atol=3e-7)
near('potential second derivative',(potential(1+h)-2*potential(1)+potential(1-h))/h**2,72,rtol=2e-6)
result=dict(status='passed',count=len(checks),checks=checks)
(HERE/'physics_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('passed',len(checks),'independent calculations and physical constraints')
