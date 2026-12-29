"""Iron feasibility only. The optimization relaxes other constraints and cannot qualify a diet."""
import csv
import numpy as np
from scipy.optimize import linprog
from design import write,load
from pathlib import Path
a=list(csv.reader(Path('tools/food/nutrient-inputs.csv').open()))[1:]
keys=[2,3,4,9,6,7,8]
# Raw per 100 g. Keep only the rows needed to bound the seven-ingredient trade.
food=np.array([[float(v[j] or 0) for j in keys] for v in a])/100
m=load('website/settlement11.js')
target=np.array([v[5] for v in m['nut']])
trials=[]
for fields in [[1,2,3],[1,2,3,4],[1,2,3,4,5,6]]:
    r=linprog(food[22],-food[fields],-target[fields],food[[0]],target[[0]],bounds=(0,None),method='highs')
    assert r.success
    # Dual lower bound: linear combination must not exceed measured Fe for any food.
    a0=r.eqlin.marginals[0]; b=-r.ineqlin.marginals
    assert min(b)>=-1e-9 and max(a0*food[0]+b@food[fields]-food[22])<1e-8
    assert abs(a0*target[0]+b@target[fields]-r.fun)<1e-7
    trials.append([' + '.join(m['nut'][j][0]for j in fields),target[0],r.fun,8,r.fun<=8,a0,*b,*([0.]*(6-len(b)))])
write('Iron-feasibility','Floors held,Fixed kcal,Minimum mg iron,Flight ceiling mg,Pass this screen only,Energy coefficient,Protein coefficient,Fat coefficient,Carbohydrate coefficient,Fiber coefficient,LA coefficient,ALA coefficient',trials)
print([k[2]for k in trials])
