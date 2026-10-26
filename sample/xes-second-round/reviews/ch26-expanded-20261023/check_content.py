from pathlib import Path
import re,json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={p.name:p.read_text() for p in sorted((B/'chapters').glob('ch26*.tex'))}
t='\n'.join(sources.values())
blocks=lambda typ,s:re.findall(r'\\begin\{'+typ+r'\}(.*?)\\end\{'+typ+r'\}',s,re.S)
ex=blocks('examplebox',sources['ch26-examples.tex']);es=blocks('solution',sources['ch26-examples.tex'])
pr=blocks('practicebox',sources['ch26-practice.tex']);ps=blocks('solution',sources['ch26-solutions.tex'])
assert [len(ex),len(pr),len(es),len(ps)]==[8,18,8,18]
levels={k:len(re.findall(r'\\begin\{practicebox\}\{'+k+'｜',sources['ch26-practice.tex'])) for k in 'ABC'}
assert levels==dict(A=5,B=10,C=3)
coverage=[]
for kind,questions,answers in [('e',ex,es),('p',pr,ps)]:
 for i,(q,s) in enumerate(zip(questions,answers),1):
  qid=f'{kind}{i:02d}q';sid=f'{kind}{i:02d}s'
  assert r'\POfig{'+qid+'}' in q and r'\POfig{'+sid+'}' in s
  assert r'\ref{r2ch26:fig:'+qid+'}' in s and r'\ref{r2ch26:fig:'+sid+'}' in s
  coverage.append(dict(question=f'{kind}{i:02d}',question_figure=qid,solution_figure=sid,status='passed'))
figs=re.findall(r'\\POfig\{([^{}]+)\}',t);assert len(figs)==len(set(figs))
labels=re.findall(r'\\label\{([^{}]+)\}',t)+['r2ch26:fig:'+x for x in figs]
refs=re.findall(r'\\(?:ref|eqref)\{([^{}]+)\}',t)
assert len(labels)==len(set(labels));assert not set(refs)-set(labels),set(refs)-set(labels)
assert not re.search(r'账|帐|帳|TODO|\?\?|学而思|改编自|原题出处|物理学大题典|includegraphics',t)
assert all(x in t for x in ['1.06\\times10^{-18}','8.93\\times10^{-2}','8\\pi^2R^2','m_H','提前加速','帕塞瓦尔','取向极化'])
theory=[x for x in figs if not re.match(r'[ep]\d\d[qs]$',x)]
assert len(figs)==len(theory)+52
record=dict(status='passed',examples=8,practices=18,solutions=26,levels=levels,figures=len(figs),theory_figures=len(theory),training_figures=18,
 coverage=coverage,figure_ids=figs,source_tex_sha256={k:sha(B/'chapters'/k) for k in sources},assets_sha256={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch26').glob('*')) if p.is_file()},unresolved_findings=[])
(H/'content_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Content passed:',len(figs),'figures; 8 examples, 18 practices, 26 illustrated solutions.')
