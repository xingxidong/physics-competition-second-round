from pathlib import Path
import sys,re,json,subprocess
import fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];sys.path.insert(0,str(B/'tools'))
from quality import sha256,artifact_errors
from release import pdf_errors
numbers=[int(x) for x in sys.argv[1:] if x.isdigit()] or [23]
R=H/'render';R.mkdir(exist_ok=True);result={}
for chapter in numbers:
 for kind in ['sample','training-sample']:
    tag=f'chapter-{chapter}-{kind}';work=B/'build'/tag;pdf=work/'main.pdf';key=f'ch{chapter}-{kind}'
    errors=artifact_errors(work)+pdf_errors(pdf,kind=='sample')
    log=(work/'main.log').read_text();errors+=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',log,re.M)
    D=fitz.open(pdf);texts='\n'.join(p.get_text() for p in D)
    errors+=['forbidden '+s for s in re.findall(r'账|帐|帳|学而思|改编自|原题出处|物理学大题典|TODO|\?\?',texts)]
    (H/(key+'-text.txt')).write_text(texts)
    white=[];imgs=[];figs=[]
    for i,p in enumerate(D,1):
        spans=[s for b in p.get_text('dict')['blocks'] for ln in b.get('lines',[]) for s in ln['spans']]
        n=sum(len(s['text'].strip()) for s in spans if s['color']==0xffffff)
        if n:white.append(dict(page=i,characters=n))
        path=R/f'{key}-{i:02d}.png';p.get_pixmap(dpi=105,alpha=False).save(path);imgs.append(path)
        for b in p.get_text('dict')['blocks']:
            for ln in b.get('lines',[]):
                t=''.join(s['text'] for s in ln['spans']);m=re.match(r'图\s*'+str(chapter)+r'\.(\d+)：',t)
                if m:
                    num=int(m[1]);figs.append(dict(number=num,page=i,caption=t));y=ln['bbox'][1]
                    height=350 if kind=='sample' and num in [4,5] else 235
                    p.get_pixmap(dpi=150,clip=fitz.Rect(43,max(36,y-height),p.rect.width-43,min(p.rect.height-30,y+48))).save(R/f'{key}-figure-{num:02d}.png')
    errors+=['white text '+str(x) for x in white]
    expected=18 if kind=='training-sample' else {23:69}[chapter]
    if [f['number'] for f in figs]!=list(range(1,expected+1)):errors.append(f'figure number mismatch {len(figs)} vs {expected}')
    for start in range(0,len(imgs),6):
        canvas=Image.new('RGB',(1740,1660),'white')
        for j,path in enumerate(imgs[start:start+6]):
            im=Image.open(path).convert('RGB');im.thumbnail((555,790));x,y=(j%3)*580,(j//3)*830
            canvas.paste(im,(x+10,y+25));ImageDraw.Draw(canvas).text((x+10,y+7),path.name,fill='black')
        canvas.save(R/f'{key}-overview-{start//6+1:02d}.jpg',quality=92)
    for start in range(0,len(figs),6):
        canvas=Image.new('RGB',(1500,1500),'white')
        for j,fig in enumerate(figs[start:start+6]):
            name=f'{key}-figure-{fig["number"]:02d}.png';im=Image.open(R/name).convert('RGB');im.thumbnail((730,465));x,y=(j%2)*750,(j//2)*500
            canvas.paste(im,(x+10,y+25));ImageDraw.Draw(canvas).text((x+10,y+5),name+f' p{fig["page"]}',fill='black')
        canvas.save(R/f'{key}-figures-{start//6+1:02d}.jpg',quality=93)
    result[tag]=dict(pages=len(D),figure_count=len(figs),figures=figs,pdf_sha256=sha256(pdf),errors=errors,white_text=white,
        fonts=subprocess.check_output(['pdffonts',str(pdf)],text=True),bookmarks=D.get_toc())
    print(tag,len(D),'pages',len(figs),'figures',errors,flush=True)
target=H/'pdf_checks.json';prior=json.loads(target.read_text()) if target.exists() else {};prior.update(result)
target.write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n')
if '--allow-errors' not in sys.argv:assert not any(x['errors'] for x in result.values())

