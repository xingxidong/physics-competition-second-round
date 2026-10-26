"""Build both editions of changed chapters; publication is a separate checked step."""
from pathlib import Path
import concurrent.futures
import json
import re
import subprocess
import sys

H = Path(__file__).resolve().parent
B = H.parents[1]
W = B.parents[1]
O = W / 'output/pdf/二轮/审阅样章'
sys.path.insert(0, str(B / 'tools'))
from build import compile_pdf, wrapper
from quality import fingerprints, sha256, write_json

items = {x['number']: x for x in json.loads((B / 'book.json').read_text())['chapters']}
content = json.loads((H / 'content_checks.json').read_text())
chapters = list(map(int, sys.argv[1:])) or content['changed_chapters']

def output_name(n, training=False):
    suffix = '_无解答.pdf' if training else '_含详解.pdf'
    matches = [p.name for p in O.iterdir() if re.search(rf'第0?{n}章_', p.name) and p.name.endswith(suffix)]
    assert len(matches) == 1, (n, matches)
    return matches[0]

def run(n):
    item = items[n]
    title = item['title']
    compile_pdf(f'knowledge-pedagogy-20261023/chapter-{n:02d}-sample', f'第{n}章　{title}', [item], output_name(n), True)
    work = B / f'build/knowledge-pedagogy-20261023/chapter-{n:02d}-training-sample'
    work.mkdir(parents=True, exist_ok=True)
    source = wrapper(f'第{n}章　{title}训练（无解答）', [item], False)
    macro = 'rOneExercisesOnly' if n == 1 else 'rTwoExercisesOnly'
    source = source.replace(r'\begin{document}', '\\def\\' + macro + '{}' + '\n' + r'\begin{document}')
    (work / 'main.tex').write_text(source)
    before = fingerprints([item])
    write_json(work / 'artifact.json', dict(status='building', items=[item], successful_compile_passes=0))
    cmd = [str(Path.home() / '.local/bin/latexmk'), '-g', '-norc', '-xelatex',
           '-interaction=nonstopmode', '-halt-on-error', '-synctex=1',
           f'-outdir={work}', str(work / 'main.tex')]
    for pass_number in (1, 2):
        with (work / f'compile-pass-{pass_number}.log').open('w') as log:
            subprocess.run(cmd, cwd=B, stdout=log, stderr=subprocess.STDOUT, check=True)
    assert before == fingerprints([item]), 'Sources changed during compilation'
    subprocess.run(['qpdf', '--check', str(work / 'main.pdf')], check=True, stdout=subprocess.DEVNULL)
    write_json(work / 'artifact.json', dict(status='built_not_reviewed', items=[item],
               output_name=output_name(n, True), inputs=before, successful_compile_passes=2,
               pdf_sha256=sha256(work / 'main.pdf'), mode='questions_only'))
    print(f'CHAPTER {n}: BOTH EDITIONS BUILT', flush=True)

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    jobs = {pool.submit(run, n): n for n in chapters}
    failures = []
    for future in concurrent.futures.as_completed(jobs):
        try:
            future.result()
        except Exception as exc:
            failures.append((jobs[future], str(exc)))
            print('BUILD FAILED', jobs[future], exc, flush=True)
    assert not failures, failures
