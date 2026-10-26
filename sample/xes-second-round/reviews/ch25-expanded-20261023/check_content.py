from pathlib import Path
import re,json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={p.name:p.read_text() for p in sorted((B/'chapters').glob('ch25*.tex'))}
alltext='\n'.join(sources.values());errors=[]
ex=re.findall(r'\\begin\{examplebox\}(.*?)\\end\{examplebox\}',sources['ch25-examples.tex'],re.S)
pr=re.findall(r'\\begin\{practicebox\}(.*?)\\end\{practicebox\}',sources['ch25-practice.tex'],re.S)
es=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',sources['ch25-examples.tex'],re.S)
ps=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',sources['ch25-solutions.tex'],re.S)
assert [len(ex),len(pr),len(es),len(ps)]==[10,24,10,24]
levels={k:len(re.findall(r'\\begin\{practicebox\}\{'+k+'｜',sources['ch25-practice.tex'])) for k in 'ABC'}
assert levels==dict(A=7,B=13,C=4)
coverage=[]
for kind,questions,solutions in [('e',ex,es),('p',pr,ps)]:
    for i,(q,s) in enumerate(zip(questions,solutions),1):
        qid=f'{kind}{i:02d}q';sid=f'{kind}{i:02d}s'
        assert r'\DFfig{'+qid+'}' in q and r'\DFfig{'+sid+'}' in s,(kind,i)
        assert r'\ref{r2ch25:fig:'+qid+'}' in s and r'\ref{r2ch25:fig:'+sid+'}' in s,(kind,i)
        coverage.append(dict(question=f'{kind}{i:02d}',question_figure=qid,solution_figure=sid,status='passed'))
figs=re.findall(r'\\DFfig\{([^{}]+)\}',alltext);assert len(figs)==len(set(figs))
labels=re.findall(r'\\label\{([^{}]+)\}',alltext)+['r2ch25:fig:'+x for x in figs]
refs=re.findall(r'\\(?:ref|eqref)\{([^{}]+)\}',alltext)
assert len(labels)==len(set(labels));assert not set(refs)-set(labels)
assert not re.findall(r'账|帐|帳|TODO|\?\?|学而思|改编自|原题出处|物理学大题典|全息',alltext)
assert r'\includegraphics' not in alltext
theory=[x for x in figs if not re.match(r'[ep]\d\d[qs]$',x)]
assert len(figs)==len(theory)+68
for key in ['p20q','p21q','p22q']:assert key in figs
# Full original F includes the outer opaque quadrant, not merely the central disk.
assert '内圆部分与外侧部分均遮光' in pr[21]
assert '$1/4$&$1/16$' in ps[21]
result=dict(status='passed',examples=10,practices=24,solutions=34,levels=levels,figures=len(figs),theory_figures=len(theory),training_figures=24,
    coverage=coverage,figure_ids=figs,source_tex_sha256={k:sha(B/'chapters'/k) for k in sources},
    assets_sha256={str(p.relative_to(B)):sha(p) for p in sorted((B/'assets/ch25').glob('*')) if p.is_file()},unresolved_findings=[])
(H/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(f'Content passed: 10 examples + 24 practices, 34 solutions, {len(figs)} figures; every problem has question and solution figures.')
