"""Blender 5.3. Run against Tab5.blend, passing -- assembly or -- docking."""
import bpy as b
from mathutils import Vector, Euler, Quaternion
from math import pi, radians, atan2
from pathlib import Path
import json, sys

root=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:]
film=args[0]
assert film in ('assembly','docking')
out=root/'build'/film
out.mkdir(exist_ok=True,parents=True)
if not b.context.scene.objects.get('Tab5'):
    b.ops.wm.open_mainfile(filepath=str(root/'mechanical/Tab5.blend'))
s=b.context.scene
cam=s.camera
fps=24
s.render.fps=fps
s.render.resolution_x=1600
s.render.resolution_y=900
s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.cycles.samples=5
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.compression=12
s.render.filepath='//'+film+'/'
s.render.film_transparent=True
prefs=b.context.preferences.addons['cycles'].preferences
if 'gpu' in args:
    prefs.compute_device_type='OPTIX'
    prefs.get_devices()
    for device in prefs.devices:
        device.use=device.type=='OPTIX'
    s.cycles.device='GPU'
    s.cycles.denoiser='OPTIX'
    s.cycles.use_denoising=True

def classify(o):
    n=o.name
    x,y,z=o.location
    if n.startswith('Dovetail'):return 'shoe'
    if n.startswith('Latch spring'):return 'spring'
    if n.startswith('Latch button'):return 'catch'
    if n.startswith(('North','South','Edge stripe')):return 'top' if y>0 else 'bottom'
    if n.startswith(('M2.','Drive')):
        return 'outer' if abs(x+7)>110 else ('upper' if y>0 else 'lower')
    if n.startswith('USB A'):return 'plug'
    if n.startswith('USB C'):return 'tail'
    if n.startswith('FFC'):return 'film'
    if n.startswith(('Local ','Bus ')):return 'loom'
    if n.startswith('Carrier M2'):return 'retention'
    if n.startswith('PH carrier'):return 'cpu'
    if n.startswith('Plug carrier'):return 'carrierplug'
    if n.startswith('Plug '):return 'deckplug'
    if n.startswith('SMD '):return 'boards' if ' land' in n else 'smd'
    if n.startswith(('Selector','Grip RN','Grip filter','PH ')):return 'boards'
    if abs(x)<70:
        return 'screen' if z>.18 and n!='Camera' else 'tablet'
    if n.endswith(' tub'):return 'shell'
    if n.endswith(' deck') or n.startswith('Inlay'):return 'deck'
    if n.startswith('Shoulder joint'):return 'switches'
    if n.startswith('Shoulder cap'):return 'caps'
    if 'Shoulder' in n:return 'switches'
    if n.startswith(('Key','Plunger')) or o.type=='FONT':return 'keys'
    if n.startswith(('XIAO','Carrier','4k7')):return 'cpu'
    assert n.startswith(('JP19','Socket','Stem','Thumb','Grip','Knurl','B3F','Actuator')) or 'Grip PCB' in n,n
    return 'boards'

groups={}
for o in list(s.objects):
    if o.type in ('CAMERA','LIGHT'):continue
    tag=classify(o)
    side=0 if tag not in ('smd','deck','keys','boards','caps','switches','shell') else (1 if o.location.x<0 else -1)
    if (tag,side) not in groups:
        pivot=b.data.objects.new(tag+{1:' L',-1:' R',0:''}[side],None)
        s.collection.objects.link(pivot)
        groups[tag,side]=pivot
    o.parent=groups[tag,side]
    if o.name.startswith('M2.'):
        length={'outer':8,'upper':12,'lower':12}[tag]
        axis=Vector((0,0,-1))
        b.ops.mesh.primitive_cylinder_add(vertices=18,radius=1.16,depth=length+.1,
            location=o.location+axis*(1.2+length/2))
        shaft=b.context.object
        shaft.name='M2.5 shank'
        shaft.parent=o.parent
        shaft.data.materials.append(b.data.materials['Nickel'])
