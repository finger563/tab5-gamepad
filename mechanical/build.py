"""Run in Blender background mode. Millimetres, glass at Z=0."""
import bpy as b, math as m, bmesh
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
def mat(name,h,rough=.42,metal=0):
    a=b.data.materials.new(name); a.use_nodes=True
    c=[(i/255)**2.2 for i in bytes.fromhex(h)]+[1]
    p=a.node_tree.nodes['Principled BSDF'].inputs
    p['Base Color'].default_value=c;p['Roughness'].default_value=rough;p['Metallic'].default_value=metal
    a.diffuse_color=c
    return a
body=mat('Midnight','232938'); face=mat('Slate','424c60'); black=mat('Elastomer','111621')
orange=mat('Tangerine','ff632d'); light=mat('Ivory','f1ecdc'); mint=mat('Ice','7eeed8')
glass=mat('Glass','091022',.19); green=mat('PCB','136763'); metal=mat('Nickel','989ca5',.27,.8)
def active(o):
    b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
def apply(o,mod):
    active(o);b.ops.object.modifier_apply(modifier=mod.name)
def finish(o,n,a,r=0):
    o.name=n;o.data.materials.append(a)
    if r:
        mod=o.modifiers.new('Fillet','BEVEL');mod.width=r;mod.segments=5
        apply(o,mod)
    return o
def box(n,p,d,a=body,r=0):
    b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.dimensions=d
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,n,a,r)
def cyl(n,p,r,h,a=black,f=0,side=False):
    b.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=h,location=p,rotation=(-m.pi/2 if side else 0,0,0))
    o=b.context.object;b.ops.object.transform_apply(location=False,rotation=True,scale=True)
    return finish(o,n,a,f)
def boolean(o,c,op='DIFFERENCE'):
    mod=o.modifiers.new('Tool','BOOLEAN');mod.object=c;mod.operation=op;mod.solver='EXACT'
    apply(o,mod);b.data.objects.remove(c,do_unlink=True)
def label(t,x,y,z,size,a=light):
    b.ops.object.text_add(location=(x,y,z));o=b.context.object;o.name=t
    o.data.body=t;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=size;o.data.extrude=.025;o.data.materials.append(a)
    return o
