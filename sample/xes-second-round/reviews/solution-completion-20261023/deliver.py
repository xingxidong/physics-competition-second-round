"""Publish checked local samples atomically and emit the final verification record."""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

R = Path(__file__).resolve().parent
B = R.parents[1]
W = B.parents[1]
O = W / 'output/pdf/二轮/审阅样章'
sys.path.insert(0, str(B / 'tools'))
from quality import artifact_errors

read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
content = read(R / 'content_checks.json')
pdfs = read(R / 'pdf_checks.json')
packages = read(R / 'package_checks.json')
visual = read(R / 'visual_review.json')
physics = read(R / 'physics_checks.json')
bundle = read(R / 'bundle_checks.json')
baseline = read(R / 'baseline.json')
state = read(B / 'chapter_status.json')
assert all(d['status'] == 'passed' for d in [content, pdfs, packages, visual, physics, bundle])
assert content['question_count'] == content['solution_count'] == 704
assert content['changed_solution_count'] == 104
assert content['previous_audit_findings_addressed'] == 19
for d in [pdfs, packages, visual, physics]:
    assert d['current_source_sha256'] == content['current_source_sha256']
for name, digest in content['current_source_sha256'].items():
    assert sha(W / name) == digest, name
for name, digest in visual['manually_viewed_images'].items():
    assert sha(R / name) == digest, name
assert visual['unresolved_findings'] == []
assert read(R / 'visual_findings.json')['status'] == 'resolved'
assert bundle['zip_sha256'] == packages['packages'][0]['sha256']
assert state['release_status'] == 'not_ready'

def atomic_copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix='.solution-revision-', dir=target.parent, delete=False) as f:
        staged = Path(f.name)
    try:
        shutil.copyfile(source, staged)
        os.replace(staged, target)
    finally:
        if staged.exists():
            staged.unlink()

artifacts = {}
for n in content['changed_chapters']:
    manifest = read(B / f'reviews/chapter-{n:02d}-sample.json')
    assert manifest['status'] == 'sample_reviewed'
    assert manifest['release_status'] == 'not_ready'
    for training in [False, True]:
        tag = f'chapter-{n:02d}-' + ('training-sample' if training else 'sample')
        work = B / 'build/solution-completion-20261023' / tag
        assert not artifact_errors(work), artifact_errors(work)
        build = read(work / 'artifact.json')
        check = pdfs['artifacts'][tag]
        assert check['status'] == 'passed' and not check['errors'] and not check['overfull_hbox_pt']
        assert build['pdf_sha256'] == check['pdf_sha256'] == visual['reviewed_pdf_sha256'][tag]
        entry = manifest['artifacts'][tag]
        assert entry['sha256'] == check['pdf_sha256'] and entry['pages'] == check['pages']
        assert entry['figures'] == check['figure_count']
        assert manifest['inputs'] == build['inputs']
        if training:
            assert check['training_body_text_unchanged'] is True
        target = O / build['output_name']
        atomic_copy(work / 'main.pdf', target)
        assert sha(target) == check['pdf_sha256']
        # Replace generated canonical cache files through a new inode. Opening
        # the prior macOS dataless main.tex directly can block indefinitely.
        canonical = B / 'build' / tag
        for source in work.iterdir():
            if source.is_file():
                atomic_copy(source, canonical / source.name)
        assert not artifact_errors(canonical), artifact_errors(canonical)
        artifacts[tag] = dict(path=str(target.relative_to(W)), sha256=sha(target),
            pages=check['pages'], figures=check['figure_count'], canonical_cache_checked=True)
    chapter = state['chapters'][str(n)]
    assert chapter['pages'] == pdfs['artifacts'][f'chapter-{n:02d}-sample']['pages']
    assert chapter['solution_revision']['changed_solutions'] == content['changed_solution_counts_by_chapter'][str(n)]
    for name, digest in manifest['evidence_sha256'].items():
        assert sha(B / name) == digest, name
    assert (B / manifest['prior_review']).exists()

source_packages = []
for package in packages['packages']:
    source = R / package['path']
    assert sha(source) == package['sha256']
    with zipfile.ZipFile(source) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == package['files']
        for name, digest in package['source_manifest'].items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest, name
            if name.startswith(('chapters/', 'assets/')) or name in ['style.tex', 'book.json']:
                assert sha(B / name) == digest, name
    target = O / package['name']
    atomic_copy(source, target)
    assert sha(target) == package['sha256']
    source_packages.append(dict(path=str(target.relative_to(W)), sha256=sha(target), files=package['files']))

untouched_pdfs = []
for name, digest in baseline['files'].items():
    if name.startswith('output/') and name.endswith('.pdf'):
        match = re.search(r'第0?(\d+)章_', name)
        if match and int(match[1]) not in content['changed_chapters']:
            assert sha(W / name) == digest, name
            untouched_pdfs.append(name)
for n in [1, 2, 5, 6, 7, 8, 27, 28]:
    old_state = read(R / 'previous-metadata/sample/xes-second-round/chapter_status.json')
    assert state['chapters'].get(str(n)) == old_state['chapters'].get(str(n)), n

docs = [W / 'README.md', B / 'README.md', O / 'README.md',
        O / '解答修订交付清单.md', R / 'README.md']
docs += [O / f'第{n}章交付清单.md' for n in range(20, 27)]
docs += [O / name for name in ['第20—24章图文与解答检查清单.md', '第10—19章修订交付清单.md', '第20—21章检查交付清单.md']]
broken = []
checked_links = 0
for path in docs:
    for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
        if target.startswith(('https://', 'http://', '#')):
            continue
        target = target.split('#', 1)[0].strip('<>')
        destination = Path(target) if target.startswith('/') else (path.parent / target).resolve()
        if destination == R / 'final_delivery_checks.json':
            continue  # This record is emitted below and saved with apply_patch.
        checked_links += 1
        if not destination.exists():
            broken.append(dict(document=str(path.relative_to(W)), target=target))
assert not broken, broken

evidence_names = ['content_checks.json', 'physics_checks.json', 'pdf_checks.json', 'package_checks.json', 'bundle_checks.json', 'visual_review.json', 'visual_findings.json', '修订题目清单.tsv']
record = dict(status='passed', completed_on='2026-10-23',
    changed_chapters=content['changed_chapters'], changed_solutions=104,
    prior_specific_findings_addressed=19, question_count=704,
    scope=visual['scope'], artifacts=artifacts, source_packages=source_packages,
    untouched_pdf_count=len(untouched_pdfs), untouched_pdfs=untouched_pdfs,
    checked_local_links=checked_links, broken_links=[],
    current_source_sha256=content['current_source_sha256'],
    metadata_sha256={str(path.relative_to(W)): sha(path) for path in docs + [B / 'chapter_status.json'] + [B / f'reviews/chapter-{n:02d}-sample.json' for n in content['changed_chapters']]},
    evidence_sha256={name:sha(R / name) for name in evidence_names},
    release_status='not_ready', formal_outputs_unchanged=True,
    unresolved_findings=[])
print(json.dumps(record, ensure_ascii=False, indent=2))
