#!/usr/bin/env python3
"""Move confirmed first-round material out; preserve second-round dependencies."""
from pathlib import Path
import argparse
import json
import os

ROOT = Path('/Users/dongxingxi/Documents/物理竞赛一轮资料')
STAGE = ROOT.parent / '物理竞赛一轮资料_待删除_20261021_01a15d3e'
PROTECTED = [
    ROOT / 'sample/xes-second-round',
    ROOT / 'sample/xes-original/restructured-complete/generated/chapters',
    ROOT / 'output/pdf/二轮',
    ROOT / 'archive/2026-09-04-r2-main-baseline',
    ROOT / 'audit/second-round-quality-20261012',
    ROOT / 'audit/二轮对话接管记录_20261012.md',
    ROOT / 'audit/二轮对话接管记录_20261013.md',
    ROOT / 'audit/保留二轮_清理一轮_20261021',
]

def walk_candidates(path):
    if path in PROTECTED:
        return []
    if any(path in keep.parents for keep in PROTECTED):
        return [item for child in sorted(path.iterdir()) for item in walk_candidates(child)]
    return [path]

def plan():
    candidates = []
    for name in ['sample', 'audit', 'archive']:
        candidates.extend(walk_candidates(ROOT / name))
    candidates.extend(walk_candidates(ROOT / 'output/pdf'))
    candidates.extend(ROOT / name for name in [
        'build', '.ocr-next.HHWCiG', 'ocrpage.jpg', '习题册',
        '参考资料/学而思资料/一轮', 'output/archive', 'README.md',
    ])
    # This separate paper revision is unrelated to the first-round manuscript.
    candidates.extend(child for child in (ROOT / 'tmp').iterdir()
                      if child.name != 'planet-editor-revision')
    return sorted(set(path for path in candidates if path.exists()))

def inventory(paths):
    entries = {}
    for path in paths:
        files = [path] if path.is_file() else [x for x in path.rglob('*') if x.is_file()]
        for file in files:
            st = file.lstat()
            entries[str(file.relative_to(ROOT))] = [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns]
    return entries

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute', action='store_true')
    args = parser.parse_args()
    assert ROOT.is_dir() and not ROOT.is_symlink()
    assert not STAGE.exists(), 'Staging destination already exists'
    paths = plan()
    assert all(not (p == keep or p in keep.parents or keep in p.parents)
               for p in paths for keep in PROTECTED)
    protected_before = inventory(PROTECTED)
    moved_files = inventory(paths)
    summary = dict(
        mode='execute' if args.execute else 'preview',
        staging_directory=str(STAGE),
        paths=[str(p.relative_to(ROOT)) for p in paths],
        files=len(moved_files), bytes=sum(v[2] for v in moved_files.values()),
        protected_files=len(protected_before),
    )
    if args.execute:
        STAGE.mkdir(mode=0o700)
        moved = []
        try:
            for path in paths:
                destination = STAGE / path.relative_to(ROOT)
                destination.parent.mkdir(parents=True, exist_ok=True)
                os.rename(path, destination)
                moved.append((path, destination))
            assert inventory(PROTECTED) == protected_before, 'Protected inventory changed'
            for original, destination in moved:
                assert destination.exists() and not original.exists()
            for relative, expected in moved_files.items():
                st = (STAGE / relative).lstat()
                assert [st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns] == expected
            summary['verification'] = 'All protected and moved file identities, sizes and modification times match'
        except BaseException:
            for original, destination in reversed(moved):
                original.parent.mkdir(parents=True, exist_ok=True)
                os.rename(destination, original)
            raise
    print(json.dumps(summary, ensure_ascii=False))

if __name__ == '__main__':
    main()
