"""Reproducible numerical tables; all plotting remains editable PGFPlots/TikZ."""
from pathlib import Path
import numpy as np
import mpmath as mp
def j1(x):return np.array([float(mp.besselj(1,float(t))) for t in x])
def fresnel(x):return (np.array([float(mp.fresnels(float(t))) for t in x]),np.array([float(mp.fresnelc(float(t))) for t in x]))
P=Path(__file__).resolve().parent
def save(name,header,cols):
    np.savetxt(P/name,np.column_stack(cols),header=header,comments='',fmt='%.10g')
x=np.linspace(-8,8,1001)
def airy(x):
    a=np.ones_like(x);nz=np.abs(x)>1e-12;a[nz]=(2*j1(x[nz])/x[nz])**2;return a
save('airy.dat','v I',[x,airy(x)])
save('rayleigh.dat','v left right total',[x,airy(x+3.8317059702/2),airy(x-3.8317059702/2),airy(x+3.8317059702/2)+airy(x-3.8317059702/2)])
v=np.linspace(-4,4,801);s,c=fresnel(v)
save('edge.dat','v C S I',[v,c,s,.5*((.5+c)**2+(.5+s)**2)])
u=np.linspace(-10,10,1601)
save('slit.dat','u rect phase triangle',[u,np.sinc(u/np.pi)**2,4*np.sin(u/2)**4/np.where(u==0,1,u*u),np.sinc(u/(2*np.pi))**4])
M=8
def arr(delta):
    z=sum(np.exp(1j*j*(delta-u)) for j in range(M))/M
    return np.sinc(u/(2*np.pi))**2*abs(z)**2
save('phase-grating.dat','u zero quarter half',[u,arr(0),arr(np.pi/2),arr(np.pi)])
print('Generated five editable plot tables.')
