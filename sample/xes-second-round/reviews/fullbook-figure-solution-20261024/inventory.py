from pathlib import Path
import re,json
R=Path(__file__).resolve().parent;B=R.parents[1]
def group(t,i):
    while i<len(t) and t[i].isspace():i+=1
    if i>=len(t) or t[i]!='{':return None,i
    start=i+1;depth=1;i+=1
    while i<len(t) and depth:
        if t[i] in '{}' and (i==0 or t[i-1]!='\\'):depth+=1 if t[i]=='{' else -1
        i+=1
    return t[start:i-1],i
defs={}
for p in list((B/'chapters').glob('*.tex'))+list((B/'advanced').glob('*.tex'))+[B/'style.tex']:
 t=p.read_text()
 for m in re.finditer(r'\\(?:newcommand|renewcommand|providecommand)\*?\s*(?:\{\\([A-Za-z]+)\}|\\([A-Za-z]+))',t):
    i=m.end()
    while i<len(t) and t[i].isspace():i+=1
    while i<len(t) and t[i]=='[':
        i=t.index(']',i)+1
        while i<len(t) and t[i].isspace():i+=1
    body,_=group(t,i)
    if body is not None:
     name=m.group(1) or m.group(2)
     defs[name]=defs.get(name,'')+'\n'+body
 for m in re.finditer(r'\\(?:NewDocumentCommand|RenewDocumentCommand|ProvideDocumentCommand)\s*\{\\([A-Za-z]+)\}',t):
    signature,i=group(t,m.end());body,_=group(t,i)
    if body is not None:defs[m.group(1)]=defs.get(m.group(1),'')+'\n'+body
figures={k for k,v in defs.items() if re.search(r'\\begin\{(?:tikzpicture|axis)\}|\\bookcaption|\\includegraphics',v)}
for _ in range(20):
 before=len(figures)
 for k,v in defs.items():
    if any(n in figures for n in re.findall(r'\\([A-Za-z]+)',v)):figures.add(k)
 if len(figures)==before:break
def hasfigure(t):
 return bool(re.search(r'\\begin\{tikzpicture\}|\\includegraphics|\\bookcaption',t)) or any(n in figures for n in re.findall(r'\\([A-Za-z]+)',t))
rows=[]
for key in [f'{i:02d}' for i in range(1,29)]+[f'H{i}'for i in range(1,7)]:
 files=sorted((B/('advanced' if key.startswith('H') else 'chapters')).glob((key.lower() if key.startswith('H') else 'ch'+key)+'*.tex'))
 qs=[];ss=[]
 for p in files:
  t=p.read_text()
  for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}(.*?)\\end\{\1\}',t,re.S):
    body=m.group(2).split(r'\begin{solution}')[0]
    label=re.search(r'\\label\{([^}]+)\}',body)
    title,_=group(body,0)
    qs.append(dict(file=str(p.relative_to(B)),start=m.start(),end=m.end(),kind=m.group(1),title=title,label=label.group(1) if label else None,has_figure=hasfigure(body),body=body))
  for m in re.finditer(r'\\begin\{solution\}(.*?)\\end\{solution\}',t,re.S):
    prior=t[:m.start()];labs=re.findall(r'\\(?:label|ref)\{(r2ch\d+:(?:pr|ex):[^}]+|h\d:[^}]+)\}',prior)
    ss.append(dict(file=str(p.relative_to(B)),start=m.start(),end=m.end(),label=labs[-1]if labs else None,has_figure=hasfigure(m.group(1)),body=m.group(1),bare=False))
  # Older training solutions are unwrapped subsections, not solution environments.
  if 'solutions' in p.stem:
   chunks=list(re.finditer(r'\\sub(?:sub)?section\*?\{',t))
   for j,m in enumerate(chunks):
    title,stop=group(t,m.end()-1);end=chunks[j+1].start()if j+1<len(chunks)else len(t)
    block=t[stop:end]
    labs=re.findall(r'\\ref\{(r2ch\d+:(?:pr|ex):[^}]+)\}',title or '')
    if not labs:
     numbered=re.match(r'练\s*(\d+)\.(\d+)',title or '')
     if numbered:labs=[f'r2ch{int(numbered[1]):02d}:pr:{int(numbered[2]):03d}']
    if labs and r'\begin{solution}' not in block:ss.append(dict(file=str(p.relative_to(B)),start=stop,end=end,label=labs[0],has_figure=hasfigure(block),body=block,bare=True))
 rows.append(dict(chapter=key,questions=qs,solutions=ss))
(R/'inventory.json').write_text(json.dumps(dict(figure_macros=sorted(figures),chapters=rows),ensure_ascii=False,indent=2)+'\n')
for r in rows:
 print(r['chapter'],'q',len(r['questions']),'q_without_figure',sum(not q['has_figure']for q in r['questions']),'s',len(r['solutions']),'s_without_figure',sum(not q['has_figure']for q in r['solutions']))

