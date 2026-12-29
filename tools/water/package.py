from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json
d=Path('primary-habitat/water')
with ZipFile(d/'Stage12-Review.zip','w',ZIP_DEFLATED,compresslevel=9)as z:
    for f in sorted(d.iterdir()):
        if f.suffix in ('.pdf','.dxf','.csv'):z.write(f,f.name)
    for name in ['nutrient-inputs.csv','diet-basis.json']:z.write('tools/food/'+name,'inputs/'+name)
Path('website/files12.js').write_text('const WATER_FILES='+json.dumps([[p.as_posix(),p.stat().st_size] for p in sorted(d.iterdir()) if p.is_file()])+';\n')
