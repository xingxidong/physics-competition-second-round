"""Check the exact current PDFs, locate expanded explanations, and render reviews."""
from pathlib import Path
import difflib
import hashlib
import json
import re
import sys
import fitz
from PIL import Image, ImageDraw

R=Path(__file__).resolve().parent
B=R.parents[1]
W=B.parents[1]
O=W/'output/pdf/二轮/审阅样章'
sys.path.insert(0,str(B/'tools'))
from quality import artifact_errors
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cjk=lambda s:''.join(re.findall('[\u4e00-\u9fff]',s))
content=read(R/'content_checks.json')
before=read(R/'blank_pages_before.json')['files']
render=R/'after';render.mkdir(exist_ok=True)
results={};atlases=[]

def atlas(paths,target):
    cols=min(3,len(paths));rows=(len(paths)+cols-1)//cols
    canvas=Image.new('RGB',(cols*600,rows*850),'white');draw=ImageDraw.Draw(canvas)
    for i,path in enumerate(paths):
        im=Image.open(path).convert('RGB');im.thumbnail((584,814))
        x=i%cols*600;y=i//cols*850
        canvas.paste(im,(x+8,y+26));draw.text((x+8,y+6),path.stem,fill='black')
    canvas.save(target,quality=94);atlases.append(str(target.relative_to(R)))

