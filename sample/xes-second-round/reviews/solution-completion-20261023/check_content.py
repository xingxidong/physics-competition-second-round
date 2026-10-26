"""Bind the revision to unchanged questions and retained editable figures."""
from pathlib import Path
import collections
import contextlib
import hashlib
import io
import json
import re

H = Path(__file__).resolve().parent
B = H.parents[1]
W = B.parents[1]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
baseline = json.loads((H / 'baseline.json').read_text())
old = json.loads((H / 'previous/audit/solution-depth-20261023/solution_census.json').read_text())
scanner = (W / 'audit/solution-depth-20261023/scan_solutions.py').read_text()
prefix = "H=Path(__file__).resolve().parent;W=H.parents[1];B=W/'sample/xes-second-round';C=B/'chapters'"
assert prefix in scanner
scanner = scanner.replace(prefix, f"H=Path({str(H)!r});W=Path({str(W)!r});B=W/'sample/xes-second-round';C=B/'chapters'", 1)
ns = {'__file__': str(W / 'audit/solution-depth-20261023/scan_solutions.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(scanner, str(W / 'audit/solution-depth-20261023/scan_solutions.py'), 'exec'), ns)
new = json.loads((H / 'solution_census.json').read_text())
byid_old = {x['id']: x for x in old['rows']}
byid_new = {x['id']: x for x in new['rows']}
assert len(byid_new) == len(byid_old) == 704
assert byid_new.keys() == byid_old.keys()
changed = []
for identifier, x in byid_new.items():
    prev = byid_old[identifier]
    assert x['question'] == prev['question'], ('Question changed', identifier)
    assert x['title'] == prev['title'], ('Title changed', identifier)
    if x['solution'] == prev['solution']:
        continue
    tokens = re.findall(r'\\([A-Za-z]+)', x['solution'])
    has_diagram = r'\begin{tikzpicture}' in x['solution'] or any(t in ns['figs'] for t in tokens)
    has_reference = r'\ref{' in x['solution'] or any(r'\ref{' in ns['defs'].get(t, (0, False, ''))[2] for t in tokens)
    assert has_diagram, ('Modified solution lacks editable diagram', identifier)
    assert has_reference, ('Modified solution lacks figure reference', identifier)
    assert not re.search('[账帐帳]', x['solution']), identifier
    changed.append(dict(id=identifier, chapter=x['chapter'], title=x['title'],
                        file=x['solution_file'], line=x['solution_line'],
                        before_prose_cjk=prev['metrics']['prose_cjk'],
                        after_prose_cjk=x['metrics']['prose_cjk'],
                        inline_diagram=True, figure_reference=True))

old_tikz = 0
changed_sources = []
for rel, digest in baseline['files'].items():
    if not rel.startswith('sample/xes-second-round/chapters/'):
        continue
    previous = H / 'previous' / rel
    current = W / rel
    assert current.exists(), rel
    a, b = previous.read_text(), current.read_text()
    for block in re.findall(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', a, flags=re.S):
        assert block in b, ('Existing TikZ removed or replaced', rel)
        old_tikz += 1
    if sha(current) != digest:
        changed_sources.append(rel)
assert sha(B / 'style.tex') == baseline['files']['sample/xes-second-round/style.tex']
assert sha(B / 'book.json') == baseline['files']['sample/xes-second-round/book.json']
counts = collections.Counter(x['chapter'] for x in changed)
chapters = sorted(counts)
required={'r2ch03:pr:014','r2ch09:ex:005','r2ch10:ex:003',
          'r2ch11:ex:04','r2ch11:pr:10','r2ch15:pr:16','r2ch16:ex:02',
          'ch17-example-2','ch18-example-7','r2ch18:pr:pulse','r2ch19:pr:skin',
          'r2ch20:pr:12','r2ch22:ex:04','ch23-example-5','ch24-example-11',
          'r2ch25:ex:02','r2ch26:ex:03','r2ch26:pr:14','r2ch26:ex:08'}
assert len(required)==19 and required.issubset({x['id'] for x in changed})
out = dict(status='passed', structural_scope_chapters=list(range(1, 27)),
           all_questions_unchanged=True, question_count=704,
           examples=216, practices=488, solution_count=704,
           original_tikz_blocks_retained=old_tikz,
           changed_solution_count=len(changed), changed_chapters=chapters,
           previous_audit_findings_addressed=19,previous_audit_solution_ids=sorted(required),
           changed_solution_counts_by_chapter=dict(sorted(counts.items())),
           modified_solutions_have_diagrams_and_references=True,
           shared_style_unchanged=True, book_plan_unchanged=True,
           changed_sources=changed_sources, changed_solutions=changed,
           current_source_sha256=new['source_sha256'])
(H / 'content_checks.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
lines = ['章\t题目ID\t标题\t解答文件\t起始行\t修订前解释字数\t修订后解释字数']
for x in changed:
    lines.append('\t'.join(map(str, [x['chapter'], x['id'], x['title'], x['file'], x['line'], x['before_prose_cjk'], x['after_prose_cjk']])))
(H / '修订题目清单.tsv').write_text('\n'.join(lines) + '\n')
print('Changed solutions:', len(changed), '; chapters:', chapters)
print('Original editable TikZ blocks retained:', old_tikz)
