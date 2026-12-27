"""Render the linked interior mock-up. Run from the repository root.
blender -b -t 7 -P tools/website/interior.py -- H 2304 24
Rooms H,A,B,B-mars,B-off,C,G,D,E,M are visual studies without engineering dimensions.
"""
import bpy as b, os, math, sys, random
from math import radians as R, sin, cos, pi
from mathutils import Vector, Matrix
room, width, samples = sys.argv[sys.argv.index('--')+1:]
kind=room[0]
width=int(width) if room=="B" else min(int(width),2048)
random.seed(2026)
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
sc=scene.collection
scene.render.engine='CYCLES'
scene.cycles.samples=int(samples) if kind=='B' else min(int(samples),10)
scene.cycles.use_denoising=False
scene.cycles.sample_clamp_indirect=2.0
scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=1
scene.render.image_settings.file_format='WEBP'
scene.render.image_settings.quality=90
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.25
scene.world=b.data.worlds.new('Black')
scene.world.color=(.09,.10,.15)
def mat(name,rgb,m=0.0,rough=.4):
    n=b.data.materials.new(name)
    n.diffuse_color=(*rgb,1)
    n.use_nodes=True
    x=n.node_tree.nodes.get('Principled BSDF')
    x.inputs['Base Color'].default_value=(*rgb,1)
    x.inputs['Metallic'].default_value=m
    x.inputs['Roughness'].default_value=rough
    return n
white=mat('Porcelain',(.81,.855,.9),.24,.28)
w2=mat('Satin',(.56,.62,.68),.25)
silver=mat('Aluminium',(.35,.42,.47),.65,.29)
dark=mat('Rib',(.065,.093,.12),.75,.26)
black=mat('Rubber',(.009,.014,.022),.13,.42)
ink=mat('Graphics',(.014,.023,.034),.08)
gold=mat('Purdue',(.99,.384,.005),.22,.27)
amber=mat('Amber',(.81,.29,.004),.15)
pv=mat('Cell',(.005,.023,.053),.51,.39)
light=mat('Coated glass',(.088,.16,.19),.67,.18)
font=b.data.fonts.load(os.environ.get("ASTRO_FONT","/usr/share/fonts/truetype/artifacts/inter/Inter_700Bold.ttf"))
spin=Matrix.Identity(4)
def mount(ob,loc,ma,rot=None,bevel=0,smooth=False):
    ob.data.materials.append(ma)
    ob.matrix_world=spin @ Matrix.Translation(Vector(loc)) @ (rot if rot is not None else Matrix.Identity(4))
    if smooth:
        for p in ob.data.polygons: p.use_smooth=True
    if bevel:
        m=ob.modifiers.new('Edge','BEVEL')
        m.width=bevel;m.segments=3
        ob.modifiers.new('Highlights','WEIGHTED_NORMAL')
    return ob
def box(loc,d,ma,bevel=.02,rot=None):
    # Construct in object space so the bevel stays even on all faces.
    v=[(a*d[0]/2,b1*d[1]/2,c*d[2]/2) for a in [-1,1] for b1 in [-1,1] for c in [-1,1]]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    mesh=b.data.meshes.new("Panel");mesh.from_pydata(v,[],f)
    ob=b.data.objects.new('Panel',mesh);sc.objects.link(ob)
    return mount(ob,loc,ma,rot,bevel)
def X(a):return Matrix.Rotation(R(a),4,'X')
def Y(a):return Matrix.Rotation(R(a),4,'Y')
def Z(a):return Matrix.Rotation(R(a),4,'Z')
def tube(loc,rad,depth,ma,rot=None,bev=.02,verts=64):
    v=[(rad*cos(2*pi*i/verts),rad*sin(2*pi*i/verts),z) for z in (-depth/2,depth/2) for i in range(verts)]
    faces=[(i,(i+1)%verts,(i+1)%verts+verts,i+verts) for i in range(verts)]
    faces+= [tuple(reversed(range(verts))),tuple(range(verts,2*verts))]
    mesh=b.data.meshes.new('Cylinder');mesh.from_pydata(v,[],faces)
    ob=b.data.objects.new('Cylinder',mesh);sc.objects.link(ob)
    for i,p in enumerate(ob.data.polygons): p.use_smooth=i<verts
    return mount(ob,loc,ma,rot,bev)
def rod(a,d,r,ma,verts=10):
    v=Vector(d)-Vector(a)
    return tube((Vector(a)+Vector(d))*.5,r,v.length,ma,v.to_track_quat('Z','Y').to_matrix().to_4x4(),0,verts)
