from pathlib import Path
import re,json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={p.name:p.read_text()for p in sorted((B/'chapters').glob('ch27*.tex'))}
t='\n'.join(sources.values());blocks=lambda env,s:re.findall(r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}',s,re.S)
ex=blocks('examplebox',sources['ch27-examples.tex']);es=blocks('solution',sources['ch27-examples.tex'])
pr=blocks('practicebox',sources['ch27-practice.tex']);ps=blocks('solution',sources['ch27-solutions.tex'])
assert [len(ex),len(pr),len(es),len(ps)]==[10,24,10,24]
levels={k:len(re.findall(r'\\begin\{practicebox\}\{'+k+'｜',sources['ch27-practice.tex']))for k in 'ABC'}
assert levels==dict(A=7,B=10,C=7),levels
coverage=[]
for typ,qs,ss in [('e',ex,es),('p',pr,ps)]:
    for n,(q,s)in enumerate(zip(qs,ss),1):
        qid=f'{typ}{n:02d}q';sid=f'{typ}{n:02d}s'
        assert r'\SRfig{'+qid+'}'in q and r'\SRfig{'+sid+'}'in s,(qid,'missing figure')
        for ref in [qid,sid]:assert r'\ref{r2ch27:fig:'+ref+'}'in s,(qid,'missing explicit reference',ref)
        coverage.append(dict(question=f'{typ}{n:02d}',question_figure=qid,solution_figure=sid,answer_cjk=len(re.findall('[\u4e00-\u9fff]',s)),status='passed'))
figs=re.findall(r'\\SRfig\{([^{}]+)\}',t);labels=re.findall(r'\\label\{([^{}]+)\}',t)+['r2ch27:fig:'+f for f in figs]
refs=re.findall(r'\\(?:ref|eqref)\{([^{}]+)\}',t)
assert len(labels)==len(set(labels));assert not(set(refs)-set(labels)),set(refs)-set(labels)
assert not re.search(r'账|帐|帳|TODO|\?\?|学而思|改编自|原题出处|includegraphics|clearpage|newpage',t)
assert len(figs)==77,len(figs)
record=dict(status='passed',examples=10,practices=24,solutions=34,levels=levels,figures=len(figs),theory_figures=7,training_figures=26,
    coverage=coverage,figure_ids=figs,source_tex_sha256={name:sha(B/'chapters'/name)for name in sources},unresolved_findings=[])
(R/'content_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Content passed: 10 examples, 24 practices, 34 illustrated solutions, 77 figures.')
