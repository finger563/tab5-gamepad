"""Check the A5.5 North rail against evaluated Blender geometry (mm)."""
import bpy
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]
if not bpy.context.scene.objects.get('Tab5'):
    bpy.ops.wm.open_mainfile(filepath=str(root/'mechanical/Tab5.blend'))
items=bpy.context.scene.objects
meshes={}
for o in items:
    if o.type!='MESH':continue
    meshes[o.name]=([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
def surface(name,y=0,z=0):
    points,faces=meshes[name]
    offset=Vector((0,y,z))
    return BVHTree.FromPolygons([p+offset for p in points],faces)
fixed={n:surface(n) for n in meshes if n.startswith(('Dovetail','M2.5','Drive','Key','Plunger','Thumb pad','Left deck','Right deck',
    'Left tub','Right tub','Power','Lock','NP-F550','Tab5','USB A','USB C','FFC USB','Case screw','Shoulder cap'))}
buttons=[n for n in meshes if n.startswith('Latch button')]
keys=[n for n in meshes if n.startswith('Dovetail')]
springs=[n for n in meshes if n.startswith('Latch spring')]
assert len(buttons)==len(keys)==len(springs)==2
rail=surface('North')
for n in keys:
    deck='Left deck' if meshes[n][0][0].x<0 else 'Right deck'
    assert not surface(n,z=.01).overlap(fixed[deck]),n
for n in buttons:
    # A seated button must block withdrawal, even with only one pawl engaged.
    assert surface('North',1).overlap(surface(n)),n
    assert not rail.overlap(surface(n)),n
    for i in range(41):
        h=min(1.99,max(.01,i*.05))
        pin=surface(n,z=-h)
        for name in fixed:
            assert not pin.overlap(fixed[name]),(n,name,h)
# Bring the print-oriented dummy decks back into the assembly frame.
def read_stl(file,offset):
    import struct
    points=[]
    for tri in struct.iter_unpack('<12fH',file.read_bytes()[84:]):
        for k in (3,6,9):
            points.append(Vector(tri[k:k+3])+Vector(offset))
    return BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)])

quick=root/'mechanical/quick'
for file in ('Dovetail.stl','Latch button.stl','North.stl'):
    # STL headers may differ between exports.
    assert (quick/file).read_bytes()[80:]==(root/'mechanical/print'/file).read_bytes()[80:],file
for hand in ('Left','Right'):
    name=hand+' controls'
    fixed[name]=read_stl(quick/(name+'.stl'),(0,0,-1))

# Sweep 26 mm through disengagement. Loading follows the ramp, unloading
# holds the pins down until the leading edges have cleared them.
for i in range(261):
    dy=i/10
    body=surface('North',dy)
    for name,mesh in fixed.items():
        assert not body.overlap(mesh),(name,dy)
    drop=0 if dy<.4 else min(1.65,max(0, .46*(10.1-dy)))
    for n in buttons:
        for travel in {drop,2 if dy<12 else 0}:
            assert not body.overlap(surface(n,z=-travel)),(n,dy,travel)
print('Both latches block withdrawal, compress and clear the 26 mm insertion/removal sweep')

# Geometry checks use actual surfaces. Also validate the coupons in the pose
# they have in the full controller. Bores are measured at the nominal axis.
def depth(tree,x,y,z,sign):
    hit=tree.ray_cast(Vector((x,y,z)),Vector((0,0,sign)))[0]
    assert hit is not None,(x,y,z,sign)
    return hit.z

gauge=root/'mechanical/gauges'
sample=read_stl(gauge/'Receiver sample.stl',(82,32,2.36))
base=read_stl(gauge/'Latch base.stl',(82,32,-10))
assert abs(depth(base,82,30,4,-1)-.25)<.005
assert abs(depth(base,82,24.1,4,-1)-.6)<.005

