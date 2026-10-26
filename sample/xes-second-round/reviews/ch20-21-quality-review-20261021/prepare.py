from pathlib import Path
import hashlib,json,re,shutil
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1];O=W/'output/pdf/二轮/审阅样章'
P=H/'previous';P.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[B/'chapter_status.json',B/'README.md',W/'README.md',O/'README.md']
for n in (20,21):
    files+=list((B/'chapters').glob(f'ch{n}*.tex'))
    files+=[B/f'reviews/chapter-{n}-sample.json']
    files+=list(O.glob(f'*第{n}章*'))
record={}
for p in files:
    if not p.is_file():continue
    rel=p.relative_to(W);dest=P/rel
    assert not dest.exists(),dest
    dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);record[str(rel)]=sha(p)
issues=[]
for n in (20,21):
    texts={p.name:p.read_text() for p in (B/'chapters').glob(f'ch{n}*.tex')}
    examples=re.findall(r'\\begin\{examplebox\}(.*?)\\end\{examplebox\}',texts[f'ch{n}-examples.tex'],re.S)
    practices=re.findall(r'\\begin\{practicebox\}(.*?)\\end\{practicebox\}',texts[f'ch{n}-practice.tex'],re.S)
    sol=re.findall(r'\\begin\{solution\}(.*?)\\end\{solution\}',texts[f'ch{n}-examples.tex']+texts[f'ch{n}-solutions.tex'],re.S)
    issues.append(dict(chapter=n,examples=len(examples),practices=len(practices),solutions=len(sol),
        question_blocks_with_figure=sum(bool(re.search(r'\\(?:OCfigure|ChTwenty[A-Z])',t)) for t in examples+practices),
        solution_blocks_with_figure=sum(bool(re.search(r'\\(?:OCfigure|ChTwenty[A-Z])',t)) for t in sol),
        solutions_with_explicit_figure_ref=sum(bool(re.search(r'\\ref\{[^}]*:fig:',t)) for t in sol)))
(H/'initial_audit.json').write_text(json.dumps(dict(snapshot_sha256=record,coverage=issues),ensure_ascii=False,indent=2)+'\n')
print(issues)
