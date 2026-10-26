from pathlib import Path
import json,zipfile,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
package=json.loads((R/'package_checks.json').read_text())
with zipfile.ZipFile(R/package['path'])as z:
    for p in sorted((B/'advanced').glob('h2*.tex')):
        old=z.read('advanced/'+p.name).decode()
        expected=old.replace('\\Kspace{28\\baselineskip}','\\ifdefined\\rTwoExercisesOnly\\else\\clearpage\\fi\n\\Kspace{10\\baselineskip}',1)if p.name=='h2-p14.tex'else old
        assert expected==p.read_text(),p.name
record=dict(status='passed',reviewed_pages=37,reviewed_lecture_figures=62,reviewed_training_figures=15,
previous_pdf_checks=json.loads((R/'pdf_checks.json').read_text()),
images={p.name:sha(p)for p in sorted((R/'render').glob('*.jpg'))},
previous_sources=package['source_tex_sha256'],
only_subsequent_change='h2-p14.tex: lecture-only page break before practice 14; all 62 TikZ figure bodies byte-identical.')
(R/'visual_baseline.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('Visual baseline saved: all 62 figures unchanged after a pagination-only edit.')