# Add the mating ends missing from the simplified adapter envelopes.
# Port interiors are omitted, so each seated blade is concealed by its host.
def detail(tag,location,dimensions,material,fillet):
    b.ops.mesh.primitive_cube_add(size=1,location=location)
    o=b.context.object
    o.dimensions=dimensions
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.parent=groups[tag,0]
    o.name='USB contact detail'
    mod=o.modifiers.new('Radius','BEVEL')
    mod.width=fillet
    mod.segments=5
    o.data.materials.append(b.data.materials[material])
detail('plug',(-59,15,-5.25),(10.2,12,4.4),'Nickel',.35)
for y in (12,18):
    detail('plug',(-59,y,-3.04),(2.2,1.9,.08),'Midnight',.03)
detail('tail',(-118,33.9,-19.9),(8.3,6,2.4),'Nickel',1.05)
for tag,x,y,z in [('plug',-75,15,-2.74),('tail',-118,46,-18.39)]:
    detail(tag,(x,y,z),(5,1,.1),'Tangerine',.04)
# Illustrate the three retaining strips, omitting their folded ends.
for gx in (-54,0,49):
    b.ops.mesh.primitive_cube_add(size=1,location=(gx,-42.7,-21.74))
    strip=b.context.object
    strip.name='Saddle tape'
    strip.dimensions=(6.35,8.65,.13)
    strip.data.materials.append(b.data.materials['Tangerine'])
    if ('tape',0) not in groups:
        groups['tape',0]=b.data.objects.new('tape',None)
        s.collection.objects.link(groups['tape',0])
    strip.parent=groups['tape',0]
# Keep the flexible tail attached while the tablet slides the last 12 mm.
ffc=b.data.objects['FFC USB 3560']
# Transport the width along the centerline and distribute residual twist.
def ribbon_frame(points):
    tangents=[(points[min(i+1,120)]-points[max(0,i-1)]).normalized() for i in range(121)]
    widths=[Vector((0,1,0))]
    for a,c in zip(tangents,tangents[1:]):
        widths.append(a.rotation_difference(c)@widths[-1])
    end=Vector((1,0,0))
    angle=atan2(tangents[-1].dot(widths[-1].cross(end)),widths[-1].dot(end))
    if abs(angle)>pi/2:angle-=pi if angle>0 else -pi
    for i,(w,t) in enumerate(zip(widths,tangents)):
        width=Quaternion(t,angle*i/120)@w
        for sign in (-1,1):
            yield points[i]+sign*5*width
verts=ffc.data.vertices
path=[(verts[i].co+verts[i+1].co)/2 for i in range(0,len(verts),2)]
for vert,co in zip(verts,ribbon_frame(path)):
    vert.co=co
for poly in ffc.data.polygons:poly.use_smooth=True
ffc.shape_key_add(name='Basis')
slack=ffc.shape_key_add(name='Tail clear of socket')
for i,v in enumerate(path):
    u=max(0,min(1,(i-64)/38))
    v.y+=12*u*u*(3-2*u)
for v,co in zip(slack.data,ribbon_frame(path)):
    v.co=co

# Deform only the appropriate end of each wire during insertion and closure.
wire_keys=[]
for wire in [o for o in s.objects if o.name.startswith(('Bus ','Local '))]:
    wire.shape_key_add(name='Rest')
    for tag in ('carrierplug','deckplug'):
        if wire.name.startswith('Local shoulder') and tag=='carrierplug':continue
        key=wire.shape_key_add(name=tag,from_mix=False)
        key.slider_min=-1
        points=list(key.data)
        if tag=='deckplug':points.reverse()
        for j,point in enumerate(points[:5]):
            for co in (point.co,point.handle_left,point.handle_right):
                co.z+=(40,40,30,15,4)[j]
        wire_keys.append((tag,key))
    if wire.name.startswith('Bus '):
        key=wire.shape_key_add(name='Clear saddle lips',from_mix=False)
        for point in key.data:
            if -78.1 < point.co.x < 69.1:
                for co in (point.co,point.handle_left,point.handle_right):
                    co.z-=7.5 if -60<point.co.x<60 else 0
        wire_keys.append(('saddle',key))
