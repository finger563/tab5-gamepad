"""A6 installed harness checks. Run after build.py with Blender or Python + bpy."""
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from itertools import combinations, product
from pathlib import Path
import math
import csv
import struct
import sys
import json

root=Path(__file__).resolve().parents[1]
if not bpy.context.scene.objects.get('Tab5'):
    bpy.ops.wm.open_mainfile(filepath=str(root/'mechanical/Tab5.blend'))
variant=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'nominal'
length_delta={'nominal':0,'short':-5,'long':5,'inset':-9}[variant]
if length_delta:
    # Same plugs and straight exits as build.py. Redress the interior knots only.
    routes=json.loads((root/'mechanical'/f'paths-{variant}.json').read_text())
    for ob in bpy.context.scene.objects:
        if not ob.name.startswith(('Local ','Bus ')):continue
        if ob.name.startswith('Bus '):
            i=['V33','SCL','SDA','GND','INT'].index(ob.name.split()[-1])
            left=routes[f'B{i}']
            right=routes[f'C{i}']
            _,y,z=left[-1][0]
            knots=left+[((x,y,z),(1,0,0)) for x in (-78,-58,54,69)]+right
        else:
            key='L' if ob.name.startswith('Local left') else ('S' if 'shoulder L' in ob.name else 'R')
            knots=routes[key+str(int(ob.name[-1])-1)]
        first=0 if 'shoulder' in ob.name else 1
        pts=list(ob.data.splines[0].bezier_points)[first:-1]
        assert len(pts)==len(knots)
        for point,(p,t) in zip(pts,knots):
            point.co=p
            point.handle_left=Vector(p)-Vector(t)
            point.handle_right=Vector(p)+Vector(t)
    bpy.context.view_layer.update()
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

# The render uses generic radial capacitors. Check the TDK FG18X7R1H104KNT06
# maximum envelope, allowing 0.15 mm lateral movement and 0.2 mm seating lift.
if variant=='nominal':
    for x,sign in ((-118,-1),(104,1)):
        for row in (13,18):
            cx,cy=x+sign*(21-4.27),-5+sign*(row-37)
            part,=[o for o in objects if o.name.startswith('Grip filter')
                   and abs(o.location.x-cx)<.01 and abs(o.location.y-cy)<.01]
            pcb=objects['Left Grip PCB' if sign<0 else 'Right Grip PCB']
            face=pcb.location.z+pcb.dimensions.z/2
            bottom=face+.01  # Exclude intentional contact with the PCB.
            top=face+5.5+.2
            box('TDK envelope',(cx,cy,(top+bottom)/2),(4.3,2.8,top-bottom))
            for name,tree in trees.items():
                if name in ('TDK envelope',part.name):continue
                assert not trees['TDK envelope'].overlap(tree),(part.name,name)
            deck=trees['Left deck' if sign<0 else 'Right deck']
            z=deck.ray_cast(Vector((cx,cy,face)),Vector((0,0,1)))[0].z
            assert z-top>.59,(cx,cy,z)
            print('TDK filter',cx,cy,'deck gap at maximum height',round(z-top+.2,2))
            for table in (trees,verts,faces):del table['TDK envelope']

# Additional envelopes for trimmed switch, stick, filter and RN tails.
# The rear-mounted PH tails project AWAY from the harness.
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

