"""Package only Stage 14 drawing and data outputs."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
D=Path('primary-habitat/air')
bundle=D/'Stage14-Review.zip'
with ZipFile(bundle,'w',ZIP_DEFLATED)as z:
    for p in sorted(D.glob('*')):
        if p!=bundle and p.suffix in ('.pdf','.csv','.dxf','.zip'):z.write(p,p.name)
    z.write('primary-habitat/mission/Mission_requirements.csv','Mission_requirements.csv')
    for n in ['Full-crops','Full-lots','P07-rooms','P07-passages','P07-crossings','P07-exits','Wing-totals','Water-storage']:
        z.write('primary-habitat/water/'+n+'.csv','P07/'+n+'.csv')
    for area,name in [('farm','Backup-allocation'),('waste','Gas-points'),('waste','Daily-balances'),('waste','Pressure-cases')]:
        z.write('primary-habitat/'+area+'/'+name+'.csv','Prior/'+name+'.csv')
    z.write('tools/air/README.md','Readme.md')
Path('website/files14.js').write_text('const AIR_FILES='+json.dumps([[str(p),p.stat().st_size]for p in sorted(D.glob('*')) if p.is_file()])+';\n')
