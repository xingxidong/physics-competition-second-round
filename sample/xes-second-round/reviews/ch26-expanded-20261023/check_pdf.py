from pathlib import Path
import sys,re,json,subprocess
import fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];sys.path.insert(0,str(B/'tools'))
from quality import sha256,artifact_errors
from release import pdf_errors
R=H/'render';R.mkdir(exist_ok=True);result={}
content=json.loads((H/'content_checks.json').read_text())
for kind,expected in [('sample',content['figures']),('training-sample',18)]:
    tag='chapter-26-'+kind;work=B/'build'/tag;pdf=work/'main.pdf'
    build_errors=artifact_errors(work)
    assert not build_errors,build_errors
    errors=pdf_errors(pdf,kind=='sample')
    log=(work/'main.log').read_text();errors+=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',log,re.M)
    D=fitz.open(pdf);texts='\n'.join(p.get_text() for p in D)
    for stale in R.glob(tag+'-page-*.png'):
        if int(stale.stem.rsplit('-',1)[1])>len(D):stale.unlink()
    errors+=['forbidden '+s for s in re.findall(r'账|帐|帳|学而思|改编自|原题出处|TODO|\?\?',texts)]
    (H/(tag+'-text.txt')).write_text(texts)
    white=[];imgs=[];figs=[];outside=[]
    for i,p in enumerate(D,1):
        spans=[s for b in p.get_text('dict')['blocks'] for ln in b.get('lines',[]) for s in ln['spans']]
        for s in spans:
            if s['color']==0xffffff and s['text'].strip():white.append(dict(page=i,text=s['text']))
            if s['text'].strip() and (s['bbox'][0]<15 or s['bbox'][2]>p.rect.width-15):outside.append(dict(page=i,text=s['text']))
        path=R/f'{tag}-page-{i:02d}.png';p.get_pixmap(dpi=105,alpha=False).save(path);imgs.append(path)
        for b in p.get_text('dict')['blocks']:
            for ln in b.get('lines',[]):
                t=''.join(s['text'] for s in ln['spans']);m=re.match(r'图\s*26\.(\d+)：',t)
                if m:
                    num=int(m[1]);y=ln['bbox'][1];figs.append(dict(number=num,page=i,caption=t))
                    p.get_pixmap(dpi=155,clip=fitz.Rect(38,max(36,y-330),p.rect.width-38,min(p.rect.height-30,y+50))).save(R/f'{tag}-figure-{num:03d}.png')
    errors+=['white text '+str(x) for x in white]+['outside page '+str(x) for x in outside]
    if [f['number'] for f in figs]!=list(range(1,expected+1)):errors.append(f'figure number mismatch {len(figs)} vs {expected}')
    for start in range(0,len(imgs),6):
        canvas=Image.new('RGB',(1740,1660),'white')
        for j,path in enumerate(imgs[start:start+6]):
            im=Image.open(path).convert('RGB');im.thumbnail((555,790));x,y=j%3*580,j//3*830
            canvas.paste(im,(x+10,y+25));ImageDraw.Draw(canvas).text((x+10,y+7),path.name,fill='black')
        canvas.save(R/f'{tag}-pages-{start//6+1:02d}.jpg',quality=93)
    for start in range(0,len(figs),6):
        canvas=Image.new('RGB',(1600,1800),'white')
        for j,fig in enumerate(figs[start:start+6]):
            name=f'{tag}-figure-{fig["number"]:03d}.png';im=Image.open(R/name).convert('RGB');im.thumbnail((780,565));x,y=j%2*800,j//2*600
            canvas.paste(im,(x+10,y+26));ImageDraw.Draw(canvas).text((x+10,y+5),name+f' p{fig["page"]}',fill='black')
        canvas.save(R/f'{tag}-atlas-{start//6+1:02d}.jpg',quality=94)
    result[tag]=dict(status='passed' if not errors else 'failed',pages=len(D),figure_count=len(figs),figures=figs,pdf_sha256=sha256(pdf),errors=errors,white_text=white,outside_page=outside,
        fonts=subprocess.check_output(['pdffonts',str(pdf)],text=True),bookmarks=D.get_toc())
    print(tag,len(D),'pages',len(figs),'figures',errors,flush=True)
(H/'pdf_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
if '--allow-errors' not in sys.argv:assert not any(x['errors'] for x in result.values())

