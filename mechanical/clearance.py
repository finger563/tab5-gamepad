"""A5.1 installed harness checks. Run after build.py with Blender or Python + bpy."""
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from itertools import combinations, product
from pathlib import Path
import math
import csv
import struct

root=Path(__file__).resolve().parents[1]
if not bpy.context.scene.objects.get('Tab5'):
    bpy.ops.wm.open_mainfile(filepath=str(root/'mechanical/Tab5.blend'))
deps=bpy.context.evaluated_depsgraph_get()
objects=bpy.context.scene.objects
trees={}
verts={}
faces={}
def register(n,v,f):
    verts[n]=v
    faces[n]=f
    trees[n]=BVHTree.FromPolygons(v,f)
def box(n,ctr,size):
    corners=[Vector(ctr)+Vector([a*b/2 for a,b in zip(sign,size)])
             for sign in product((-1,1),repeat=3)]
    register(n,corners,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])

# Use actual evaluated meshes, including bevels, recesses and full wire insulation.
for obj in objects:
    if obj.type not in ('MESH','CURVE') or obj.name.startswith(('Grid','Knurl','Tick','Axis')):continue
    o=obj.evaluated_get(deps)
    mesh=o.to_mesh()
    register(obj.name,[o.matrix_world@v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    o.to_mesh_clear()

# Additional envelopes for trimmed switch, stick, filter and RN tails.
# The rear-mounted socket and PH tails project AWAY from the harness.
for x,s in ((-118,-1),(104,1)):
    pins=[(33.6,9.3+2*i) for i in range(6)]
    pins+=[(u,v) for u in (3,5.54) for v in (13,18)]
    pins+=[(1.8,33+2.54*i) for i in range(9)]
    for u,v in [(26,39),(37,50),(26,61),(15,50),(7,58)]:
        pins.extend((u+a,v+b) for a in (-3.25,3.25) for b in (-2.25,2.25))
    for i,(u,v) in enumerate(pins):
        box(f'Grip tail {s}/{i}',(x+s*(21-u),-5+s*(v-37),-9.1),(1.8,1.8,1.2))
    for u,v in product((-10.25,-3.75,3.75,10.25),(-2.25,2.25)):
        box(f'Shoulder tail {s}/{u}/{v}',(x+u,34.7,-9.5+v),(1.8,.8,1.8))
# PH wall offset relative to pad center can go either way.
for n in list(trees):
    if n.startswith('PH '):
        p=objects[n].location
        size=list(objects[n].dimensions)
        size[1 if 'carrier' in n else 0]=5.6
        box('Shroud '+n,p,size)

def gap(a,b):
    if trees[a].overlap(trees[b]):return 0
    return min(trees[x].find_nearest(v)[3] for x,y in ((a,b),(b,a)) for v in verts[y])

# Verify that the printed retainer still has a bed and two lips at every station.
for x in (-54,0,49):
    for y,z in [(-42.7,-16.3),(-46.4,-21.675),(-39,-21.675)]:
        hit=trees['South'].ray_cast(Vector((x,y,-30)),Vector((0,0,1)))[0]
        assert hit and abs(hit.z-z)<.03, ('missing or misplaced South guide',x,y,hit)

for hand in ('Left','Right'):
    def same(n):return (verts[n][0].x<0)==(hand=='Left')
    for ref in ('U3','U4'):
        group=[n for n in trees if n.startswith(('Module '+ref,'Socket row '+ref)) and same(n)]
        if ref=='U3':
            other=[n for n in trees if n.startswith(('Module U4','Socket row U4')) and same(n)]
            assert all(not trees[a].overlap(trees[b]) for a in group for b in other)
        assert len([n for n in group if 'Socket row' in n])==2 and any(' QT' in n for n in group)
        for prefix in [(hand+' tub',),('Grip screw','Shoulder screw'),('Shroud ','Plug ','Carrier','XIAO','4k7',hand+' Shoulder PCB')]:
            dist,a,b=min((gap(a,b),a,b) for a in group for b in trees if b.startswith(prefix) and same(b))
            print(hand,ref,b,round(dist,3))
            assert dist>=(3 if 'tub' in b else 1), (a,b,dist)

def trace(w):
    # Evaluate cubic spans explicitly. The control polygon bounds the derivative.
    spline=w.data.splines[0]
    pts=spline.bezier_points
    samples=[]
    radius=1e6
    for a,b in zip(pts,pts[1:]):
        p,q,r,s=a.co,a.handle_right,b.handle_left,b.co
        v1,v2,v3=q-p,r-q,s-r
        steps=max(24,math.ceil(3*max(v1.length,v2.length,v3.length)/.12))
        for j in range(steps+1):
            t=j/steps;u=1-t
            if j<steps:
                samples.append(w.matrix_world@(p*u**3+q*(3*u*u*t)+r*(3*u*t*t)+s*t**3))
            v=3*(v1*u*u+v2*(2*u*t)+v3*t*t)
            acc=6*((v2-v1)*u+(v3-v2)*t)
            assert v.length>.001,w.name
            radius=min(radius,v.length**3/max(v.cross(acc).length,1.e-10))
    samples.append(w.matrix_world@pts[-1].co)
    for a in pts[1:-1]:
        assert (a.co-a.handle_left).normalized().dot((a.handle_right-a.co).normalized())>.9999,w.name
    return samples,radius

spec={}
for pin,signal in enumerate(('V33','SCL','SDA','GND','INT'),1):
    d=2*(pin-3)
    spec['Bus '+signal]=('Plug carrier J2','Plug right 5',pin,(-108.92+d,9.27,-17.2),(116.5,-30+d,-16.5))
    spec['Local left '+str(pin)]=('Plug carrier J1','Plug left 5',pin,(-124.16+d,9.27,-17.2),(-130.5,20-d,-16.5))
for pin in (1,2,3):
    for h,x in (('L',-118),('R',104)):
        start=(x,33.1,-9.5-(pin-2)*2.54)
        end=(-101,-27.5-(pin-2)*2,-16.5) if h=='L' else (87,17.5+(pin-2)*2,-16.5)
        joint,=[n for n in trees if n.startswith('Shoulder joint') and (objects[n].location-Vector(start)).length<1.1]
        spec[f'Local shoulder {h}{pin}']=(joint,'Plug '+('left' if h=='L' else 'right')+' 3',pin,start,end)
assert {n for n in trees if n.startswith(('Bus ','Local '))}==set(spec)
for a,b in combinations(spec,2):
    assert not trees[a].overlap(trees[b]),(a,b)

# Make sure the printable stand-ins also admit the dressed harness.
for part,x,s in [('Grip',-118,-1),('Grip',104,1),('Shoulder',-118,-1),('Shoulder',104,1),('Carrier',-118,-1)]:
    data=(root/'mechanical/gauges'/(part+' gauge.stl')).read_bytes()
    points=[]
    for tri in struct.iter_unpack('<12fH',data[84:]):
        for i in (3,6,9):
            a,b,c=tri[i:i+3]
            if part=='Grip':pt=(x+s*a,-5-s*b,-7.3-c)
            elif part=='Carrier':pt=(x+a,20.7+b,-26.8+c)
            else:pt=(x+a,36.7-c,-9.5+b)
            points.append(pt)
    gauge=BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)])
    for n in spec:
        assert not gauge.overlap(trees[n]),(part,x,n)

