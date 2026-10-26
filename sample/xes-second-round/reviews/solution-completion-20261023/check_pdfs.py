"""Inspect current PDFs and render changed solution pages and referenced new figures."""
from pathlib import Path
import collections
import difflib
import hashlib
import json
import re
import sys
import fitz
from PIL import Image, ImageDraw

H = Path(__file__).resolve().parent
B = H.parents[1]
W = B.parents[1]
sys.path.insert(0, str(B / 'tools'))
from quality import artifact_errors
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
read = lambda p: json.loads(p.read_text())
content = read(H / 'content_checks.json')
current = {x['id']: x for x in read(H / 'solution_census.json')['rows']}
previous = {x['id']: x for x in read(H / 'previous/audit/solution-depth-20261023/solution_census.json')['rows']}
render = H / 'render'
render.mkdir(exist_ok=True)
results = {}
all_atlases = []

def only_cjk(text):
    return ''.join(re.findall('[\u4e00-\u9fff]', text))

def atlas(paths, target, columns=3, rows=2, cell=(600,850)):
    columns=min(columns,len(paths))
    rows=min(rows,(len(paths)+columns-1)//columns)
    canvas = Image.new('RGB',(columns*cell[0],rows*cell[1]),'white')
    draw=ImageDraw.Draw(canvas)
    for index,path in enumerate(paths):
        im=Image.open(path).convert('RGB')
        im.thumbnail((cell[0]-16,cell[1]-36))
        x=index%columns*cell[0];y=index//columns*cell[1]
        canvas.paste(im,(x+8,y+26));draw.text((x+8,y+6),path.stem,fill='black')
    canvas.save(target,quality=94)
    all_atlases.append(str(target.relative_to(H)))

selected=list(map(int,sys.argv[1:])) or content['changed_chapters']
for n in selected:
    for training in [False,True]:
        tag=f'chapter-{n:02d}-'+('training-sample' if training else 'sample')
        work=B/'build/solution-completion-20261023'/tag
        errors=artifact_errors(work)
        assert not errors,errors
        artifact=read(work/'artifact.json')
        pdf=work/'main.pdf'
        doc=fitz.open(pdf)
        texts=[page.get_text() for page in doc]
        cjk=[only_cjk(t) for t in texts]
        white=[];outside=[];replacement=[];captions=[]
        for page_index,page in enumerate(doc,1):
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    line_text=''.join(span['text'] for span in line['spans'])
                    m=re.match(r'图\s*(\d+)\.(\d+)\s*[:：]',line_text)
                    if m:
                        captions.append(dict(number=f'{m[1]}.{m[2]}',page=page_index,y=line['bbox'][1],caption=line_text))
                    for span in line['spans']:
                        if not span['text'].strip():continue
                        if span['color']==0xffffff:white.append(dict(page=page_index,text=span['text']))
                        x0,y0,x1,y1=span['bbox']
                        if x0<12 or x1>page.rect.width-12 or y0<8 or y1>page.rect.height-8:
                            outside.append(dict(page=page_index,text=span['text'],bbox=span['bbox']))
                        if '\ufffd' in span['text']:replacement.append(dict(page=page_index,text=span['text']))
        intentional_white=[]
        if n==16 and not training and white:
            # Visually confirmed: the unchanged periodic-table metalloid cells
            # use white labels on dark fill. Never allow white answer text.
            baseline_pdf=H/'previous/output/pdf/二轮/审阅样章'/artifact['output_name']
            baseline_doc=fitz.open(baseline_pdf)
            old_white=[]
            for block in baseline_doc[6].get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    old_white.extend(span['text'] for span in line['spans'] if span['color']==0xffffff and span['text'].strip())
            expected={'5','B','14','Si','32','Ge','33','As','51','Sb','52','Te','85','At','类金属'}
            if all(x['page']==7 and x['text'] in expected for x in white) and collections.Counter(x['text'] for x in white)==collections.Counter(old_white):
                intentional_white=white;white=[]
        log=(work/'main.log').read_text(errors='replace')
        if re.search(r'(undefined references|multiply defined|Missing character:)',log,re.I):
            errors.append('Unresolved references, duplicate labels or missing glyphs in final TeX log')
        if white:errors.append(f'White text: {len(white)} spans')
        if outside:errors.append(f'Outside page: {len(outside)} spans')
        if replacement:errors.append(f'Replacement characters: {len(replacement)} spans')
        numbers=[int(x['number'].split('.')[1]) for x in captions]
        if numbers!=list(range(1,len(numbers)+1)):
            errors.append('Figure caption sequence is not consecutive')
        overfull=[float(x) for x in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide\)',log)]
        data=dict(status='passed' if not errors else 'failed',pdf_sha256=sha(pdf),
                  pages=len(doc),figure_count=len(captions),errors=errors,
                  white_text=white,intentional_white_on_dark_table_labels=intentional_white,
                  outside_page=outside,replacement_characters=replacement,
                  overfull_hbox_pt=overfull,captions=captions)
        if training:
            old_pdf=H/'previous/output/pdf/二轮/审阅样章'/artifact['output_name']
            old_doc=fitz.open(old_pdf)
            normalize=lambda t:re.sub(r'\s+','',t)
            same=normalize(''.join(texts[1:]))==normalize(''.join(p.get_text() for p in list(old_doc)[1:]))
            data['training_body_text_unchanged']=same
            if not same:errors.append('Training PDF body differs from baseline')
        else:
            changed_pages=set()
            solution_pages={}
            for record in [x for x in content['changed_solutions'] if x['chapter']==n]:
                identifier=record['id'];new=current[identifier]['metrics']['formula_free_text'];old=previous[identifier]['metrics']['formula_free_text']
                added=[]
                for op,a0,a1,b0,b1 in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
                    if op in ['insert','replace']:added.extend(re.findall('[\u4e00-\u9fff]{8,}',new[b0:b1]))
                candidates=added or re.findall('[\u4e00-\u9fff]{10,}',new)
                hits=set()
                for chunk in candidates:
                    chunk=chunk[:24]
                    match=[i+1 for i,t in enumerate(cjk) if chunk in t]
                    if 1<=len(match)<=2:hits.update(match)
                if not hits:
                    errors.append(f'Cannot locate revised answer in PDF: {identifier}')
                solution_pages[identifier]=sorted(hits)
                changed_pages.update(hits)
            # Locate literal figure references newly added to chapter sources.
            old_figs=set();new_figs=set()
            for p in (B/'chapters').glob(f'ch{n:02d}*.tex'):
                pat=rf'r2ch{n:02d}:fig:[A-Za-z0-9-]+'
                new_figs.update(re.findall(pat,p.read_text()))
                prior=H/'previous'/p.relative_to(W)
                if prior.exists():old_figs.update(re.findall(pat,prior.read_text()))
            label_records={}
            aux=(work/'main.aux').read_text(errors='replace')
            for name,number,page in re.findall(r'\\newlabel\{([^{}]+)\}\{\{([^{}]+)\}\{([^{}]+)\}',aux):
                label_records[name]=(number,page)
            new_figures=[];crops=[]
            for label in sorted(new_figs-old_figs):
                if label not in label_records:
                    errors.append(f'Missing figure label: {label}');continue
                number,_=label_records[label]
                matches=[x for x in captions if x['number']==number]
                if len(matches)!=1:
                    errors.append(f'Cannot locate unique caption: {label}, {number}');continue
                fig=matches[0];page=doc[fig['page']-1];y=fig['y']
                name=render/f'ch{n:02d}-figure-{number.replace(".","-")}.png'
                page.get_pixmap(dpi=150,alpha=False,clip=fitz.Rect(32,max(32,y-320),page.rect.width-32,min(page.rect.height-28,y+42))).save(name)
                crops.append(name);changed_pages.add(fig['page'])
                new_figures.append(dict(label=label,number=number,page=fig['page'],image=str(name.relative_to(H))))
            # Include adjacent pages to review formula and solution continuation boundaries.
            review_pages=sorted({j for i in changed_pages for j in (i-1,i,i+1) if 1<=j<=len(doc)})
            images=[]
            for page in review_pages:
                name=render/f'ch{n:02d}-page-{page:03d}.png'
                doc[page-1].get_pixmap(dpi=105,alpha=False).save(name);images.append(name)
            for start in range(0,len(images),6):
                atlas(images[start:start+6],render/f'ch{n:02d}-pages-atlas-{start//6+1:02d}.jpg')
            for start in range(0,len(crops),6):
                atlas(crops[start:start+6],render/f'ch{n:02d}-figures-atlas-{start//6+1:02d}.jpg',columns=2,rows=3,cell=(800,540))
            data.update(solution_pages=solution_pages,rendered_solution_and_adjacent_pages=review_pages,figures_to_review=new_figures)
        data['status']='passed' if not errors else 'failed'
        results[tag]=data
        print(tag,len(doc),'pages',len(captions),'figures','errors',len(errors),'overfull',overfull,flush=True)

out=dict(status='passed' if all(x['status']=='passed' for x in results.values()) else 'failed',
         checked_chapters=selected,artifacts=results,atlases=all_atlases,current_source_sha256=content['current_source_sha256'])
result_name='pdf_checks.json' if selected==content['changed_chapters'] else 'pdf_checks-partial.json'
(H/result_name).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('PDF checks:',out['status'],'atlases:',len(all_atlases))
if out['status']!='passed':
    print({k:v['errors'] for k,v in results.items() if v['errors']})
    raise SystemExit(1)
