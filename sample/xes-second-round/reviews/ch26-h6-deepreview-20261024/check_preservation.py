from pathlib import Path
import re,json,hashlib
R=Path(__file__).resolve().parent;B=R.parents[1];W=B.parents[1]
base=json.loads((R/'baseline_extended.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def strip_figures(text):
    pat=re.compile(r'\\(?:Hfig|Kfig|Mfig|Efig|Ofig|Qfig|POfig|SRfig|QUfig)\s*')
    while m:=pat.search(text):
        stop=m.end()
        for _ in range(3):
            while text[stop].isspace():stop+=1
            assert text[stop]=='{'
            depth=1;stop+=1
            while depth:
                if text[stop] in '{}':
                    if stop==0 or text[stop-1]!='\\':depth+=1 if text[stop]=='{' else -1
                stop+=1
        text=text[:m.start()]+text[stop:]
    return text
def questions(text):
    result=[]
    for m in re.finditer(r'\\begin\{(examplebox|practicebox)\}(.*?)\\end\{\1\}',text,re.S):
        body=strip_figures(m.group(2))
        body=re.sub(r'(?<!\\)%[^\n]*','',body)
        result.append((m.group(1),re.sub(r'\s+','',body)))
    return result
rows=[];errors=[]
for key in base['scope']:
    files=[p for p in base['target_sources'] if (('/advanced/'+key.lower()) in p if key.startswith('H') else ('/chapters/ch'+key) in p)]
    oldq=[];newq=[];changed=[]
    for p in sorted(files):
        old=(R/'previous'/p).read_text();new=(W/p).read_text()
        oldq+=questions(old);newq+=questions(new)
        if old!=new:changed.append(dict(path=p,before_chars=len(old),after_chars=len(new),before_sha256=base['sources'][p],sha256=sha(W/p)))
    same=oldq==newq
    if not same:
        errors.append(dict(chapter=key,question_differences=[i+1 for i in range(max(len(oldq),len(newq))) if (oldq[i] if i<len(oldq) else None)!=(newq[i] if i<len(newq) else None)]))
    rows.append(dict(chapter=key,source_files=len(files),questions_before=len(oldq),questions_after=len(newq),question_text_and_subparts_identical=same,changed_files=changed))
outside=[p for p,h in base['sources'].items() if p not in base['target_sources'] and ((not (W/p).is_file()) or sha(W/p)!=h)]
outside_outputs=[p for p,h in base['outputs'].items() if p not in base['target_outputs'] and ((not (W/p).is_file()) or sha(W/p)!=h)]
if outside:errors.append(dict(unrelated_source_changes=outside))
if outside_outputs:errors.append(dict(unrelated_output_changes=outside_outputs))
report=dict(status='passed' if not errors else 'failed',scope=base['scope'],question_total=sum(x['questions_after'] for x in rows),source_files=sum(x['source_files'] for x in rows),chapters=rows,unrelated_source_changes=outside,unrelated_output_changes=outside_outputs,errors=errors)
(R/'preservation_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Preservation:',report['status'],'questions',report['question_total'],'source files',report['source_files'],'errors',errors)
assert not errors

