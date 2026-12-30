from pathlib import Path
import csv,math,json,zipfile,io
import numpy as np
D=Path('primary-habitat/structure');D.mkdir(exist_ok=True)
P=D.parent
def read(name):
    with (P/(name+'.csv')).open(encoding='utf-8-sig')as h:return list(csv.DictReader(h))
def save(k,names,rows):
    with (D/(k+'.csv')).open('w',encoding='utf-8-sig',newline='')as h:
        r=csv.writer(h);r.writerow(names.split(','))
        for t in rows:
            assert len(names.split(','))==len(t),(k,t)
            r.writerow([round(float(x),7)if isinstance(x,(float,np.floating))else x for x in t])
def data(name):return json.loads(Path('website/'+name+'.js').read_text().split('=',1)[1].strip().rstrip(';'))
def js(k,name,x):Path('website/'+k+'.js').write_text('const '+name+'='+json.dumps(x,separators=(',',':'),allow_nan=False)+';\n')
def dump(z,name,data):
    z.writestr(zipfile.ZipInfo(name,(2026,12,30,0,0,0)),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
materials={'Al':(69e9,.33,2700,23e-6),'Steel':(200e9,.30,7850,12e-6)}
worlds={'Earth':(9.81,1800,101.325),'Moon':(1.624,1500,0.),'Mars':(3.71,1500,.6)}
covers={0:0.,12:.3048,36:.9144}
points=[50.6625,56.5370074,70.3265214,101.325,202.65]
