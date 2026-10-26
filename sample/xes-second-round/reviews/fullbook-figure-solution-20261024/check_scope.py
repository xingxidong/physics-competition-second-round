from pathlib import Path
import sys,re,json
import fitz
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(B/'tools'))
from quality import sha256,artifact_errors,fingerprints,write_json
from release import pdf_errors
from build_scope import scope,work_for
def atlas(paths,target,cols=3,rows=4,w=620,h=380):
 for start in range(0,len(paths),cols*rows):
  im=Image.new('RGB',(cols*w,rows*h),'white');draw=ImageDraw.Draw(im)
  for j,p in enumerate(paths[start:start+cols*rows]):
   pic=Image.open(p).convert('RGB');pic.thumbnail((w-12,h-24));x=j%cols*w;y=j//cols*h
   im.paste(pic,(x+6,y+20));draw.text((x+8,y+3),p.stem,fill='black')
  im.save(target.parent/(target.name+f'-{start//(cols*rows)+1:02d}.jpg'),quality=95)
def check(key,render):
 item=scope[key];dest=R/key;dest.mkdir(exist_ok=True);rd=dest/'render';rd.mkdir(exist_ok=True)
 reports={}
 for mode in ['lecture','training']:
  work=work_for(key,mode);pdf=work/'main.pdf';issues=artifact_errors(work)+pdf_errors(pdf,mode=='lecture')
  log=(work/'main.log').read_text(errors='replace')
  warnings=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',log,re.M)
  issues+=warnings;D=fitz.open(pdf);(dest/(mode+'-text.txt')).write_text('\n'.join(p.get_text()for p in D))
  pat=r'图\s*'+(key if key.startswith('H')else str(int(key)))+r'\.(\d+)：'
  figs=[];pages=[];crops=[];blank=[];sparse=[];outside=[]
  for n,p in enumerate(D,1):
   spans=[s for b in p.get_text('dict')['blocks']for ln in b.get('lines',[])for s in ln['spans']]
   body=[s for s in spans if 58<s['bbox'][1]<p.rect.height-58 and s['text'].strip()]
   frac=(max((s['bbox'][3]for s in body),default=58)-58)/(p.rect.height-116)
   if not body:blank.append(n)
   if 2<n<len(D)and frac<.58:sparse.append(dict(page=n,fraction=round(frac,3)))
   for s in spans:
    if s['text'].strip()and(s['bbox'][0]<15 or s['bbox'][2]>p.rect.width-15):outside.append(dict(page=n,text=s['text']))
   pp=rd/f'{mode}-p{n:03d}.png';pages.append(pp)
   if render:p.get_pixmap(dpi=110,alpha=False).save(pp)
   for b in p.get_text('dict')['blocks']:
    for ln in b.get('lines',[]):
     line=''.join(s['text']for s in ln['spans']);m=re.match(pat,line)
     if not m:continue
     ident=int(m[1]);y=ln['bbox'][1];figs.append(dict(number=ident,page=n,caption=line))
     fp=rd/f'{mode}-f{ident:03d}.png';crops.append(fp)
     if render:p.get_pixmap(dpi=160,clip=fitz.Rect(30,max(44,y-270),p.rect.width-30,min(p.rect.height-40,y+44)),alpha=False).save(fp)
  if blank:issues.append('blank '+str(blank))
  if outside:issues.append('outside '+str(outside))
  if [f['number']for f in figs]!=list(range(1,len(figs)+1)):issues.append('nonconsecutive figure sequence')
  txt='\n'.join(p.get_text()for p in D)
  for s in ['账','帐','帳','TODO','??']:
   if s in txt:issues.append('forbidden '+s)
  if render:
   atlas(pages,rd/(mode+'-pages'),4,2,440,625)
   if mode=='lecture':atlas(crops,rd/(mode+'-figures'))
  reports[mode]=dict(status='passed'if not issues else'failed',pages=len(D),figure_count=len(figs),figures=figs,pdf_sha256=sha256(pdf),errors=issues,blank_pages=blank,sparse_candidates=sparse,inputs=fingerprints([item]))
  print(key,mode,len(D),'pages',len(figs),'figures',len(issues),'issues','sparse',sparse,flush=True)
  for issue in issues:print(issue,flush=True)
 write_json(dest/'pdf_checks.json',reports)
if __name__=='__main__':
 for key in [x for x in sys.argv[1:]if x!='--no-render']or list(scope):check(key,'--no-render'not in sys.argv)
