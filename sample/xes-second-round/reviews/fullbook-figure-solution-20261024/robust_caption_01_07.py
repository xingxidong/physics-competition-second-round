"""One-use: bind every pending question label inside the actual caption paragraph."""
from pathlib import Path
import re,difflib
B=Path(__file__).resolve().parent.parents[1]
def endgroup(t,i):
 assert t[i]=='{';d=1;i+=1
 while d:
  if t[i]in'{}'and t[i-1]!='\\':d+=1 if t[i]=='{'else-1
  i+=1
 return i
print('*** Begin Patch')
for n,word in enumerate(['One','Two','Three','Four','Five','Six','Seven'],1):
 p=B/'chapters'/f'ch{n:02}-review-figures.tex';old=p.read_text();t=old;pre='Full'+word
 needle='\\newcommand{\\'+pre+'BindNextFigure}[1]'
 i=t.index(needle);a=i+len(needle);z=endgroup(t,a)
 binder='\\newcommand{\\'+pre+'BindNextFigure}[1]{\\gdef\\'+pre+'PendingFigureLabel{#1}\\xdef\\'+pre+'ExpectedFigureNumber{\\number\\numexpr\\value{figure}+1\\relax}}'
 t=t[:i]+binder+t[z:]
 needle='\\renewcommand{\\bookcaption}[1]';i=t.index(needle);a=i+len(needle);z=endgroup(t,a)
 caption='\\renewcommand{\\bookcaption}[1]{\\'+pre+'OriginalCaption{#1\\ifdefined\\'+pre+'PendingFigureLabel\\ifnum\\value{figure}=\\'+pre+'ExpectedFigureNumber\\relax\\label{\\'+pre+'PendingFigureLabel}\\fi\\fi}}'
 t=t[:i]+caption+t[z:]
 print('*** Update File: '+str(p))
 for z in list(difflib.unified_diff(old.splitlines(),t.splitlines(),n=1))[2:]:print('@@'if z.startswith('@@')else z)
print('*** End Patch')
