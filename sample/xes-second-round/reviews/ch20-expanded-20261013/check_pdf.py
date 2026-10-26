from pathlib import Path
import sys,re,json,hashlib,subprocess
import fitz
from PIL import Image,ImageOps,ImageDraw
HERE=Path(__file__).resolve().parent;B=HERE.parents[1];sys.path.insert(0,str(B/'tools'))
from quality import artifact_errors,sha256
from release import pdf_errors
out=HERE/'render';out.mkdir(exist_ok=True);result={}
for kind in ['sample','training-sample']:
 tag='chapter-20-'+kind;work=B/'build'/tag;pdf=work/'main.pdf'
 errors=artifact_errors(work)+pdf_errors(pdf,kind=='sample')
 log=(work/'main.log').read_text();warn=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$' ,log,re.M);errors+=warn
 doc=fitz.open(pdf);texts=[p.get_text() for p in doc];txt='\n'.join(texts)
 forbidden=re.findall(r'账|帐|帳|学而思|改编自|原题出处|物理学大题典|TODO|\?\?',txt);errors += ['forbidden: '+x for x in forbidden]
 (HERE/(kind+'-text.txt')).write_text(txt)
 imgs=[];figs=[]
 for n,p in enumerate(doc,1):
  path=out/f'{kind}-{n:02d}.png';p.get_pixmap(dpi=120,alpha=False).save(path);imgs.append(path)
  for line in p.get_text().splitlines():
   if re.match(r'图\s*20\.',line):figs.append({'page':n,'caption':line})
 for k in range(0,len(imgs),6):
  thumbs=[]
  for ip in imgs[k:k+6]:
   im=Image.open(ip).convert('RGB');im.thumbnail((590,845));tile=Image.new('RGB',(620,890),'#dddddd');tile.paste(im,((620-im.width)//2,28));ImageDraw.Draw(tile).text((12,8),ip.name,fill='black');thumbs.append(tile)
  sheet=Image.new('RGB',(1860,1780),'white')
  for i,im in enumerate(thumbs):sheet.paste(im,((i%3)*620,(i//3)*890))
  sheet.save(out/f'{kind}-overview-{k//6+1:02d}.jpg',quality=90)
 result[tag]={'pages':len(doc),'pdf_sha256':sha256(pdf),'errors':errors,'figures':figs,'figure_count':len(figs),'font_report':subprocess.check_output(['pdffonts',str(pdf)],text=True),'bookmarks':doc.get_toc()}
 print(tag,len(doc),'pages',len(figs),'figures',errors)
assert not any(r['errors'] for r in result.values()),'PDF checks failed'
(HERE/'pdf_checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
