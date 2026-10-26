from pathlib import Path
import fitz,json,hashlib,subprocess,os
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent; BOOK=HERE.parents[1]; ROOT=BOOK.parents[1]
SRC=ROOT/'参考资料/学而思资料/二轮/兴趣二阶春季.pdf'
CACHE=BOOK/'build/source-pages/spring_second_stage'; OUT=HERE/'source'
nums=list(range(31,111))+list(range(149,188))
doc=fitz.open(SRC)
for n in nums:
 p=OUT/f'original-{n:03}'
 if not p.with_suffix('.png').exists():doc[n-1].get_pixmap(dpi=130).save(p.with_suffix('.png'))
 cached=CACHE/f'page-{n:03}.txt'
 if cached.exists() and not cached.stat().st_flags&0x40000000:p.with_suffix('.txt').write_text(cached.read_text())
def ocr(n):
 p=OUT/f'original-{n:03}'
 if p.with_suffix('.txt').exists():return
 env=dict(os.environ,OMP_THREAD_LIMIT='1')
 subprocess.run(['tesseract',str(p.with_suffix('.png')),str(p),'-l','chi_sim+eng','--psm','3'],env=env,check=True,capture_output=True)
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(ocr,nums))
for name,rng in [('ch15',range(31,57)),('ch16',range(57,75)),('ch17',range(75,91)),('ch18',range(91,97)),('ch19',range(97,111)),('practice',range(149,188))]:
 (OUT/f'{name}-ocr.txt').write_text('\n\n'.join(f'=== PHYSICAL PAGE {n} ===\n'+(OUT/f'original-{n:03}.txt').read_text() for n in rng))
(HERE/'source_manifest.json').write_text(json.dumps({'source':str(SRC),'sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'pages':nums,'ocr_status':'unverified_search_aid','scope':[15,16,17,18,19],'supplemental_source_review':'Chapter19 exercise7 continues on physical186;187 is blank;188 begins AC and belongs20.'},ensure_ascii=False,indent=2))
print('Prepared',len(nums),'pages')
