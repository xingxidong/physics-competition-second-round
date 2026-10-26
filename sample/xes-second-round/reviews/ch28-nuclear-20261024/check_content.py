from pathlib import Path
import re,json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
sources={p.name:p.read_text()for p in sorted((B/'chapters').glob('ch28*.tex'))}
t='\n'.join(sources.values())
blocks=lambda env,s:re.findall(r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}',s,re.S)
ex=blocks('examplebox',sources['ch28-examples.tex'])+blocks('examplebox',sources['ch28-nuclear-examples.tex'])
es=blocks('solution',sources['ch28-examples.tex'])+blocks('solution',sources['ch28-nuclear-examples.tex'])
pr=blocks('practicebox',sources['ch28-practice.tex'])+blocks('practicebox',sources['ch28-nuclear-practice.tex'])
ps=blocks('solution',sources['ch28-solutions.tex'])+blocks('solution',sources['ch28-nuclear-solutions.tex'])
assert [len(ex),len(pr),len(es),len(ps)]==[14,32,14,32]
levels={k:sum(len(re.findall(r'\\begin\{practicebox\}\{'+k+'｜',sources[n]))for n in ['ch28-practice.tex','ch28-nuclear-practice.tex'])for k in 'ABC'}
assert levels==dict(A=10,B=13,C=9)
coverage=[]
for typ,qs,ss in [('e',ex,es),('p',pr,ps)]:
    for n,(q,s)in enumerate(zip(qs,ss),1):
        qid=f'{typ}{n:02d}q';sid=f'{typ}{n:02d}s'
        assert r'\QUfig{'+qid+'}'in q and r'\QUfig{'+sid+'}'in s,(qid,'figure')
        for ref in [qid,sid]:assert r'\ref{r2ch28:fig:'+ref+'}'in s,(qid,'reference',ref)
        coverage.append(dict(question=f'{typ}{n:02d}',question_figure=qid,solution_figure=sid,
            answer_cjk=len(re.findall('[\u4e00-\u9fff]',s)),status='passed'))
figs=re.findall(r'\\QUfig\{([^{}]+)\}',t)
labels=re.findall(r'\\label\{([^{}]+)\}',t)+['r2ch28:fig:'+f for f in figs]
refs=re.findall(r'\\(?:ref|eqref)\{([^{}]+)\}',t)
assert len(labels)==len(set(labels));assert not(set(refs)-set(labels)),set(refs)-set(labels)
assert not re.search(r'账|帐|帳|TODO|\?\?|学而思|改编自|原题出处|includegraphics|clearpage|newpage',t)
assert len(figs)==102
previous=R/'previous/sample/xes-second-round/chapters'
kept=[p.name for p in previous.glob('ch28*.tex')if p.name!='ch28.tex']
for name in kept:assert sha(previous/name)==sha(B/'chapters'/name),name
record=dict(status='passed',examples=14,practices=32,solutions=46,levels=levels,figures=len(figs),
    theory_figures=10,training_figures=32,new_examples=4,new_practices=8,new_solutions=12,new_figures=27,
    coverage=coverage,figure_ids=figs,source_tex_sha256={name:sha(B/'chapters'/name)for name in sources},
    unchanged_previous_chapter_28_modules=kept,unresolved_findings=[])
(R/'content_checks.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Content passed: 14 examples, 32 practices, 46 illustrated solutions, 102 figures.')
