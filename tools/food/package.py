from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
d=Path('primary-habitat/food')
with ZipFile(d/'Stage11-Review.zip','w',ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(d.iterdir()):
        if p.suffix in ('.csv','.pdf','.dxf'):z.write(p,p.name)
    for f in ['diet-basis.json','nutrient-inputs.csv']:z.write('tools/food/'+f,'inputs/'+f)
Path('website/food-files.js').write_text('const FOOD_FILES='+json.dumps([(p.as_posix(),p.stat().st_size)for p in sorted(d.iterdir())if p.is_file()],separators=(',',':'))+';\n')
