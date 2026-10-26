"""Inspect and render the twenty current builds, leaving historical evidence intact."""
from pathlib import Path
import sys,re,json,hashlib
import fitz
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import artifact_errors,sha256
from release import pdf_errors
before=json.loads((HERE/'before.json').read_text())
counts={int(n):(v['counts']['examples'],v['counts']['practices'],v['counts']['figures']) for n,v in before.items()}
phrases={10:['摩尔体积','练10.6'],11:['端板保持平行','零频'],12:['面积函数','干球'],13:['平均自由程','练13.13'],14:['转动惯量','练14.13'],15:['切向力','麦克斯韦电容'],16:['带底','横向短接'],17:['666','束缚电流'],18:['实际场边界','临界阻尼'],19:['正则角动量','贝塞尔函数']}
requested=set(map(int,sys.argv[1:])) if len(sys.argv)>1 else set(counts)
results=json.loads((HERE/'pdf_checks.json').read_text())['artifacts'] if len(sys.argv)>1 and (HERE/'pdf_checks.json').exists() else {}
for n,(examples,practices,figures) in counts.items():
    if n not in requested:continue
    out=HERE/f'ch{n:02d}'/'render';out.mkdir(parents=True,exist_ok=True)
    for training in [False,True]:
        tag=f'chapter-{n:02d}-'+('training-sample' if training else 'sample');work=BOOK/'build'/tag
        errors=artifact_errors(work)+pdf_errors(work/'main.pdf',not training);assert not errors,errors
        warnings=re.findall(r'.*(?:Warning:|Overfull|Underfull|Missing character|undefined|multiply defined).*',(work/'main.log').read_text());assert not warnings,warnings
        labels=dict(re.findall(r'\\newlabel\{(r2ch'+str(n)+r':pr:[^}]+)\}\{\{([^}]+)\}',(work/'main.aux').read_text()))
        assert len(labels)==practices and set(labels.values())=={f'{n}.{i}' for i in range(1,practices+1)},labels
        with fitz.open(work/'main.pdf') as pdf:
            texts=[p.get_text() for p in pdf];text='\n\n'.join(texts)
            assert '??' not in text and '\ufffd' not in text
            assert not re.search(r'原题出处|改编说明|学生版讲义|秋季|春季|寒假|学而思',text)
            nums=set(re.findall(r'例\s*'+str(n)+r'\.(\d+)',text))
            assert nums==(set() if training else {str(i) for i in range(1,examples+1)}),nums
            if training:assert not re.search(r'训练题详解|训练提示与详细解答|练习提示与详细解答|提示：',text)
            else:
                assert len(re.findall(r'练\s*'+str(n)+r'\.(\d+)',text))>=2*practices
            figs=[];detail_pages=set()
            for i,page in enumerate(pdf):
                for b in page.get_text('dict')['blocks']:
                    for line in b.get('lines',[]):
                        st=''.join(sp['text'] for sp in line['spans'])
                        match=re.match(r'图\s*'+str(n)+r'\.(\d+)[:：]',st)
                        if match:
                            num=int(match[1]);figs.append(dict(number=num,page=i+1,caption=st))
                            if not training:
                                y=line['bbox'][1];clip=fitz.Rect(35,max(35,y-280),page.rect.width-35,min(page.rect.height-35,y+38))
                                page.get_pixmap(matrix=fitz.Matrix(1.7,1.7),clip=clip,alpha=False).save(out/f'figure-{num:02d}.png')
                                if (n,num) in [(11,17),(12,20),(15,20),(18,4)]:detail_pages.add(i+1)
                normalized=''.join(texts[i].split())
                if not training and any(p in normalized for p in phrases[n]):
                    # Solutions are also retained when the same exercise occurs in the question section.
                    detail_pages.add(i+1)
                page.get_pixmap(matrix=fitz.Matrix(.85,.85),alpha=False).save(out/f'{tag}-page-{i+1:02d}.png')
            assert {f['number'] for f in figs}==set(range(1,len(figs)+1)) and len({f['number'] for f in figs})==len(figs)
            if not training:assert len(figs)==figures,(n,len(figs),figures)
            
            for pg in sorted(detail_pages):
                pdf[pg-1].get_pixmap(matrix=fitz.Matrix(1.9,1.9),alpha=False).save(out/f'{tag}-detail-{pg:02d}.png')
            for start in range(0,len(pdf),9):
                sheet=Image.new('RGB',(1110,1647),'#b0b0b0');draw=ImageDraw.Draw(sheet)
                for i in range(start,min(start+9,len(pdf))):
                    im=Image.open(out/f'{tag}-page-{i+1:02d}.png');im.thumbnail((360,512));j=i-start;xx=j%3*370;yy=j//3*549
                    sheet.paste(im,(xx,yy+26));draw.text((xx+5,yy+7),f'Chapter {n} / PDF page {i+1}',fill='black')
                sheet.save(out/f'{tag}-contact-{start//9+1:02d}.jpg',quality=93)
            (out/f'{tag}-text.txt').write_text(text)
            results[tag]=dict(status='passed',pages=len(pdf),examples=len(nums),exercises=practices,figures=len(figs),figures_manifest=figs,detail_pages=sorted(detail_pages),pdf_sha256=sha256(work/'main.pdf'),input_sha256=json.loads((work/'artifact.json').read_text())['inputs'])
        print(tag,results[tag]['pages'],'pages;',len(figs),'figures',flush=True)
    lecture=results[f'chapter-{n:02d}-sample'];figs=lecture['figures_manifest']
    for start in range(0,len(figs),8):
        sheet=Image.new('RGB',(1100,1080),'#b0b0b0');draw=ImageDraw.Draw(sheet)
        for j,f in enumerate(figs[start:start+8]):
            im=Image.open(out/f'figure-{f["number"]:02d}.png');im.thumbnail((540,240));xx=j%2*550;yy=j//2*270
            sheet.paste(im,(xx,yy+24));draw.text((xx+5,yy+6),f'Figure {f["number"]} / PDF page {f["page"]}',fill='black')
        sheet.save(out/f'figures-contact-{start//8+1:02d}.jpg',quality=94)
(HERE/'pdf_checks.json').write_text(json.dumps(dict(status='passed',artifacts=results,limits='结构、字体嵌入、引用、题号、禁用出处文本、编译日志及渲染检查；目视结论另记。'),ensure_ascii=False,indent=2)+'\n')