O=(0,0,0)
H=(0,0,-4000)
def up(z):return (0,0,z)
def along(y):return (0,y,0)
def rig(x,y,z,tilt,yaw,width):
    cam.rotation_euler=Euler((radians(tilt),0,radians(yaw)))
    cam.location=Vector((x,y,z))+cam.rotation_euler.to_matrix()@Vector((0,0,600))
    cam.data.ortho_scale=width
def angle(t,y,w):return (-7,-10,-6,t,y,w)
allparts={key:O for key,side in groups}
base=dict.fromkeys('shell caps switches cpu retention loom smd deckplug carrierplug deck boards keys outer bottom lower tape'.split(),O)
unlatched=base.copy()
base.update(shoe=O,spring=O,upper=O,catch=O)
seated=dict(base,tablet=O,plug=O,tail=along(12),film=O)
closed=dict(seated,top=O,upper=O)
ready=dict(base,top=O,upper=O)
timeline=[]
frame=1

def shot(seconds,title,description,start,end,parts,moves=None,spacing=0,bend=(0,0)):
    global frame
    count=round(seconds*fps)
    finish=frame+count-1
    timeline.append([frame,finish,title,description])
    s.timeline_markers.new(title,frame=frame)
    for f,view in [(frame,start),(finish,end)]:
        rig(*view)
        cam.keyframe_insert('location',frame=f)
        cam.keyframe_insert('rotation_euler',frame=f)
        cam.data.keyframe_insert('ortho_scale',frame=f)
    for (tag,side),pivot in groups.items():
        path=(moves or {}).get(tag,[])
        fixed=parts.get(tag,H)
        for t,xyz in [(0,path[0][1] if path else fixed),*path,(1,path[-1][1] if path else fixed)]:
            pivot.location=Vector(xyz)+Vector((spacing*side,0,0))
            pivot.keyframe_insert('location',frame=frame+round((count-1)*t))
    for spring in [o for o in s.objects if o.name.startswith('Latch spring')]:
        free=spring.data.shape_keys.key_blocks['Free']
        pressed=spring.data.shape_keys.key_blocks['Released']
        path=(moves or {}).get('catch',[])
        for t,pos in [(0,path[0][1] if path else O),*path,(1,path[-1][1] if path else O)]:
            free.value=1 if title in ('Seat both springs','Load the buttons') else max(0,min(1,pos[2]/.85))
            pressed.value=max(0,min(1,-pos[2]/2))
            for key in (free,pressed):key.keyframe_insert('value',frame=frame+round((count-1)*t))
    for tag,key in wire_keys:
        if tag=='saddle':
            for t,v in [(0,1),(.62,1),(.94,0),(1,0)]:
                key.value=v if title=='Attach the lower rail' else 0
                key.keyframe_insert('value',frame=frame+round((count-1)*t))
            continue
        path=(moves or {}).get(tag,[])
        fixed=parts.get(tag,O)
        for t,pos in [(0,path[0][1] if path else fixed),*path,(1,path[-1][1] if path else fixed)]:
            key.value=pos[2]/40 if pos!=H else 0
            key.keyframe_insert('value',frame=frame+round((count-1)*t))
    for t,value in [(0,bend[0]),(.14,bend[0]),(.84,bend[1]),(1,bend[1])]:
        slack.value=value
        slack.keyframe_insert('value',frame=frame+round((count-1)*t))
    frame=finish+1

