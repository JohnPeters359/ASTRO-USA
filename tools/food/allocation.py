"""Assign crops to P06 without changing a single physical rack or floor location."""
from collections import Counter
from pathlib import Path
import json

# Index by the seven ingredients in full.py. Position 8 is an unlit three-tier bay.
# Keep at least two physically separate bays per ingredient. Spread tall crops over
# all three buildings where count permits. The core contains only one short bay.
targets = {'Core': ([4,7,3,0,1,10,0,0,0], [3]),
           'W': ([2,4,1,0,1,4,0,0,0], [3]+[6]*7),
           'E': ([2,4,1,0,0,5,0,0,0], [3]+[6]*6+[8])}

def assign(program):
    for zone,(counts,short) in targets.items():
        tall=[k for k,n in enumerate(counts) for _ in range(n)]
        for height,crops in [(2,tall),(3,short)]:
            loc=sorted(k for k,(_,h,z) in program.items() if h==height and z==zone)
            assert len(crops)==len(loc)
            for j,value in enumerate(crops):
                # Stride seven is coprime to 25, 12, 8 and 1.
                program[loc[7*j%len(loc)]][0]=value
    assert Counter(r[0] for r in program.values())=={0:8,1:15,2:5,3:3,4:2,5:19,6:13,8:1}
    return program

if __name__=='__main__':
    p=Path('website/food-campus.js')
    head,body=p.read_text().split('=',1)
    model=json.loads(body.strip().rstrip(';'))
    assign(model['program'])
    p.write_text(head+'='+json.dumps(model,separators=(',',':'))+';\n')
