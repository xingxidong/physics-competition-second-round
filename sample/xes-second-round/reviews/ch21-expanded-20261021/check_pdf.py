from pathlib import Path
import sys,re,json,subprocess
import fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1]
sys.path.insert(0,str(B/'tools'))
from quality import artifact_errors,sha256
from release import pdf_errors
R=H/'render';R.mkdir(exist_ok=True)
result={}
for kind in ['sample','training-sample']:
    tag='chapter-21-'+kind;work=B/'build'/tag;pdf=work/'main.pdf'
    errors=artifact_errors(work)+pdf_errors(pdf,kind=='sample')
    log=(work/'main.log').read_text()
    warnings=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',log,re.M)
    doc=fitz.open(pdf);alltext='\n'.join(p.get_text() for p in doc)
    white_text=[]
    for number,page in enumerate(doc,1):
        spans=[s for b in page.get_text('dict')['blocks'] for line in b.get('lines',[]) for s in line['spans']]
        chars=sum(len(s['text'].strip()) for s in spans if s['color']==0xffffff)
        if chars:white_text.append(dict(page=number,characters=chars))
    errors += ['white text on white paper '+str(x) for x in white_text]
    bad=re.findall(r'账|帐|帳|学而思|原题出处|改编自|物理学大题典|TODO|\?\?',alltext)
    errors += warnings+['forbidden text '+x for x in bad]
    (H/(kind+'-text.txt')).write_text(alltext)
    imgs=[];figs=[]
    for i,p in enumerate(doc,1):
        path=R/f'{kind}-{i:02d}.png';p.get_pixmap(dpi=105,alpha=False).save(path);imgs.append(path)
        for block in p.get_text('dict')['blocks']:
            for ln in block.get('lines',[]):
                t=''.join(sp['text'] for sp in ln['spans'])
                m=re.match(r'图\s*21\.(\d+)：',t)
                if m:
                    num=int(m[1]);figs.append(dict(number=num,page=i,caption=t,bbox=ln['bbox']))
                    y=ln['bbox'][1];height=190 if num!=5 else 340
                    p.get_pixmap(dpi=155,clip=fitz.Rect(43,max(38,y-height),p.rect.width-43,min(p.rect.height-30,y+42))).save(R/f'{kind}-figure-{num:02d}.png')
    for start in range(0,len(imgs),6):
        canvas=Image.new('RGB',(1740,1660),'white')
        for j,path in enumerate(imgs[start:start+6]):
            im=Image.open(path).convert('RGB');im.thumbnail((555,790));x,y=(j%3)*580,(j//3)*830
            canvas.paste(im,(x+10,y+25));ImageDraw.Draw(canvas).text((x+10,y+7),path.name,fill='black')
        canvas.save(R/f'{kind}-overview-{start//6+1:02d}.jpg',quality=92)
    for start in range(0,len(figs),6):
        canvas=Image.new('RGB',(1500,1500),'white')
        for j,fig in enumerate(figs[start:start+6]):
            name=f'{kind}-figure-{fig["number"]:02d}.png'
            im=Image.open(R/name).convert('RGB');im.thumbnail((730,465))
            x,y=(j%2)*750,(j//2)*500
            canvas.paste(im,(x+10,y+25));ImageDraw.Draw(canvas).text((x+10,y+5),name+f' p{fig["page"]}',fill='black')
        canvas.save(R/f'{kind}-figures-{start//6+1:02d}.jpg',quality=94)
    result[tag]=dict(pages=len(doc),figure_count=len(figs),figures=figs,pdf_sha256=sha256(pdf),errors=errors,white_text=white_text,
        fonts=subprocess.check_output(['pdffonts',str(pdf)],text=True),bookmarks=doc.get_toc())
    print(tag,len(doc),'pages',len(figs),'figures',len(errors),'errors')
(H/'pdf_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
assert not any(x['errors'] for x in result.values()),'Review PDF errors before delivery'