# Install before the deck and plugs. Sweep a 4 mm driver shaft along each axis.
heads=[n for n in trees if n.startswith('Carrier M2 head')]
assert len(heads)==3
for head in heads:
    shank=head.replace('head','shank')
    x,y,z=objects[head].location
    assert (objects[shank].location-Vector((x,y,-27.2))).length<.001
    assert abs(z+24.2)<.001 and abs(objects[shank].dimensions.z-4)<.001
    assert (objects[head].dimensions-Vector((3.8,3.8,2))).length<.02
    underside=trees['Left tub'].ray_cast(Vector((x,y,-40)),Vector((0,0,1)))[0]
    assert underside and underside.z<=-30.99,(head,underside)
    assert not trees[shank].overlap(trees['Carrier'])
    for dx,depth in [(0,-30),(.75,-30),(1.4,-26.8),(2.7,-28)]:
        hit=trees['Left tub'].ray_cast(Vector((x+dx,y,-20)),Vector((0,0,-1)))[0]
        assert hit and abs(hit.z-depth)<.03,(head,dx,hit)
    obstacles=('XIAO','4k7','Shroud PH carrier','Left tub','Left Shoulder PCB')
    for n in trees:
        if n.startswith(obstacles):assert not trees[head].overlap(trees[n]),(head,n)
    distance,item=min((trees[n].find_nearest(Vector((x,y,-23.2+i*.1)))[3],n)
                      for i in range(365) for n in trees if n.startswith(obstacles))
    print(head,'driver margin',round(distance-2,3),item)
    assert distance>2.05,(head,distance,item)

# A5.4 rear ledges and deck locators. Check the effective dimensions used
# in the plate calculation, plus the approach of the populated Grip.
seats=json.loads((root/'mechanical/seats.json').read_text())
assert not any(n.startswith('Grip screw') for n in trees)
for hand,x,rot in [('Left',-118,1),('Right',104,-1)]:
    tub,deck,pcb=[hand+suffix for suffix in (' tub',' deck',' Grip PCB')]
    assert len(seats[hand])==9
    assert (objects[pcb].dimensions-Vector((42,74,1.2))).length<.001
    def zhit(part,u,v,z,sign,target):
        hit=trees[part].ray_cast(Vector((u,v,z)),Vector((0,0,sign)))[0]
        assert hit and abs(hit.z-target)<.01,(part,u,v,hit,target)
    for side,y,w,h,a in seats[hand]:
        for r in (a+.1,max(19,a+.2),20.7):
            u=x+side*r
            for v in (y-w/2+.1,y,y+w/2-.1):
                zhit(tub,u,v,-6,-1,-8.5)
                zhit(tub,u,v,-15,1,-8.5-h)
        zhit(tub,x+side*22.2,y,0,-1,-2.2)
        zhit(pcb,x+side*(20 if a>19 else 19 if a>16 else 16.5),y,-10,1,-8.5)
    for mx in (-17,17):
        for my in (-33,9,33):
            u,v=x+rot*mx,-5+rot*my
            zhit(deck,u,v,-10,1,-8.3)
            zhit(deck,u+2,v,-10,1,-7.3)
            zhit(pcb,u+2,v,-5,-1,-7.3)
            assert not trees[pcb].ray_cast(Vector((u,v,-10)),Vector((0,0,1)))[0]
    for n,part,dz in [(pcb,deck,-.01),(pcb,tub,.01)]:
        mesh=BVHTree.FromPolygons([v+Vector((0,0,dz)) for v in verts[n]],faces[n])
        assert not mesh.overlap(trees[part]),(n,part)
    if not length_delta:
        for n in trees:
            if not n.startswith(('Grip tail','Selector','SMD ','Plug left','Plug right',
                                 'Shroud PH left','Shroud PH right')):continue
            if abs(verts[n][0].x-x)>35:continue
            for i in range(45):
                moved=BVHTree.FromPolygons([v+Vector((0,0,.25*i)) for v in verts[n]],faces[n])
                assert not moved.overlap(trees[tub]),(hand,n,i)
        print(hand,'six pins, nine rear supports and Grip closure passed')

