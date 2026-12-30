"""New P09 east portal, covered return and ramp. Concept geometry in metres. No hazard qualification."""
from plan import *
def install(m):
    import cadquery as cq
    y=AL-41.495;f=-1.2192
    # In AL local coordinates, the pressure-side portal occupies 1.2 x 2.1 m in the OUTER compartment.
    cut=m.box(1.96,y,f+1.05,1.44,1.2,2.10)
    before=m.cyl(2,5.49,0)
    for i,(material,body) in enumerate(m.groups['AL']):
        if material not in ('skin','rib','band','accent') or isinstance(body,list):continue
        m.groups['AL'][i]=(material,body.cut(cut))
    m.begin('AL')
    m.put('neck',m.box(1.75,y,f+1.05,.90,1.40,2.30).cut(before).cut(cut))
    m.put('deck',m.box(1.82,y,f-.045,.84,1.2,.09).intersect(m.cyl(1.88,5.49,0)))
    m.add('door',2.14,y,f+1.05,.08,1.20,2.1)
    for sign in [-1,1]:
        m.add('accent',2.2125,y+.64*sign,f+1.05,.025,.076,2.10)
    m.begin('EVA17')
    # Ground datum at the hub. Unpressurized protection under the shoulder extends to the existing north notch.
    def prism(x1,x2,y1,y2,lo,hi,mat):
        m.add(mat,(x1+x2)/2,(y1+y2)/2,(hi+lo)/2,x2-x1,y2-y1,hi-lo)
    prism(2.2,5.15,41.61,44.24,F-.1,F,'deck')
    prism(2.2,5.15,41.61,41.71,F,F+2.40,'cap')
    prism(5.05,5.15,41.71,44.24,F,F+2.40,'skin')
    prism(2.2,3.05,43.98,44.24,F,F+2.40,'skin')
    for j,b in [(41.71,42.26),(43.46,43.98)]:prism(2.225,2.30,j,b,F,F+2.40,'cap')
    prism(2.2,5.15,41.61,44.24,F+2.40,F+2.5,'jacket')
    prism(3.05,5.05,44.24,53.5,F-.10,F,'deck')
    prism(3.44,4.66,44.24,53.4,F,F+.004,'path')
    for edge,stop in [(3.11,53.5),(4.99,51.5)]:
        prism(edge-.04,edge+.04,44.24,stop,F,F+.09,'accent')
        prism(edge-.027,edge+.027,44.24,stop,F+.945,F+1.0,'rail')
        for yy in np.linspace(44.30,stop-.08,7):
            prism(edge-.024,edge+.024,yy-.024,yy+.024,F+.09,F+.945,'frame')
    for yy in (44.5,47.4,50.4,53.2):
        for x in (3.32,4.78):prism(x-.08,x+.08,yy-.08,yy+.08,.08,F-.1,'frame')
    prism(3.15,5.05,53.4,53.48,F,F+.09,'accent')
    prism(3.15,5.05,53.413,53.467,F+.945,F+1.,'rail')
    for x in (3.91,4.94):prism(x-.024,x+.024,53.416,53.464,F+.09,F+.945,'frame')
    m.place('EVA','EVA17',0,0,0)
    m.begin('RAMP17')
    def slab(a,b,u,v,p,w,z,t,mat):
        corners=[(a,u+z),(b,v+z),(b,v+z+t),(a,u+z+t)]
        xx=cq.Workplane('XZ',origin=(0,p+w/2,0)).polyline(corners).close().extrude(w).val()
        m.put(mat,xx.scale(1000))
    for tag,a,b,u,v in ramp():
        if tag!='L3':
            # Use a tapered nose meeting the existing surface at grade.
            if tag=='R3':
                corners=[(a,u),(b,v),(a,u-.1)]
                m.put('deck',cq.Workplane('XZ',origin=(0,Y+1,0)).polyline(corners).close().extrude(RW).val().scale(1000))
            else:slab(a,b,u,v,Y,RW,-.10,.10,'deck')
        else:
            # Reference landing at grade. No below-grade solids.
            prism(a,b,Y-1,Y+1,0,.003,'apron')
            continue
        for dy in (-.94,.94):
            slab(a,b,u,v,Y+dy,.08,0,.09,'accent')
            slab(a,b,u,v,Y+dy,.054,.945,.055,'rail')
            for x in np.linspace(a+.07,b-.07,6 if tag[0]=='R' else 2):
                z=u+(v-u)*(x-a)/(b-a)
                # End faces parallel to the handrail to avoid a wedge intersection.
                slope=(v-u)/(b-a)
                slab(x-.024,x+.024,z-.024*slope,z+.024*slope,Y+dy,.048,.09,.855,'frame')
        if tag!='R3':
            for x in [a+.32,(a+b)/2,b-.32]:
                z=u+(v-u)*(x-a)/(b-a)-.10
                for dy in [-.78,.78]:
                    shift=.07*(v-u)/(b-a)
                    vertices=[(x-.07,0),(x+.07,0),(x+.07,z+shift),(x-.07,z-shift)]
                    m.put("frame",cq.Workplane("XZ",origin=(0,Y+dy+.07,0)).polyline(vertices).close().extrude(.14).val().scale(1000))
    m.place('RAMP','RAMP17',0,0,0)
