"""Read-only A5 clearance audit. Run Blender -b mechanical/Tab5.blend -P mechanical/review_a5.py."""
import bpy
from mathutils.bvhtree import BVHTree
from itertools import combinations
from mathutils import Vector
from mathutils.geometry import interpolate_bezier

deps=bpy.context.evaluated_depsgraph_get()
trees={}
verts={}
wires={}
for obj in bpy.context.scene.objects:
    name=obj.name
    if obj.type=='CURVE' and name.startswith(('Bus ','Local ')):
        spline=obj.data.splines[0]
        points=spline.bezier_points
        trace=[]
        for a,b in zip(points,points[1:]):
            steps=int((a.co-b.co).length*10)+3
            trace.extend(interpolate_bezier(a.co,a.handle_right,b.handle_left,b.co,steps)[:-1])
        wires[name]=(trace+[points[-1].co.copy()],obj.data.bevel_depth,spline.calc_length())
    elif obj.type!='MESH' or not name.startswith(('Module ','Socket row','PH ','Plug ','Grip screw','Shoulder screw','Left ','Right ','Carrier','XIAO','Selector','North','South','4k7','USB C','FFC')):
        continue
    o=obj.evaluated_get(deps)
    mesh=o.to_mesh()
    verts[name]=[o.matrix_world @ v.co for v in mesh.vertices]
    trees[name]=BVHTree.FromPolygons(verts[name],[f.vertices[:] for f in mesh.polygons])
    o.to_mesh_clear()

def gap(a,b):
    if trees[a].overlap(trees[b]):return 0
    return min(trees[x].find_nearest(v)[3] for x,y in ((a,b),(b,a)) for v in verts[y])

for hand in ('Left','Right'):
    def same(n):return (verts[n][0].x<0)==(hand=='Left')
    for ref in ('U3','U4'):
        group=[n for n in trees if n.startswith(('Module '+ref,'Socket row '+ref)) and same(n)]
        for obstacle in [(hand+' tub',),('Carrier','XIAO','4k7','PH carrier','Plug carrier'),('Grip screw','Shoulder screw'),('PH '+hand.lower(),'Plug '+hand.lower()),(hand+' Shoulder PCB',)]:
            if hand=='Right' and 'Carrier' in obstacle:continue
            print(hand,ref,min((round(gap(a,b),3),a,b) for a in group for b in trees if b.startswith(obstacle) and same(b)))

for w,(trace,r,length) in sorted(wires.items()):
    hits=[n for n in trees if n not in wires and trees[w].overlap(trees[n])]
    # Endpoints intentionally enter their own plugs and shoulder solder lands.
    exits=[]
    for i,d in [(0,1),(-1,-1)]:
        if i==0 and w.startswith('Local shoulder'):continue
        axis=trace[i+d]-trace[i]
        exits.append(round(axis.normalized().z*d,2))
    print(w,round(length,2),'exit alignment',exits,'mesh contacts:',hits)
    for n in hits:
        if n.startswith('Plug ') or 'Shoulder PCB' in n:continue
        p=min(trace,key=lambda x:trees[n].find_nearest(x)[3])
        print('  ',n,tuple(round(v,2) for v in p))
pairs=[(a,b) for a,b in combinations(wires,2) if trees[a].overlap(trees[b])]
print('Wire-to-wire contacts',len(pairs))

# Straight exit sweep for a 1.5 mm OD lead, no solder or tape included.
fixed={n:t for n,t in trees.items() if n not in wires}
def nearest(p,ignore=()):
    return min((t.find_nearest(p)[3],n) for n,t in fixed.items() if n not in ignore)
for n in fixed:
    if not n.startswith('Plug '):continue
    origin=bpy.data.objects[n].location
    carrier='carrier' in n
    direction=1 if carrier else -1
    count=3 if n.endswith(' 3') else 5
    stop=[]
    for offset in range(1-count,count,2):
        start=origin+Vector((offset if carrier else 0,0 if carrier else offset,1.4*direction))
        for i in range(151):
            dist,part=nearest(start+Vector((0,0,direction*i/10)),(n,))
            if dist<.75:
                stop.append((i/10,part))
                break
    print(n,'first obstruction after',min(stop) if stop else '>15 mm')

# Check axis-aligned space reservations in critical sections. Bends between them are excluded.
# Check surface crossings, contained obstacle vertices and vertex-to-face gaps.
def corridor(label,lo,hi):
    margin=float('inf');near=None
    for n,t in fixed.items():
        a=[min(p[i] for p in verts[n]) for i in range(3)]
        b=[max(p[i] for p in verts[n]) for i in range(3)]
        if any(a[i]>hi[i]+5 or b[i]<lo[i]-5 for i in range(3)):continue
        corners=[Vector((x,y,z)) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
        faces=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
        volume=BVHTree.FromPolygons(corners,faces)
        if t.overlap(volume) or any(all(lo[i]<p[i]<hi[i] for i in range(3)) for p in verts[n]):
            print(label,'BLOCKED',n)
            continue
        g=min([volume.find_nearest(p)[3] for p in verts[n]]+[t.find_nearest(p)[3] for p in corners])
        if g<margin:margin=g;near=n
    print(label,'nearest sampled gap',round(margin,3),near)

corridor('lower rail',(-95,-45.2,-20.2),(93,-40.2,-16.7))
corridor('left bus trunk',(-99.5,-40.2,-21.3),(-94.5,1,-17.8))
corridor('left shoulder trunk',(-103.5,-21,-15.5),(-98.5,28,-13.5))
corridor('left outer slack pocket',(-139,7,-24),(-133,22,-17))
corridor('right slack pocket',(96,-39,-26),(112,-16,-19))
