from pathlib import Path
import json
import re
import sys
import fitz
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import artifact_errors, sha256
from release import pdf_errors

previous = json.loads((HERE/'previous_reviews.json').read_text())
chapter_status = json.loads((BOOK/'chapter_status.json').read_text())['chapters']
baseline = json.loads((HERE/'before_pdf.json').read_text())
render = HERE/'render'
render.mkdir(exist_ok=True)
selected = list(map(int, sys.argv[1:])) or list(range(1,9))
results = json.loads((HERE/'pdf_checks.json').read_text())['artifacts'] if sys.argv[1:] else {}
for chapter in selected:
    tags = [f'chapter-{chapter:02}-sample',f'chapter-{chapter:02}-training-sample'] if chapter<8 else ['chapter-08-humanized-draft']
    for tag in tags:
        training = 'training' in tag
        work = BOOK/'build'/tag
        errors = artifact_errors(work)+pdf_errors(work/'main.pdf', not training)
        assert not errors, (tag, errors)
        log = (work/'main.log').read_text()
        assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined', log), tag
        aux = (work/'main.aux').read_text()
        pattern = rf'\\newlabel\{{(r2ch{chapter:02}:pr:[^}}]+)\}}\{{\{{([^}}]+)\}}'
        labels = dict(re.findall(pattern, aux))
        if chapter<8:
            counts = previous[str(chapter)].get('counts', chapter_status[str(chapter)])
            assert len(labels)==counts['practices'],(tag,len(labels))
            assert set(labels.values())=={f'{chapter}.{n}' for n in range(1,counts['practices']+1)}, tag
        with fitz.open(work/'main.pdf') as doc:
            pages = [page.get_text() for page in doc]
            text = '\n\n'.join(pages)
            assert '??' not in text and '\ufffd' not in text,tag
            assert not re.search(r'原题出处|改编说明|学生版讲义|秋季|春季|寒假|学而思',text),tag
            figures=[]
            for index,page in enumerate(doc):
                for block in page.get_text('dict')['blocks']:
                    for line in block.get('lines',[]):
                        value=''.join(span['text'] for span in line['spans'])
                        match=re.match(rf'图\s*{chapter}\.(\d+)[:：]',value)
                        if match:
                            figures.append(dict(number=int(match[1]),page=index+1,caption=value,bbox=line['bbox']))
            assert len({f['number'] for f in figures})==len(figures),tag
            assert {f['number'] for f in figures}==set(range(1,len(figures)+1)),tag
            if chapter<8:
                examples = set(re.findall(rf'例\s*{chapter}\.(\d+)',text))
                assert examples==({str(n) for n in range(1,counts['examples']+1)} if not training else set()),tag
                if not training:
                    assert len(figures)==counts['figures'],(tag,len(figures))
                else:
                    assert '解答\n' not in text and '提示：' not in text,tag
                    old='\n\n'.join(baseline[tag]['text_pages'])
                    assert re.sub(r'\s+','',text)==re.sub(r'\s+','',old),(tag,'training content changed')
            else:
                examples=set()
            (render/f'{tag}-text.txt').write_text(text)
            sheets=[]
            for start in range(0,len(doc),12):
                sheet=Image.new('RGB',(1230,1848),'#b0b0b0')
                draw=ImageDraw.Draw(sheet)
                for index in range(start,min(start+12,len(doc))):
                    pix=doc[index].get_pixmap(matrix=fitz.Matrix(395/doc[index].rect.width,395/doc[index].rect.width))
                    im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
                    im.thumbnail((395,435))
                    pos=index-start;x=pos%3*410;y=pos//3*462
                    sheet.paste(im,(x,y+23));draw.text((x+5,y+5),f'{tag} / page {index+1}',fill='black')
                name=f'{tag}-contact-{start//12+1:02}.jpg';sheet.save(render/name,quality=92);sheets.append('reviews/humanizer-20261008/render/'+name)
            # Larger first teaching/intro page for checking the newly rewritten opening.
            if not training:
                index=2 if chapter<8 else min(2,len(doc)-1)
                doc[index].get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(render/f'{tag}-opening.png')
            results[tag]=dict(chapter=chapter,pages=len(doc),figures=len(figures),figure_captions=figures,
                              exercises=len(labels),examples=len(examples),pdf_sha256=sha256(work/'main.pdf'),
                              inputs=json.loads((work/'artifact.json').read_text())['inputs'],
                              contact_sheets=sheets,training_text_unchanged=training)
        print(tag,{key:results[tag][key] for key in ['pages','figures','exercises','examples']},flush=True)
(HERE/'pdf_checks.json').write_text(json.dumps(dict(status='passed',artifacts=results),ensure_ascii=False,indent=2)+'\n')
print('All current PDF, numbering, fonts, references and training-text checks passed',flush=True)
