"""Re-run the book's independent checks without changing earlier evidence."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import subprocess
import sys
import re
from collections import Counter

R = Path(__file__).resolve().parent
B = R.parents[1]
OLD = B / 'reviews/fullbook-figure-solution-20261024'
PREV = B / 'reviews/guide-cleanup-20261026'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run_one(path):
    bootstrap = '''
from pathlib import Path
import runpy, sys
origin=Path(sys.argv[1]); target=Path(sys.argv[2]); script=Path(sys.argv[3])
original=Path.write_text
original_read=Path.read_text
written=set()
def capture(self, text, *args, **kwargs):
    self=Path(self)
    if not self.is_relative_to(origin):
        raise RuntimeError('Unexpected report destination: '+str(self))
    dest=target/self.relative_to(origin)
    dest.parent.mkdir(parents=True,exist_ok=True)
    result=original(dest,text,*args,**kwargs)
    written.add(self)
    return result
def redirected_read(self,*args,**kwargs):
    self=Path(self)
    if self in written:
        return original_read(target/self.relative_to(origin),*args,**kwargs)
    return original_read(self,*args,**kwargs)
Path.write_text=capture
Path.read_text=redirected_read
runpy.run_path(str(script),run_name='__main__')
'''
    result = subprocess.run([sys.executable, '-c', bootstrap, str(OLD), str(R/'physics'), str(path)],
                            capture_output=True, text=True)
    log = R/'logs'/str(path.relative_to(OLD)).replace('/', '__')
    log.parent.mkdir(parents=True, exist_ok=True)
    log.with_suffix('.log').write_text(result.stdout + result.stderr)
    row = {'script': str(path.relative_to(B)), 'script_sha256': sha(path),
           'exit_code': result.returncode, 'log': str(log.with_suffix('.log').relative_to(R)),
           'last_output': (result.stdout+result.stderr).splitlines()[-3:]}
    print(path.relative_to(OLD), 'PASS' if not result.returncode else 'FAIL', flush=True)
    return row

def physics():
    paths = sorted(OLD.glob('check_ch*.py'))
    paths += [OLD/key/'check_physics.py' for key in ['26','27','28','H1','H2','H3','H4','H5','H6']]
    paths += [OLD/'check_26_h6_added_math.py']
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(run_one, paths))
    (R/'physics-runs.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    assert all(row['exit_code']==0 for row in rows), 'Inspect failed checks'

def integrity():
    sys.path.insert(0, str(PREV))
    from revision import gate
    result = gate()
    result['verified_at'] = '2026-10-26'
    result['revision'] = R.name
    result['source_hashes'] = {str(p.relative_to(B)):sha(p) for folder in ['chapters','advanced']
                             for p in sorted((B/folder).glob('*.tex'))}
    (R/'integrity.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='source_hashes'}, flush=True)

def relationships():
    inventory=json.loads((R/'inventory.json').read_text())
    rows=[]
    for chapter in inventory['chapters']:
        targets=[]
        key=chapter['chapter']
        for question in chapter['questions']:
            m=re.search(r'\\\w+BindNextFigure\{(full:[^}]+)\}',question['body'])
            if m:
                target=m[1]
            else:
                m=re.search(r'\\(?:POfig|SRfig|QUfig|Hfig|Kfig|Mfig|Efig|Ofig|Qfig)\{([^}]+)\}',question['body'])
                assert m,(key,question['title'])
                target=(key.lower()if key.startswith('H')else'r2ch'+key)+':fig:'+m[1]
            targets.append(target)
        refs=[]
        for solution in chapter['solutions']:
            own=[label for label in re.findall(r'\\ref\{([^}]+)\}',solution['body'])if label in targets]
            assert own,(key,solution['file'],solution['start'])
            refs.append(own[0])
        assert Counter(targets)==Counter(refs),key
        assert len(set(targets))==len(targets),key
        rows.append({'chapter':key,'questions':len(targets),'solutions':len(refs),
                     'question_diagram_references_match_one_to_one':True})
    report={'status':'passed','inventory_sha256':sha(R/'inventory.json'),'chapters':rows,
            'matched_pairs':sum(row['questions']for row in rows),'unresolved_findings':[]}
    (R/'relationships.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('Question diagrams match all',report['matched_pairs'],'solution references one to one.',flush=True)

if __name__ == '__main__':
    {'physics':physics,'integrity':integrity,'relationships':relationships}[sys.argv[1]]()