selected=list(map(int,sys.argv[1:])) or list(range(1,27))
for n in selected:
    for training in [False,True]:
        tag=f'chapter-{n:02d}-'+('training-sample'if training else'sample')
        matches=[p for p in O.glob('高中物理竞赛二轮*.pdf') if re.search(rf'第0?{n}章_',p.name) and ('无解答' in p.name)==training]
        assert len(matches)==1,(n,training,matches)
        target=matches[0]
        changed=n in content['changed_chapters']
        if changed:
            work=B/'build/knowledge-pedagogy-20261023'/tag
            assert not artifact_errors(work),artifact_errors(work)
            pdf=work/'main.pdf';artifact=read(work/'artifact.json')
            assert artifact['output_name']==target.name
        else:
            pdf=target;work=None
        doc=fitz.open(pdf);errors=[];blank=[];sparse=[];white=[];outside=[];captions=[];page_metrics=[]
        strings=[p.get_text()for p in doc];cjk_pages=[cjk(s)for s in strings]
        old_doc=fitz.open(R/'previous'/target.relative_to(W))
        def body_text(document):
            return re.sub(r'\s+','', ''.join(p.get_text(clip=fitz.Rect(30,63,p.rect.width-30,p.rect.height-53))for p in list(document)[1:]))
        for i,page in enumerate(doc,1):
            body=fitz.Rect(35,63,page.rect.width-35,page.rect.height-53)
            blocks=page.get_text('blocks',clip=body)
            text=''.join(d[4]for d in blocks if len(d)>4)
            rectangles=[fitz.Rect(d[:4])for d in blocks if len(d)>4 and d[4].strip()]
            for drawing in page.get_drawings():
                rect=drawing['rect']&body
                if not rect.is_empty and rect.width<body.width*.99:rectangles.append(rect)
            bottom=max((r.y1 for r in rectangles),default=body.y0)
            fraction=max(0,min(1,(bottom-body.y0)/body.height))
            is_blank=False
            if len(re.sub(r'\s+','',text))<8:
                pix=page.get_pixmap(dpi=45,colorspace=fitz.csGRAY,clip=body,alpha=False)
                is_blank=sum(v<220 for v in pix.samples)/len(pix.samples)<.0005
            if is_blank:blank.append(i)
            if i>=(2 if training else 3)and i<len(doc)and fraction<.58:sparse.append(i)
            page_metrics.append(dict(page=i,last_content_fraction=round(fraction,3),blank=is_blank))
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    line_text=''.join(s['text']for s in line['spans'])
                    m=re.match(r'图\s*(\d+)\.(\d+)\s*[:：]',line_text)
                    if m:captions.append(dict(number=f'{m[1]}.{m[2]}',page=i,y=line['bbox'][1]))
                    for span in line['spans']:
                        if not span['text'].strip():continue
                        if span['color']==0xffffff:white.append(dict(page=i,text=span['text']))
                        x0,y0,x1,y1=span['bbox']
                        if x0<12 or x1>page.rect.width-12 or y0<8 or y1>page.rect.height-8:outside.append(dict(page=i,text=span['text']))
                        if '\ufffd' in span['text']:errors.append('replacement glyph')
        intentional_white=[]
        if white:
            old_white=[]
            for op in old_doc:
                for block in op.get_text('dict')['blocks']:
                    for line in block.get('lines',[]):
                        old_white.extend(s['text']for s in line['spans']if s['color']==0xffffff and s['text'].strip())
            if n==16 and not training and sorted(x['text']for x in white)==sorted(old_white):
                intentional_white=white;white=[]
        if white:errors.append(f'white text spans: {len(white)}')
        if outside:errors.append(f'outside page spans: {len(outside)}')
        if blank:errors.append(f'blank pages: {blank}')
        sequence=[int(d['number'].split('.')[1])for d in captions]
        if sequence!=list(range(1,len(sequence)+1)):errors.append('nonconsecutive figure captions')
        overfull=[]
        if work:
            log=(work/'main.log').read_text(errors='replace')
            if re.search(r'undefined references|multiply defined|Missing character:',log,re.I):errors.append('references or glyphs')
            overfull=[float(v)for v in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide\)',log)]
            if overfull:errors.append(f'overfull hboxes: {overfull}')
        same_training=body_text(doc)==body_text(old_doc)if training else None
        if training and not same_training:errors.append('training text changed')
        review_pages=set(sparse);located={};unlocated=[]
        if not training:
            for record in [d for d in content['changed_files']if d['chapter']==n]:
                path=W/record['file']
                if any(token in path.stem for token in ['solution','example','practice']):continue
                old=(R/'previous'/record['file']).read_text();new=path.read_text()
                chunks=[]
                for op,a0,a1,b0,b1 in difflib.SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
                    if op in ['replace','insert']:chunks+=re.findall('[\u4e00-\u9fff]{10,}',new[b0:b1])
                if not chunks:continue
                hits=set()
                for chunk in chunks:
                    hit=[j+1 for j,text in enumerate(cjk_pages)if chunk[:22]in text]
                    if 1<=len(hit)<=2:hits.update(hit)
                if not hits:unlocated.append(path.name)
                located[path.name]=sorted(hits);review_pages.update(hits)
            # Map previous sparse pages to the same surviving prose, even when
            # the forced page break that caused the old whitespace is gone.
            for old_page in before[target.name]['sparse_candidates']:
                prose=cjk(old_doc[old_page-1].get_text())
                # Omit running header before locating the body fragment.
                prose=cjk(old_doc[old_page-1].get_text(clip=fitz.Rect(30,70,old_doc[old_page-1].rect.width-30,old_doc[old_page-1].rect.height-55)))
                for offset in [0,12,24]:
                    token=prose[offset:offset+18]
                    if len(token)<10:continue
                    hits=[j+1 for j,text in enumerate(cjk_pages)if token in text]
                    if len(hits)==1:review_pages.add(hits[0]);break
        if unlocated:errors.append('cannot locate changed knowledge files: '+','.join(unlocated))
        if n==5 and not training:
            review_pages.update(i+1 for i,text in enumerate(cjk_pages) if '圆轨道条件与驻点处曲率为' in text)
        if training:
            for old_page in before[target.name]['sparse_candidates']:
                old_p=old_doc[old_page-1]
                prose=cjk(old_p.get_text(clip=fitz.Rect(30,70,old_p.rect.width-30,old_p.rect.height-55)))
                for offset in [0,12,24]:
                    token=prose[offset:offset+18]
                    if len(token)<10:continue
                    hits=[j+1 for j,text in enumerate(cjk_pages) if token in text]
                    if len(hits)==1:review_pages.add(hits[0]);break
        chosen=sorted({p for i in review_pages for p in [i-1,i,i+1]if 1<=p<=len(doc)})
        # Every knowledge continuation is rendered; layout-only chapter output
        # includes the old sparse locations and any remaining sparse candidates.
        paths=[]
        for page in chosen:
            image=render/f'ch{n:02d}-{ "training"if training else"lecture"}-p{page:03d}.png'
            doc[page-1].get_pixmap(dpi=105,alpha=False).save(image);paths.append(image)
        for start in range(0,len(paths),6):atlas(paths[start:start+6],render/f'ch{n:02d}-{ "training"if training else"lecture"}-atlas-{start//6+1:02d}.jpg')
        data=dict(status='passed'if not errors else'failed',output_name=target.name,pdf_path=str(pdf.relative_to(W)),pdf_sha256=sha(pdf),
            pages=len(doc),figure_count=len(captions),blank_pages=blank,sparse_candidates=sparse,
            prior_sparse_candidates=before[target.name]['sparse_candidates'],page_metrics=page_metrics,
            intentional_white_on_dark_table_labels=intentional_white,white_text=white,outside_page=outside,
            overfull_hbox_pt=overfull,training_text_unchanged=same_training,
            located_knowledge_pages=located,rendered_pages=chosen,captions=captions,errors=errors)
        results[tag]=data
        print(tag,len(doc),'pages','sparse',sparse,'errors',errors,flush=True)
out=dict(status='passed'if all(d['status']=='passed'for d in results.values())else'failed',
    artifacts=results,blank_count=sum(len(d['blank_pages'])for d in results.values()),
    sparse_count=sum(len(d['sparse_candidates'])for d in results.values()),atlases=atlases,
    current_source_sha256=content['current_source_sha256'])
(R/('pdf_checks.json' if selected==list(range(1,27)) else 'pdf_checks-partial.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print('PDF review:',out['status'],'blank',out['blank_count'],'sparse',out['sparse_count'],'atlases',len(atlases))
assert out['status']=='passed'