def export(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    print(o.name,bm.calc_volume(signed=True),[tuple(e.verts[0].co) for e in bm.edges if not e.is_manifold][:8])
    assert len(bm.faces) and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
    bm.free();active(o)
    b.ops.wm.stl_export(filepath=str(root/'mechanical/print'/(o.name+'.stl')),export_selected_objects=True)
def rounded(n,x,y,z,w,h,t,r,a):
    v=[]
    for u,k in [(1,1),(-1,1),(-1,-1),(1,-1)]:
        angle=m.atan2(k,u)-m.pi/4
        for i in range(17):
            q=angle+i*m.pi/32
            v.append((u*(w/2-r)+r*m.cos(q),k*(h/2-r)+r*m.sin(q)))
    N=len(v);mesh=b.data.meshes.new(n)
    mesh.from_pydata([(i,j,l) for l in (-t/2,t/2) for i,j in v],[],[list(reversed(range(N))),list(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
    o=b.data.objects.new(n,mesh);s.collection.objects.link(o);o.location=(x,y,z)
    return finish(o,n,a)
def soften(o,r):
    mod=o.modifiers.new('Edge radius','BEVEL');mod.width=r;mod.segments=6;mod.limit_method='ANGLE'
    apply(o,mod)
# Opposed channels. Bond end flats to grip tubs.
for d,n in [(1,'North'),(-1,'South')]:
    rail=box(n,(0,d*42,-6),(152,8,17),body,.65)
    boolean(rail,box('slot',(0,d*37.4,-6),(155,6,12.8)))
    for k in (-1,1):
        boolean(rail,box('stop',(k*70.25,d*39,-6),(11.5,4,13.4)),'UNION')
        if d==1:
            boolean(rail,box('root',(k*72,40,1.7),(7,9,5),body,.45),'UNION')
            boolean(rail,box('lug',(k*78,39,3.65),(18,10,3.2),body,.7),'UNION')
            boolean(rail,cyl('clear',(k*82,39,4),1.55,10))
    export(rail)
    box('Edge stripe',(0,d*44,2.53),(112,.55,.12),orange,.05)
rounded('Tab5',0,0,-6,128,80,12,4,light)
rounded('Bezel',0,0,.04,126.6,78.6,.12,3.5,black)
rounded('LCD',0,0,.12,110.7,62.3,.09,1,glass)
box('NP-F550 envelope',(0,0,-19.35),(71,39,14.7),black,2)
for i in range(5):box('Battery ribs',(0,-12+i*6,-26.7),(60,1,.5),body,.22)
cyl('Camera',(-60,0,.2),2,.2,face)
# Original controller diagnostic UI
label('T A B   /   0 5',-39,24,.24,3.1)
label('USB   •   HID',37,24,.24,2.9,mint)
for i in range(3):box('Charge',(49+i*1.6,24,.23),(1,2.5,.12),mint)
for x in [-28,28]:
    for r,a,z in [(16,face,.24),(15.65,glass,.32),(12,body,.4),(11.7,glass,.48)]:
        cyl('Axis dial',(x,0,z),r,.06,a)
    for i in range(32):
        q=i*m.pi/16
        o=box('Tick',(x+14.5*m.cos(q),14.5*m.sin(q),.53),(1 if i%4 else 2,.35,.07),mint if i%4==0 else face)
        o.rotation_euler.z=q
    for w,h in [(21,.22),(.22,21)]:box('Grid',(x,0,.54),(w,h,.07),face)
    cyl('Cursor',(x+(-3 if x<0 else 1),2,.64),2.1,.1,orange if x<0 else mint)
    label('L   /   X Y' if x<0 else 'R   /   X Y',x,-21,.34,3)
label('01',0,2,.4,9)
label('PLAYER',0,-4,.4,2.3,orange)
for i in range(16):box('Keys',(-37.5+i*5,-27,.3),(4,1.1,.12),orange if i in (2,8) else face)
for k,n in [(-1,'Left'),(1,'Right')]:
    x=104*k
    tub=rounded(n+' tub',x,-8,-16,56,108,30,10,body)
    def palm(o,r):
        bm=bmesh.new();bm.from_mesh(o.data)
        bmesh.ops.bevel(bm,geom=[e for e in bm.edges if all(v.co.z<0 for v in e.verts)],offset=r,segments=12,affect='EDGES')
        bm.to_mesh(o.data);bm.free()
    palm(tub,8)
    cavity=rounded('hollow',x,-8,-12,50,102,32,7,body)
    palm(cavity,5)
    boolean(tub,cavity)
    lid=rounded(n+' deck',x,-8,.5,56,108,3,10,face);soften(lid,1.1)
    for u in (82,126):
        for y in (-53,39):
            boolean(tub,cyl('boss',(k*u,y,-14.80),3.8,27.38,body),'UNION')
            boolean(tub,cyl('pilot',(k*u,y,-5),1.15,11))
            boolean(lid,cyl('clear',(k*u,y,0),1.5,8))
            a=3.25 if u==82 and y==39 else 0
            cyl('M2.5',(k*u,y,2.6+a),2.25,1.2,black,.4)
            box('Drive',(k*u,y,3.21+a),(2.3,.5,.06),face)
    # Lower interconnect and USB lead exits
    boolean(tub,box('cable',(77*k,-42,-8),(9,6,6)))
    if k<0:
        boolean(tub,box('USB',(-104,44,-21),(15,12,10)))
        # Four insulated landing pads, with 0.4 mm left for adhesive.
        for px in (-115,-93):
            for py in (-14,30):
                boolean(tub,box('island',(px,py,-27.7),(5,5,1.0)),'UNION')
        box('Carrier',(-104,10,-26),(38.1,55.88,1.6),green,.45)
        box('XIAO S3',(-104,27,-22.9),(17.8,21,4.5),metal,.6)
        for a in (-111.62,-96.38):box('PCF8574',(a,1,-22.5),(6.5,20,5),black,.5)
    for j,u in enumerate((94,114)):
        boolean(tub,cyl('shoulder',(k*u,44,-9),3.65,12,side=True))
        cyl('Shoulder bezel',(k*u,46.6,-9),5,1.2,black,.4,True)
        cyl(n+str(j+1),(k*u,48.5,-9),4.2,3.6,orange if j else face,1,True)
    sx,sy=(-108,18) if k<0 else (96,-17)
    boolean(lid,cyl('stick aperture',(sx,sy,0),10.9,9))
    box('Stick module',(sx,sy,-6),(24,24,10),black,2)
    cyl('Socket',(sx,sy,.5),10.55,4,black,.7)
    cyl('Collar',(sx,sy,2.55),9.4,.4,orange,.15)
    cyl('Stem',(sx,sy,5),5,5,black,1)
    cyl('Thumb pad',(sx,sy,8),10.4,4.6,black,1.9)
    cyl('Grip',(sx,sy,10.3),8,.6,body,.27)
    for i in range(36):
        q=i*m.pi/18
        cyl('Knurl',(sx+8.65*m.cos(q),sy+8.65*m.sin(q),10.03),.29,.35,face,.1)
    ax,ay=(-97,-17) if k<0 else (108,18)
    for dx,dy,t in [(0,11,'Y'),(11,0,'B'),(0,-11,'A'),(-11,0,'X'),(0,0,'−' if k<0 else '+')]:
        u,v=(ax+dx,ay+dy) if dx or dy else (k*115,-38)
        boolean(lid,cyl('bore',(u,v,0),3.65,9))
        cyl('Bezel',(u,v,2.55),5.15,1.1,black,.45)
        cyl('Key',(u,v,4),4.45,3.9,orange if t=='A' and k>0 else black,1.1)
        if k<0 and (dx or dy):
            o=label('▲',u,v,6,3.6);o.rotation_euler.z=m.atan2(dy,dx)-m.pi/2
        else:label(t,u,v,6,4.4,black if t=='A' else light)
    for j in range(4):
        box('Inlay',(k*(93+j*3),-43,2.08),(1.35,4,.18),orange if j==0 else body,.08).rotation_euler.z=-.28
    export(tub);export(lid)
# Flexible harness, approximate low-profile overmould
def lead(name,points,r):
    cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for p,co in zip(sp.bezier_points,points):
        p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
    o=b.data.objects.new(name,cu);s.collection.objects.link(o);cu.materials.append(black)
box('USB A elbow',(-69,16,-6),(10,16,9),black,1.8)
box('USB C plug',(-104,44,-21),(11,13,6),black,1.4)
lead('USB data + VBUS',[(-69,16,-8),(-69,16,-20),(-69,31,-34),(-83,50,-34),(-100,57,-21),(-104,50,-21)],1.6)
lead('L to R',[(-80,-42,-8),(-74,-42,-18),(0,-42,-17),(74,-42,-18),(80,-42,-8)],1.8)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(100,-265,470));cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=323;cam.data.clip_end=2500
aim(cam,(0,-4,-6))
s.world=b.data.worlds.new('Studio');s.world.color=(.48,.52,.63)
for p,e,w in [((-180,-150,310),1550000,210),((120,220,160),1150000,155),((0,-50,-280),900000,180)]:
    b.ops.object.light_add(type='AREA',location=p);o=b.context.object;o.data.energy=e;o.data.shape='DISK';o.data.size=w;aim(o,(0,0,0))
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True
s.render.resolution_x=1600;s.render.resolution_y=940
s.render.film_transparent=True;s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath='//../renders/assembled.png'
for name in ['01 Printed parts','02 Tablet and display','03 Left controls','04 Right controls','05 Wiring and carrier','06 Studio']:
    s.collection.children.link(b.data.collections.new(name))
for o in list(s.collection.objects):
    x,y,z=o.location
    if o.type in ('CAMERA','LIGHT'):idx=5
    elif o.name in ['North','South'] or o.name.endswith((' tub',' deck')):idx=0
    elif o.type=='CURVE' or o.name.startswith(('XIAO','PCF8574','Carrier','USB A','USB C')):idx=4
    elif abs(x)<76:idx=1
    else:idx=2 if x<0 else 3
    s.collection.children[idx].objects.link(o)
    s.collection.objects.unlink(o)
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_distance=240
            space.region_3d.view_perspective='CAMERA'
            space.shading.color_type='MATERIAL'
            space.overlay.show_overlays=False
active(cam)
b.ops.wm.save_as_mainfile(filepath=str(root/'mechanical/Tab5.blend'),compress=True)
def render(n):
    s.render.filepath=str(root/'renders'/(n+'.png'));b.ops.render.render(write_still=True)
render('assembled')
cam.location=(0,0,500);aim(cam,(0,0,0));render('front')
cam.location=(-120,-250,-440);aim(cam,(0,0,-14));render('rear')
cam.location=(165,-430,330);aim(cam,(0,0,0));cam.data.ortho_scale=365
for o in s.objects:
    if o.type not in ('MESH','FONT','CURVE'):continue
    if o.name.startswith(('North','Edge stripe')) and o.location.y>0:
        o.location.y+=23
        o.location.z+=26
    if o.type=='CURVE':o.hide_render=True
    if abs(o.location.x)<76:
        if o.name.startswith('USB A'):o.hide_render=True
        continue
    if 'tub' in o.name or 'Shoulder' in o.name or o.name in ('Left1','Left2','Right1','Right2','USB C plug'):o.location.z-=39
    elif o.location.z>=-6:
        o.location.z+=52 if o.name.startswith(('M2.5','Drive')) else 33
render('exploded')
