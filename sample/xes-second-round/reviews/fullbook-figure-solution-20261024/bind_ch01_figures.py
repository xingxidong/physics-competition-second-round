from pathlib import Path
import re,difflib
R=Path(__file__).resolve().parent;B=R.parents[1]
patch='*** Begin Patch\n'
for name in ['ch01-practice.tex','ch01-solutions.tex','ch01-sample-examples.tex','ch01-theory.tex']:
 p=B/'chapters'/name;old=p.read_text();new=old
 # Bind at the actual caption, inside its grouping environment. A label after
 # a minipage would otherwise refer to the enclosing exercise counter.
 matches=list(re.finditer(r'\\begin\{(examplebox|practicebox)\}\{[^\n]*\}',new))
 for m in reversed(matches):
  end=new.index(r'\end{'+m[1]+'}',m.end())
  head=new[m.end():end].split(r'\begin{solution}')[0]
  labs=re.findall(r'\\label\{(full:c01:q:[^}]+)\}',head);assert len(labs)==1
  new=new[:m.end()]+'\n'+r'\FullOneBindNextFigure{'+labs[0]+'}'+new[m.end():]
 matches=list(re.finditer(r'\\begin\{solution\}',new))
 for m in reversed(matches):
  end=new.index(r'\end{solution}',m.end());body=new[m.end():end]
  labs=re.findall(r'\\label\{(full:c01:s:[^}]+)\}',body);assert len(labs)==1
  new=new[:m.end()]+'\n'+r'\FullOneBindNextFigure{'+labs[0]+'}'+new[m.end():]
 new=re.sub(r'\\label\{full:c01:[qs]:[^}]+\}\n?','',new)
 diff=list(difflib.unified_diff(old.splitlines(True),new.splitlines(True),n=3))
 patch+='*** Update File: '+str(p)+'\n'+re.sub(r'^@@.*@@$', '@@',''.join(diff[2:]),flags=re.M)
patch+='*** End Patch\n';print(patch,end='')
