"""Check audit provenance and render representative delivered pages; no manuscript writes."""
from pathlib import Path
import hashlib
import json
import re
import fitz

H = Path(__file__).resolve().parent
W = H.parents[1]
O = W / 'output/pdf/二轮/审阅样章'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
census = json.loads((H / 'solution_census.json').read_text())
assert len(census['rows']) == 704
assert sum(s['solutions'] for s in census['summary']) == 704
assert len(census['summary']) == 26
changed = [p for p, digest in census['source_sha256'].items() if sha(W / p) != digest]
assert not changed, changed
report = H / '解答深度检查报告.md'
links = re.findall(r'\]\((/[^)]+)\)', report.read_text())
for link in links:
    target, _, lineno = link.rpartition(':')
    if not lineno.isdigit():
        target, lineno = link, ''
    p = Path(target)
    assert p.is_file(), target
    if lineno:
        assert 1 <= int(lineno) <= len(p.read_text().splitlines()), link

samples = [(22, 17, '逐次成像与主平面给出同一个像'),
           (24, 22, '对称腔的峰宽'),
           (25, 15, '沿图25.26'),
           (26, None, '输入傅里叶包络')]
pdfs = []
for chapter, page, marker in samples:
    p = next(O.glob(f'*第{chapter}章*含详解.pdf'))
    doc = fitz.open(p)
    if page is None:
        matches = [i + 1 for i, pg in enumerate(doc) if marker in pg.get_text()]
        assert len(matches) == 1, matches
        page = matches[0]
    assert marker in doc[page - 1].get_text(), (chapter, page, marker)
    png = H / f'ch{chapter:02d}-pdf-page-{page:02d}.png'
    doc[page - 1].get_pixmap(dpi=115, alpha=False).save(png)
    pdfs.append(dict(chapter=chapter, pdf=str(p), sha256=sha(p),
                     page=page, marker=marker, image=str(png)))

result = dict(scope='structural census of all solutions plus chapter-by-chapter content sampling',
              chapters=26, solutions=704, examples=216, practices=488,
              unchanged_source_files=len(census['source_sha256']),
              report_links_checked=len(links), pdf_evidence=pdfs,
              report_sha256=sha(report), manuscript_changes=False)
(H / 'audit_validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: v for k, v in result.items() if k != 'pdf_evidence'}, ensure_ascii=False))
print('PDF evidence pages:', [(x['chapter'], x['page']) for x in pdfs])