def label(loc,txt,height,ma,rot):
    o=b.data.curves.new('Mark','FONT')
    o.body=txt;o.size=height;o.align_x='CENTER';o.align_y='CENTER'
    o.font=font;o.extrude=.006
    ob=b.data.objects.new('Mark',o);sc.objects.link(ob)
    return mount(ob,loc,ma,rot)
def glow(name,c,intensity):
    n=mat(name,c)
    shader=n.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Emission Color"].default_value=(*c,1)
    shader.inputs["Emission Strength"].default_value=intensity
    return n
lamp=glow("Overhead",(.82,.94,1),4.5)
signal=glow('Signal',(.12,.92,.84),2.3)
orange=glow('Marker',(1,.32,.02),1.5)
steel=mat('Floor',(.14,.18,.21),.19,.38)
seat=mat('Upholstery',(.024,.12,.17),0,.58)
wood=mat('Maple',(.58,.31,.13),.06,.56)
leaves=[mat('Leaf'+str(i),c,0,.55) for i,c in enumerate([(.15,.45,.028),(.036,.20,.019),(.29,.57,.056)])]
def fill(y,z=2.91,power=105,size=2.7,warm=False):
    ld=b.data.lights.new('Panel','AREA')
    ld.energy=power
    ld.color=(1,.84,.67) if warm else (.89,.949,1.)
    ld.shape='DISK'
    ld.size=size
    ob=b.data.objects.new('Panel',ld)
    sc.objects.link(ob);ob.location=(0,y,z)
def plate(x,y,z,w,txt,c=gold):
    box((x,y,z),(w,.05,.31),ink,.03)
    box((x-w/2+.049,y-.029,z),(.052,.014,.235),c,.006)
    label((x+.03,y-.04,z),txt,min(.169,1.22*w/len(txt)),white,X(90))
def door(x,y,code,name):
    for i,(w,d,h,c) in enumerate([(1.68,.13,2.27,dark),(1.52,.07,2.17,w2),(1.4,.08,2.10,black),(1.31,.045,2.04,white)]):
        box((x,y-i*.056,h/2),(w,d,h),c,.065)
    box((x,y-.197,1.59),(1.25,.02,.36),seat,.014)
    label((x,y-.215,1.59),code,.34,white,X(90))
    for k in [-1,1]:
        rod((x+k*.445,y-.237,.76),(x+k*.445,y-.237,1.22),.03,dark)
        for z in [.77,1.21]:box((x+k*.445,y-.203,z),(.094,.084,.047),gold,.01)
    box((x,y-.21,.24),(1.2,.02,.074),silver,.008)
    plate(x,y-.08,2.48,1.78,name)
    box((x+.98,y-.04,1.26),(.19,.12,.30),ink)
    box((x+.98,y-.11,1.32),(.14,.02,.042),signal)
    for j in range(4):box((x+.98,y-.11,1.26-.031*j),(.119,.013,.009),silver,.002)
def display(x,y,z,w=1,txt='ASTRO-USA'):
    box((x,y,z),(w,.074,.60*w),black,.028)
    box((x,y-.041,z),(.957*w,.012,.53*w),pv,.006)
    label((x,y-.055,z+.172*w),txt,.063*w,lamp,X(90))
    for i in range(14):
        h=(.05+.16*abs(sin(i*.29+z*5)))*w
        box((x+(i-6.5)*.056*w,y-.052,z-.162*w+h/2),(.036*w,.009,h),signal if i<11 else orange,.003)
def chair(x,y,sign):
    tube((x,y,.054),.278,.065,dark)
    tube((x,y,.26),.047,.42,silver)
    box((x,y,.49),(.51,.48,.14),seat,.060)
    box((x,y+sign*.22,.79),(.505,.104,.68),seat,.043)
    box((x,y+sign*.226,1.03),(.514,.106,.036),gold,.01)
def locker(x,y,height=2.07,c=white,idx=1):
    box((x,y,height/2),(.965,.50,height),dark)
    for j in range(2):
        a=x-.232+j*.464
        box((a,y-.265,height/2),(.452,.049,height-.089),c,.017)
        box((a,y-.299,height*.75),(.188,.018,.069),ink,.004)
        label((a,y-.315,height*.75),str(idx*2+j).zfill(2),.063,white,X(90))
        box((a+.15,y-.305,height*.52),(.05,.044,.17),dark,.005)
        for n in range(4):box((a,y-.295,.17+n*.034),(.285,.013,.013),steel,.002)
