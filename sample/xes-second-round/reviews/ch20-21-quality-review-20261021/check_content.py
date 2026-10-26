from pathlib import Path
import re,json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
out={}
for n in (20,21):
    files=list((B/'chapters').glob(f'ch{n}*.tex'));tex={p.name:p.read_text() for p in files};alltext='\n'.join(tex.values())
    assert not re.search(r'账|帐|帳|学而思|改编自|原题出处|物理学大题典|TODO',alltext)
    blocks=[('e',re.findall(r'\\begin\{examplebox\}(.*?)\\end\{examplebox\}',tex[f'ch{n}-examples.tex'],re.S),re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',tex[f'ch{n}-examples.tex'],re.S)),
            ('p',re.findall(r'\\begin\{practicebox\}(.*?)\\end\{practicebox\}',tex[f'ch{n}-practice.tex'],re.S),re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',tex[f'ch{n}-solutions.tex'],re.S))]
    coverage=[]
    for kind,qs,ss in blocks:
        assert len(qs)==len(ss)==(10 if kind=='e' else 24)
        for i,(q,s) in enumerate(zip(qs,ss),1):
            if n==20:
                root='ACEx' if kind=='e' else 'ACPr';qid=f'r2ch20:fig:{kind}{i}q';sid=f'r2ch20:fig:{kind}{i}s'
                assert '\\'+root+'Q{'+str(i)+'}' in q
                assert '\\'+root+'S{'+str(i)+'}' in s
                assert '\\ACFigure{'+qid+'}' in alltext and '\\ACFigure{'+sid+'}' in alltext
                assert '\\ref{'+sid+'}' in tex['ch20-figure-cards.tex']
            else:
                qid=f'r2ch21:fig:{kind}{i:02d}q';sid=f'r2ch21:fig:{kind}{i:02d}s'
                assert '\\OCfigure{'+qid+'}' in q and '\\OCfigure{'+sid+'}' in s
                assert '\\ref{'+sid+'}' in s
            coverage.append(dict(item=f'{kind}{i:02d}',question_figure=qid,solution_figure=sid,solution_reference=True))
    literal=re.findall(r'\\label\{([^}]+)\}',alltext)+re.findall(r'\\(?:ACFigure|OCfigure)\{([^}]+)\}',alltext)
    assert len(literal)==len(set(literal));refs=re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',alltext)
    assert set(refs)<=set(literal),set(refs)-set(literal)
    out[str(n)]=dict(status='passed',examples=10,practices=24,solutions=34,coverage=coverage,forbidden_terms=0,
        source_tex_sha256={p.name:sha(p) for p in files})
(H/'content_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Both chapters: 34 questions + 34 solutions each; every question has a figure, every solution has its own referenced figure.')
