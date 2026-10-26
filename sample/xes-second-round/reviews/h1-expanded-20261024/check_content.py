from pathlib import Path
import re,json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=sorted((B/'advanced').glob('h1*.tex'));sources={p.name:sha(p)for p in paths}
text='\n'.join(p.read_text()for p in paths);ids=re.findall(r'\\Hfig\{([^}]+)\}',text)
assert len(paths)==50 and len(ids)==len(set(ids))==92
assert text.count(r'\begin{examplebox}')==18 and text.count(r'\begin{practicebox}')==24
assert text.count(r'\begin{solution}')==42
assert not re.search(r'账|帐|帳|TODO|原题出处|学而思|课上描述|\\includegraphics|\\newpage',text)
for p in paths:
 for ref in re.findall(r'\\input\{([^}]+)\}',p.read_text()):assert(B/ref).exists(),ref
for kind,count in [('e',18),('p',24)]:
 for n in range(1,count+1):
  ident=f'{kind}{n:02d}';s=(B/'advanced'/f'h1-{ident}.tex').read_text()
  for end in ['q','s']:
   assert ident+end in ids and (r'\ref{h1:fig:'+ident+end+'}')in s,ident
  body=s.split(r'\begin{solution}')[1].split(r'\end{solution}')[0]
  assert len(re.sub(r'\s+','',body))>=300 and len(re.findall('[\u4e00-\u9fff]',body))>=60,(ident,'incomplete solution body')
levels={k:len(re.findall(r'\\begin\{practicebox\}\{'+k+'｜',text))for k in ['A','B','C']}
record=dict(status='passed',examples=18,practices=24,solutions=42,figures=92,theory_figures=8,
 training_figures=24,levels=levels,tex_files=len(paths),source_tex_sha256=sources,unresolved_findings=[])
(R/'content_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Content passed:',{k:record[k]for k in ['examples','practices','solutions','figures','levels']})