def cam(x,y,z):
    box((x,y,z+.072),(.23,.19,.10),white)
    tube((x,y,z),.079,.09,black)
    tube((x,y,z-.026),.081,.009,signal)
def hub():
    global spin
    tube((0,0,-.068),3.38,.124,steel,verts=80)
    tube((0,0,3.16),3.39,.19,white)
    for r,z,c,d in [(2.56,.002,dark,.007),(2.52,.006,gold,.01),(2.46,.012,steel,.01),(1.39,.019,dark,.01),(1.33,.025,white,.01),(1.31,.03,ink,.01),(2.72,3.03,dark,.08),(2.56,2.982,lamp,.065),(2.41,2.934,w2,.065),(1.59,2.88,dark,.09),(1.48,2.831,white,.036)]:
        tube((0,0,z),r,d,c,bev=.002,verts=80)
    label((0,0,.04),'ASTRO-USA',.405,white,Z(0))
    for i,(code,txt) in enumerate(zip('BDCEA',['COMMONS','UTILITIES','RESEARCH','ENTRY','CREW'])):
        spin=Z(-72*i)
        box((0,3.,1.55),(4.36,.22,3.25),w2,.04)
        door(0,2.853,code,txt)
        for s in [-1,1]:
            u=s*1.57
            box((u,2.829,1.5),(.82,.17,2.94),white,.04)
            box((u,2.71,.29),(.815,.14,.42),dark)
            box((s*1.123,2.776,1.48),(.038,.04,2.62),lamp)
            for j in range(6):box((u,2.731,.74+j*.043),(.46,.026,.021),steel,.005)
        display(-1.55,2.69,1.63,.72,'ZONE  '+code)
        box((1.55,2.7,1.55),(.62,.085,.86),gold)
        label((1.55,2.61,1.55),code,.66,ink,X(90))
        box((0,2.36,.024),(.58,.214,.025),gold,.01)
        if i==2:cam(.84,2.59,2.70)
    spin=Z(0)
    fill(0,2.75,280,3.8)
def wing():
    global spin
    for j in range(8):
        y=j-3.5
        box((0,y,-.055),(3.82,.99,.104),steel,.02)
        for s in [-1,1]:
            box((s*.859,y,.002),(.043,.96,.009),gold,.002)
            box((s*.945,y,.001),(.068,.96,.008),dark,.002)
    for i in range(-11,12):
        a=i*11.25
        spin=Matrix.Translation(Vector((0,0,1.2)))@Y(a)
        for y in [-3,-1,1,3]:box((0,y,2.02),(.392,1.99,.113),white if i%5 else w2,.014)
        for y in [-3.9,-2,0,2,3.9]:box((0,y,1.94),(.409,.088,.126),silver,.009)
        if abs(i)==2:box((0,0,1.868),(.125,7.79,.05),lamp,.015)
        if abs(i)==4:box((0,0,1.86),(.105,7.70,.069),gold,.016)
    for s in [1,-1]:
        spin=Z(90-90*s)
        tube((0,4.05,1.2),2.02,.14,w2,X(90))
        if s==-1:door(0,3.94,'C' if kind=='G' else 'H','LAB' if kind=='G' else 'HUB')
    spin=Z(0)
    for y in [-2.65,0,2.65]:fill(y,2.94,123,2.7,kind in 'BA')
    if kind!='A':cam(-.98,-3.53,2.61)
