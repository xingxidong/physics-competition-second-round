"""Editable dimensionless Lorentz and radiation-reaction plot data."""
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
x=np.linspace(.02,2.4,1191);g=.12;f=.12
chi=f/(1-x*x-1j*g*x);n=np.sqrt(1+chi)
np.savetxt(P/'lorentz.dat',np.column_stack([x,(1+chi).real,chi.imag,n.real,n.imag]),header='w er ei n kappa',comments='',fmt='%.10g')
d=np.linspace(-4,4,401)
np.savetxt(P/'line.dat',np.column_stack([d,1/(1+4*d*d)]),header='d L',comments='',fmt='%.10g')
t=np.linspace(-2,2,501);a=np.where(t<0,np.exp(t/.2)*(1-np.exp(-5)),np.where(t<1,1-np.exp((t-1)/.2),0))
np.savetxt(P/'pulse.dat',np.column_stack([t,a]),header='t a',comments='',fmt='%.10g')
th=np.linspace(0,360,721)
np.savetxt(P/'angular.dat',np.column_stack([th,np.sin(np.deg2rad(th))**2,(1+np.cos(np.deg2rad(th))**2)/2]),header='theta dipole natural',comments='',fmt='%.10g')
print('Generated 4 plot tables.')
