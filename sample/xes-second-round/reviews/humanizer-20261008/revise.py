from pathlib import Path
import argparse
import collections
import hashlib
import importlib.util
import json
import re

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[1]
MATH = re.compile(r'(?s)\$\$.*?\$\$|(?<!\\)\$.*?(?<!\\)\$|\\\[.*?\\\]|\\\(.*?\\\)|\\begin\{(?P<env>equation\*?|align\*?|gather\*?)\}.*?\\end\{(?P=env)\}')
PROTECTED = re.compile(r'\\(?:label|ref|eqref|input|include|includegraphics|cite)\s*(?:\[[^\]]*\])?\{[^}]*\}|\\(?:begin|end)\{[^}]*\}|\\(?:fig|rOneExample)[A-Z]\w*\b')

def math_parts(text):
    return [re.sub(r'\s+', '', match[0]) for match in MATH.finditer(text)]

def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()

def run():
    p = argparse.ArgumentParser()
    p.add_argument('--apply', action='store_true')
    args = p.parse_args()
    before = json.loads((HERE/'before.json').read_text())
    prior_checks = HERE/'source_checks.json'
    known_applied = {item['file']:item['after_sha256'] for item in json.loads(prior_checks.read_text())['files']} if prior_checks.exists() else {}
    after = dict(before)
    changes = []
    for name in ('edits01_02', 'edits03_04', 'edits05_08'):
        path = HERE/(name+'.py')
        if not path.exists():
            continue
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        for item in module.EDITS:
            file = item['file']
            assert after[file].count(item['before']) == 1, (file, item['before'][:80], after[file].count(item['before']))
            line = after[file][:after[file].index(item['before'])].count('\n')+1
            after[file] = after[file].replace(item['before'], item['after'], 1)
            changes.append(dict(item, line=line))
    summaries = []
    for chapter in range(1,9):
        names = [name for name in before if Path(name).name.startswith(f'ch{chapter:02}')]
        count_han = lambda text: len(re.findall('[\u4e00-\u9fff]',text))
        summaries.append(dict(chapter=chapter, edits=sum(Path(item['file']).name.startswith(f'ch{chapter:02}') and item.get('kind')!='layout' for item in changes),
                              layout_adjustments=sum(Path(item['file']).name.startswith(f'ch{chapter:02}') and item.get('kind')=='layout' for item in changes),
                              files_changed=sum(before[name]!=after[name] for name in names),
                              han_before=sum(count_han(before[name]) for name in names),
                              han_after=sum(count_han(after[name]) for name in names)))
    files = []
    for name, old in before.items():
        new = after[name]
        assert math_parts(old) == math_parts(new), (name, 'math changed')
        assert PROTECTED.findall(old) == PROTECTED.findall(new), (name, 'labels, inputs, environment or figure calls changed')
        if any(word in name for word in ('diagram','figure','trace','layout')):
            assert old == new, (name,'drawing or layout changed')
        current = (BOOK/name).read_text()
        assert current in (old, new) or sha(current)==known_applied.get(name), (name,'source changed independently')
        files.append(dict(file=name, changed=old!=new, before_sha256=sha(old), after_sha256=sha(new),
                          math_fragments=len(math_parts(old)), protected_constructs=len(PROTECTED.findall(old))))
    if args.apply:
        for name, old in before.items():
            if old != after[name]:
                (BOOK/name).write_text(after[name])
        (HERE/'changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
        (HERE/'source_checks.json').write_text(json.dumps(dict(status='passed', chapters=summaries, files=files,
                                                              mathematical_expressions_unchanged=True,
                                                              diagram_and_dedicated_layout_sources_unchanged=True,
                                                              layout_adjustments=[item for item in changes if item.get('kind')=='layout'],
                                                              labels_and_inputs_unchanged=True),ensure_ascii=False,indent=2)+'\n')
        prose = '# 二轮讲义文字修改对照\n\n'
        for chapter in range(1,9):
            prose += f'## 第{chapter}章\n\n'
            for item in changes:
                if Path(item['file']).name.startswith(f'ch{chapter:02}'):
                    prose += f"### {Path(item['file']).name}，第 {item['line']} 行附近\n\n修改理由：{item['reason']}。\n\n原文：\n\n{item['before']}\n\n修订：\n\n{item['after']}\n\n"
        (HERE/'文字修改对照.md').write_text(prose)
    print(json.dumps(dict(applied=args.apply,prose_edits=sum(item.get('kind')!='layout' for item in changes),layout_adjustments=sum(item.get('kind')=='layout' for item in changes),chapters=summaries),ensure_ascii=False,indent=2))

if __name__ == '__main__':
    run()
