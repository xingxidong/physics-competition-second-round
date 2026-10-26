from pathlib import Path
import sys,re,json,subprocess
import fitz
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1];sys.path.insert(0,str(B/'tools'))
from quality import sha256,artifact_errors
from release import pdf_errors
H=R/'render';H.mkdir(exist_ok=True);result={}
for old in H.iterdir():
    if old.suffix in ['.png','.jpg']:old.unlink()
content=json.loads((R/'content_checks.json').read_text())
def atlas(paths,name,cols,w,h):
    for first in range(0,len(paths),6):
        rows=6//cols;sheet=Image.new('RGB',(cols*w,rows*h),'white')
        for j,p in enumerate(paths[first:first+6]):
            im=Image.open(p).convert('RGB');im.thumbnail((w-20,h-35));x,y=j%cols*w,j//cols*h
            sheet.paste(im,(x+10,y+25));ImageDraw.Draw(sheet).text((x+10,y+5),p.name,fill='black')
        sheet.save(H/f'{name}-{first//6+1:02d}.jpg',quality=94)
for kind,expected in [('sample',content['figures']),('training-sample',content['training_figures'])]:
    tag='chapter-28-'+kind;work=B/'build'/tag;pdf=work/'main.pdf'
    errors=artifact_errors(work)+pdf_errors(pdf,kind=='sample')
    log=(work/'main.log').read_text();errors+=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',log,re.M)
    D=fitz.open(pdf);texts='\n'.join(p.get_text()for p in D)
    errors+=['forbidden '+s for s in re.findall(r'账|帐|帳|学而思|原题出处|TODO|\?\?',texts)]
    (R/(tag+'-text.txt')).write_text(texts)
    pages=[];figs=[];white=[];outside=[];blank=[];sparse=[];metrics=[];crops=[]
    for i,p in enumerate(D,1):
        spans=[s for b in p.get_text('dict')['blocks']for ln in b.get('lines',[])for s in ln['spans']]
        body=[s for s in spans if 58<s['bbox'][1]<p.rect.height-58 and s['text'].strip()]
        isblank=not body;end=max((s['bbox'][3]for s in body),default=58);frac=(end-58)/(p.rect.height-116)
        if isblank:blank.append(i)
        if i>2 and i<len(D)and frac<.58:sparse.append(dict(page=i,fraction=round(frac,3)))
        metrics.append(dict(page=i,body_bottom_fraction=round(frac,3),blank=isblank))
        for s in spans:
            if s['text'].strip()and s['color']==0xffffff:white.append(dict(page=i,text=s['text']))
            if s['text'].strip()and(s['bbox'][0]<15 or s['bbox'][2]>p.rect.width-15):outside.append(dict(page=i,text=s['text']))
        path=H/f'{tag}-page-{i:02d}.png';p.get_pixmap(dpi=110,alpha=False).save(path);pages.append(path)
        for b in p.get_text('dict')['blocks']:
            for ln in b.get('lines',[]):
                t=''.join(s['text']for s in ln['spans']);m=re.match(r'图\s*28\.(\d+)：',t)
                if m:
                    n=int(m[1]);y=ln['bbox'][1];figs.append(dict(number=n,page=i,caption=t))
                    out=H/f'{tag}-figure-{n:03d}.png'
                    p.get_pixmap(dpi=155,clip=fitz.Rect(35,max(44,y-290),p.rect.width-35,min(p.rect.height-40,y+50))).save(out);crops.append(out)
    errors+=['white text '+str(x)for x in white]+['outside '+str(x)for x in outside]+['blank '+str(x)for x in blank]+['sparse '+str(x)for x in sparse]
    if [f['number']for f in figs]!=list(range(1,expected+1)):errors.append(f'figure sequence {len(figs)} expected {expected}')
    atlas(pages,tag+'-pages',3,580,830);atlas(crops,tag+'-atlas',2,800,600)
    result[tag]=dict(status='passed'if not errors else'failed',pages=len(D),figure_count=len(figs),figures=figs,pdf_sha256=sha256(pdf),errors=errors,
        blank_pages=blank,sparse_candidates=sparse,page_metrics=metrics,white_text=white,outside_page=outside,inputs=json.loads((work/'artifact.json').read_text())['inputs'],bookmarks=D.get_toc())
    print(tag,len(D),'pages',len(figs),'figures',errors,flush=True)
(R/'pdf_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
assert not any(x['errors']for x in result.values())