# Nominal and tolerance limits from Lee Spring LC016A01S, in mm and N.
import csv
rows=[]
for x,hand in [(-96,'Left'),(82,'Right')]:
    deck=fixed[hand+' deck']
    key,=[n for n in keys if abs(meshes[n][0][0].x-x)<9]
    nose,=[n for n in buttons if abs(items[n].location.x-x)<.001]
    spring,=[n for n in springs if abs(items[n].location.x-x)<.001]
    assert surface('North',z=1.2).overlap(fixed[key]),(key,'missing dovetail undercut')
    assert surface('North',y=-.6).overlap(fixed[key]),(key,'missing forward stop')
    assert surface('North',y=1,z=.6).overlap(surface(nose)),(nose,'insufficient engagement')
    if x==82:
        assert not sample.overlap(fixed[key]) and not sample.overlap(surface(nose))
        assert not base.overlap(surface(key,z=.01))
        assert not sample.overlap(surface(nose,y=-10,z=-2))
        assert sample.overlap(surface(nose,y=-1))
    part=surface(nose)
    floor=depth(deck,x,30,3,-1)
    dummy=fixed[hand+' controls']
    assert abs(depth(dummy,x,30,3,-1)-floor)<.005
    assert abs(depth(dummy,x,24.1,3,-1)-.6)<.005
    assert not dummy.overlap(surface(key,z=.01))
    assert not dummy.overlap(surface(nose,z=-1.99))
    seat=depth(part,x,30,3,1)
    bottom=depth(part,x+2.2,30,3,1)
    stop=depth(deck,x+2.2,30,3,-1)
    tip=depth(part,x,30,15,-1)
    roof=depth(rail,x+3.3,30,6,1)
    stroke=bottom-stop
    locked=seat-floor
    pressed=locked-stroke
    assert abs(stroke-2)<.005 and abs(locked-5.5)<.005
    assert tip-roof>1.45 and roof-(tip-stroke)>.45
    assert pressed>2.90+.5 and locked<6.35-.46-.2
    assert not surface(nose,z=-1.99).overlap(deck)
    assert surface(nose,z=-2.1).overlap(deck)
    assert surface(nose,z=.1).overlap(fixed[key])
    for tree,z in [(deck,1),(part,5)]:
        for dx in (-1,1):
            distance=tree.ray_cast(Vector((x,30,z)),Vector((dx,0,0)))[3]
            assert distance and distance>1.8 # Lee 3.13, Acxess 3.175 max OD
    # Acxess PC012-120-5750-SST-0250-CG-N-IN. Use the catalog's
    # conservative travel/load limits, including 0.10 mm seat error.
    k=5.45925*4.448221615/25.4
    longest=6.35+.381
    shortest=6.35-.381
    travel=longest-(pressed-.10)
    assert shortest>locked+.10
    assert travel<.1462*25.4 and travel*k*1.10<.7979*4.448221615
    assert pressed-.10>.069*25.4
    for label,length in [('Latched',locked),('Pressed',pressed)]:
        rate=2.56
        rows.append([hand,label,round(length,3),round(length-2.90,3),
                     round(rate*(6.35-length),3),round(2.30*(5.89-length),3),
                     round(2.82*(6.81-length),3),'LC016A01S'])
        rows.append([hand,label,round(length,3),round(length-.069*25.4,3),
                     round(k*(6.35-length),3),round(.9*k*(shortest-length),3),
                     round(1.1*k*(longest-length),3),'PC012-120-5750-SST-0250-CG-N-IN'])
    for shape,L in [('Basis',locked),('Free',6.35),('Released',pressed)]:
        block=items[spring].data.shape_keys.key_blocks[shape]
        if shape!="Basis":assert block.value==0,(spring,shape,block.value)
        coords=block.data
        span=max(v.co.z for v in coords)-min(v.co.z for v in coords)
        assert abs(span-L)<.025,(spring,shape,span,L)
    print(hand,'positive lock and stop, spring length',round(locked,3),round(pressed,3))

(root/'build').mkdir(exist_ok=True)
with (root/'build/latches.csv').open('w',newline='') as file:
    writer=csv.writer(file)
    writer.writerow(['Grip','State','Length mm','Margin over solid mm','Nominal N','Low N','High N','Spring'])
    writer.writerows(rows)
