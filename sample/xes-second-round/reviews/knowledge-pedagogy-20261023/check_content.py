"""Verify knowledge edits preserve every exercise, answer and existing TikZ."""
from pathlib import Path
import collections
import contextlib
import difflib
import hashlib
import io
import json
import re

R = Path(__file__).resolve().parent
B = R.parents[1]
W = B.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
scanner = (W / 'audit/solution-depth-20261023/scan_solutions.py').read_text()
prefix = "H=Path(__file__).resolve().parent;W=H.parents[1];B=W/'sample/xes-second-round';C=B/'chapters'"
assert prefix in scanner
scanner = scanner.replace(prefix, f"H=Path({str(R)!r});W=Path({str(W)!r});B=W/'sample/xes-second-round';C=B/'chapters'", 1)
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(scanner, 'scan_solutions.py', 'exec'), {'__file__':str(W / 'audit/solution-depth-20261023/scan_solutions.py')})
new = read(R / 'solution_census.json')
prior = read(B / 'reviews/solution-completion-20261023/solution_census.json')
a = {d['id']:d for d in prior['rows']}
b = {d['id']:d for d in new['rows']}
assert a.keys() == b.keys() and len(b) == 704
normalize = lambda s: re.sub(r'\s+', '', s.replace(r'\clearpage', ''))
for key in a:
    assert a[key]['title'] == b[key]['title'], key
    assert normalize(a[key]['question']) == normalize(b[key]['question']), ('question',key)
    assert normalize(a[key]['solution']) == normalize(b[key]['solution']), ('answer',key)
baseline = read(R / 'baseline.json')
changed=[]; retained=0; forced_removed=0; source_bindings={}
for rel,digest in baseline['files'].items():
    if not rel.startswith('sample/xes-second-round/chapters/'):
        continue
    old=(R/'previous'/rel).read_text();current=(W/rel).read_text()
    source_bindings[rel]=sha(W/rel)
    for block in re.findall(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}',old,re.S):
        assert block in current,('removed existing TikZ',rel)
        retained+=1
    forced_removed+=old.count(r'\clearpage')-current.count(r'\clearpage')
    if digest!=sha(W/rel):
        added='\n'.join(line[1:] for line in difflib.ndiff(old.splitlines(),current.splitlines()) if line.startswith('+ '))
        assert not re.search('[账帐帳]',added),rel
        changed.append(dict(file=rel,chapter=int(Path(rel).stem[2:4])))
for name in ['style.tex','book.json']:
    assert sha(B/name)==baseline['files'][str((B/name).relative_to(W))],name
out=dict(status='passed',chapters_reviewed=26,knowledge_blocks_screened=read(R/'knowledge_inventory.json')['section_count'],
         examples=216,practices=488,questions=704,solutions=704,
         questions_and_solutions_unchanged_except_pagination=True,
         existing_tikz_retained=retained,forced_page_breaks_removed=forced_removed,
         changed_chapters=sorted({d['chapter'] for d in changed}),changed_files=changed,
         shared_style_unchanged=True,book_plan_unchanged=True,
         current_source_sha256=source_bindings,
         build_tool_sha256={p:sha(B/p) for p in ['tools/build.py','tools/quality.py']})
(R/'content_checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('Content retained:',len(b),'questions and answers;',retained,'TikZ blocks')
print('Chapters changed:',out['changed_chapters'],'forced page breaks removed:',forced_removed)
