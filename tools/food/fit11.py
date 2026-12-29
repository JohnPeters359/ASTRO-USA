"""Stage 11 / ZR1. Metre local envelopes. No fabrication or life-safety qualification."""
def tower(put):
    # datum is the floor at rack centre, X across, Y along barrel
    for base in (0,1.15):
        for x in (-.3773,.3773):
            for y in (-.5673,.5673):put('rack',x,y,base+.575,.0254,.0254,1.15)
        put('tray',0,0,base+.255,.72,1.10,.19)
        put('leaf',0,0,base+.68,.70,1.08,.66)
        put('light',0,0,base+1.085,.72,1.10,.05)
    put('foot',0,0,.012,.72,1.10,.024)
    put('case',0,0,.086,.66,1.04,.12)
    put('frame',0,0,1.213,.50,.94,.09)
    put('trim',0,0,1.276,.40,.73,.025)

def define(m,zones):
    # Parts inherit the shell axis, 1219.2 mm above the walking surface.
    m.begin('T11')
    for s in (-1,1):
        for j in range(-2,3):
            tower(lambda mat,x,y,z,w,d,h:m.add(mat,x+s*1.19,y+j*1.18,z-1.2192,w,d,h))
    # Sealed equipment envelopes. No common fluid path, shared bench or in-room grow procedures.
    for k in ['PACK11','MY11','LAB11']:
        m.begin(k)
        for s in (-1,1):
            for i in (-1,0,1):
                y=1.92*i
                add=lambda mat,x,z,w,d,h:m.add(mat,s*x,y,z-1.2192,w,d,h)
                if k=='MY11' or (k=='PACK11' and s==1 and i!=0) or (k=='LAB11' and s==1):
                    add('case',1.225,1,.65,1.72,2.0)
                    add('frame',.88,1,.04,1.66,1.94)
                    add('display' if k!='MY11' else 'tray',.85,1.35,.02,1.36,.63)
                    add('trim',.85,.67,.02,1.2,.055)
                    add('duct',1.18,2.09,.42,1.56,.18)
                else:
                    add('case',1.23,.43,.56,1.58,.86)
                    add('tray',1.2,.9,.72,1.78,.08)
                    add('rail',1.53,1.105,.035,1.78,.33)
                    add('display' if k=='LAB11' else 'rack',1.28,1.095,.36,1,.31)
    for b in zones:
        if b['tag']=='U-A5':b['use']='Research lab and repair'
        if b['tag']=='M-B8':b['use']='Isolated culinary mycoponics'
        if b['tag'].startswith('F-'):b['use']='Twin-tier crop bay'

