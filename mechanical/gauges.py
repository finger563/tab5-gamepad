"""A5.5 harness and latch gauges, in mm. Run in Blender background mode or bpy."""
from pathlib import Path
import bpy as b
import bmesh

root=Path(__file__).resolve().parent
out=root/'gauges'
out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)

def block(x,y,z,w,h,t):
    b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    o=b.context.object
    o.dimensions=(w,h,t)
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o

def boolean(part,tool,op):
    m=part.modifiers.new('Tool','BOOLEAN')
    m.object=tool
    m.operation=op
    m.solver='EXACT'
    b.context.view_layer.objects.active=part
    b.ops.object.modifier_apply(modifier=m.name)
    b.data.objects.remove(tool,do_unlink=True)

def hole(x,y,d=1.15):
    b.ops.mesh.primitive_cylinder_add(vertices=32,radius=d/2,depth=5,location=(x,y,1))
    boolean(part,b.context.object,'DIFFERENCE')

def body(x,y,w,h,rise):
    boolean(part,block(x,y,thickness+(rise-.2)/2,w,h,rise+.2),'UNION')

def export(name):
    bm=bmesh.new()
    bm.from_mesh(part.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00015)
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(part.data)
    bm.free()
    b.ops.object.select_all(action='DESELECT')
    part.select_set(True)
    b.ops.wm.stl_export(filepath=str(out/(name+'.stl')),export_selected_objects=True)

# Viewed from the rear with stick end up, so the switch-side X axis reverses.
thickness=1.2
part=block(0,0,.6,42,74,thickness)
for x in (-17,17):
    for y in (-33,9,33):hole(x,y,2.9)
for i in range(5):hole(12.5,29-i*2)
for i in range(3):hole(-17,-20.5-i*2)
body(0,-24.35,15.24,15.24,11.15)
body(0,-30.7,25.4,2.54,11.15)
boolean(part,block(0,-24.35,thickness+11.85,25.4,17.78,1.6),'UNION')
for x in (-10,10):
    boolean(part,block(x,-24.35,thickness+14.1,5,6,3.1),'UNION')
boolean(part,block(0,-24.35,thickness+13.38,6,6,1.66),'UNION')
# A0/A1 module overhang. Preserve the wire space alongside the two 6-way sockets.
body(0,-1.35,15.24,15.24,11.15)
boolean(part,block(0,-1.35,thickness+13.35,25.4,17.78,4.60),'UNION')
body(-12.6,22.7,1.8,11.8,1.2)
for y in (19,24):body(16.73,y,4.34,1.8,1.2)
body(-17,16,2,6,.95)
body(19.2,-6.16,1.8,22.12,1.2)
export('Grip gauge')

thickness=1.6
part=block(0,0,.8,38.1,30.48,thickness)
for x,y in [(-12.7,6.35),(12.7,6.35),(12.7,-5.08)]:hole(x,y,2.4)
for x in (-6.16,9.08):
    for i in range(5):hole(x-4+2*i,-11.43)
body(0,5.08,17.8,21,5.55)
body(-16.51,6.35,2.3,6.3,2.55)
export('Carrier gauge')

part=block(0,0,.8,35,12,thickness)
for x in (-15.5,15.5):hole(x,0,2.9)
for y in (-2.54,0,2.54):hole(0,y,1.65)
for x in (-10.25,-3.75,3.75,10.25):
    for y in (-2.25,2.25):body(x,y,1.8,1.8,.8)
export('Shoulder gauge')

# Crop the real production meshes to test both guides together, with the
# actual deck tabs, plunger bores and neighboring case fastener interfaces.
with b.data.libraries.load(str(root/'Tab5.blend')) as (_,dst):
    dst.objects=['Right tub','Right deck']
for part in dst.objects:
    b.context.scene.collection.objects.link(part)
    b.context.view_layer.update()
    boolean(part,block(104,39.8,-7.275,52,14.4,20.55),'INTERSECT')
    deck='deck' in part.name
    part.location=(0,39.8 if deck else -39.8,2 if deck else 17.55)
    if deck:
        import math
        part.rotation_euler.x=math.pi
    b.context.view_layer.update()
    export('Capture deck' if deck else 'Guide section')

# One working latch. Crop the actual cover and receiver. Give the test
# cover an integral threaded base so the sample needs no Grip tub.
with b.data.libraries.load(str(root/'Tab5.blend')) as (_,dst):
    dst.objects=['Right deck','North']
for part in dst.objects:
    b.context.scene.collection.objects.link(part)
    b.context.view_layer.update()
    deck=part.name.startswith('Right deck')
    if deck:
        boolean(part,block(83,32,1.3,13,26,3.4),'INTERSECT')
        boolean(part,block(82,32,-5.15,11,25,9.7),'UNION')
        b.ops.mesh.primitive_cylinder_add(vertices=64,radius=1.06,depth=13,location=(82,39,-4))
        boolean(part,b.context.object,'DIFFERENCE')
        part.location.x-=82;part.location.y-=32;part.location.z+=10
    else:
        boolean(part,block(82.2,33.5,7.36,19.1,26,10),'INTERSECT')
        part.location.x-=82;part.location.y-=32;part.location.z-=2.36
    b.context.view_layer.update()
    export('Latch base' if deck else 'Receiver sample')
