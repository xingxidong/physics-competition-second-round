from pathlib import Path
import concurrent.futures
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
sys.path.insert(0, str(BOOK/'tools'))
from build import compile_pdf
from quality import fingerprints, sha256, write_json


def rebuild(number):
    for kind in ('sample', 'training-sample'):
        tag = f'chapter-{number:02}-{kind}'
        work = BOOK/'build'/tag
        previous = json.loads((work/'artifact.json').read_text())
        items = previous['items']
        before = fingerprints(items)
        write_json(work/'artifact.json', dict(status='building', items=items, successful_compile_passes=0))
        cmd = [str(Path.home()/'.local/bin/latexmk'), '-g', '-norc', '-xelatex',
               '-interaction=nonstopmode', '-halt-on-error', '-synctex=1',
               f'-outdir={work}', str(work/'main.tex')]
        for n in (1, 2):
            with (work/f'compile-pass-{n}.log').open('w') as stream:
                subprocess.run(cmd, cwd=BOOK, stdout=stream, stderr=subprocess.STDOUT, check=True)
            print(f'{tag}: pass {n}/2', flush=True)
        assert before == fingerprints(items)
        subprocess.run(['qpdf', '--check', str(work/'main.pdf')], stdout=subprocess.DEVNULL, check=True)
        result = dict(previous, status='built_not_reviewed', inputs=before,
                      successful_compile_passes=2, pdf_sha256=sha256(work/'main.pdf'),
                      prose_revision='humanizer-20261008')
        write_json(work/'artifact.json', result)
    return number


if __name__ == '__main__':
    selected = list(map(int, sys.argv[1:])) or list(range(1,8))
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(rebuild, selected))
    if not sys.argv[1:]:
        items = [{'number':8, 'title':'流体', 'volume':'mechanics'}]
        compile_pdf('chapter-08-humanized-draft', '第08章　流体（文字修订底稿，待内容审阅）',
                    items, '第08章_流体_文字修订底稿_待审阅.pdf', True)
    print('Current chapter builds complete', flush=True)