# A5.3 shoulder capture. Probe each guide independently on the finished meshes.
assert not any(n.startswith('Shoulder screw') for n in trees)
for hand,x in [('Left',-118),('Right',104)]:
    tub,deck,pcb=[hand+suffix for suffix in (' tub',' deck',' Shoulder PCB')]
    assert (objects[pcb].dimensions-Vector((35,1.6,12))).length<.001
    assert (objects[pcb].location-Vector((x,35.9,-9.5))).length<.001
    def probe(part,origin,axis,expected):
        hit=trees[part].ray_cast(Vector(origin),Vector(axis))[3]
        assert hit is not None and abs(hit-expected)<.01,(part,origin,axis,hit,expected)
    for side in (-1,1):
        for u in (13.5,14.9,16.3):
            point=(x+side*u,35.9,-9.5)
            probe(tub,point,(0,0,-1),6.1)
            probe(deck,point,(0,0,1),6.2)
            for z in (-14,-9.5,-4):
                p=(*point[:2],z)
                probe(tub,p,(0,1,0),.95)
                probe(tub,p,(0,-1,0),1.05)
                probe(tub,p,(side,0,0),17.75-u)
        # Check the running clearance of each 1.4 mm tongue.
        for y in (35.20,36.50):
            probe(deck,(x+side*14.9,y, -5),(0,0,1),1.7)
    def local(n):return abs(verts[n][0].x-x)<30
    caps=[n for n in trees if n.startswith('Shoulder cap') and local(n)]
    moving=[pcb]+[n for n in trees if n.startswith(('Shoulder B3F','Shoulder actuator',
             'Shoulder joint','Shoulder tail')) and local(n)]
    assert len(caps)==2 and len(moving)==16,(caps,moving)
    if not length_delta:
        lifted=BVHTree.FromPolygons([v+Vector((0,0,.01)) for v in verts[deck]],faces[deck])
        assert not lifted.overlap(trees[tub]),(hand,'deck to guide interference')
        # Sweep from the open face with the plungers fully extended. Moving
        # the board down relative to the closed deck also tests deck approach
        # in reverse when the offset is negative.
        for i in range(-48,97):
            dz=Vector((0,0,.25*i))
            for n in moving:
                shifted=BVHTree.FromPolygons([v+dz for v in verts[n]],faces[n])
                obstacles=([deck] if i<=0 else [])+([tub,*caps] if i>=0 else [])
                for obstacle in obstacles:
                    assert not shifted.overlap(trees[obstacle]),(hand,n,obstacle,i)
        for cap in caps:
            for dy in (-.01,-.3,-.6,-.9):  # flange rests on the wall at zero
                moved=BVHTree.FromPolygons([v+Vector((0,dy,0)) for v in verts[cap]],faces[cap])
                assert not moved.overlap(trees[tub]),(cap,dy)
        print(hand,'shoulder slide, deck capture and plunger guide checks passed')

# Verify that the printed retainer still has a bed and two lips at every station.
for x in (-54,0,49):
    for y,z in [(-42.7,-16.3),(-46.4,-21.675),(-39,-21.675)]:
        hit=trees['South'].ray_cast(Vector((x,y,-30)),Vector((0,0,1)))[0]
        assert hit and abs(hit.z-z)<.03, ('missing or misplaced South guide',x,y,hit)

