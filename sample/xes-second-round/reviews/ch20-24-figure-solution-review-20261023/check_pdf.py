from pathlib import Path
import sys,re,json,subprocess
import fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];sys.path.insert(0,str(B/'tools'))
from quality import sha256,artifact_errors
from release import pdf_errors
R=H/'after';R.mkdir(exist_ok=True)
data=json.loads((H/'pdf_checks.json').read_text()) if (H/'pdf_checks.json').exists() else {}
numbers=[int(x) for x in sys.argv[1:]] or list(range(20,25))
expected={20:(78,24),21:(82,24),22:(82,24),23:(70,18),24:(105,30)}
for k in numbers:
 for kind,nf in zip(['sample','training-sample'],expected[k]):
  tag=f'chapter-{k}-{kind}';work=B/'build'/tag;pdf=work/'main.pdf';doc=fitz.open(pdf)
  errors=artifact_errors(work)+pdf_errors(pdf,kind=='sample')
  errors+=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',(work/'main.log').read_text(),re.M)
  text='\n'.join(p.get_text() for p in doc)
  errors+=['forbidden '+x for x in re.findall(r'账|帐|帳|TODO|\?\?|学而思|原题出处',text)]
  white=[];figs=[];imgs=[]
  for i,p in enumerate(doc,1):
   for block in p.get_text('dict')['blocks']:
    for ln in block.get('lines',[]):
     for s in ln['spans']:
      if s['color']==0xffffff and s['text'].strip():white.append(dict(page=i,text=s['text']))
     t=''.join(s['text'] for s in ln['spans']);m=re.match(r'图\s*'+str(k)+r'\.(\d+)：',t)
     if m:
      num=int(m[1]);y=ln['bbox'][1];f=R/f'{tag}-figure-{num:03d}.png'
      p.get_pixmap(dpi=155,clip=fitz.Rect(40,max(35,y-260),p.rect.width-40,min(p.rect.height-30,y+48))).save(f)
      figs.append(dict(number=num,page=i,caption=t,path=str(f.relative_to(H))))
   f=R/f'{tag}-page-{i:02d}.png';p.get_pixmap(dpi=100,alpha=False).save(f);imgs.append(f)
  if [f['number'] for f in figs]!=list(range(1,nf+1)):errors.append(f'figure number mismatch {len(figs)} vs {nf}')
  errors+=['white student text'] if white else []
  for start in range(0,len(figs),6):
   canvas=Image.new('RGB',(1600,1500),'white')
   for j,f in enumerate(figs[start:start+6]):
    im=Image.open(H/f['path']).convert('RGB');im.thumbnail((780,465));x,y=j%2*800,j//2*500
    canvas.paste(im,(x+10,y+28));ImageDraw.Draw(canvas).text((x+10,y+5),f"{tag} Figure {f['number']} PDF p{f['page']}",fill='black')
   canvas.save(R/f'{tag}-atlas-{start//6+1:02d}.jpg',quality=93)
  for start in range(0,len(imgs),6):
   canvas=Image.new('RGB',(1740,1660),'white')
   for j,f in enumerate(imgs[start:start+6]):
    im=Image.open(f).convert('RGB');im.thumbnail((555,790));x,y=j%3*580,j//3*830
    canvas.paste(im,(x+10,y+25));ImageDraw.Draw(canvas).text((x+10,y+6),f.name,fill='black')
   canvas.save(R/f'{tag}-pages-{start//6+1:02d}.jpg',quality=92)
  data[tag]=dict(status='passed' if not errors else 'failed',pdf_sha256=sha256(pdf),pages=len(doc),figure_count=len(figs),figures=figs,errors=errors,white_text=white)
  print(tag,len(doc),'pages',len(figs),'figures',errors,flush=True)
(H/'pdf_checks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
assert not any(v['errors'] for v in data.values())
