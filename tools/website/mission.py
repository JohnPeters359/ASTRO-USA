"""Run from repository root with Python 3. Regenerate the offline mission data."""
from pathlib import Path
import csv, json
p=Path("primary-habitat/mission")
d={}
for f in sorted(p.glob("*.csv")):
    with f.open(encoding="utf-8-sig",newline='') as src:
        fields,*rows=csv.reader(src)
    assert all(len(r)==len(fields) for r in rows), f
    d[f.stem]=rows
    d[f.stem+"_columns"]=fields
d['files']=[[str(f),f.stat().st_size] for f in sorted(p.iterdir()) if f.suffix in ('.pdf','.csv')]
Path("website/mission-data.js").write_text("const MISSION = "+json.dumps(d,ensure_ascii=False,indent=1)+";\n")
