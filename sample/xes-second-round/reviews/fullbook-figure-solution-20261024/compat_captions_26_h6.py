"""One-use: retain reviewed figure IDs, bind them in the caption paragraph."""
from pathlib import Path
import difflib
B=Path(__file__).resolve().parent.parents[1]
print('*** Begin Patch')
targets=[(B/'chapters'/f'ch{k}-diagrams.tex','r2ch'+k)for k in ['26','27','28']]
targets +=[(B/'advanced'/f'h{k}-diagrams.tex','h'+str(k))for k in range(1,7)]
for p,prefix in targets:
 old=p.read_text();needle=r'\bookcaption{#3}\label{'+prefix+':fig:#1}'
 assert old.count(needle)==1,(p,old.count(needle))
 t=old.replace(needle,r'\bookcaption{#3\label{'+prefix+':fig:#1}}')
 print('*** Update File: '+str(p))
 for z in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=1))[2:]:print('@@'if z.startswith('@@')else z)
for k in ['26','27']:
 p=B/'chapters'/f'ch{k}.tex';old=p.read_text();t=old.replace(r'\RenewDocumentEnvironment{solution}{+b}{\par\smallskip',r'\RenewDocumentEnvironment{solution}{+b}{\par\nobreak\smallskip')
 print('*** Update File: '+str(p))
 for z in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=1))[2:]:print('@@'if z.startswith('@@')else z)
print('*** End Patch')
