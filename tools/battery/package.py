"""Keep the hourly archives separate for selective download."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
D=Path('primary-habitat/battery')
items=[(p.name,p) for p in sorted(D.iterdir())if p.suffix in {'.csv','.pdf','.dxf'}]
items+=[('Methods.md',Path('tools/battery/README.md'))]
with ZipFile(D/'Stage18-Review.zip','w')as z:
    for name,p in items:
        z.writestr(ZipInfo(name,(2026,12,30,0,0,0)),p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
Path('website/files18.js').write_text('const BATTERY_FILES='+json.dumps([[str(p),p.stat().st_size]for p in sorted(D.iterdir())if p.is_file()])+';\n')
