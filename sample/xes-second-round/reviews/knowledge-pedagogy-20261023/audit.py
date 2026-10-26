"""Inventory knowledge explanations and detect blank or unusually sparse pages."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys
import fitz
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parent
B = R.parents[1]
W = B.parents[1]
O = W / 'output/pdf/二轮/审阅样章'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
save = lambda name, data: (R / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

if '--snapshot' in sys.argv:
    assert not (R / 'baseline.json').exists(), 'Baseline already exists'
    paths = list((B / 'chapters').glob('ch*.tex'))
    paths += [B / p for p in ['style.tex', 'book.json', 'chapter_status.json', 'README.md', 'tools/build.py', 'tools/quality.py']]
    paths += list((B / 'reviews').glob('chapter-*-sample.json'))
    paths += [p for p in O.iterdir() if p.suffix in ['.pdf', '.zip', '.md']]
    paths += [W / 'README.md']
    records = {}
    unavailable = []
    for path in paths:
        if path.stat().st_flags & 0x40000000:
            unavailable.append(str(path.relative_to(W)))
            continue
        target = R / 'previous' / path.relative_to(W)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        records[str(path.relative_to(W))] = sha(path)
    save('baseline.json', dict(files=records, unmodified_cloud_placeholders=unavailable, date='2026-10-23'))
    print('Snapshot files:', len(records), flush=True)

rows = []
for n in range(1, 27):
    for path in sorted((B / 'chapters').glob(f'ch{n:02d}*.tex')):
        if any(token in path.stem for token in ['diagram', 'figure', 'example', 'practice', 'solution', 'trace', 'layout']):
            continue
        source = path.read_text()
        headings = list(re.finditer(r'\\(subsubsection|subsection|section)\*?\{([^\n]+)\}', source))
        boundaries = [(m.start(), m.end(), m[1], m[2]) for m in headings]
        if not boundaries:
            continue
        for i, (start, end, level, title) in enumerate(boundaries):
            stop = boundaries[i + 1][0] if i + 1 < len(boundaries) else len(source)
            block = source[end:stop]
            prose = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', '', block, flags=re.S)
            prose = re.sub(r'(?<!\\)%[^\n]*', '', prose)
            cjk = len(re.findall('[\u4e00-\u9fff]', prose))
            formulas = len(re.findall(r'\\\[|\\begin\{(?:align|equation)', block))
            items = len(re.findall(r'\\item\b', block))
            if cjk == formulas == items == 0:
                continue
            rows.append(dict(chapter=n, file=str(path.relative_to(W)),
                line=source.count('\n', 0, start) + 1, title=title, level=level,
                prose_cjk=cjk, display_groups=formulas, list_items=items,
                candidate=cjk < 170 or items >= 3,
                excerpt=prose[:250]))
save('knowledge_inventory.json', dict(chapters=26, section_count=len(rows), rows=rows))
for n in range(1, 27):
    chosen = [d for d in rows if d['chapter'] == n]
    weak = [d for d in chosen if d['candidate']]
    print(f'CH{n:02d}: {len(chosen)} blocks; {len(weak)} structural candidates; ' + ' / '.join(d['title'] for d in weak), flush=True)

if '--pages' in sys.argv:
    records = {}
    render = R / 'before'
    render.mkdir(exist_ok=True)
    images = []
    for path in sorted(O.glob('*.pdf')):
        match = re.search(r'第0?(\d+)章_', path.name)
        if not match or not 1 <= int(match[1]) <= 26:
            continue
        n = int(match[1]); training = '无解答' in path.name
        doc = fitz.open(path)
        blank = []; sparse = []; data = []
        for index, page in enumerate(doc):
            body = fitz.Rect(35, 63, page.rect.width - 35, page.rect.height - 53)
            blocks = page.get_text('blocks', clip=body)
            text = ''.join(b[4] for b in blocks if len(b) > 4)
            text_chars = len(re.sub(r'\s+', '', text))
            rectangles = [fitz.Rect(b[:4]) for b in blocks if len(b) > 4 and b[4].strip()]
            for drawing in page.get_drawings():
                rect = drawing['rect'] & body
                if not rect.is_empty and rect.width < body.width * .99:
                    rectangles.append(rect)
            bottom = max((rect.y1 for rect in rectangles), default=body.y0)
            extent = max(0, min(1, (bottom - body.y0) / body.height))
            is_blank = False
            if text_chars < 8:
                pix = page.get_pixmap(dpi=45, colorspace=fitz.csGRAY, clip=body, alpha=False)
                dark = sum(v < 220 for v in pix.samples) / len(pix.samples)
                is_blank = dark < .0005
            if is_blank:
                blank.append(index + 1)
            # Covers, contents, and final pages have a separate purpose.
            is_sparse = index >= (1 if training else 2) and index < len(doc)-1 and extent < .58
            if is_sparse:
                sparse.append(index + 1)
            if is_blank or is_sparse:
                name = render / f'ch{n:02d}-{ "training" if training else "lecture"}-p{index+1:03d}.png'
                page.get_pixmap(dpi=80, alpha=False).save(name)
                images.append(name)
            data.append(dict(page=index+1, body_text_chars=text_chars, last_content_fraction=round(extent, 3), blank=is_blank, sparse_candidate=is_sparse))
        records[path.name] = dict(chapter=n, training=training, pages=len(doc), sha256=sha(path),
            blank_pages=blank, sparse_candidates=sparse, page_metrics=data)
    for start in range(0, len(images), 12):
        group = images[start:start+12]
        cols = 4; rows_count = (len(group)+cols-1)//cols
        canvas = Image.new('RGB', (cols*360, rows_count*525), 'white'); draw = ImageDraw.Draw(canvas)
        for i, path in enumerate(group):
            im=Image.open(path).convert('RGB');im.thumbnail((350, 493))
            x=i%cols*360;y=i//cols*525
            canvas.paste(im,(x+5,y+25));draw.text((x+6,y+5),path.stem,fill='black')
        canvas.save(render/f'sparse-atlas-{start//12+1:02d}.jpg',quality=94)
    save('blank_pages_before.json', dict(files=records, blank_count=sum(len(d['blank_pages']) for d in records.values()), sparse_count=sum(len(d['sparse_candidates']) for d in records.values()), atlas_count=(len(images)+11)//12))
    print('PDFs',len(records),'blank',sum(len(d['blank_pages']) for d in records.values()),'sparse candidates',sum(len(d['sparse_candidates']) for d in records.values()),flush=True)