def move(p,q=O):return [(.14,p),(.84,q)]
if film=='assembly':
    shot(2.2,'Tab5 gamepad','Two identical A6 Grip boards with onboard I/O and ADCs share one five-wire bus.',
         angle(35,21,454),angle(26,7,414),allparts)
    shot(2.7,'Fit the shoulder buttons','Feed the four plungers through the shells from inside.',
         (-7,31,3,34,-9,252),(-7,30,0,23,0,230),{'shell':O},
         {'caps':[(.08,(0,-23,28)),(.48,along(-23)),(.58,along(-23)),(.88,O)]},68)
    shoulders=dict(shell=O,caps=O)
    shot(3.5,'Slide in the shoulder boards','Hold plungers out. Lower both ends into the slots with switches facing the buttons.',
         (-7,32,1,43,-7,180),(-7,33,-5,21,0,154),shoulders,
         {'switches':[(.12,up(24)),(.84,O)]},68)
    shot(2.5,'Check the stops','Seat both ends. Leave the old screw holes empty. Keep wires away from the slots.',
         (-118,34,-9,26,-19,79),(-118,34,-9,10,-5,67),dict(shoulders,switches=O))
    shot(4.0,'Mount the carrier','Lower into the heel. Slide under the ledges toward USB, clear of all three bosses.',
         (-118,-2,-14,21,-12,179),(-118,15,-18,10,-4,131),dict(shoulders,switches=O),
         {'cpu':[(.08,(0,-39,32)),(.42,(0,-39,1.3)),(.8,up(1.3)),(.95,O)]})
    shot(3.6,'Fasten the carrier','Fit three M2 × 4 mm screws with a 1.5 mm hex key. Snug gently before plugging in.',
         (-118,20,-18,17,-6,103),(-118,20,-19,4,0,87),dict(shoulders,switches=O,cpu=O),
         {'retention':[(.08,up(26)),(.55,up(3)),(.87,O)]})
    shot(2.5,'Inspect the deck tabs','These two narrow ribs keep the shoulder board seated. Clear any support material.',
         (-118,35,-2,138,-14,90),(-118,35,-2,156,0,69),{'deck':O})
    shot(3.8,'Populate the rear pads','Align both dots to pin 1. Solder the six rear parts before the through-hole controls.',
         (-121,4.5,-10,164,-5,104),(-121,4.5,-10,180,0,96),dict(boards=O),
         {'smd':move(up(-10))})
    shot(2.6,'Load the face buttons','Underside view. Fit five captive plungers in each deck.',
         (-7,-10,-9,147,-7,344),(-7,-10,-6,167,0,328),{'deck':O},
         {'keys':move(up(-38))},68)
    shot(3.6,'Seat the Grip boards','JP1 left 1–2, right 2–3. Rotate the right board. Lower each PCB over six locating pins.',
         (-7,-9,-13,145,12,348),(-7,-9,-9,160,0,329),dict(deck=O,keys=O),
         {'boards':move(up(-31)),'smd':move(up(-31))},68)
    decks=dict(deck=O,keys=O,boards=O,smd=O)
    shot(2.8,'Check the locating pins','Support the deck face down. All six posts must touch. Keep the board seated.',
         (-118,1,-8,143,5,168),(-118,4,-8,162,-7,136),decks)
    shot(3.2,'Plug in the grip leads','Use five pre-crimped wires at J1. Plug the trimmed shoulder pigtail into J2.',
         (-7,-4,-15,161,6,399),(-7,-4,-15,154,-4,382),dict(decks,loom=O),
         {'deckplug':move(up(-13))})
    open_case=dict(shell=O,caps=O,switches=O,cpu=O,retention=O,loom=O,deckplug=O,carrierplug=O)
    shot(3.4,'Connect the carrier','Fit the 2-inch PH leads to J1 and the 12-inch leads to J2. Check pin 1 at each end.',
         (-117,15,-10,31,-12,184),(-117,13,-14,12,0,162),open_case,
         {'carrierplug':move(up(14))})
    shot(4.0,'Dress the left harness','Loop J1 outward. Route the shoulder wires below the ledges. Keep all seats clear.',
         (-117,2,-14,31,-9,164),(-117,0,-14,5,0,171),open_case)
    shot(3.3,'Route the five wires','Use two layers in the slots. Leave slack at the right heel. Keep all five wires loose.',
         (-7,-21,-9,31,5,371),(-7,-24,-12,9,0,356),open_case)
    shot(3.2,'Inspect the rear supports','Nine ledges support each Grip PCB. Clear all wiring and check the stick supports.',
         (-118,-5,-7,20,-9,170),(-118,-4,-8,4,3,166),open_case)
    shot(3.6,'Close both grips','Hold the boards on their pins. Align the shoulder tabs. Close both seams by hand.',
         (-7,-6,9,51,5,406),(-7,-8,0,32,-7,417),dict(unlatched,outer=H,lower=H,bottom=H,tape=H),
         {key:move(up(11)) for key in ('deck','boards','keys','smd','deckplug')})
    shot(2.4,'Fasten the outer corners','Install four M2.5 × 8 mm screws. Leave the inner holes free.',
         angle(28,-9,436),angle(13,0,402),dict(unlatched,lower=H,bottom=H,tape=H),
         {'outer':move(up(47))})
    bare=dict(unlatched,bottom=H,lower=H,tape=H)
    shot(2.8,'Seat both springs','Fit one LC016A01S into each deep round pocket. Keep the grips face up.',
         (-96,30,6,39,17,87),(-96,30,3,25,8,62),bare,{'spring':move(up(16))})
    shot(2.6,'Load the buttons','Cup down over the spring. Keep the orange nose facing up.',
         (-96,30,6,36,10,77),(-96,30,6,24,4,62),dict(bare,spring=O),
         {'catch':move(up(15),up(.85))})
    shot(3.2,'Fit the dovetails','Seat each locating stud in the small recess. Hold the blocks down against the springs.',
         (-96,31,9,33,-12,90),(-96,32,4,19,6,70),dict(bare,spring=O),
         {'shoe':[(.1,up(19)),(.64,up(.85)),(.85,O)],'catch':[(.64,up(.85)),(.85,O)]})
    shot(3.3,'Secure the fixed blocks','One M2.5 × 12 mm screw per block. Leave these installed when removing the tablet.',
         (-96,33,9,27,7,105),(-96,34,4,12,0,78),dict(bare,spring=O,shoe=O,catch=O),
         {'upper':move(up(21))})
    shot(2.9,'Attach the lower rail','Hold wires clear of the guides. Slide the rail home. Fit two M2.5 × 12 mm screws.',
         (-7,-33,0,36,4,399),(-7,-25,0,22,-4,389),dict(base,tape=H),
         {'bottom':[(.08,along(-39)),(.6,O)],'lower':[(.08,(0,-39,31)),(.6,up(31)),(.9,O)]})
    shot(4.0,'Secure the bus','Seat 3 wires near the rail and 2 above. Tape across each saddle. Check for pinching.',
         (0,-42,-18,156,-4,111),(0,-42,-18,139,4,78),base,{'tape':move(up(-9))})
