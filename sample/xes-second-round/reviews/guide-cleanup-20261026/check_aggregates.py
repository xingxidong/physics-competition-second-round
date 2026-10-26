"""Check every aggregate page and compare each chapter body with its reviewed single."""
from pathlib import Path
import sys,json,re
import fitz
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(R))
from build_aggregates import jobs,work_for
from build_scope import work_for as single_work
from check_scope import atlas
sys.path.insert(0,str(B/'tools'));from quality import artifact_errors,sha256,write_json
from release import pdf_errors
def check(tag):
 job=jobs()[tag];work=work_for(tag);pdf=work/'main.pdf';errors=artifact_errors(work)+pdf_errors(pdf,True)
 log=(work/'main.log').read_text(errors='replace')
 errors+=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',log,re.M)
 doc=fitz.open(pdf);dest=R/'aggregates'/tag;dest.mkdir(parents=True,exist_ok=True)
 rd=dest/'render';rd.mkdir(exist_ok=True);figures={};blank=[];outside=[]
 toc=[row for row in doc.get_toc()if row[0]==1]
 if len(toc)!=len(job['items']):errors.append('chapter outline count mismatch')
 for n,p in enumerate(doc,1):
  body=[s for block in p.get_text('dict')['blocks']for line in block.get('lines',[])for s in line['spans']if 58<s['bbox'][1]<p.rect.height-58 and s['text'].strip()]
  if not body:blank.append(n)
  spans=[s for block in p.get_text('dict')['blocks']for line in block.get('lines',[])for s in line['spans']]
  outside.extend({'page':n,'text':s['text']}for s in spans if s['text'].strip()and(s['bbox'][0]<15 or s['bbox'][2]>p.rect.width-15))
  for line in p.get_text().splitlines():
   m=re.match(r'图\s*(H\d|\d+)\.(\d+)：',line)
   if m:figures.setdefault(m[1],[]).append(int(m[2]))
 if blank:errors.append('blank pages '+str(blank))
 if outside:errors.append('outside margin '+str(outside))
 text='\n'.join(p.get_text()for p in doc)
 for forbidden in ['账','帐','帳','TODO','??']:
  if forbidden in text:errors.append('forbidden '+forbidden)
 (dest/'text.txt').write_text(text)
 rows=[];changed=[];front=[]
 for item,chapter in zip(job['items'],toc):
  key=item['id']if item.get('kind')=='advanced'else f"{item['number']:02}"
  ref=fitz.open(single_work(key,'lecture')/'main.pdf');start=next(v[2]for v in ref.get_toc()if v[0]==1)-1
  at=chapter[2]-1;count=len(ref)-start;difference=[]
  expected=json.loads((R/key/'pdf_checks.json').read_text())['lecture']['figure_count']
  ident=key if key.startswith('H')else str(int(key))
  if figures.get(ident)!=list(range(1,expected+1)):errors.append(key+' figure sequence mismatch')
  for j in range(count):
   if at+j>=len(doc):errors.append(key+' missing body page');break
   p=doc[at+j];q=ref[start+j];clip=fitz.Rect(0,58,p.rect.width,p.rect.height-58)
   a=p.get_pixmap(dpi=96,clip=clip,alpha=False);b=q.get_pixmap(dpi=96,clip=clip,alpha=False)
   if a.width!=b.width or a.height!=b.height or a.samples!=b.samples:
    difference.append(at+j+1);changed.append(at+j+1)
    target=rd/f'body-p{at+j+1:04}.png';p.get_pixmap(dpi=110,alpha=False).save(target)
  rows.append({'chapter':key,'first_page':at+1,'body_pages':count,'identical_reviewed_body_pages':count-len(difference),'changed_pages':difference})
  if chapter!=toc[-1]:
   nxt=toc[toc.index(chapter)+1][2]-1
   if at+count!=nxt:errors.append(key+' chapter page count mismatch')
 if toc:
  if rows[-1]['first_page']-1+rows[-1]['body_pages']!=len(doc):errors.append('last chapter page count mismatch')
  for i in range(toc[0][2]-1):
   p=rd/f'front-p{i+1:03}.png';doc[i].get_pixmap(dpi=110,alpha=False).save(p);front.append(p)
 if front:atlas(front,rd/'front',4,2,440,625)
 if changed:atlas([rd/f'body-p{n:04}.png'for n in changed],rd/'changed',4,2,440,625)
 report={'status':'failed'if errors else('requires_visual_review'if changed else'passed'),'tag':tag,'pages':len(doc),'figure_count':sum(map(len,figures.values())),'pdf_sha256':sha256(pdf),'chapters':rows,'errors':errors,'changed_body_pages':changed,'blank_pages':blank}
 write_json(dest/'checks.json',report)
 print(tag,len(doc),'pages',report['figure_count'],'figures',len(errors),'errors',len(changed),'changed body pages',flush=True)
 if errors:print('\n'.join(errors[:16]),flush=True)
if __name__=='__main__':
 for tag in sys.argv[1:]or list(jobs()):check(tag)