# Combine stationary surfaces for nearest queries. Endpoint hardware gets checked
# separately so only the intended termination is exempt.
parts=[];v=[];f=[]
for n in trees:
    if n in spec or n.startswith(('Plug ','Shoulder joint')):continue
    off=len(v)
    v.extend(verts[n])
    f.extend([[i+off for i in face] for face in faces[n]])
    parts.extend([n]*len(faces[n]))
world=BVHTree.FromPolygons(v,f)
records=[]
paths={}
samples=[]
for name,(start,end,pin,p,q) in spec.items():
    w=objects[name]
    assert abs(w.data.bevel_depth-.65)<.001
    pts,radius=trace(w)
    paths[name,pin]=pts
    assert (pts[0]-Vector(p)).length<.001 and (pts[-1]-Vector(q)).length<.001,name
    anchors=w.data.splines[0].bezier_points
    for i,j,sign in [(0,1,1),(-1,-2,-1)]:
        if i==0 and start.startswith('Shoulder'):continue
        delta=anchors[j].co-anchors[i].co
        assert sign*delta.z>=1.49 and delta.xy.length<.001,name
    assert radius>=4,(name,radius)
    assert not trees[name].overlap(world),name
    offsets=[0.]
    for a,b in zip(pts,pts[1:]):offsets.append(offsets[-1]+(a-b).length)
    near=[]
    for point,arc in zip(pts,offsets):
        samples.append((point,name,arc))
        _,_,idx,dist=world.find_nearest(point)
        near.append((dist-.65,parts[idx]))
    for n in trees:
        if not n.startswith(('Plug ','Shoulder joint')):continue
        if n not in (start,end):assert not trees[name].overlap(trees[n]),(name,n)
        for point,arc in zip(pts,offsets):
            if (n==start and arc<(.72+1.45 if n.startswith('Shoulder joint') else 1.45)) or (n==end and offsets[-1]-arc<1.45):continue
            near.append((trees[n].find_nearest(point)[3]-.65,n))
    clearance,part=min(near)
    print(name,'length, radius, gap, nearest',round(offsets[-1],2),round(radius,2),round(clearance,3),part)
    records.append((name,pin,round(offsets[-1],2),round(radius,2),round(clearance,3),part))

kd=KDTree(len(samples))
for i,(p,_,_) in enumerate(samples):kd.insert(p,i)
kd.balance()
closest=(10,'','')
for i,(p,name,arc) in enumerate(samples):
    for _,j,dist in kd.find_range(p,2.1):
        if j<=i:continue
        _,other,station=samples[j]
        if name==other and abs(station-arc)<4:continue
        closest=min(closest,(dist-1.3,name,other))
print('Minimum insulation separation',closest)
assert closest[0]>.25,closest
assert min(row[4] for row in records)>.25,records
(root/'build').mkdir(exist_ok=True)
with (root/'build/harness.csv').open('w',newline='') as file:
    writer=csv.writer(file)
    writer.writerow(['Route','Pin','Exposed path mm','Minimum bend radius mm','Sampled rigid gap mm','Nearest object'])
    writer.writerows(records)
import sys
sys.path.insert(0,str(root/'mechanical'))
from routing_view import render
render(paths,root/'build/harness.svg')