else:
    shot(3.1,'Press both releases','Power off and unplug USB-C. Press both orange buttons below the slot roof.',
         (-7,29,7,28,2,310),(-96,30,7,19,0,79),ready,{'catch':move(O,up(-2))})
    shot(3.4,'Slide the rail away','Slide toward the shoulders. Let go once clear. Leave both dovetails in place.',
         (-7,29,5,25,0,315),(-7,23,0,12,0,397),ready,
         {'top':[(.1,O),(.55,along(13)),(.92,along(48))],
          'catch':[(.55,up(-2)),(.65,O)]})

# Insertion. Both adapters travel together until the last part of the slide.
raised=(0,12,46)
start=(-24,12,46)
high=dict(base,tablet=raised)
shot(2.9,'Connect USB-A','Fit the battery first. Plug the ribbon adapter into the left edge of the powered-off Tab5.',
     (-68,23,40,33,-21,240),(-68,24,40,18,-8,222),high,
     {key:move(start,raised) for key in ('film','tail','plug')})
shot(2.7,'Lower the Tab5','Keep the battery toward the back and leave the USB-C end clear.',
     (-7,0,20,59,15,424),(-7,-2,0,39,8,416),base,
     {key:move(raised,along(12)) for key in ('tablet','plug','film','tail')})
shot(2.6,'Seat the lower edge','Slide the frame into the channel. Check that the USB plug carries no load.',
     (-7,-4,0,19,-8,391),(-7,-5,0,9,0,380),seated,
     {key:move(along(12)) for key in ('tablet','plug','film')},bend=(0,1))
