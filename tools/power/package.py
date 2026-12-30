"""Keep the hourly archives separate for selective download."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
D=Path('primary-habitat/power')
items=[(p.name,p) for p in sorted(D.iterdir())if p.suffix in {'.csv','.pdf','.dxf'}]
items+=[('Methods.md',Path('tools/power/README.md'))]
with ZipFile(D/'Stage16-Review.zip','w')as z:
    for name,p in items:
        z.writestr(ZipInfo(name,(2026,12,29,0,0,0)),p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
Path('website/files16.js').write_text('const POWER_FILES='+json.dumps([[str(p),p.stat().st_size]for p in sorted(D.iterdir())if p.is_file()])+';\n')
