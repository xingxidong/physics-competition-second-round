"""Preserve the five delivered chapters and render a new figure/solution audit."""
from pathlib import Path
import json,hashlib,shutil,re
import fitz
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent;B=H.parents[1];W=B.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
previous=H/'previous';previous.mkdir(exist_ok=True)
targets=list((B/'chapters').glob('ch2[0-4]*.tex'))
targets += [B/'style.tex',B/'book.json',B/'chapter_status.json',B/'README.md',W/'README.md',W/'output/pdf/二轮/审阅样章/README.md']
targets += [B/f'reviews/chapter-{k}-sample.json' for k in range(20,25)]
for k in range(20,25):
 d=json.loads((B/f'reviews/chapter-{k}-sample.json').read_text())
 targets += [W/x['path'] for x in d['artifacts'].values()]+[W/d['editable_source']['path']]
 targets += [W/f'output/pdf/二轮/审阅样章/第{k}章交付清单.md']
initial={}
for p in sorted(set(targets)):
 rel=p.relative_to(W);dst=previous/rel;dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(dst)==sha(p),f'Already modified: {rel}'
 else:shutil.copy2(p,dst)
 initial[str(rel)]=sha(p)
(H/'initial_state.json').write_text(json.dumps(initial,ensure_ascii=False,indent=2)+'\n')
R=H/'before';R.mkdir(exist_ok=True);out={}
for k in range(20,25):
 d=json.loads((B/f'reviews/chapter-{k}-sample.json').read_text());pdf=W/d['artifacts'][f'chapter-{k}-sample']['path'];doc=fitz.open(pdf);figs=[]
 for i,p in enumerate(doc,1):
  for block in p.get_text('dict')['blocks']:
   for ln in block.get('lines',[]):
    t=''.join(s['text'] for s in ln['spans']);m=re.match(r'图\s*'+str(k)+r'\.(\d+)：',t)
    if m:
     n=int(m[1]);y=ln['bbox'][1];dest=R/f'ch{k}-fig-{n:03d}.png'
     p.get_pixmap(dpi=150,clip=fitz.Rect(40,max(35,y-255),p.rect.width-40,min(p.rect.height-30,y+48))).save(dest)
     figs.append(dict(number=n,page=i,caption=t,path=str(dest.relative_to(H))))
 for start in range(0,len(figs),6):
  canvas=Image.new('RGB',(1600,1500),'white')
  for j,f in enumerate(figs[start:start+6]):
   im=Image.open(H/f['path']).convert('RGB');im.thumbnail((780,465));x,y=j%2*800,j//2*500
   canvas.paste(im,(x+10,y+28));ImageDraw.Draw(canvas).text((x+10,y+5),f"CH{k} Figure {f['number']} PDF page {f['page']}",fill='black')
  canvas.save(R/f'ch{k}-atlas-{start//6+1:02d}.jpg',quality=93)
 out[str(k)]=dict(pages=len(doc),figures=figs,pdf_sha256=sha(pdf))
 print(k,len(doc),'pages',len(figs),'figures',flush=True)
(H/'before_inventory.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