shot(3.1,'Refit the upper rail','Start both channels together. Slide the rail onto the dovetails without twisting.',
     (-7,31,5,24,2,368),(-7,32,6,18,0,290),seated,{'top':move(along(48),along(13))},bend=(1,1))
shot(3.2,'Engage the latches','Slide to the stops. The entry ramps depress the buttons until the holes line up.',
     (-96,36,7,34,-16,95),(-96,32,5,14,-4,77),seated,
     {'top':[(.08,along(13)),(.26,along(10.1)),(.52,along(6.5)),(.8,O)],
      'catch':[(.26,O),(.52,up(-1.65)),(.8,up(-1.65)),(.9,O)]},bend=(1,1))
shot(2.5,'Verify both locks','Both orange buttons must rise. Tug the rail gently before lifting the controller.',
     (-7,29,4,13,0,256),(-7,10,4,22,0,375),closed,bend=(1,1))
shot(2.9,'Connect USB-C','Plug into the left grip. Leave slack in the ribbon and check for pinching.',
     (-104,40,-15,-119,-9,154),(-104,43,-16,-138,4,158),closed,
     {'tail':move(along(12))},bend=(1,0))
shot(2.7,'Check the battery bay','Confirm the pack clears the rail and the ribbon is free.',
     (-7,-3,-13,157,9,445),(-7,-3,-13,176,0,406),dict(allparts,screen=H))
shot(2.8,'Ready for a fit check','Power on the Tab5 and start your USB host app.',
     angle(32,-13,451),angle(17,5,408),allparts)
# Stop the outgoing camera velocity at cuts, including the 180 degree flips.
for obj in [cam,cam.data,*groups.values(),ffc.data.shape_keys,*[o.data.shape_keys for o in s.objects if o.name.startswith('Latch spring')],*set(k.id_data for _,k in wire_keys)]:
    anim=obj.animation_data
    bag=anim.action.layers[0].strips[0].channelbag(anim.action_slot)
    for curve in bag.fcurves:
        for pt in curve.keyframe_points:
            pt.handle_left_type=pt.handle_right_type='FREE'
            pt.handle_left.y=pt.handle_right.y=pt.co.y
        curve.update()
