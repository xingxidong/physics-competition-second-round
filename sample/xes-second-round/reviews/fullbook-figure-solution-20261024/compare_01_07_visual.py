from pathlib import Path
import sys,re,json,hashlib
import fitz
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R));from build_scope import work_for
from check_scope import atlas
results={}
for key in ['01','02','03','04','05','06','07']:
 row={}
 for mode in ['lecture','training']:
  doc=fitz.open(work_for(key,mode)/'main.pdf');changed=[];identical=[];refs={}
  dest=R/key/'caption-continuity';dest.mkdir(exist_ok=True)
  for i,p in enumerate(doc,1):
   previous=R/key/'render'/f'{mode}-p{i:03}.png'
   refs[str(previous.relative_to(R))]=hashlib.sha256(previous.read_bytes()).hexdigest()
   old=Image.open(previous).convert('RGB')
   pm=p.get_pixmap(dpi=110,alpha=False);new=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
   same=old.size==new.size
   if same:
    for block in p.get_text('dict')['blocks']:
     text=''.join(s['text']for ln in block.get('lines',[])for s in ln['spans'])
     if re.match(r'图\s*\d+\.\d+：',text):
      box=block['bbox']
      for im in [old,new]:ImageDraw.Draw(im).rectangle((0,int((box[1]-2)*110/72),im.width,int((box[3]+2)*110/72)+1),fill='white')
    same=old.tobytes()==new.tobytes()
   if same:identical.append(i)
   else:
    changed.append(i);p.get_pixmap(dpi=110,alpha=False).save(dest/f'{mode}-p{i:03}.png')
  if changed:atlas([dest/f'{mode}-p{i:03}.png'for i in changed],dest/(mode+'-changed'),4,2,440,625)
  row[mode]={'pages':len(doc),'current_pdf_sha256':hashlib.sha256((work_for(key,mode)/'main.pdf').read_bytes()).hexdigest(),'identical_except_caption_position':identical,'changed_pages':changed,'reference_images_sha256':refs}
  print(key,mode,'body identical',len(identical),'changed',changed,flush=True)
 results[key]=row
(R/'01-07-caption-continuity.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
