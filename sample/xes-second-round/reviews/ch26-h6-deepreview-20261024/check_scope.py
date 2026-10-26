from pathlib import Path
import sys,re,json,hashlib
import fitz
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parent;B=R.parents[1]
sys.path.insert(0,str(B/'tools'))
from quality import sha256,artifact_errors,fingerprints,write_json
from release import pdf_errors
from build_scope import scope
def atlas(paths,target,cols,rows,w,h):
    for start in range(0,len(paths),cols*rows):
        im=Image.new('RGB',(cols*w,rows*h),'white');d=ImageDraw.Draw(im)
        for j,path in enumerate(paths[start:start+cols*rows]):
            pic=Image.open(path).convert('RGB');pic.thumbnail((w-12,h-24))
            x=j%cols*w;y=j//cols*h;im.paste(pic,(x+6,y+20));d.text((x+8,y+3),path.stem,fill='black')
        im.save(target.parent/(target.name+f'-{start//(cols*rows)+1:02d}.jpg'),quality=95)
def check(key,render=True):
    item=scope[key];prefix='unit-'+key.lower() if key.startswith('H') else 'chapter-'+key
    dest=R/key;dest.mkdir(exist_ok=True);H=dest/'render';H.mkdir(exist_ok=True)
    files=sorted((B/'advanced').glob(key.lower()+'*.tex')) if key.startswith('H') else sorted((B/'chapters').glob('ch'+key+'*.tex'))
    src='\n'.join(p.read_text() for p in files);errors=[]
    examples=src.count(r'\begin{examplebox}');practices=src.count(r'\begin{practicebox}');solutions=src.count(r'\begin{solution}')
    for word in ['账','帐','帳','TODO','课上描述']:
        if word in src:errors.append('forbidden '+word)
    if solutions!=examples+practices:errors.append('solution coverage')
    macro={'H1':'Hfig','H2':'Kfig','H3':'Mfig','H4':'Efig','H5':'Ofig','H6':'Qfig','26':'POfig','27':'SRfig','28':'QUfig'}[key]
    ids=re.findall(r'\\'+macro+r'\{([^{}]+)\}',src)
    if len(ids)!=len(set(ids)):errors.append('duplicate figure id')
    for kind,n in [('e',examples),('p',practices)]:
        for i in range(1,n+1):
            for role in ['q','s']:
                ident=f'{kind}{i:02d}'+role
                if role=='s' and ident not in ids and ident+'1' in ids:ident+='1'
                if ident not in ids:errors.append('missing diagram '+ident)
                refprefix=key.lower()+':fig:' if key.startswith('H') else 'r2ch'+key+':fig:'
                if r'\ref{'+refprefix+ident+'}' not in src:errors.append('missing figure reference '+ident)
    content=dict(status='passed' if not errors else 'failed',examples=examples,practices=practices,solutions=solutions,source_files=len(files),figure_ids=ids,source_tex_sha256={str(p.relative_to(B)):sha256(p) for p in files},errors=errors)
    write_json(dest/'content_checks.json',content)
    out={}
    for mode in ['sample','training-sample']:
        tag=prefix+'-'+mode;work=B/'build'/tag;pdf=work/'main.pdf';issues=artifact_errors(work)+pdf_errors(pdf,mode=='sample')
        log=(work/'main.log').read_text(errors='replace');issues+=re.findall(r'^.*(?:Warning:|Overfull|Underfull|Missing character|multiply defined).*$',log,re.M)
        D=fitz.open(pdf);txt='\n'.join(p.get_text() for p in D);(dest/(mode+'-text.txt')).write_text(txt)
        issues+=['forbidden '+s for s in re.findall(r'账|帐|帳|学而思|原题出处|TODO|\?\?',txt)]
        figs=[];pages=[];crops=[];blank=[];sparse=[];outside=[];white=[];metrics=[]
        pat=r'图\s*'+(key if key.startswith('H') else key)+r'\.(\d+)：'
        for n,p in enumerate(D,1):
            spans=[s for b in p.get_text('dict')['blocks'] for ln in b.get('lines',[]) for s in ln['spans']]
            body=[s for s in spans if 58<s['bbox'][1]<p.rect.height-58 and s['text'].strip()]
            frac=(max((s['bbox'][3] for s in body),default=58)-58)/(p.rect.height-116)
            if not body:blank.append(n)
            if n>2 and n<len(D) and frac<.58:sparse.append(dict(page=n,fraction=round(frac,3)))
            metrics.append(dict(page=n,body_bottom_fraction=round(frac,3)))
            for s in spans:
                if not s['text'].strip():continue
                if s['color']==0xffffff:white.append(dict(page=n,text=s['text']))
                if s['bbox'][0]<15 or s['bbox'][2]>p.rect.width-15:outside.append(dict(page=n,text=s['text']))
            pagepath=H/f'{mode}-p{n:03d}.png';pages.append(pagepath)
            if render:p.get_pixmap(dpi=110,alpha=False).save(pagepath)
            for b in p.get_text('dict')['blocks']:
                for ln in b.get('lines',[]):
                    line=''.join(s['text'] for s in ln['spans']);m=re.match(pat,line)
                    if not m:continue
                    ident=int(m[1]);y=ln['bbox'][1];figs.append(dict(number=ident,page=n,caption=line))
                    path=H/f'{mode}-f{ident:03d}.png';crops.append(path)
                    if render:p.get_pixmap(dpi=150,clip=fitz.Rect(30,max(44,y-270),p.rect.width-30,min(p.rect.height-40,y+44)),alpha=False).save(path)
        issues+=['blank '+str(blank)] if blank else []
        issues+=['outside '+str(outside)] if outside else []
        issues+=['white '+str(white)] if white else []
        expected=sum(bool(re.fullmatch(r'p\d+q|p\d+sky|p\d+path',x)) for x in ids) if mode=='training-sample' else len(ids)+(1 if key=='26' else 0)
        if [f['number'] for f in figs]!=list(range(1,expected+1)):issues.append(f'figure sequence: {len(figs)} vs {expected}')
        if render:
            atlas(pages,H/(mode+'-pages'),4,2,440,625)
            if mode=='sample':atlas(crops,H/(mode+'-figures'),3,4,620,380)
        out[tag]=dict(status='passed' if not issues else 'failed',pages=len(D),figure_count=len(figs),figures=figs,pdf_sha256=sha256(pdf),errors=issues,blank_pages=blank,sparse_candidates=sparse,page_metrics=metrics,white_text=white,outside_page=outside,inputs=fingerprints([item]),bookmarks=D.get_toc())
        print(key,mode,len(D),'pages',len(figs),'figures','errors',issues,'sparse',sparse,flush=True)
    write_json(dest/'pdf_checks.json',out)
    print(key,'content errors',errors,flush=True)
if __name__=='__main__':
    keys=[x for x in sys.argv[1:] if x!='--no-render'] or list(scope)
    for key in keys:check(key,'--no-render' not in sys.argv)