s.frame_start=1
s.frame_end=frame-1
s.frame_set(1)
(out/'shots.json').write_text(json.dumps(timeline),encoding='utf8')
if 'check' in args:
    from mathutils.bvhtree import BVHTree
    from itertools import combinations
    names=['Tab5','NP-F550','North','South','Left tub','Right tub','USB A 4109','USB C 4108','Power','Lock','FFC USB 3560']
    contacts=[]
    springs=[o for o in s.objects if o.name.startswith('Latch spring')]
    buttons=[o for o in s.objects if o.name.startswith('Latch button')]
    assert len(springs)==len(buttons)==2
    for first,last,title,_ in timeline:
        if title in ('Seat both springs','Load the buttons','Fit the dovetails','Secure the fixed blocks',
                     'Press both releases','Slide the rail away','Engage the latches','Verify both locks'):
            # Check the animated pitch against the moving cup, including the
            # transition from free length to preload as the blocks go on.
            for f in range(first,last+1):
                s.frame_set(f)
                for spring in springs:
                    keys=spring.data.shape_keys.key_blocks
                    length=5.5+.85*keys['Free'].value-2*keys['Released'].value
                    if title in ('Seat both springs','Load the buttons'):
                        assert abs(length-6.35)<.001,(title,f,length)
                        continue
                    button,=[o for o in buttons if abs(o.matrix_world.translation.x-spring.matrix_world.translation.x)<.01]
                    span=button.matrix_world.translation.z+.25-spring.matrix_world.translation.z
                    assert abs(length-span)<.01,(title,f,length,span)
                    assert 3.49<=length<=6.36,(title,f,length)
        if title in ('Mount the carrier','Fasten the carrier'):
            # Intentional contacts at the boss seat and tapped threads are checked
            # separately against the blind pilot depths in clearance.py.
            fasten=title=='Fasten the carrier'
            screws=[o for o in s.objects if o.name.startswith('Carrier M2')]
            board=[o for o in s.objects if o.name.startswith(('Carrier','XIAO','4k7','PH carrier')) and o not in screws]
            fixed=[o for o in s.objects if o.name.startswith(('Left tub','Left Shoulder PCB'))]
            assert len(screws)==6 and len(board)>=8
            print('Checking',title,flush=True)
            for f in range(first,last+1):
                s.frame_set(f)
                deps=b.context.evaluated_depsgraph_get()
                def surface(o):
                    # Lift the incoming PCB or heads 10 microns to allow face contact.
                    lift=.01 if (not fasten and o.name=='Carrier') or 'M2 head' in o.name else 0
                    offset=Vector((0,0,lift))
                    return BVHTree.FromPolygons(
                        [o.matrix_world@v.co+offset for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
                mesh={o.name:surface(o.evaluated_get(deps)) for o in board+fixed+screws}
                for a in (screws if fasten else board):
                    for c in (board+fixed if fasten else fixed):
                        if c.name=='Left tub' and 'shank' in a.name:continue
                        if mesh[a.name].overlap(mesh[c.name]):contacts.append((title,f,a.name,c.name))
            continue
        if title not in ['Press both releases','Engage the latches','Verify both locks','Connect USB-A','Lower the Tab5','Seat the lower edge','Refit the upper rail','Connect USB-C','Slide the rail away','Attach the lower rail']:continue
        print('Checking',title,flush=True)
        for f in range(first,last+1):
            s.frame_set(f)
            deps=b.context.evaluated_depsgraph_get()
            trees={}
            for n in names:
                o=b.data.objects[n].evaluated_get(deps)
                if o.matrix_world.translation.z < -500:continue
                trees[n]=BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
            # The fixed blocks stay installed while the rail or tablet moves.
            for o in s.objects:
                if not o.name.startswith(('Dovetail','Latch button','Latch spring')):continue
                obj=o.evaluated_get(deps)
                tree=BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],
                                            [p.vertices[:] for p in obj.data.polygons])
                for n in ('North','Tab5','USB A 4109','USB C 4108','FFC USB 3560','NP-F550'):
                    if n in trees and tree.overlap(trees[n]):contacts.append((title,f,o.name,n))
            # The cross-grip bundle moves away from the saddles until the rail is seated.
            if title=='Attach the lower rail':
                bus={}
                for wire in s.objects:
                    if not wire.name.startswith('Bus '):continue
                    o=wire.evaluated_get(deps)
                    mesh=o.to_mesh()
                    bus[wire.name]=BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],
                                                         [p.vertices[:] for p in mesh.polygons])
                    o.to_mesh_clear()
                assert len(bus)==5
                for name,tree in bus.items():
                    for n in ('South','Left tub','Right tub'):
                        if tree.overlap(trees[n]):contacts.append((title,f,name,n))
                for a,c in combinations(bus,2):
                    if bus[a].overlap(bus[c]):contacts.append((title,f,a,c))
            for a,c in combinations(trees,2):
                if {a,c}<={'Tab5','Power','Lock','NP-F550','USB A 4109'}:continue
                if 'FFC' in c and a.startswith('USB'):continue
                if trees[a].overlap(trees[c]):contacts.append((title,f,a,c))
    assert not contacts,contacts[:12]
    s.frame_set(1)
    if 'save' in args:
        b.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
elif 'preview' in args:
    s.render.resolution_percentage=40
    for first,last,*_ in timeline:
        for f in (first,(first+last)//2,last):
            s.frame_set(f)
            s.render.filepath=str(out/('p%04d.png'%f))
            b.ops.render.render(write_still=True)
else:
    b.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
    if 'render' in args:
        if 'intro' in args:
            assert film=='docking'
            s.frame_end=timeline[1][1]
        if 'steps' in args:
            first,last=map(int,args[args.index('steps')+1:args.index('steps')+3])
            s.frame_start=timeline[first-1][0]
            s.frame_end=timeline[last-1][1]
        b.ops.render.render(animation=True)
