"""Recheck the DP-01 screen-space fit in geometry.json with SciPy HiGHS.
For convex polygon edge normals n (outward) solve max d s.t.
    n dot translation + d <= n dot edge_origin - max(n dot rotated_vertex).
Search sampled angles, not a proof over every orientation or an optimizer of site use.
"""
import numpy as np
from scipy.optimize import linprog
import json
from pathlib import Path
p=np.array(json.loads(Path('primary-habitat/site/drawings/geometry.json').read_text())['discovery']['trace'])
v=np.roll(p,-1,axis=0)-p
n=np.column_stack([-v[:,1],v[:,0]])/np.linalg.norm(v,axis=1)[:,None]
support=(p*n).sum(1)
assert np.all(n@p.T<=support[:,None]+1e-8)
def rect(x,y,w,h):return [[x,y],[x+w,y],[x+w,y+h],[x,y+h]]
def solve(angle):
    t=np.radians(angle)
    corners=np.array(pts)@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
    r=linprog([0,0,-1],np.column_stack([n,np.ones(len(p))]),support-(n@corners.T).max(1),bounds=(None,None))
    assert r.success
    return (r.x[2],angle,*r.x[:2])
for pts,expected in [(rect(0,0,225,150),[-9.71225,-10.66,-5.48908,45.1231]),
    (rect(0,0,134,134)+rect(134,48,8,70)+rect(142,48,90,70),[6.70008,-3.14,22.25043,22.82743])]:
    coarse=max(solve(i/2) for i in range(-360,360))
    best=max(solve(coarse[1]+i/50) for i in range(-25,26))
    print('Best sampled clearance, angle and local origin',np.round(best,5))
    assert np.allclose(best,expected,atol=.0001)