def vista():
    # Recessed virtual windows. All offsets are inboard of the opaque cylinder end.
    from mathutils import noise
    from math import atan2, exp, sqrt
    mars=room=='B-mars'
    face=3.58;z0=1.62
    # One continuous synthetic horizon sampled at two separate screen positions.
    if room!='B-off':
        def rough(x,y,seed):
            return noise.fractal(Vector((x,y,seed)),.92,2.17,5,noise_basis='PERLIN_ORIGINAL')
        def terrain(x,y):
            h=rough(x*3.1,y*3.1,20.83)*.040+rough(10*x,10*y,3.1)*.009
            for a,d,r in [(-.55,.30,.14),(.77,.24,.22),(.28,.37,.08),(-.96,.41,.07)]:
                u=sqrt((x-a)**2+(y-d)**2)/r
                h+=r*(.11*exp(-((u-1)*7)**2)-.22*max(0,1-u*u))
            return h
        skyhot=(1.13,.49,.20) if mars else (.001,.002,.004)
        def color(x,z):
            ridge=.041+.083*rough(x*1.75,1.928,1.34)
            front=-.012+.046*rough(x*3.7,3.93,1.34)
            if z>ridge and z>front:
                u=x-.62;v=z-.122;r=sqrt(u*u+v*v)
                if mars:
                    return tuple(ch*(1.16-z*1.95)+1.7*exp(-r*25)+(1.7 if r<.016 else 0) for ch in skyhot)
                if r<.046:
                    q=sqrt(max(0,1-(r/.046)**2))
                    l=max(0,.8*q-.53*u/.046+.33*v/.046)
                    cloud=min(.93,max(0,.04+rough(u*91,v*174,2.83)*.94))
                    return tuple((ch*(1-cloud)+cloud)*l*1.4+(.12 if q<.19 else .004) for ch in (.013,.21,.59))
                return skyhot
            if z>front:
                s=.34+.13*rough(x*32,z*24,19.5)
                return tuple(s*ch for ch in ((1.46,.60,.26) if mars else (.69,.71,.78)))
            y=(-z+.1)*1.16
            h=terrain(x,y)
            u=(h-terrain(x-.003,y))/.003;v=(h-terrain(x,y-.003))/.003
            l=(.36+.76*u-.39*v)/sqrt(1+u*u+v*v)
            l=max(.04,l)*(.90+.25*rough(x*88,y*88,1.92))+.055
            return tuple(l*ch for ch in ((1.32,.399,.127) if mars else (.99,.95,.91)))
        w,h=900,208
        raster=b.data.images.new("Simulated exterior",width=w,height=h,float_buffer=True)
        rgb=[]
        for iy in range(h):
            for ix in range(w):rgb.extend((*color((ix/w-.5)*2.34,(iy/h-.5)*.54),1))
        raster.pixels[:]=rgb
        raster.update()
        sky=b.data.materials.new('Shared viewport image')
        sky.use_nodes=True
        nodes=sky.node_tree.nodes;links=sky.node_tree.links
        photo=nodes.new("ShaderNodeTexImage");photo.image=raster
        emission=nodes.new("ShaderNodeEmission");emission.inputs["Strength"].default_value=1.46
        links.new(photo.outputs["Color"],emission.inputs["Color"])
        links.new(emission.outputs[0],nodes.get("Material Output").inputs[0])
    # A lined service cavity, two removable trim rings and a common sill.
    box((0,3.68,.656),(3.16,.20,1.32),white,.025)
    box((0,3.69,2.136),(3.079,.21,.412),white,.019)
    box((0,3.71,2.5),(2.49,.22,.32),w2,.037)
    box((0,3.68,z0),(.22,.21,.718),white,.025)
    for side in [-1,1]:
        box((1.415*side,3.68,z0),(.44,.207,.808),white,.026)
        for k in range(9):box(((.368+k*.086)*side,3.573,2.074),(.055,.019,.024),steel,.005)
        for z in [.34,.698,1.056]:
            box((side*.667,3.566,z),(1.286,.11,.342),w2,.02)
            box((side*.667,3.493,z+.061),(.224,.029,.044),dark,.009)
        x=side*.626
        box((x,3.804,z0),(1.116,.114,.722),black,.025)
        if room!='B-off':
            m=b.data.meshes.new("Screen")
            pts=[(x+a,3.740,z0+d) for a,d in [(-.48,-.27),(.48,-.27),(.48,.27),(-.48,.27)]]
            m.from_pydata(pts,[],[(0,1,2,3)])
            uv=m.uv_layers.new()
            for i,(u,v,w) in enumerate(pts):uv.data[i].uv=(.5+u/2.34,.5+(w-z0)/.54)
            ob=b.data.objects.new('Inboard display',m);sc.objects.link(ob);m.materials.append(sky)
        def ring(w,h,r,y):
            pts=[]
            for sx,sz,t in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
                for n in range(12):
                    a=R(t+n*90/11)
                    pts.append((x+sx*(w/2-r)+r*cos(a),y,z0+sz*(h/2-r)+r*sin(a)))
            return pts
        rings=[(1.195,.795,.084,3.607),(1.148,.749,.11,3.527),(1.055,.66,.14,3.51),(.993,.596,.137,3.514),(.956,.559,.134,3.499),(.86,.472,.12,3.518),(.814,.426,.105,3.526),(.790,.401,.10,3.541),(.913,.503,.104,3.735)]
        for j,matr in enumerate([w2,white,silver,dark,white,w2,ink,dark]):
            pts=ring(*rings[j])+ring(*rings[j+1])
            faces=[(n,(n+1)%48,(n+1)%48+48,n+48) for n in range(48)]
            m=b.data.meshes.new("Recess bezel")
            m.from_pydata(pts,[],faces);ob=b.data.objects.new('Trim ring',m);sc.objects.link(ob);m.materials.append(matr)
        for u in [-1,1]:
            for v in [-1,1]:tube((x+u*.495,3.509,z0+v*.292),.017,.02,steel,X(90),.002,8)
    box((0,3.474,1.226),(2.65,.31,.077),wood,.023)
    box((0,3.562,2.298),(2.17,.08,.046),dark,.009)
    box((0,3.508,2.298),(2.063,.019,.012),lamp,.004)
    box((0,3.523,z0),(.122,.054,.209),dark,.013)
    label((0,3.489,z0+.035),'SIM',.052,lamp,X(90))
    box((0,3.481,z0-.038),(.071,.012,.025),orange if room=='B-off' else signal,.003)
