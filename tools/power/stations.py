"""Rebuild reference points from the P08 deck. Reassign two inhibited previews to perimeter landings."""
from pathlib import Path
import sys,tempfile,subprocess,shutil
root=Path.cwd()
with tempfile.TemporaryDirectory()as t:
    t=Path(t)
    s=Path('tools/water/stations.py').read_text().replace('C-X2A','W-X3A').replace('C-X2B','E-X3B').replace('P07','P08')
    s=s.replace('from radial import *','''import json,csv
from collections import Counter
from pathlib import Path
def load(k):return json.loads(Path('website/'+k+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def write(name,h,r):
    with open('primary-habitat/power/'+name+'.csv','w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(h.split(','));w.writerows(r)
def js(k,var,data):Path('website/'+k+'.js').write_text('const '+var+'='+json.dumps(data,separators=(',',':'))+';\\n')
rad=load('radial12')
bays,exits,tunnels=rad['bays'],rad['exits'],rad['tunnels']
assert len(exits)==14''')
    (t/'stations.py').write_text(s)
    subprocess.run([sys.executable,'-B',t/'stations.py'],cwd=root,check=True)
