"""Structural census only: length flags are not pedagogical verdicts."""
from pathlib import Path
import re,json,hashlib,statistics
H=Path(__file__).resolve().parent;W=H.parents[1];B=W/'sample/xes-second-round';C=B/'chapters'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def group(s,i,opening='{',closing='}'):
 while i<len(s) and s[i].isspace():i+=1
 if i>=len(s) or s[i]!=opening:return '',i
 start=i;i+=1;depth=1
 while i<len(s) and depth:
  if s[i]=='\\' and i+1<len(s) and s[i+1] in '{}[]%':i+=2;continue
  if s[i]==opening:depth+=1
  elif s[i]==closing:depth-=1
  i+=1
 return s[start+1:i-1],i
def clean_comments(s):return re.sub(r'(?<!\\)%[^\n]*','',s)
defs={}
for p in C.glob('*.tex'):
 s=clean_comments(p.read_text())
 for m in re.finditer(r'\\(newcommand|renewcommand|providecommand|NewDocumentCommand|RenewDocumentCommand)\*?\s*',s):
  a=m.end()
  if s[a:a+1]=='{':name,a=group(s,a)
  else:
   z=re.match(r'\\[A-Za-z]+',s[a:])
   if not z:continue
   name=z[0];a+=len(name)
  if not re.fullmatch(r'\\[A-Za-z]+',name):continue
  opt=False
  if 'Document' in m[1]:
   sig,a=group(s,a);ss=re.sub(r'\{[^{}]*\}','',sig);required=ss.count('m');opt='O' in ss or 'o' in ss
  else:
   a0=a
   while a<len(s) and s[a].isspace():a+=1
   if s[a:a+1]=='[':n,a=group(s,a,'[',']');required=int(n) if n.isdigit() else 0
   else:required=0
   while a<len(s) and s[a].isspace():a+=1
   if s[a:a+1]=='[':_,a=group(s,a,'[',']');required=max(0,required-1);opt=True
  body,a=group(s,a)
  defs[name[1:]]=(required,opt,body)
figs={n for n,(_,_,s) in defs.items() if any(x in s for x in [r'\begin{tikzpicture}',r'\bookcaption',r'\begin{figure}'])}
for _ in range(8):
 old=len(figs)
 for n,(_,_,s) in defs.items():
  if any(z in figs for z in re.findall(r'\\([A-Za-z]+)',s)):figs.add(n)
 if old==len(figs):break
def without_figures(s):
 s=re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}','',s,flags=re.S)
 out=[];pos=0
 for m in re.finditer(r'\\([A-Za-z]+)',s):
  if m.start()<pos:continue
  if m[1] not in figs:continue
  out.append(s[pos:m.start()]);a=m.end();required,opt,_=defs[m[1]]
  if opt:
   while True:
    while a<len(s) and s[a].isspace():a+=1
    if s[a:a+1]!='[':break
    _,a=group(s,a,'[',']')
  for _ in range(required):_,a=group(s,a)
  pos=a
 out.append(s[pos:]);return ''.join(out)
def measures(s):
 z=without_figures(clean_comments(s));prose=z
 for pat in [r'\\\[.*?\\\]',r'\\\(.*?\\\)',r'\$\$.*?\$\$',r'\$[^$]*\$',r'\\begin\{(?:equation|align|gather|aligned|cases)\*?\}.*?\\end\{(?:equation|align|gather|aligned|cases)\*?\}']:
  prose=re.sub(pat,'',prose,flags=re.S)
 prose=re.sub(r'\\(?:label|ref|eqref)\{[^{}]*\}','',prose)
 return dict(prose_cjk=len(re.findall('[\u4e00-\u9fff]',prose)),total_cjk=len(re.findall('[\u4e00-\u9fff]',z)),equal_signs=z.count('='),display_blocks=len(re.findall(r'\\\[|\\begin\{(?:equation|align|gather)\*?\}',z)),paragraphs=len([x for x in re.split(r'\n\s*\n',prose) if re.search('[\u4e00-\u9fff]',x)]),formula_free_text=re.sub(r'\s+',' ',prose).strip())
def blocks(s,typ):
 begin=r'\begin{'+typ+'}';end=r'\end{'+typ+'}';out=[];start=0
 while True:
  a=s.find(begin,start)
  if a<0:break
  b=s.find(end,a)
  assert b>=0,(typ,a)
  title,e=group(s,a+len(begin)) if typ!='solution' else ('',a+len(begin))
  out.append(dict(start=a,end=b+len(end),body=s[e:b],title=title));start=b+len(end)
 return out