def furnish():
    global spin
    if kind=='B':
        vista()
        box((0,1.26,.82),(1.052,2.62,.096),wood,.046)
        for y in [.4,2.12]:
            box((0,y,.39),(.7,.16,.78),white)
            box((0,y,.05),(.88,.32,.09),dark)
        for i in range(3):
            for s in [-1,1]:
                spin=Matrix.Translation((s*.743,.39+.84*i,0))@Z(-90*s)
                chair(0,0,1)
                box((0,-.426,.879),(.30,.214,.021),seat,.01)
                tube((.234,-.39,.929),.053,.112,white)
        spin=Z(0)
    if kind in 'CG':door(0,3.94,'G' if kind=='C' else '+','CROPS' if kind=='C' else 'SERVICE')
    if kind=='A':plate(0,3.89,1.68,1.68,'QUIET   /   A')
    if kind=='D':
        plate(0,3.864,2.42,1.816,'AIR  +  WATER')
        for i,c in enumerate([gold,seat,white,silver]):
            x=(i-1.5)*.62
            tube((x,3.372,1.076),.289,2.,c,bev=.075)
            tube((x,3.37,2.144),.08,.14,silver)
            for z in [.32,1.74]:tube((x,3.372,z),.296,.084,dark)
            tube((x,3.035,1.334),.115,.134,dark,X(90))
            tube((x,2.957,1.334),.099,.026,white,X(90))
            rod((x,2.935,1.334),(x+.061,2.935,1.364),.009,black)
    if kind=='E':door(0,3.899,'E','MOCK  HATCH')
    for s in [-1,1]:
        spin=Z(-90*s)
        if kind=='A':
            for j in range(-1,2):
                box((2.4*j,1.63,1.39),(2.395,.24,2.70),w2)
                door(j*2.4,1.486,str(2+j+(3 if s==1 else 0)).zfill(2),'CABIN')
        if kind=='B':
            for j in range(3):
                locker(2*s+j-1,1.439,1.,white,j)
            box((2*s,1.404,1.05),(3.08,.634,.076),wood)
            if s==-1:
                display(-2,1.54,1.68,1.46,'CREW  /  LOCAL')
                box((-2,1.29,1.112),(.57,.22,.039),black)
            else:
                for x in [1.25,2.42]:locker(x,1.416,.94,white)
                plate(2.,1.655,1.969,1.20,'GALLEY')
                for xx in [1.38,1.70,2.36,2.68]:
                    tube((xx,1.47,1.28),.107,.38,silver)
                    tube((xx,1.47,1.47),.112,.037,ink)
        if kind in 'CD':
            for j in range(-3,4):
                locker(j,1.444,1.0 if kind=='C' else 2.16,w2 if j%3==0 else white,4+j)
                if kind=='D':
                    for i in range(3):
                        box((j,1.13,1.32+.144*i),(.88,.06,.124),ink)
                        for k in range(6):box((j-.35+k*.059,1.09,1.32+.144*i),(.029,.02,.028),signal if i else orange)
                    tube((j,1.395,2.24),.04,.982,gold,Y(90))
                elif j%2==0:
                    display(j,1.492,1.62,.91,'LAB   /   '+str(j+5).zfill(2))
                    box((j,1.198,1.079),(.495,.2,.031),dark)
                    box((j,1.538,1.293),(.084,.08,.48),silver)
                else:
                    for k in range(4):
                        x=j-.3+.21*k
                        tube((x,1.442,1.198),.083,.284,white)
                        tube((x,1.446,1.354),.059,.043,seat)
            if kind=='C':box((0,1.377,1.026),(7.16,.85,.067),white)
        if kind=='E':
            for i in range(7):
                if s==1 or i%2==0:locker(i-3,1.469,2.19,gold if i in [1,4] else white,i)
                else:
                    for j in range(4):
                        x=i-3
                        box((x,1.46,.27+j*.491),(.91,.53,.456),seat,.072)
                        box((x,1.185,.27+j*.491),(.30,.043,.101),white)
                        for a in [-.315,.315]:box((x+a,1.455,.27+j*.491),(.048,.595,.462),dark)
        if kind=='G':
            for i in range(5):box((i*1.67-3.34,1.057,1.227),(.056,.07,2.394),silver)
            for z in [.39,1.015,1.64]:
                box((0,1.396,z),(6.75,.75,.17),white,.041)
                box((0,1.043,z),(6.611,.074,.072),seat)
                box((0,1.394,z+.553),(6.739,.523,.067),lamp)
                for i in range(24):
                    x=(i-11.5)*.276
                    tube((x,1.241,z+.092),.093,.043,dark,verts=12)
                    for j in range(7):
                        rot=Z(360*j/7+i*32)@Y(20+j*7)
                        sprig=tube((x,1.24,z+.225),.039,.266,random.choice(leaves),rot,.026,9)
                        sprig.scale.x=.45;sprig.scale.y=1.767
    spin=Z(0)
