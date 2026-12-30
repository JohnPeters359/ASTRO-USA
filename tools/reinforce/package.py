"""Keep STEP and field archives separate for selective download."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
D=Path('primary-habitat/reinforce')
items=[(p.name,p) for p in sorted(D.iterdir())if p.suffix in {'.csv','.pdf','.dxf'}]
items+=[('Methods.md',Path('tools/reinforce/README.md'))]
with ZipFile(D/'P11-Review.zip','w')as z:
    for name,p in items:
        z.writestr(ZipInfo(name,(2026,12,30,0,0,0)),p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
Path('website/p11-files.js').write_text('const P11_FILES='+json.dumps([[str(p),p.stat().st_size]for p in sorted(D.iterdir())if p.is_file()])+';\n')
