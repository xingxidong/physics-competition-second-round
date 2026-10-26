"""Match current pages against every previously reviewed page; render differences."""
from pathlib import Path
import sys,json,hashlib,re
import fitz
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
sys.path.insert(0,str(R));from build_scope import work_for
from check_scope import atlas
results={}
for key in ['26','27','28','H1','H2','H3','H4','H5','H6']:
 prefix='unit-'+key.lower() if key.startswith('H')else'chapter-'+key
 meta=json.loads((R/'previous'/((B/'reviews'/(prefix+'-sample.json')).relative_to(W))).read_text())
 row={}
 for mode in ['lecture','training']:
  oldkey=prefix+('-sample'if mode=='lecture'else'-training-sample')
  previous_pdf=R/'previous'/meta['artifacts'][oldkey]['path'];current_pdf=work_for(key,mode)/'main.pdf'
  old=fitz.open(previous_pdf)
  new=fitz.open(current_pdf)
  same=[];caption_only=[];changed=[];rendered=[];dest=R/key/'render-differences';dest.mkdir(parents=True,exist_ok=True)
  for i in range(max(len(old),len(new))):
   equal=i<len(old)and i<len(new)
   if equal:
    a=old[i].get_pixmap(dpi=96,alpha=False);b=new[i].get_pixmap(dpi=96,alpha=False)
    equal=a.width==b.width and a.height==b.height and a.samples==b.samples
   if equal:same.append(i+1)
   elif i<len(old)and i<len(new):
    def parts(p):
     caps=[];body=[]
     for block in p.get_text('dict')['blocks']:
      lines=block.get('lines',[]);txt=''.join(s['text']for ln in lines for s in ln['spans'])
      if re.match(r'图\s*(?:H\d|\d+)\.\d+：',txt):
       caps.append((txt,block['bbox']))
      else:
       body.extend((s['text'],tuple(round(z,3)for z in s['bbox']))for ln in lines for s in ln['spans'])
     return caps,body
    ac,ab=parts(old[i]);bc,bb=parts(new[i]);only=ab==bb and [x[0]for x in ac]==[x[0]for x in bc]
    if only:
     aa=Image.frombytes('RGB',(a.width,a.height),a.samples);ba=Image.frombytes('RGB',(b.width,b.height),b.samples)
     for im in [aa,ba]:
      draw=ImageDraw.Draw(im)
      for _,box in ac+bc:draw.rectangle((0,int((box[1]-2)*96/72),im.width,int((box[3]+2)*96/72)+1),fill='white')
     only=aa.tobytes()==ba.tobytes()
    if only:caption_only.append(i+1)
    else:changed.append(i+1)
   else:changed.append(i+1)
   if i+1 in changed and i<len(new):
    p=dest/f'{mode}-p{i+1:03}.png';new[i].get_pixmap(dpi=110,alpha=False).save(p);rendered.append(p)
  if rendered:atlas(rendered,dest/(mode+'-changed'),4,2,440,625)
  row[mode]={'previous_pages':len(old),'current_pages':len(new),'previous_pdf_sha256':hashlib.sha256(previous_pdf.read_bytes()).hexdigest(),'current_pdf_sha256':hashlib.sha256(current_pdf.read_bytes()).hexdigest(),'identical_reviewed_pages':same,'identical_body_only_caption_alignment_changed':caption_only,'changed_pages':changed}
  print(key,mode,'identical',len(same),'caption alignment only',len(caption_only),'changed',changed,flush=True)
 results[key]=row
(R/'26-h6-visual-continuity.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
