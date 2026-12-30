"""Keep the hourly archives separate for selective download."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
D=Path('primary-habitat/solar')
items=[(p.name,p) for p in sorted(D.iterdir())if p.suffix in {'.csv','.pdf','.dxf'}]
items+=[('Methods.md',Path('tools/solar/README.md'))]
with ZipFile(D/'Stage17-Review.zip','w')as z:
    for name,p in items:
        z.writestr(ZipInfo(name,(2026,12,29,0,0,0)),p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
Path('website/files17.js').write_text('const SOLAR_FILES='+json.dumps([[str(p),p.stat().st_size]for p in sorted(D.iterdir())if p.is_file()])+';\n')
