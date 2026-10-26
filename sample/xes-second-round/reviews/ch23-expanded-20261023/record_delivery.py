"""Bind reviewed chapter 23 sources, evidence and sample delivery; keep formal release closed."""
from pathlib import Path
import hashlib
import json
import re
import sys
import zipfile

H = Path(__file__).resolve().parent
B = H.parents[1]
W = B.parents[1]
O = W / 'output/pdf/二轮/审阅样章'
sys.path.insert(0, str(B / 'tools'))
from quality import artifact_errors, fingerprints

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text())

def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def deliver(source, target):
    if target.exists():
        assert sha(target) == sha(source), f'Refusing to replace a different existing output: {target}'
    else:
        target.write_bytes(source.read_bytes())
    assert sha(target) == sha(source)

item = next(x for x in read(B / 'book.json')['chapters'] if x['number'] == 23)
inputs = fingerprints([item])
source_hashes = {p.name: sha(p) for p in (B / 'chapters').glob('ch23*.tex')}
assets = {str(p.relative_to(B)): sha(p) for p in sorted((B / 'assets/ch23').iterdir()) if p.is_file()}
assert len(source_hashes) == 9
for name in ['physics_checks.json', 'content_checks.json', 'source_audit.json']:
    record = read(H / name)
    assert record['status'] in ['passed', 'reviewed']
    assert record['source_tex_sha256'] == source_hashes, f'Stale evidence: {name}'
    assert record['assets_sha256'] == assets, f'Stale asset evidence: {name}'
physics = read(H / 'physics_checks.json')
assert physics['count'] == 171
content = read(H / 'content_checks.json')
assert [content[k] for k in ['examples', 'practices', 'solutions', 'figures']] == [8, 18, 26, 69]
audit = read(H / 'source_audit.json')
assert sha(W / audit['primary']['path']) == audit['primary']['sha256']
assert audit['original_questions'] == len(audit['original_subparts_preserved']) == 7
assert len(audit['primary']['theory_pages']) == 9 and len(audit['primary']['practice_pages']) == 3

initial = read(H / 'initial_state.json')
allowed = {'README.md', 'sample/xes-second-round/README.md',
           'sample/xes-second-round/chapter_status.json', 'output/pdf/二轮/审阅样章/README.md'}
unchanged = {}
for name, digest in initial.items():
    assert sha(H / 'previous' / name) == digest, f'Backup changed: {name}'
    if name not in allowed:
        assert sha(W / name) == digest, f'Unrelated file changed: {name}'
        unchanged[name] = digest
old = read(H / 'previous/sample/xes-second-round/chapter_status.json')
new = read(B / 'chapter_status.json')
assert {k: v for k, v in old.items() if k != 'chapters'} == {k: v for k, v in new.items() if k != 'chapters'}
assert {k: v for k, v in old['chapters'].items() if k != '23'} == {k: v for k, v in new['chapters'].items() if k != '23'}
assert new['release_status'] == 'not_ready'
assert new['chapters']['23']['status'] == 'sample_reviewed'
write(H / 'previous_chapters_check.json', dict(status='passed', unchanged=unchanged,
      chapter_states_unchanged_except=[23], release_status='not_ready'))

pdf_checks = read(H / 'pdf_checks.json')
visual = read(H / 'visual_review.json')
assert visual['status'] == 'reviewed' and not visual['unresolved_findings']
artifacts = {}
for tag, pages, figures, name in [
    ('chapter-23-sample', 44, 69, '高中物理竞赛二轮讲义_第23章_光学仪器_含详解.pdf'),
    ('chapter-23-training-sample', 10, 18, '高中物理竞赛二轮训练_第23章_光学仪器_无解答.pdf')]:
    work = B / 'build' / tag
    assert not artifact_errors(work)
    built = read(work / 'artifact.json')
    assert built['successful_compile_passes'] == 2 and built['inputs'] == inputs
    result = pdf_checks[tag]
    assert not result['errors'] and not result['white_text']
    assert result['pages'] == pages and result['figure_count'] == figures
    digest = sha(work / 'main.pdf')
    assert digest == built['pdf_sha256'] == result['pdf_sha256'] == visual['artifacts'][tag]['pdf_sha256']
    assert visual['artifacts'][tag]['reviewed_page_range_inclusive'] == [1, pages]
    assert visual['artifacts'][tag]['reviewed_figure_range_inclusive'] == [1, figures]
    deliver(work / 'main.pdf', O / name)
    artifacts[tag] = dict(path=str((O / name).relative_to(W)), sha256=digest,
                          pages=pages, figures=figures, status='sample_reviewed')

