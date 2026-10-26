"""Fetch official CIE tables, verify published MD5, derive editable plot data."""
from pathlib import Path
import urllib.request,json,hashlib,csv,math
import numpy as np
H=Path(__file__).resolve().parent;B=H.parents[1];A=B/'assets/ch23';A.mkdir(parents=True,exist_ok=True)
sets={
 'CIE_xyz_1931_2deg.csv':'17cca777db64b17170f06f67ce9d3ab7',
 'CIE_lms_cf_2deg.csv':'dba2e9d1f5e6667575aa069832159510',
 'CIE_sle_photopic.csv':'f389958555461a7d9a7562145e8ca9c0',
 'CIE_sle_scotopic.csv':'3e45714a429d02e5d1f2a752226d7698'}
records={}
for name,md5 in sets.items():
    url='https://files.cie.co.at/Publications-datasets/'+name
    data=(A/name).read_bytes() if (A/name).exists() else urllib.request.urlopen(url,timeout=45).read()
    assert hashlib.md5(data).hexdigest()==md5,name
    (A/name).write_bytes(data)
    meta=(A/(name+'_metadata.json')).read_bytes() if (A/(name+'_metadata.json')).exists() else urllib.request.urlopen(url+'_metadata.json',timeout=45).read()
    (A/(name+'_metadata.json')).write_bytes(meta)
    records[name]=dict(url=url,md5=md5,sha256=hashlib.sha256(data).hexdigest(),metadata=json.loads(meta))
xyz=np.genfromtxt(A/'CIE_xyz_1931_2deg.csv',delimiter=',')
lms=np.genfromtxt(A/'CIE_lms_cf_2deg.csv',delimiter=',')
vp=np.genfromtxt(A/'CIE_sle_photopic.csv',delimiter=',')
vs=np.genfromtxt(A/'CIE_sle_scotopic.csv',delimiter=',')
def interp(x,t,j):return np.interp(x,t[:,0],np.nan_to_num(t[:,j]),left=0,right=0)
grid=xyz[:,0]
lines=['lambda xbar ybar zbar x y V Vprime L M S']
for row in xyz:
    w,x,y,z=row;s=x+y+z
    vals=[w,x,y,z,x/s,y/s,interp(w,vp,1),interp(w,vs,1),*[interp(w,lms,j) for j in [1,2,3]]]
    lines.append(' '.join(f'{q:.12g}' for q in vals))
(A/'cie-plot.dat').write_text('\n'.join(lines)+'\n')
# Planckian locus: integrate spectral radiance against the official 1 nm CMFs.
lines=['T x y']
for T in [1000,1500,2000,2500,3000,3500,4000,5000,6500,8000,10000,15000,25000]:
    lam=grid*1e-9;power=lam**-5/np.expm1(.014387768775039337/(lam*T))
    trist=np.trapezoid(xyz[:,1:]*power[:,None],grid,axis=0);xy=trist[:2]/sum(trist)
    lines.append(f'{T} {xy[0]:.12g} {xy[1]:.12g}')
(A/'planck.dat').write_text('\n'.join(lines)+'\n')
(A/'planck-path.dat').write_text('\n'.join(' '.join(line.split()[1:]) for line in lines[1:])+'\n')
(A/'locus-path.dat').write_text('\n'.join(f'{r[1]/sum(r[1:]):.12g} {r[2]/sum(r[1:]):.12g}' for r in xyz if 380<=r[0]<=700 and int(r[0])%2==0)+'\n')
# Retain every original 5 nm V(lambda) entry, extended to 780 nm.
waves=list(range(380,781,5));rows=[]
for off in range(0,len(waves),3):
    row=[]
    for w in waves[off:off+3]:row += [str(w),f'{interp(w,vp,1):.6g}']
    while len(row)<6:row+=['','']
    rows.append(' & '.join(row)+r' \\')
header=r'''\begin{longtable}{rr@{\qquad}rr@{\qquad}rr}
\caption{亮视觉$V(\lambda)$，波长单位nm。}\\
\toprule$\lambda$&$V$&$\lambda$&$V$&$\lambda$&$V$\\\midrule\endfirsthead
\toprule$\lambda$&$V$&$\lambda$&$V$&$\lambda$&$V$\\\midrule\endhead
'''
(A/'v-table.tex').write_text(header+'\n'.join(rows)+'\n'+r'\bottomrule\end{longtable}'+'\n')
# Chromaticity diagram is an editable TikZ triangulation. Interior colours are illustrative.
cmf={int(r[0]):r[1:] for r in xyz}
points=[(w,*(cmf[w][:2]/sum(cmf[w]))) for w in range(380,701,5)]
def rgb(X,Y,Z):
    v=np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.204,1.057]])@np.array([X,Y,Z])
    v=np.maximum(v,0);v=v/max(max(v),1e-12);v=np.where(v<=.0031308,12.92*v,1.055*v**(1/2.4)-.055)
    return ','.join(f'{a:.5f}' for a in v)
lines=[]
for j,((w,x,y),(w2,x2,y2)) in enumerate(zip(points,points[1:]+points[:1])):
    X,Y,Z=cmf[w]/sum(cmf[w]);color=rgb(X,Y,Z)
    lines += [f'\\definecolor{{OIcol{j}}}{{rgb}}{{{color}}}',f'\\fill[OIcol{j},opacity=.30](.333333,.333333)--({x:.9f},{y:.9f})--({x2:.9f},{y2:.9f})--cycle;']
(A/'chromatic-fill.tex').write_text('\n'.join(lines)+'\n')
curves=[]
for b in [.5,.7,.9,1,1.15,1.35,1.6]:
    if b>1:
        theta=np.linspace(0,2*np.pi,361);rr=np.sqrt(np.cos(2*theta)+np.sqrt(b**4-np.sin(2*theta)**2))
        parts=[np.column_stack([rr*np.cos(theta),rr*np.sin(theta)])]
    else:
        angle=np.arcsin(b*b)/2;theta=np.linspace(-angle,angle,181)
        root=np.sqrt(np.maximum(0,b**4-np.sin(2*theta)**2))
        outer=np.sqrt(np.maximum(0,np.cos(2*theta)+root));inner=np.sqrt(np.maximum(0,np.cos(2*theta)-root))
        xy=np.column_stack([outer*np.cos(theta),outer*np.sin(theta)])
        back=np.column_stack([inner*np.cos(theta[::-1]),inner*np.sin(theta[::-1])])
        # inner radii must reverse together with their angles.
        back=np.column_stack([inner[::-1]*np.cos(theta[::-1]),inner[::-1]*np.sin(theta[::-1])])
        xy=np.vstack([xy,back]);parts=[xy,-xy]
    for xy in parts:curves.append('\\draw[red!60!black,thin]plot coordinates{'+''.join(f'({x:.6f},{y:.6f})' for x,y in xy)+'}--cycle;')
(A/'cassini-paths.tex').write_text('\n'.join(curves)+'\n')
(H/'data_sources.json').write_text(json.dumps(dict(status='verified',retrieved_on='2026-10-23',datasets=records,
    derived={str(p.relative_to(B)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(A.iterdir())}),ensure_ascii=False,indent=2)+'\n')
print('Four official CIE tables verified; editable curve, chromaticity and V-table data generated.')
