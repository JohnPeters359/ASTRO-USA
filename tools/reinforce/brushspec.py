"""P11 rail sweeper assumptions per independent P05/P09 table. SI."""
BRUSH=1.762
OVER=.120  # head centre at both stops, beyond the aperture
EXTRA=.235 # actual rail extension, each end
LINE=1.5   # kg/m per guide, including drive run and fasteners
HEAD=18.   # moving assembly kg incl. drive
BOX=6.     # kg fixed controls and end devices
SPEED=.10
WATTS=120
def rail(L):return L+2*EXTRA
def cleaner_mass(L):return 2*LINE*rail(L)+HEAD+BOX
def stroke(L):return L+2*OVER
def seconds(L):return 2*stroke(L)/SPEED
def wh(L):return WATTS*seconds(L)/3600
