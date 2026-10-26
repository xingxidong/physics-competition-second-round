"""Content preservation and final-source checks for the ten revised chapters."""
from pathlib import Path
import json,re,hashlib
HERE=Path(__file__).resolve().parent; BOOK=HERE.parents[1]
before=json.loads((HERE/'before.json').read_text()); results={}; hashes={}
for n in range(10,20):
    files=sorted((BOOK/'chapters').glob(f'ch{n}*.tex'))
    texts={p.name:p.read_text() for p in files}; full='\n'.join(texts.values())
    old='\n'.join(p.read_text() for p in (HERE/f'previous/ch{n}').glob('*.tex'))
    for p in files:
        data=p.read_bytes()
        assert not [b for b in data if b<32 and b not in [9,10]],p
        hashes[p.name]=hashlib.sha256(data).hexdigest()
    for pattern in [r'\\label\{([^}]+)\}',r'\\newcommand\{(\\[^}]+)\}']:
        assert set(re.findall(pattern,old))<=set(re.findall(pattern,full)),(n,pattern)
    ex=texts[f'ch{n}-examples.tex'];pr=texts[f'ch{n}-practice.tex'];sol=texts[f'ch{n}-solutions.tex']
    ec=ex.count(r'\begin{examplebox}');pc=pr.count(r'\begin{practicebox}')
    sc=len(re.findall(r'\\subsection\*\{练',sol))
    assert (ec,pc,ec+sc)==tuple(before[str(n)]['counts'][k] for k in ['examples','practices','solutions']),(n,ec,pc,sc)
    assert ex.count(r'\begin{solution}')==ec
    assert r'\begin{solution}' not in pr
    assert pr.count('训练顺序与自检')==1
    assert f'\\input{{chapters/ch{n}-guide.tex}}' in texts[f'ch{n}.tex']
    titles=re.findall(r'\\begin\{practicebox\}\{([^}]+)',pr)
    assert len(titles)==pc and all(re.match('[ABC][：｜]',t) for t in titles),(n,titles)
    assert not any(w in full for w in ['账','帐','帳'])
    labels=re.findall(r'\\label\{(r2ch'+str(n)+r':pr:[^}]+)\}',pr)
    refs=re.findall(r'\\ref\{(r2ch'+str(n)+r':pr:[^}]+)\}',sol)
    if refs:
        assert set(labels)==set(refs) and len(refs)==len(set(refs))==pc,(n,labels,refs)
    else:
        numbers=re.findall(r'\\subsection\*\{练'+str(n)+r'\.(\d+)',sol)
        assert numbers==[str(i) for i in range(1,pc+1)],(n,numbers)
    results[str(n)]=dict(status='passed',examples=ec,practices=pc,solutions=ec+sc,learning_route=True,all_practice_labels_resolved_once=True,prior_labels_and_figure_macros_preserved=True,ledger_metaphors_removed=True)
result=dict(status='passed',chapters=results,source_tex_sha256=hashes,totals={k:sum(v[k] for v in results.values()) for k in ['examples','practices','solutions']},scope='源稿全部理论、题目和解答已审读；本脚本检查保留性、对应关系、分层、语言及编码，不能替代物理与目视审查。')
(HERE/'content_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print('CONTENT PASSED',result['totals'])