for hand in ('Left','Right'):
    def same(n):return (verts[n][0].x<0)==(hand=='Left')
    assert not any(name.startswith(('Module ','Socket row')) for name in trees)
    rear=json.loads((root/'electrical/Grip/rear.json').read_text())
    for ref in rear:
        group=[n for n in trees if n.startswith('SMD '+ref) and same(n)]
        assert len(group)=={'U3':34,'U4':22}.get(ref,3),(hand,ref,len(group))
        for n in group:
            for b in trees:
                if b.startswith(('Grip tail','Selector','SMD ')) and b not in group and same(b):
                    assert not trees[n].overlap(trees[b]),(n,b)
        for prefix in [(hand+' tub',),('Shroud ','Plug ','Carrier','XIAO','4k7',hand+' Shoulder PCB')]:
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
    if part=='Grip':
        hand='Left' if x<0 else 'Right'
        for suffix,shift in [(' deck',-.01),(' tub',.01)]:
            check=BVHTree.FromPolygons([(a,b,c+shift) for a,b,c in points],
                                        [(i,i+1,i+2) for i in range(0,len(points),3)])
            assert not check.overlap(trees[hand+suffix]),(hand,'Grip gauge',suffix)
    if part=='Shoulder':
        hand='Left' if x<0 else 'Right'
        for obstacle in (' tub',' deck'):
            assert not gauge.overlap(trees[hand+obstacle]),(hand,obstacle)
        if x>0 and not length_delta:
            # Put both print-ready test sections back into assembly coordinates.
            for filename in ('Guide section','Capture deck'):
                section=(root/'mechanical/gauges'/(filename+'.stl')).read_bytes()
                points=[]
                for tri in struct.iter_unpack('<12fH',section[84:]):
                    for i in (3,6,9):
                        a,b,c=tri[i:i+3]
                        points.append((x+a,39.8+b,c-17.55) if filename=='Guide section'
                                      else (x+a,39.8-b,2-c))
                surface=BVHTree.FromPolygons(points,[(i,i+1,i+2) for i in range(0,len(points),3)])
                assert not gauge.overlap(surface),filename
                for side in (-1,1):
                    start=Vector((x+side*14.9,35.9,-9.5))
                    sign=-1 if filename=='Guide section' else 1
                    hit=surface.ray_cast(start,Vector((0,0,sign)))[3]
                    assert hit and abs(hit-(6.1 if sign<0 else 6.2))<.01,(filename,hit)
    if part=='Carrier':
        for head in heads:
            assert not gauge.overlap(trees[head.replace('head','shank')]),head
    for n in spec:
        for i,j in gauge.overlap(trees[n])[:1]:raise AssertionError((part,x,n,points[3*i]))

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
    assert abs(w.data.bevel_depth-.75)<.001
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
    if not name.startswith('Local shoulder'):
        target=(304.8 if name.startswith('Bus') else 50.8)+length_delta
        assert abs(offsets[-1]-target)<.1,(name,target,offsets[-1])
    near=[]
    for point,arc in zip(pts,offsets):
        samples.append((point,name,arc))
        _,_,idx,dist=world.find_nearest(point)
        near.append((dist-.75,parts[idx]))
    for n in trees:
        if not n.startswith(('Plug ','Shoulder joint')):continue
        if n not in (start,end):assert not trees[name].overlap(trees[n]),(name,n)
        for point,arc in zip(pts,offsets):
            if (n==start and arc<(.72+1.45 if n.startswith('Shoulder joint') else 1.45)) or (n==end and offsets[-1]-arc<1.45):continue
            near.append((trees[n].find_nearest(point)[3]-.75,n))
    clearance,part=min(near)
    print(name,'length, radius, gap, nearest',round(offsets[-1],2),round(radius,2),round(clearance,3),part)
    records.append((name,pin,round(offsets[-1],2),round(radius,2),round(clearance,3),part))

for pin in (1,2,3):
    pair=[r[2] for r in records if r[0].startswith('Local shoulder') and r[1]==pin]
    assert len(pair)==2 and sum(pair)<125 and pair[0]<86 and pair[1]<45,pair
kd=KDTree(len(samples))
for i,(p,_,_) in enumerate(samples):kd.insert(p,i)
kd.balance()
closest=(10,'','')
for i,(p,name,arc) in enumerate(samples):
    for _,j,dist in kd.find_range(p,2.1):
        if j<=i:continue
        _,other,station=samples[j]
        if name==other and abs(station-arc)<4:continue
        closest=min(closest,(dist-1.5,name,other))
print('Minimum insulation separation',closest)
assert closest[0]>.25,closest
assert min(row[4] for row in records)>.25,records
(root/'build').mkdir(exist_ok=True)
report='harness.csv' if not length_delta else f'harness-{variant}.csv'
with (root/'build'/report).open('w',newline='') as file:
    writer=csv.writer(file)
    writer.writerow(['Route','Pin','Exposed path mm','Minimum bend radius mm','Sampled rigid gap mm','Nearest object'])
    writer.writerows(records)
sys.path.insert(0,str(root/'mechanical'))
from routing_view import render
if not length_delta:render(paths,root/'build/harness.svg')