def qrecord(p,s,q,kind,index,chapter):
 body=q['body'];body=body.split(r'\begin{solution}')[0]
 label=re.search(r'\\label\{([^{}]+)\}',body)
 return dict(id=label[1] if label else f'ch{chapter:02d}-{kind}-{index}',chapter=chapter,kind=kind,index=index,title=q['title'],file=str(p.relative_to(W)),line=s[:q['start']].count('\n')+1,question=body,question_metrics=measures(body))
rows=[];summaries=[];bindings={};status=json.loads((B/'chapter_status.json').read_text())
for chapter in range(1,27):
 files=sorted(C.glob(f'ch{chapter:02d}*.tex'),key=lambda p:('extra' in p.name,p.name))
 examples=[];practices=[];sol_pr=[]
 for p in files:
  raw=p.read_text();s=clean_comments(raw);bindings[str(p.relative_to(W))]=sha(p)
  ex=blocks(s,'examplebox');pr=blocks(s,'practicebox')
  allsol=blocks(s,'solution')
  for j,q in enumerate(ex):
   stop=ex[j+1]['start'] if j+1<len(ex) else len(s)
   sol=[z for z in allsol if q['start']<=z['start']<stop];assert len(sol)==1,(p,q['title'],len(sol))
   rec=qrecord(p,s,q,'example',len(examples)+1,chapter);rec['solution']=sol[0]['body'];absolute=sol[0]['start']
   rec['solution_file']=str(p.relative_to(W));rec['solution_line']=s[:absolute].count('\n')+1
   rec['metrics']=measures(rec['solution']);examples.append(rec)
  for q in pr:practices.append(qrecord(p,s,q,'practice',len(practices)+1,chapter))
  if 'solutions' not in p.name:continue
  ss=blocks(s,'solution')
  if not ss:
   heads=list(re.finditer(r'\\subsection\*?\{练',s))
   for j,m in enumerate(heads):
    title,e=group(s,s.find('{',m.start()));end=heads[j+1].start() if j+1<len(heads) else len(s)
    sol_pr.append(dict(solution=s[e:end],solution_file=str(p.relative_to(W)),solution_line=s[:e].count('\n')+1,heading=s[m.start():e]))
  else:
   for q in ss:
    prefix=s[max(0,q['start']-700):q['start']]
    marker=max(prefix.rfind(r'\subsection'),prefix.rfind(r'\noindent\textbf{练'))
    if marker>=0:prefix=prefix[marker:]
    sol_pr.append(dict(solution=q['body'],solution_file=str(p.relative_to(W)),solution_line=s[:q['start']].count('\n')+1,heading=prefix))
 exp=status['chapters'][str(chapter)]
 assert len(examples)==exp['examples'] and len(practices)==len(sol_pr)==exp['practices'],(chapter,len(examples),len(practices),len(sol_pr))
 for i,(q,a) in enumerate(zip(practices,sol_pr),1):
  # Prefer the explicit reference heading; a position pair is only fallback.
  matched=[x for x in sol_pr if q['id'] in x['heading']]
  if len(matched)==1:a=matched[0]
  q.update(a);q['metrics']=measures(q['solution'])
 current=examples+practices;rows+=current
 mm=[x['metrics']['prose_cjk'] for x in current];pp=[x['metrics']['prose_cjk'] for x in practices]
 title=next(x['title'] for x in json.loads((B/'book.json').read_text())['chapters'] if x['number']==chapter)
 summaries.append(dict(chapter=chapter,title=title,examples=len(examples),practices=len(practices),solutions=len(current),median_prose_cjk=statistics.median(mm),median_practice_prose_cjk=statistics.median(pp),under_120=sum(x<120 for x in mm),under_200=sum(x<200 for x in mm),minimum=min(mm),maximum=max(mm)))
record=dict(method='去掉题图、解图、图注及数学公式后统计中文说明字数；长度只作筛查信号，不直接判定合格。逐题保存题干与解答供实质对照。',chapters=26,solutions=len(rows),figure_macros_identified=len(figs),summary=summaries,rows=rows,source_sha256=bindings)
(H/'solution_census.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
for x in summaries:print(f"{x['chapter']:02d} {x['title']} | {x['solutions']}题 | 说明中位{x['median_prose_cjk']:g}字 | 训练中位{x['median_practice_prose_cjk']:g}字 | <120字{x['under_120']}题 | <200字{x['under_200']}题")
print('TOTAL',len(rows),'solutions; figure macros excluded',len(figs))