def ground():
    box((0,0,-.09),(8,8,.16),steel)
    box((0,0,3.21),(8,8,.19),white)
    global spin
    for i in range(4):
        spin=Z(90*i)
        for j in range(8):box((j-3.5,4.,1.59),(.989,.22,3.25),dark if i%2==0 else w2)
        box((0,3.81,2.888),(7.72,.07,.063),gold)
        box((0,2.,3.06),(4.,.18,.067),lamp)
        if not i:
            plate(0,3.778,2.605,3.09,'MISSION CONTROL')
            for j,name in enumerate(['HUB','COMMONS','LAB','CROPS','UTILITIES','ENTRY']):
                display((j%3-1)*1.59,3.733,1.957-.994*(j//3),1.49,name)
            for s in [-1,1]:
                x=s*1.22
                box((x,.84,.78),(2.4,.933,.088),wood)
                for t in [-1,1]:
                    box((x+t*.992,.84,.38),(.1,.821,.765),ink)
                    display(x+t*.465,1.045,1.20,.91,'WATCH '+str((s+3)//2))
                    box((x+t*.465,1.077,.956),(.072,.044,.34),silver)
                    box((x+t*.465,.63,.851),(.53,.177,.06),black)
                chair(x,0,-1)
        elif i==2:
            door(0,3.724,'M','GROUND')
        else:
            for j in range(-2,3):locker(j,3.433,1.017,white,j+3)
    spin=Z(0)
    for y in [-2,1.96]:fill(y,2.92,314,4.4)
if kind=='H':hub()
elif kind=='M':ground()
else:wing();furnish()
camera=b.data.cameras.new('Eye')
ob=b.data.objects.new('Viewer',camera)
sc.objects.link(ob);scene.camera=ob
def render(tag,w,h):
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.render.filepath=os.path.abspath('views/interior/'+tag+'.webp')
    b.ops.render.render(write_still=True)
camera.type='PANO'
camera.panorama_type='EQUIRECTANGULAR'
ob.location=(0,{'H':0,'B':-.83,'M':-2.37}.get(kind,-1.37),1.58)
ob.rotation_euler=(pi/2,0,0)
if os.environ.get('PORT_PREVIEW')!='1':render(room,width,width//2)
if kind in 'HBCGDE' and os.environ.get('PORT_PREVIEW')!='1':
    camera.type='PERSP';camera.lens=16.9
    ob.location=(.684,2.276,2.512) if kind=='H' else (-.84,-3.335,2.51)
    ob.rotation_euler=(Vector((0,-2 if kind=='H' else .285,1.035))-ob.location).to_track_quat('-Z','Y').to_euler()
    render('cam-'+room,1024,576)
if kind=='B':
    camera.type="PERSP";camera.lens=32.1
    ob.location=(.26,.733,1.561)
    ob.rotation_euler=(Vector((0,3.58,1.574))-ob.location).to_track_quat('-Z','Y').to_euler()
    render('window-'+room,1200,660)
