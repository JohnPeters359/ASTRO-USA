"""Rebuild the website's static index from the repository root.
Run after changing a worklist or adding a file to SHA256SUMS.
"""
import json, csv, hashlib
from pathlib import Path
root=Path('.')
def rows(i):
    with next((root/'primary-habitat/worklists').glob(i+'*.csv')).open(encoding='utf-8-sig') as f:
        data=list(csv.reader(f))
        return data[1:]
def crop(rows,inds):return [[r[i] for i in inds] for r in rows]
manifest=(root/'SHA256SUMS').read_text().splitlines()
files=[]
for s in manifest:
    sha,name=s.split('  ')
    p=root/name
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
    files.append([name,p.stat().st_size])
tasks=crop(rows('01'),[0,1,3,4,5,10,11,12,13,14])
links=crop(rows('02'),list(range(12)))
quotes=crop(rows('03'),list(range(7)))
assert len(links)==136 and len(set(x[1] for x in links))==125
assert len(tasks)==35 and len(quotes)==57
anchors=json.loads((root/'views/anchor-data.json').read_text())
assert len(anchors)==36
data=dict(files=files,tasks=tasks,links=links,quotes=quotes,anchors=anchors)
(root/'website/data.js').write_text('const ASTRO = '+json.dumps(data, ensure_ascii=False, indent=1)+';\n')
