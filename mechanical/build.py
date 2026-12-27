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
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00015)
    bm.to_mesh(o.data);o.data.update()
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
    rail=box(n,(-7,d*42,-6),(166,8,17),body,.65)
    boolean(rail,box('slot',(-7,d*37.4,-6),(170,6,12.8)))
    for k in (-1,1):
        shift=-14 if k<0 else 0
        boolean(rail,box('stop',(k*70.25+shift/2,d*39,-6),(11.5-shift,4,13.4)),'UNION')
        if d==1:
            boolean(rail,box('root',(k*72+shift,40,1.7),(7,9,5),body,.45),'UNION')
            boolean(rail,box('lug',(k*78+shift,39,3.65),(18,10,3.2),body,.7),'UNION')
            boolean(rail,cyl('clear',(k*82+shift,39,4),1.55,10))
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
    shift=-14 if k<0 else 0
    x=104*k+shift
    tub=rounded(n+' tub',x,-8,-16,56,108,30,10,body)
    def palm(o,r):
        # Loft tangent rings explicitly. Keep equal 3 mm offsets through the bend.
        ring=[v.co.copy() for v in o.data.vertices if v.co.z<0]
        count=len(ring)
        points=[]
        faces=[tuple(reversed(range(count)))]
        for layer in range(14):
            angle=min(12,layer)*m.pi/24
            inset=r*(1-m.sin(angle))
            for j,v in enumerate(ring):
                q=(j//17)*m.pi/2+(j%17)*m.pi/32
                z=-v.z if layer==13 else v.z+r*(1-m.cos(angle))
                points.append((v.x-inset*m.cos(q),v.y-inset*m.sin(q),z))
                if layer:
                    lo=(layer-1)*count
                    a,b=lo+j,lo+(j+1)%count
                    faces.append((a,b,b+count,a+count))
        faces.append(tuple(range(13*count,14*count)))
        o.data.clear_geometry()
        o.data.from_pydata(points,[],faces)
        o.data.update()
    palm(tub,8)
    cavity=rounded('hollow',x,-8,-12,50,102,32,7,body)
    palm(cavity,5)
    boolean(tub,cavity)
    lid=rounded(n+' deck',x,-8,.5,56,108,3,10,face);soften(lid,1.1)
    for u in (82,126):
        for y in (-53,39):
            boolean(tub,cyl('boss',(k*u+shift,y,-14.80),3.8,27.38,body),'UNION')
            boolean(tub,cyl('pilot',(k*u+shift,y,-5),1.06,11))
            boolean(lid,cyl('clear',(k*u+shift,y,0),1.5,8))
            a=3.25 if u==82 and y==39 else 0
            cyl('M2.5',(k*u+shift,y,3.25+a),2.25,2.5,black,.4)
            box('Drive',(k*u+shift,y,4.51+a),(2.3,.5,.06),face)
    # Lower interconnect and USB lead exits
    boolean(tub,box('cable',(77*k+shift,-44,-13),(9,7,6)))
    if k<0:
        boolean(tub,box('USB',(-118,44,-21.5),(19,12,9)))
        # Four insulated landing pads, with 0.4 mm left for adhesive.
        for px in (-129,-107):
            for py in (-16,28):
                boolean(tub,box('island',(px,py,-27.7),(5,5,1.0)),'UNION')
        box('Carrier',(-118,8,-26),(38.1,55.88,1.6),green,.45)
        box('XIAO S3',(-118,25,-22.9),(17.8,21,4.5),metal,.6)
        for a in (-125.62,-110.38):box('PCF8574',(a,-1,-22.5),(6.5,20,5),black,.5)
    # Universal 42 x 74 board. Rotate the entire right assembly a half turn.
    rot=-k
    pcb=box(n+' Grip PCB',(x,-5,-7.9),(42,74,1.2),green)
    mounts=[(u,v) for u in (-17,17) for v in (-33,33)]+[(-13,4),(14,4)]
    for mx,my in mounts:
        u,v=x+rot*mx,-5+rot*my
        boolean(lid,cyl('standoff',(u,v,-4),3.05,6.6,face),'UNION')
        boolean(lid,cyl('thread',(u,v,-4.7),1.06,7))
        boolean(pcb,cyl('mount',(u,v,-8),1.45,4))
        cyl('Grip screw',(u,v,-9.75),2.25,2.5,metal,.3)
    # Inward-facing bosses carry the separate 35 x 12 shoulder switch board.
    shoulder=box(n+' Shoulder PCB',(x,35.9,-9.5),(35,1.6,12),green)
    for u in (x-15.5,x+15.5):
        boolean(tub,cyl('standoff',(u,40,-9.5),2.95,6.6,body,side=True),'UNION')
        boolean(tub,cyl('thread',(u,39,-9.5),1.06,7,side=True))
        boolean(shoulder,cyl('mount',(u,36,-9.5),1.45,5,side=True))
        cyl('Shoulder screw',(u,33.85,-9.5),2.25,2.5,metal,.25,True)
    for j,u in enumerate((x-k*7,x+k*7)):
        boolean(tub,cyl('shoulder',(u,44,-9.5),4.45,12,side=True))
        box('Shoulder B3F',(u,38.45,-9.5),(6,3.5,6),black,.3)
        cyl('Shoulder actuator',(u,40.6,-9.5),1.75,.8,metal,side=True)
        cap=cyl('Shoulder cap',(u,45.7,-9.5),4.15,6.6,orange if j else face,.55,True)
        boolean(cap,cyl('retainer',(u,42.1,-9.5),5.1,1.8,body,side=True),'UNION')
    sx,sy=x-3*rot,-5+19*rot
    boolean(lid,cyl('stick aperture',(sx,sy,0),9.6,9))
    for ox,oy in [(-9.15,-7.1),(7.05,10.95)]:
        # Board clearances at the two JP19 mounting ears.
        hx,hy=sx+ox*rot,sy+oy*rot
        boolean(pcb,cyl('JP19 clearance',(hx,hy,-8),.625,4))
        cyl('JP19 ear',(hx,hy,-4.8),1.95,5,metal)
    box('JP19 5628',(sx+.8*rot,sy,-4.7),(17,19,5.2),metal,.65)
    box('JP19 pins',(sx+11.1*rot,sy+3.7*rot,-5.4),(4,13,3.8),black,.25)
    cyl('Socket',(sx,sy,-1.6),7.8,1.5,black,.5)
    cyl('Stem',(sx,sy,1.6),3,5,black,.8)
    cyl('Thumb pad',(sx,sy,4.5),7.5,3.35,black,1.4)
    cyl('Grip',(sx,sy,6.13),6,.5,body,.24)
    for i in range(32):
        q=i*m.pi/16
        cyl('Knurl',(sx+6.38*m.cos(q),sy+6.38*m.sin(q),5.98),.2,.25,face,.08)
    ax,ay=x+5*rot,-5-17*rot
    for dx,dy,t in [(0,11,'Y'),(11,0,'B'),(0,-11,'A'),(-11,0,'X'),(0,0,'−' if k<0 else '+')]:
        u,v=(ax+dx,ay+dy) if dx or dy else (x-14*rot,-5-25*rot)
        boolean(lid,cyl('bore',(u,v,0),4.45,9))
        box('B3F-1000',(u,v,-5.55),(6,6,3.5),black,.3)
        cyl('Actuator',(u,v,-3.4),1.75,.8,metal)
        cap=cyl('Key',(u,v,1.7),4.15,6.6,orange if t=='A' and k>0 else black,.55)
        boolean(cap,cyl('retainer',(u,v,-1.9),5.1,1.8,body),'UNION')
        if dx==0 and dy==11 and k<0:
            cap.name='Plunger'
            export(cap)
        if k<0 and (dx or dy):
            o=label('▲',u,v,5.03,3.6);o.rotation_euler.z=m.atan2(dy,dx)-m.pi/2
        else:label(t,u,v,5.03,4.4,black if t=='A' else light)
    for j in range(4):
        box('Inlay',(k*(93+j*3)+shift,-45,2.08),(1.35,4,.18),orange if j==0 else body,.08).rotation_euler.z=-.28
    export(tub);export(lid)
# Flexible harness, approximate low-profile overmould
def lead(name,points,r):
    cu=b.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for p,co in zip(sp.bezier_points,points):
        p.co=co;p.handle_left_type=p.handle_right_type='AUTO'
    o=b.data.objects.new(name,cu);s.collection.objects.link(o);cu.materials.append(black)
box('USB A 4109',(-74,16,-6),(20,17,5),black,.6)
box('USB C 4108',(-118,45.3,-21.5),(17,17,3),black,.5)
# Flat ribbon path illustrated without tight bends or tucked excess.
box('FFC tail',(-86,16,-17),(1,10,22),black,.35)
lead('USB data + VBUS',[(-86,16,-28),(-96,24,-34),(-114,41,-34),(-118,64,-30),(-118,53.8,-21.5)],1.6)
lead('L to R',[(-94,-44,-13),(-83,-43,-18),(0,-42,-17),(72,-43,-18),(80,-44,-13)],1.8)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(100,-265,470));cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=345;cam.data.clip_end=2500
aim(cam,(-7,-4,-6))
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
cam.location=(-7,0,500);cam.rotation_euler=(0,0,0);render('front')
cam.location=(-127,-250,-440);aim(cam,(-7,0,-14));render('rear')
cam.location=(165,-430,330);aim(cam,(0,0,0));cam.data.ortho_scale=365
for o in s.objects:
    if o.type not in ('MESH','FONT','CURVE'):continue
    if o.name.startswith(('North','Edge stripe')) and o.location.y>0:
        o.location.y+=23
        o.location.z+=26
    if o.type=='CURVE' or o.name.startswith(('FFC','USB A')):o.hide_render=True
    if abs(o.location.x)<76:
        if o.name.startswith('USB A'):o.hide_render=True
        continue
    if 'tub' in o.name or 'Shoulder' in o.name or o.name=='USB C 4108':o.location.z-=39
    elif 'Grip PCB' in o.name or 'Grip screw' in o.name or o.name.startswith(('B3F','Actuator','JP19')):o.location.z+=10
    elif o.location.z>=-6:
        o.location.z+=52 if o.name.startswith(('M2.5','Drive')) else 33
render('exploded')
