"""Bundle the two handbooks. The large hourly ZIPs stay selectable per case."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json
H=Path('primary-habitat/thermal');G=Path('primary-habitat/galley')
def bundle(dest,items):
    with ZipFile(dest,'w')as f:
        for k,p in items:
            f.writestr(ZipInfo(k,(2026,12,29,0,0,0)),p.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
def items(folder,pre='',types=('.csv','.pdf')):
    return [(pre+p.name,p) for p in sorted(folder.iterdir())if p.suffix in types]
bundle(G/'Galley-worksheets.zip',items(G,types=('.csv',)))
bundle(H/'Stage15-Review.zip',items(H)+items(G,'Galley/')+[('Methods.md',Path('tools/thermal/README.md'))])
Path('website/files15.js').write_text(''.join('const '+name+'_FILES='+json.dumps([[str(p),p.stat().st_size]for p in sorted(folder.iterdir())if p.is_file()])+';\n' for folder,name in [(H,'THERMAL'),(G,'GALLEY')]))