package = read(H / 'package_checks.json')
assert package['status'] == 'passed'
source_zip = H / package['path']
assert sha(source_zip) == package['sha256']
bundle = read(H / 'bundle_compile_checks.json')
assert bundle['status'] == 'passed' and bundle['zip_sha256'] == package['sha256']
assert bundle['entry_points']['main']['pages'] == 44 and bundle['entry_points']['training']['pages'] == 10
assert all(x['same_text_as_reviewed'] for x in bundle['entry_points'].values())
with zipfile.ZipFile(source_zip) as z:
    assert z.testzip() is None and len(z.namelist()) == package['files'] == 31
    read_manifest = json.loads(z.read('source-manifest.json'))
    assert read_manifest
    assert read_manifest == package['source_manifest']
    for name, digest in read_manifest.items():
        assert hashlib.sha256(z.read(name)).hexdigest() == digest
        if name.startswith(('chapters/', 'assets/')) or name in ['style.tex', 'book.json']:
            assert sha(B / name) == digest
deliver(source_zip, O / source_zip.name)

visual_hashes = {str(p.relative_to(H)): sha(p) for p in sorted((H / 'render').iterdir())
                 if p.suffix in ['.png', '.jpg']}
write(H / 'visual_evidence_sha256.json', dict(status='bound', artifacts={k: v['sha256'] for k, v in artifacts.items()},
      render_sha256=visual_hashes))
evidence_names = ['initial_state.json', 'source_audit.json', 'physics_checks.json', 'content_checks.json',
                  'pdf_checks.json', 'visual_review.json', 'visual_evidence_sha256.json', 'package_checks.json',
                  'previous_chapters_check.json', 'README.md', 'SOURCE-README.md', 'build_ch23.py',
                  'check_content.py', 'check_physics.py', 'check_pdf.py', 'package_sources.py',
                  'prepare_review.py', 'ocr_sources.py', 'prepare_data.py', 'data_sources.json',
                  'check_bundle.py', 'bundle_compile_checks.json', 'record_delivery.py']
evidence = {str((H / n).relative_to(B)): sha(H / n) for n in evidence_names}
manifest = dict(status='sample_reviewed', completed_on='2026-10-23',
    counts=dict(examples=8, practices=18, solutions=26, figures=69, training_figures=18),
    independent_physics_checks=171, inputs=inputs, artifacts=artifacts,
    editable_source=dict(path=str((O / source_zip.name).relative_to(W)), sha256=sha(source_zip)),
    evidence_sha256=evidence, source_review_scope=str((H / 'README.md').relative_to(B)),
    source_mapping=str((H / 'source_audit.json').relative_to(B)), unresolved_findings=[], release_status='not_ready')
manifest_path = B / 'reviews/chapter-23-sample.json'
write(manifest_path, manifest)

checked_links = []
for doc in [O / '第23章交付清单.md', H / 'README.md']:
    for target in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
        if target.startswith(('http://', 'https://')):
            continue
        path = Path(target) if target.startswith('/') else doc.parent / target
        if path.resolve() != H / 'final_delivery_checks.json':
            assert path.exists(), f'Broken delivery link: {doc}: {target}'
        checked_links.append(str(path.resolve().relative_to(W)))
write(H / 'final_delivery_checks.json', dict(status='passed', outputs=artifacts,
    editable_source=manifest['editable_source'], manifest=dict(path=str(manifest_path.relative_to(W)), sha256=sha(manifest_path)),
    evidence_sha256=evidence, chapter_status_sha256=sha(B / 'chapter_status.json'), checked_links=checked_links,
    shared_style_unchanged=True, previous_chapters_unchanged=True, release_status='not_ready'))
assert all((W / name).exists() for name in checked_links)
print('Chapter 23 delivered: 44 + 10 pages; 69 + 18 figures; 171 independent checks; 31 editable source/data files.')
print('All delivery hashes, evidence, links and unrelated chapter states verified; whole book remains not_ready.')

