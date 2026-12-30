"""P11 pressure barrel geometry. Axial stations in metres, relative to the CAD origin of each part."""
import math
T=.080
CAP=.120
# Lower and upper station of complete, uninterrupted load rings.
RINGS={
 'Room':[(-4.25,-3.93),(-3.1125,-2.7525),(-2.07,-1.83),(-1.095,-.855),(-.12,.12),(.855,1.095),(1.83,2.07),(2.7525,3.1125),(3.93,4.25)],
 'Lock':[(-2.745,-2.425),(-2.07405,-1.71405),(-1.12,-.88),(-.18,.18),(.445,.765),(1.965,2.285),(2.445,2.745)],
 'Hub':[(0,.30),(.6108,.9308),(3.0308,3.3508),(3.93,4.17),(4.59,4.83),(5.19,5.49)]}
# Solid course spanning an opening. No closed-ring credit across a door.
PORT={'Lock':(.765,1.965),'Hub':(.9308,3.0308)}
GEO={'Room':(2.03,-4.25,4.25,82),'Lock':(1.88,-2.745,2.745,1),'Hub':(2.03,0,5.49,1)}
def ribs(k):
    return sorted([(a,b,'Hoop') for a,b in RINGS[k]]+([(*PORT[k],'Port course')] if k in PORT else []))
def interval(k,s):
    return next((tag for a,b,tag in ribs(k)if a<s<b),'Skin')
def radius(k,t=T):return GEO[k][0]+t/2
def area(k,t=T):return math.pi*((GEO[k][0]+t)**2-GEO[k][0]**2)
def quarter(k,t=T):
    return 69e6*t**3/(16*(1-.33**2)*radius(k,t)**3)
