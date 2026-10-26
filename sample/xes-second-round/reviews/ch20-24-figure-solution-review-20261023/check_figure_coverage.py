"""Resolve chapter figure cards and verify a question and solution figure for every item."""
from pathlib import Path
import re,json,hashlib
H=Path(__file__).resolve().parent;B=H.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cards=(B/'chapters/ch20-figure-cards.tex').read_text()
def expand20(text):
    for name in ['ACExQ','ACExS','ACPrQ','ACPrS']:
        body=cards.split('\\newcommand{\\'+name+'}[1]{\\ifcase#1\\or',1)[1].split(r'\fi}',1)[0]
        cases=body.split(r'\or')
        text=re.sub(r'\\'+name+r'\{(\d+)\}',lambda m:cases[int(m[1])-1],text)
    return text
results=[]
for k in range(20,25):
    macro={20:'ACFigure',21:'OCfigure',22:'IMfig',23:'OIfig',24:'IPfig'}[k]
    for part,env in [('examples','examplebox'),('practice','practicebox')]:
        source=(B/f'chapters/ch{k}-{part}.tex').read_text()
        questions=re.findall(r'\\begin\{'+env+r'\}(.*?)\\end\{'+env+r'\}',source,re.S)
        solutions_source=source if part=='examples' else (B/f'chapters/ch{k}-solutions.tex').read_text()
        solutions=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',solutions_source,re.S)
        assert len(questions)==len(solutions)
        for i,(q,s) in enumerate(zip(questions,solutions),1):
            if k==20:q,s=expand20(q),expand20(s)
            qfig=re.findall(r'\\'+macro+r'\{([^}]+)\}',q)
            sfig=re.findall(r'\\'+macro+r'\{([^}]+)\}',s)
            refs=re.findall(r'\\ref\{([^}]+)\}',s)
            labels=sfig if k<=22 else [f'r2ch{k}:fig:{x}' for x in sfig]
            assert qfig and sfig and any(x in refs for x in labels),(k,part,i,qfig,sfig,refs)
            results.append(dict(chapter=k,kind=part,number=i,question_figures=qfig,solution_figures=labels,solution_references=refs,status='passed'))
assert len(results)==170
out=dict(status='passed',questions=170,question_figures_present=170,solution_figures_present=170,solution_figures_referenced=170,items=results,
         source_tex_sha256={p.name:sha(p) for p in sorted((B/'chapters').glob('ch2[0-4]*.tex'))})
(H/'figure_coverage.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('All 170 questions: editable question figures, solution figures and explicit solution references passed.')
