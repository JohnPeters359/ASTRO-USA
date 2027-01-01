"""Metric plan extractions from M23. Layered DXFs use metres. STEP exports use mm."""
from takeoff import *
import ezdxf,ezdxf.zoom
from ezdxf.enums import TextEntityAlignment
def plan(num,title):
    doc=ezdxf.new('R2010',units=ezdxf.units.M)
    for k,i in {'SHELL':7,'DECK':4,'FURN':5,'EQUIP':6,'ROUTE':8,'EGRESS':3,'CAM':1,'IO':30,'ID':7,'NOTE':7,'LEADER':9,'ROOF':252,'DIM':140}.items():doc.layers.add(k,color=i)
    ms=doc.modelspace()
    def poly(layer,pts,close=False):ms.add_lwpolyline(pts,close=close,dxfattribs={'layer':layer})
    def label(x,y,s,h=.16,k='NOTE',angle=0,center=False):
        ms.add_text(s,dxfattribs={'layer':k,'height':h,'rotation':angle}).set_placement((x,y),align=TextEntityAlignment.MIDDLE_CENTER if center else TextEntityAlignment.LEFT)
    def box(l,x,y,w,d):poly(l,[(x,y),(x+w,y),(x+w,y+d),(x,y+d)],True)
    def point(x,y,r,k='CAM'):ms.add_circle((x,y),r,dxfattribs={'layer':k})
    if num==2301:
        for x,y,X,Y in R['links']:poly('ROUTE',[(x,y),(X,Y)])
        for r in rows('solar/P09-passages'):
            x,y,a,d=[float(r[u])for u in ('X m','Y m','Yaw deg','Length m')]
            w,h=(d,3.8)if a%180==0 else (3.8,d)
            box('ROUTE',x-w/2,y-h/2,w,h)
        for v in R['tunnels']:
            x,y=v['a'];X,Y=v['b'];dx=1.6*(x==X);dy=1.6*(y==Y)
            box('ROUTE',min(x,X)-dx,min(y,Y)-dy,abs(X-x)+2*dx,abs(Y-y)+2*dy)
            label((x+X)/2,(y+Y)/2,v['tag'],.56,'ID',0 if dy else 90,True)
        for b in R['bays']:
            k=b['tag'];x,y=b['mid'];angle=b['yaw'];h=angle%180==0
            w,d=(4.3,8.5) if h else (8.5,4.3)
            box('SHELL',x-w/2,y-d/2,w,d);box('DECK',x-1.6 if h else x-4.08,y-4.08 if h else y-1.6,3.2 if h else 8.16,8.16 if h else 3.2)
            label(x,y,k,.44,'ID',90 if h else 0,True)
            for i,j in b['doors']:point(i,j,.24,'EGRESS')
            co=round(math.cos(math.radians(angle)));si=round(math.sin(math.radians(angle)))
            tag=next(t[1]for t in fit['scene'] if t[0]==k and t[1]in ('FIT-'+k,'FIT-'+b['part'],b['part']))
            footprints=set()
            for _,i,j,z,u,v,ht in fit['parts'].get(tag,old['parts'].get(tag,[])):
                if u*v<.05:continue
                a,c=(u,v)if h else(v,u);q=(x+i*co-j*si-a/2,y+i*si+j*co-c/2,a,c)
                if q not in footprints:box('FURN',*q);footprints.add(q)
        for k,(x,y)in R['exits'].items():box('EGRESS',x-1.1,y-1.1,2.2,2.2);label(x,y,k,.34,'ID',0,True)
        for v in rows('materials/Portal-cameras'):
            x,y,a=[float(v[k])for k in ['X m','Y m','Yaw deg']]
            point(x,y,.16);poly('CAM',[(x,y),(x-.6*math.sin(math.radians(a)),y+.6*math.cos(math.radians(a)))])
        box('SHELL',-2.15,-2.15,4.3,4.3);box('SHELL',-2,38.75,4,5.49);box('DECK',-5,44.24,10,10)
        poly('EGRESS',[(2.14,42.86),(4.05,42.86),(4.05,52.5),(32.65,52.5)])
        for q in rows('solar/EVA-profile'):
            a,b,y,w=[float(q[i]) for i in ['Start X m','End X m','Y m','Width m']]
            box('EGRESS',a,y-w/2,b-a,w)
        for q in lockdoors():point(float(q['Hub X m']),float(q['Hub Y m']),.44,'EGRESS')
        label(-66,56,'A-2301    /    '+title,1.55)
        label(-66,52,'North up    /    Meters    /    Hub (0,0)',.86)
        label(-66,49,'Planning outlines. See STEP for openings and junctions.',.69)
        label(-66,46,'Red = header camera    Green = transfer or exit    Blue = equipment',.66)
        label(8,47,'EVA ramp to grade',.82);label(8,42,'Shared outer lock and rover sleeve',.67)
        label(-66,-68,'Study only. See Room-index.csv for uses. Passage bands are diagrammatic. No field or egress approval.',.76)
    else:
        for n,m,x,y,z,w,d,h in building['boxes']:
            layer='ROOF' if n in ['Roof','Ceiling light']else 'EGRESS' if n in ['Entrance','Privacy leaf']else 'SHELL' if m=='mc' or n.startswith('West ')else 'EQUIP' if m in ('metal','slate','ink')else 'FURN'
            if n not in ['Handle','Divider header','Lintel','Telemetry','Status stripe','Data strip','West lintel']:box(layer,x,y,w,d)
        doc.layers.get('ROOF').off()
        for x,y,t in [(2.54,1.75,'Operations'),(6.26,1.51,'WC'),(6.32,4.51,'Break'),(1.66,-.9,'Entry from apron')]:
            label(x,y,t,.146,'ID',0,True)
        parts=sorted(rows('materials/Control-points'),key=lambda r:-float(r['Local Y m']))
        for i,q in enumerate(parts):
            a,b=[float(q[k])for k in ('Local X m','Local Y m')]
            point(a,b,.038,'CAM' if q['ID']=='CAM-105'else 'IO')
            y=5.78-.316*i
            poly('LEADER',[(a,b),(8.21,b),(8.76,y)])
            label(8.85,y-.05,q['ID'],.12,'IO');label(10.2,y-.05,q['Location'],.12)
        for x in (0,8):poly('DIM',[(x,6.05),(x,6.75)])
        for y in (0,6):poly('DIM',[(-.75,y),(-.08,y)])
        poly('DIM',[(0,6.53),(8,6.53)]);label(3.66,6.63,'8.00 m',.15,'DIM')
        poly('DIM',[(-.54,0),(-.54,6)]);label(-.65,2.72,'6.00 m',.15,'DIM',90)
        label(-.72,7.31,'A-2302    /    '+title,.275);label(8.85,6.28,'M23    /    PROPOSED INSTRUMENT LOCATIONS',.145)
        label(-.72,-1.42,'North up    /    Meters from SW corner    /    Add (147, -46) for hub coordinates    /    Door swings pending',.15)
        label(-.72,-1.77,'ROOF layer hidden. Turn off IO and LEADER for a clean equipment plan. Camera faces the apron only.',.15)
    f=D/('A-'+str(num)+'.dxf')
    ezdxf.zoom.extents(ms);doc.saveas(f)
    check=ezdxf.readfile(f);assert check.units==6 and not check.audit().has_errors
    print(f,len(check.modelspace()))
if __name__=='__main__':
    plan(2301,'ZR7    /    M23 habitation deck')
    plan(2302,'MC    /    M23 Mission Control')
