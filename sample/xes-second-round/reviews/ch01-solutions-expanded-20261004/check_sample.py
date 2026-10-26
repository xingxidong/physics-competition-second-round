from pathlib import Path
import sys,re,json,importlib.util,unittest
import fitz
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent;BOOK=HERE.parents[1]
sys.path.insert(0,str(BOOK/'tools'))
from quality import artifact_errors,sha256
from release import pdf_errors
out=HERE/'render';out.mkdir(exist_ok=True)
results={}
for tag,with_toc in [('chapter-01-sample',True),('chapter-01-training-sample',False)]:
    work=BOOK/'build'/tag;err=artifact_errors(work)+pdf_errors(work/'main.pdf',with_toc);assert not err,err
    log=(work/'main.log').read_text();assert not re.search(r'Warning:|Overfull|Underfull|Missing character|undefined|multiply defined',log)
    aux=(work/'main.aux').read_text();labels=dict(re.findall(r'\\newlabel\{(r2ch01:pr:[^}]+)\}\{\{([^}]+)\}',aux));assert len(labels)==24,labels
    assert set(labels.values())=={f'1.{n}' for n in range(1,25)}
    with fitz.open(work/'main.pdf') as doc:
        texts=[p.get_text() for p in doc];text='\n\n'.join(texts);assert '??' not in text and '\ufffd' not in text
        assert not re.search(r'原题出处|改编说明|学生版讲义|秋季|春季|寒假|学而思',text)
        exnums=set(re.findall(r'例\s*1\.(\d+)',text));assert exnums==({str(i) for i in range(1,11)} if with_toc else set()),exnums
        if not with_toc:assert '解答\n' not in text and '提示：' not in text
        figlist=[]
        for i,p in enumerate(doc):
            for block in p.get_text('dict')['blocks']:
                if 'lines' not in block:continue
                for line in block['lines']:
                    line_text=''.join(s['text'] for s in line['spans'])
                    match=re.match(r'图\s*1\.(\d+)[:：]',line_text)
                    if match:
                        num=int(match[1]);figlist.append(dict(number=num,page=i+1,caption=line_text))
                        if with_toc:
                            y=line['bbox'][1];clip=fitz.Rect(35,max(35,y-205),p.rect.width-35,min(p.rect.height-35,y+36))
                            p.get_pixmap(matrix=fitz.Matrix(1.7,1.7),clip=clip).save(out/f'figure-{num:02}.png')
        # Every generated figure must have exactly one numbered caption.
        assert len({f['number'] for f in figlist})==len(figlist)
        assert {f['number'] for f in figlist}==set(range(1,len(figlist)+1))
        results[tag]=dict(pages=len(doc),examples=len(exnums),exercises=24,figures=len(figlist),pdf_sha256=sha256(work/'main.pdf'),figures_manifest=figlist)
        (out/f'{tag}-text.txt').write_text(text)
        for start in range(0,len(doc),9):
            sheet=Image.new('RGB',(1110,1647),'#b0b0b0');draw=ImageDraw.Draw(sheet)
            for i in range(start,min(start+9,len(doc))):
                pix=doc[i].get_pixmap(matrix=fitz.Matrix(360/595,360/595));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
                n=i-start;x=n%3*370;y=n//3*549;sheet.paste(im,(x,y+25));draw.text((x+5,y+6),f'PDF page {i+1}',fill='black')
            sheet.save(out/f'{tag}-contact-{start//9+1:02}.jpg',quality=92)
# Same question numbering in both outputs.
assert (BOOK/'build/chapter-01-sample/main.aux').exists()
# Run existing geometry checks against this build, explicitly avoiding stale build/chapter-01.
spec=importlib.util.spec_from_file_location('oldgeo',BOOK/'tests/test_ch01_geometry.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
def setup(cls):
    log=(BOOK/'build/chapter-01-sample/main.log').read_text()
    cls.values={k:list(map(float,v.split(','))) for k,v in re.findall(r'R2GEO:([A-Z]+)=([-0-9.,]+)',log)}
mod.CompiledGeometry.setUpClass=classmethod(setup)
run=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(mod.CompiledGeometry));assert run.wasSuccessful()
figs=results['chapter-01-sample']['figures_manifest']
for start in range(0,len(figs),8):
    sheet=Image.new('RGB',(1100,1080),'#b0b0b0');draw=ImageDraw.Draw(sheet)
    for j,f in enumerate(figs[start:start+8]):
        im=Image.open(out/f'figure-{f["number"]:02}.png');im.thumbnail((540,240));x=j%2*550;y=j//2*270
        sheet.paste(im,(x,y+24));draw.text((x+5,y+6),f'Figure {f["number"]} / PDF page {f["page"]}',fill='black')
    sheet.save(out/f'figures-contact-{start//8+1:02}.jpg',quality=94)
(HERE/'pdf_checks.json').write_text(json.dumps(dict(status='passed',artifacts=results,existing_geometry_tests=run.testsRun),ensure_ascii=False,indent=2)+'\n')
for tag,v in results.items():print(tag,{k:v[k] for k in ['pages','examples','exercises','figures']})
