"""Build the website's orbit-view illustration in Blender 4.3.
Decorative surface features and proportions only. No engineering dimensions.
blender -b -t 6 --python orbit.py -- output_folder start_frame end_frame_exclusive width samples
"""
import bpy as b, os, math, sys, json
from math import radians as R, sin, cos, pi
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
def args():
    a=sys.argv[sys.argv.index('--')+1:]
    return os.path.abspath(a[0]),*map(int,a[1:])
out,start,end,width,samples=args()
os.makedirs(out,exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
sc=scene.collection
scene.render.engine='CYCLES'
scene.cycles.samples=samples
scene.cycles.use_denoising=False
scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=1
scene.cycles.glossy_bounces=2
scene.render.use_persistent_data=True
scene.render.image_settings.file_format='WEBP'
scene.render.image_settings.quality=88
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_x=width
scene.render.resolution_y=round(width*.72)
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=.06
scene.world=b.data.worlds.new('Sky')
scene.world.use_nodes=True
back=scene.world.node_tree.nodes.get('Background')
back.inputs[0].default_value=(.78,.86,1,1)
back.inputs[1].default_value=.58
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
# Vertical cylindrical hub. This visual study assigns no dimensions to the hardware.
for h,r,d,c in [
    (.18,3.20,.29,dark),(.47,3.01,.53,silver),(.79,3.23,.21,black),
    (3.63,3.39,5.60,white),(1.02,3.44,.15,silver),(1.20,3.44,.17,dark),
    (4.53,3.43,.135,silver),(4.69,3.44,.16,dark),(4.82,3.45,.07,black),
    (5.62,3.405,.04,silver),(5.91,3.42,.235,gold),(6.15,3.44,.20,dark),
    (6.31,3.49,.11,silver),(6.47,3.43,.22,white),(6.61,3.32,.077,dark),
    (6.67,3.20,.093,w2),(6.73,3.09,.083,white),
    (6.79,2.47,.075,silver),(6.86,2.38,.09,white),
    (6.95,1.76,.13,dark),(7.04,1.53,.08,gold),(7.11,1.43,.087,white),
    (7.15,1.03,.071,silver),(7.22,.91,.071,w2)]:
    tube((0,0,h),r,d,c,verts=112)
for a in range(0,360,15):
    spin=Z(a+7)
    box((3.389,0,5.43),(.018,.033,1.05),silver,.004)
    box((3.395,0,3),(.025,.035,3.1),silver,.006)
    box((2.82,0,6.79),(.47,.036,.028),silver,.007)
    box((1.57,0,7.056),(.20,.126,.14),dark)
    if a%30==0:
        box((3.445,0,6.30),(.16,.14,.31),w2)
        box((3.22,0,6.67),(.21,.14,.13),silver)
    if a in (0,15,150,165,195,210,255,270,285,300,315,330,345):
        for i in [-.26,-.13,0,.13,.26]:
            box((3.39,i,5.22),(.048,.07,.33),dark,.009)
spin=Z(0)
# Rear communications mount.
for x,y,h in [(-.85,.94,1.3),(-1.22,.12,.68)]:
    tube((x,y,7.26),.108,.45,dark)
    tube((x,y,7.41+h/2),.039,h,ink)
    tube((x,y,7.43+h),.047,.12,gold)
# Each callout is tied to the corresponding mesh in every view.
anchors={}
def wing(a,code,length,name):
    global spin
    spin=Z(a)
    z=2.86; x0=4.42; end=x0+length
    def ring(x,r,d,ma,bev=.023):
        tube((x,0,z),r,d,ma,Y(90),bev,96)
    ring(3.8,1.49,2.42,dark)
    for i in range(6): ring(3.19+.186*i,1.57,.1,black if i%2 else silver)
    ring(x0-.22,1.86,.38,silver)
    ring(x0-.12,1.95,.19,black)
    ring(x0+length*.5,1.975,length,white,.135)
    for x,r,d,c in [(x0+.15,2,.19,dark),(x0+.46,1.99,.41,gold),(x0+.68,1.987,.05,dark),(end-.66,1.985,.08,gold),(end-.43,1.993,.28,gold),(end-.155,2.016,.207,dark),(end+.024,1.959,.16,w2),(end+.138,1.803,.14,silver),(end+.221,1.72,.10,white)]:
        ring(x,r,d,c)
    for p in range(1,4):
        ring(x0+length*p/4,1.982,.027,silver,.004)
    for dx in [1.06,length-1.12]:
        x=x0+dx
        ring(x,2.003,.126,silver,.018)
        ring(x-.01,2.016,.048,white,.006)
        box((x,0,.63),(.43,3.28,.37),dark,.06)
        for sign in [-1,1]:
            box((x,sign*1.39,.41),(.36,.4,.74),silver)
            box((x,sign*1.39,.105),(.76,.85,.21),dark)
            rod((x,sign*1.25,.72),(x,sign*1.84,2.04),.118,dark)
            box((x,sign*1.66,1.77),(.36,.27,.52),silver,.04,X(20*sign))
    for s in [-1,1]:
        for y,h,r,c in [(1.74,1.91,.08,dark),(1.82,2.07,.048,silver),(1.78,3.73,.048,silver)]:
            rod((x0+.82,y*s,h),(end-.8,y*s,h),r,c)
        for j in range(4):
            box((x0+.97+(length-1.9)*j/3,1.805*s,1.915),(.085,.155,.35),dark)
        side=X(90) if s<0 else Z(180) @ X(90)
        label((x0+length*.5,s*1.99,3.19),name,.438 if length>5.0 else .35,ink,side)
        box((x0+length*.5,1.982*s,2.86),(min(2.72,length*.51),.035,.062),gold,.006)
        for j in range(3):
            box((x0+.91+j*.125,1.96*s,2.5),(.065,.046,.19),black,.01)
    # Rail on roof, access pads, identification panel.
    for s in [-1,1]:
        box((x0+length*.5,.815*s,4.713),(length-.76,.12,.11),silver)
    for q in [.22,.76]:
        x=x0+q*length
        box((x,0,4.86),(.88,1.13,.14),dark,.045)
        box((x,0,4.94),(.79,1.03,.085),w2,.04)
        for n in range(6):
            box((x-.29+n*.117,0,4.991),(.056,.74,.026),ink,.008)
    if code in "DC":
        x=x0+length/2
        box((x,0,5.065),(length*.52+0.12,2.55,.12),dark,.04)
        for i in range(2):
            for j in range(3):
                box((x+(j-1)*(length*.52/3),-.61+i*1.22,5.14),(length*.52/3-.043,1.17,.06),pv,.007)
                for p in range(3):
                    box((x+(j-1)*(length*.52/3)+(.26*(p-1)), -.61+i*1.22,5.176),(.008,1.12,.008),silver,0)
    else:
        box((x0+length*.5,0,4.88),(length*.32,1.28,.11),w2)
        box((x0+length*.5,0,4.94),(length*.30,1.19,.072),white)
    if code=='E':
        # A simulated entry, no pressure or life-safety claims.
        for x,r,d,m in [(end+.3,1.51,.21,dark),(end+.45,1.39,.12,silver),(end+.55,1.28,.24,black),(end+.71,1.23,.16,gold),(end+.82,1.12,.11,dark),(end+.89,1.02,.08,w2)]:
            ring(x,r,d,m)
        box((end+.941,0,2.82),(.06,1.48,1.59),white,.025)
        # Solid opaque hatch with a mechanical clamp and zone marking. No glazing.
        label((end+.987,0,3.23),'E',.65,ink,Z(90)@X(90))
        box((end+.985,0,2.97),(.04,1.04,.073),gold,.009)
        for hinge in [-.68,.68]:
            box((end+.998,hinge,2.78),(.095,.112,.53),silver,.02)
            for dz in [-.19,.19]:
                tube((end+1.063,hinge,2.78+dz),.038,.07,dark,Y(90),.008,8)
        box((end+.995,0,2.52),(.072,.065,.66),black,.01)
        box((end+1.018,.17,2.66),(.09,.38,.047),dark)
        box((end+1.39,0,1.746),(.97,2.22,.185),dark)
        for j in range(8):
            x=end+2.01+j*.32
            h=1.58-j*.206
            box((x,0,h),(.36,2.14,.134),dark)
            box((x+.147,0,h+.064),(.053,2.12,.026),w2,.004)
        for s in [-1,1]:
            y=s*1.032
            rod((end+1,y,2.82),(end+1.85,y,2.82),.053,gold)
            for j in [0,1,2]:
                x=end+1.85+j*1.24; h=2.82-.80*j
                rod((x,y,h-1.15),(x,y,h),.05,gold)
            rod((end+1.85,y,2.82),(end+4.33,y,1.22),.05,gold)
            rod((end+1.85,y,1.58),(end+4.33,y,.04),.1,silver)
            rod((end+1.12,y,.07),(end+1.12,y,2.82),.063,dark)
    else:
        ring(end+.29,1.295,.059,dark)
        ring(end+.345,1.204,.062,w2)
        ring(end+.38,1.04,.043,white)
        label((end+.412,0,z+.1),code,1.12,ink,Z(90)@X(90))
        box((end+.422,0,z-.46),(.046,.78,.08),gold,.012)
        for i in range(12):
            t=pi*i/6
            tube((end+.317,1.53*cos(t),z+1.53*sin(t)),.05,.132,dark,Y(90),.01,8)
    anchors[code]=spin@Vector((x0+length*.61,0,5.18 if code in 'CD' else 4.99))
for arg in [(-151,'A',7.36,'ASTRO-USA'),(137,'B',6.98,'COMMONS'),(-7,'C',7.64,'RESEARCH'),(65,'D',6.24,'UTILITIES'),(-79,'E',3.86,'ENTRY')]:
    wing(*arg)
spin=Z(0)
b.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.018))
floor=b.context.object
floor.data.materials.append(white)
floor.visible_camera=False
def illuminant(name,loc,power,size,color):
    light=b.data.lights.new(name,'AREA')
    light.energy=power;light.shape='DISK';light.size=size;light.color=color
    ob=b.data.objects.new(name,light);sc.objects.link(ob);ob.location=loc
    ob.rotation_euler=(Vector((0,0,1))-ob.location).to_track_quat('-Z','Y').to_euler()
illuminant('Key',(-9,-12,24),6900,11,(1,.953,.90))
illuminant('Rim',(8,9,16),4600,10,(.89,.95,1))
illuminant('Fill',(9,-16,8),1600,12,(1,1,1))
cam=b.data.cameras.new("Orbit")
cam.type='ORTHO';cam.ortho_scale=29.5
ob=b.data.objects.new('Camera',cam)
sc.objects.link(ob);scene.camera=ob
target=Vector((0,0,2.42))
frames={}
for frame in range(36):
    a=R(frame*10)
    el=R(32)
    ob.location=target+Vector((sin(a)*cos(el),-cos(a)*cos(el),sin(el)))*45
    ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
    b.context.view_layer.update()
    frames[frame]={}
    for code,pt in anchors.items():
        pixel=world_to_camera_view(scene,ob,pt)
        frames[frame][code]=[round(pixel.x*100,3),round((1-pixel.y)*100,3)]
    if start<=frame<end:
        scene.render.filepath=os.path.join(out,f'view-{frame}.webp')
        b.ops.render.render(write_still=True)
with open(os.path.join(out,'anchor-data.json'),'w') as f:json.dump(frames,f)
