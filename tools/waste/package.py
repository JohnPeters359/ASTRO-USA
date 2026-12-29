"""Package only Stage 13 drawing and data outputs."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
D=Path('primary-habitat/waste')
bundle=D/'Stage13-Review.zip'
with ZipFile(bundle,'w',ZIP_DEFLATED)as z:
    for p in sorted(D.glob('*')):
        if p!=bundle and p.suffix in ('.pdf','.csv','.dxf','.zip'):z.write(p,p.name)
    z.write('primary-habitat/mission/Mission_requirements.csv','Mission_requirements.csv')
    for n in ['Full-crops','P07-rooms','Water-branches','P07-crossings','P07-exits','Wing-totals']:
        z.write('primary-habitat/water/'+n+'.csv','P07/'+n+'.csv')
    if Path('tools/waste/README.md').exists():z.write('tools/waste/README.md','Readme.md')
Path('website/files13.js').write_text('const REVIEW_FILES='+json.dumps([[str(p),p.stat().st_size]for p in sorted(D.glob('*')) if p.is_file()])+';\n')
