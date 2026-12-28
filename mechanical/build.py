"""Run in Blender background mode. Millimetres, glass at Z=0."""
import bpy as b, math as m, bmesh, json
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
quick=root/'mechanical/quick'
quick.mkdir(exist_ok=True)
def export(o,folder=root/'mechanical/print'):
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00015)
    bm.to_mesh(o.data);o.data.update()
    assert len(bm.faces) and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0,o.name
    bm.free();active(o)
    b.ops.wm.stl_export(filepath=str(folder/(o.name+'.stl')),export_selected_objects=True)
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
# A5.5 permanent keys. The top two case screws never come out for docking.
def profile_solid(name,section,lo,hi,axis,material):
    # Sweep an ordered, planar XZ or YZ polygon.
    verts=[(a,d,z) if axis=='Y' else (d,a,z) for d in (lo,hi) for a,z in section]
    count=len(section)
    faces=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
    for i in range(count):
        j=(i+1)%count
        faces.append((j,i,i+count,j+count))
    mesh=b.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces);mesh.update()
    bm=bmesh.new();bm.from_mesh(mesh)
    if bm.calc_volume(signed=True)<0:bm.faces.ensure_lookup_table();bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free()
    o=b.data.objects.new(name,mesh);s.collection.objects.link(o)
    return finish(o,name,material)
def key_shape(x,slot=False):
    levels=[(-.5,5.2),(3.3,5.2),(7.1,7.05),(8.7,7.05)] if slot else [(2,4.8),(3.4,4.8),(7.2,6.6),(8.4,6.6)]
    section=[(x+r,z) for z,r in levels]+[(x-r,z) for z,r in reversed(levels)]
    return profile_solid('Socket cut' if slot else 'Dovetail',section,20 if slot else 21.8,43.35 if slot else 43,'Y',face)
def coil(x):
    # LC016A01S. End turns close up at the seats. Morph the pitch only.
    N=336
    def helix(t,L):
        a=2*m.pi*t
        z=.205+.41*min(1,t)+max(0,min(1,(t-1)/4.99))*(L-1.23)+.41*max(0,t-5.99)
        return Vector((1.32*m.cos(a),1.32*m.sin(a),z))
    coords=[];faces=[]
    for i in range(N+1):
        t=i*6.99/N
        for j in range(10):
            a=j*m.pi/5
            offset=Vector((m.cos(2*m.pi*t)*m.cos(a),m.sin(2*m.pi*t)*m.cos(a),m.sin(a)))*.205
            coords.append(helix(t,5.5)+offset)
            if i:
                u=(i-1)*10+j;v=(i-1)*10+(j+1)%10
                faces.append((u,u+10,v+10,v))
    mesh=b.data.meshes.new('LC016A01S')
    mesh.from_pydata(coords,[],faces);mesh.update()
    o=b.data.objects.new('Latch spring',mesh);s.collection.objects.link(o)
    o.location=(x,30,.25)
    finish(o,'Latch spring',metal)
    o.shape_key_add(name='Basis')
    for name,L in [('Released',3.5),('Free',6.35)]:
        key=o.shape_key_add(name=name,from_mix=False)
        key.value=0
        for i,v in enumerate(key.data):
            t=(i//10)*6.99/N
            v.co.z+=helix(t,L).z-helix(t,5.5).z
def latch(rail,x):
    # Ramped mouth cams the nose down on entry. Flat reverse shoulder locks.
    shell=box('Receiver',(x,33.5,6.5),(18.8,25,8.3),body,.65)
    boolean(rail,shell,'UNION')
    boolean(rail,box('Ramp hood',(x,23.3,10.8),(10.6,4.6,2.8),body,.55),'UNION')
    boolean(rail,key_shape(x,True))
    boolean(rail,profile_solid('Entry ramp',[(20,8),(26,8),(26,8.7),(21,11),(20,11.46)],x-3.7,x+3.7,'X',body))
    boolean(rail,cyl('Lock opening',(x,30,10.5),3.1,5))
    b.ops.mesh.primitive_cone_add(vertices=64,radius1=3.1,radius2=7.5,depth=1.2,location=(x,30,10.8))
    boolean(rail,b.context.object)
    shoe=key_shape(x)
    boolean(shoe,cyl('Datum stud',(x,24.1,1.6),1.55,1.6,face),'UNION')
    boolean(shoe,cyl('Button well',(x,30,4),3.75,6))
    boolean(shoe,cyl('Guide',(x,30,7.5),2.85,4))
    boolean(shoe,cyl('Case clearance',(x,39,5),1.5,10))
    boolean(shoe,cyl('Head clearance',(x,39,6.85),2.65,6))
    button=cyl('Latch button',(x,30,5.5),3.45,3,orange,.12)
    boolean(button,cyl('Nose',(x,30,8.45),2.6,3.5,orange,.16),'UNION')
    boolean(button,cyl('Spring cup',(x,30,4.25),1.85,3))
    coil(x)
    if x<0:
        for o in (shoe,button):
            export(o);export(o,quick)

battery_x=36.3
for d,n in [(1,'North'),(-1,'South')]:
    rail=box(n,(-7,d*42,-6),(165.4,8,17),body,.82)
    boolean(rail,box('slot',(-7,d*37.4,-6),(170,6,12.8)))
    if d==1:
        # Access to lock and power, and clearance behind the installed NP-F550.
        for center,w in [(-47,17),(-11,19)]:
            boolean(rail,box('button window',(center,43,-6),(w,13,10),body,1.8))
        boolean(rail,box('rear clearance',(battery_x,36,-14),(44,8.5,6),body,.6))
    else:
        # Rear saddles for two layers of separated 24 AWG wires, tape across lips.
        for gx in (-54,0,49):
            boolean(rail,box('bed',(gx,-42.7,-15.1),(7,7.4,2.4),body,.28),'UNION')
            for gy in (-46.4,-39):
                boolean(rail,box('fence',(gx,gy,-18.45),(7,1.15,6.45),body,.22),'UNION')
        for dx in range(-9,10,3):
            boolean(rail,box('sound',(battery_x+dx,-43,-5.25),(1.9,12,7.6),body,.85))
    for k in (-1,1):
        shift=-14 if k<0 else 0
        boolean(rail,box('stop',(k*70.1+shift/2,d*39,-6),(11.2-shift,4,13.4)),'UNION')
        bolt=k*(82 if d==1 else 85)+shift
        y=39 if d==1 else -51
        boolean(rail,box('root',(k*72+shift,d*40,1.7),(6.3,9,5),body,.45),'UNION')
        if d==1:
            latch(rail,bolt)
            continue
        lug=rounded('lug',k*(78 if d==1 else 79.5)+shift,39 if d==1 else -47,4.30,
                    18 if d==1 else 21,10 if d==1 else 17,4.6,4.5,body)
        soften(lug,.75)
        boolean(rail,lug,'UNION')
        boolean(rail,cyl('clear',(bolt,y,4),1.55,11))
        boolean(rail,cyl('counterbore',(bolt,y,6.85),2.65,6))
    export(rail)
    export(rail,quick)
    box('Edge stripe',(0,d*44,2.53),(112,.55,.12),orange,.05)
tablet=rounded('Tab5',0,0,-6,128,80,12,4,light)
boolean(tablet,box('Battery well',(battery_x,3.5,-10),(40.4,76,10),body,.8))
box('Power',(-11,40,-5.6),(9.6,1.2,4.2),light,.55)
box('Lock',(-47,40,-6),(6,1.2,5.2),orange,.48)
for dx in range(-9,10,3):box('Speaker',(battery_x+dx,-40,-5.25),(1.55,.3,6.2),black,.14)
# Approximate back panel details, located from C145 housing features.
rounded('Rear inset',-23,-1,-12.12,64,60,.25,4,body)
rounded('M-Bus',-37,0,-12.46,14,37,.72,1,black)
for u in (-40,-34):
    for j in range(15):box('Contact',(u,-14+j*2,-12.87),(2.3,1,.18),metal)
for x1 in (-59,12,60):
    for y1 in (-36,36):cyl('Case screw',(x1,y1,-12.08),1.6,.22,metal)

rounded('Bezel',0,0,.04,126.6,78.6,.12,3.5,black)
rounded('LCD',0,0,.12,110.7,62.3,.09,1,glass)
# The 71 mm dimension runs across the tablet's *short* dimension.
box('NP-F550',(battery_x,2.4,-16.35),(38.4,70.8,20.7),black,2.1)
for i in (-1,1):
    box('Battery seam',(battery_x+i*17,2.4,-26.45),(.45,65,.5),face,.18)
for t1,y1,size in [('NP-F550',8,4),('7.4 V    /    2000 mAh',2,2.45)]:
    a=label(t1,battery_x,y1,-26.74,size,light)
    a.rotation_euler.y=m.pi
for j in range(4):box('Pack mark',(battery_x+4.5-j*3,-4,-26.72),(1.7,1.3,.1),mint if j<3 else face)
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
seats=json.loads((root/'mechanical/seats.json').read_text())
for k,n in [(-1,'Left'),(1,'Right')]:
    shift=-14 if k<0 else 0
    x=104*k+shift
    def profile(inset):
        # CCW. Inner land stays straight at the rail, outside swells toward the heel.
        points=[]
        def arc(cx,cy,r,start):
            for i in range(17):
                q=(start+i*90/16)*m.pi/180
                points.append((k*(cx+(r-inset)*m.cos(q)),cy+(r-inset)*m.sin(q)))
        arc(18,36,10,0)
        arc(-18,36,10,90)
        arc(-4,-49,24,180)
        arc(12,-51,22,270)
        for i in range(1,30):
            f=i/30
            points.append((k*(34-inset-6*f*f*(3-2*f)),-51+87*f))
        return points if k==1 else points[::-1]
    def loft(name,rings,material,palm=False):
        N=len(profile(0))
        points=[(u,v,z) for inset,z in rings for u,v in profile(inset)]
        faces=[tuple(reversed(range(N))),tuple(range(len(points)-N,len(points)))]
        for i in range(len(rings)-1):
            for j in range(N):
                a=i*N+j;b0=i*N+(j+1)%N
                faces.append((a,b0,b0+N,a+N))
        mesh=b.data.meshes.new(name);mesh.from_pydata(points,[],faces);mesh.update()
        if palm:
            # Transverse slices keep the heel transition independent of PCB clearances.
            bm=bmesh.new();bm.from_mesh(mesh)
            for v in range(-21,-54,-3):
                bmesh.ops.bisect_plane(bm,geom=list(bm.edges)+list(bm.faces),
                                       plane_co=(0,v,0),plane_no=(0,1,0),dist=0.00001)
            for vert in bm.verts:
                f=max(0,min(1,(-vert.co.y-21)/32))
                vert.co.z-=8*f*f*(3-2*f)*max(0,min(1,(-vert.co.z-15)/6))
            bm.to_mesh(mesh);bm.free();mesh.update()
        obj=b.data.objects.new(name,mesh);s.collection.objects.link(obj);obj.location=(x,0,0)
        return finish(obj,name,material)
    def back(wall,top):
        r=9.5-wall
        return [(wall+r*(1-m.sin(i*m.pi/32)),-21.5-r*m.cos(i*m.pi/32)) for i in range(17)]+[(wall,top)]
    tub=loft(n+' tub',back(0,-1),body,True)
    # Split the fit model on the flat deck joint. Let the slicer make sparse infill.
    palm=tub.copy();palm.data=tub.data.copy();s.collection.objects.link(palm)
    palm.name=n+' palm'
    boolean(tub,loft('cavity',back(3,3),body,True))
    lid=loft(n+' deck',[(0,-1)]+[(2.3*(1-m.cos(i*m.pi/20)),-.3+2.3*m.sin(i*m.pi/20)) for i in range(11)],face)
    dummy=lid.copy();dummy.data=lid.data.copy();s.collection.objects.link(dummy)
    dummy.name=n+' controls'
    for outer,dy in [(False,39),(True,39),(False,-51),(True,-51)]:
        u=x+k*((22 if dy>0 else 24) if outer else (-22 if dy>0 else -19))
        if outer and dy<0:dy=-50.4
        # Top outer boss joins the sidewall. Lower bosses have feet on the deeper floor.
        ztop=-3.25 if outer else -1.08
        bottom=-27.7 if dy>0 else -37.1
        boolean(tub,cyl('boss',(u,dy,(ztop+bottom)/2),3.8,ztop-bottom,body),'UNION')
        boolean(tub,cyl('pilot',(u,dy,-5.6),1.06,12))
        if outer:
            boolean(lid,cyl('collar',(u,dy,-1.7),3.72,2.95,face),'UNION')
            boolean(lid,cyl('counterbore',(u,dy,2.35),2.65,6))
        boolean(lid,cyl('clear',(u,dy,0),1.5,9))
        if not outer:
            boolean(palm,cyl('rail pilot',(u,dy,-6),1.06,12))
            boolean(dummy,cyl('rail clearance',(u,dy,0),1.5,9))
        if not outer and dy>0:
            for cover in (lid,dummy):
                boolean(cover,cyl('Spring seat',(u,30,1.625),1.85,2.75))
                boolean(cover,cyl('Key seat',(u,24.1,1.8),1.8,2.4))
        seat=-.65 if outer else 3.85
        cyl('M2.5',(u,dy,seat+1.25),2.25,2.5,black,.4)
        box('Drive',(u,dy,seat+2.51),(2.3,.5,.06),face)
    # Lower interconnect and USB lead exits
    boolean(tub,box('cable',(77*k+shift,-42.7,-10),(9,8,24)))
    if k<0:
        boolean(tub,box('USB',(-118,44,-19.9),(19,12,9)))
        # A5.2. The fourth corner bears on a flat stop under the return loop.
        carrier=box('Carrier',(-118,20.7,-26),(38.1,30.48,1.6),green,.45)
        boolean(tub,box('support',(-130,14.35,-27.5),(5,5,1.4)),'UNION')
        for px,py in [(-130.7,27.05),(-105.3,27.05),(-105.3,15.62)]:
            boolean(tub,cyl('M2 boss',(px,py,-27.5),2.6,1.4),'UNION')
            boolean(tub,cyl('tap pilot',(px,py,-28.3),.8,3.4))
            boolean(carrier,cyl('M2 clearance',(px,py,-26),1.2,4))
            head=cyl('Carrier M2 head',(px,py,-24.2),1.9,2,metal,.12)
            b.ops.mesh.primitive_cylinder_add(vertices=6,radius=1.5/m.sqrt(3),depth=1.3,location=(px,py,-23.65))
            boolean(head,b.context.object)
            cyl('Carrier M2 shank',(px,py,-27.2),1,4,metal,.05)
        box('XIAO S3',(-118,25.78,-22.06),(17.8,21,1.2),green,.35)
        box('XIAO shield',(-118,22.78,-20.56),(12,12,1.8),metal,.25)
        box('XIAO port',(-118,33.98,-19.86),(9,7.3,3.2),metal,.45)
        for a in (-125.62,-110.38):
            box('XIAO header',(a,25.78,-23.93),(2.54,17.78,2.54),black,.2)
        box('4k7 INT',(-134.51,27.05,-23.8),(2.3,6.3,2.3),light,.55)
    # Universal PCB, rotated on the right.
    rot=-k
    pcb=box(n+' Grip PCB',(x,-5,-7.9),(42,74,1.2),green)
    mounts=[(u,v) for u in (-17,17) for v in (-33,33)]+[(-17,9),(17,9)]
    # A5.4: six shoulders seat the component face. Two diagonal datum
    # pins and four relieved pins use the existing unplated Grip holes.
    for mx,my in mounts:
        u,v=x+rot*mx,-5+rot*my
        boolean(lid,cyl('standoff',(u,v,-4),3.05,6.6,face),'UNION')
        radius=1.22 if (mx,my) in [(-17,33),(17,-33)] else 1.03
        boolean(lid,cyl('locator',(u,v,-7.7),radius,1.2,face,.14),'UNION')
        boolean(pcb,cyl('mount',(u,v,-8),1.45,4))
    # Shelves grow in from the side walls, above the wire runs. Leave the
    # underside of the bus slot open. The return web stays outside the PCB.
    for side,y,width,depth,start in seats[n]:
        f=max(0,min(1,(y+51)/87))
        wall=25 if side!=k else 31-6*f*f*(3-2*f)
        end=wall+1.15
        def shelf(a,z,height,label):
            boolean(tub,box(label,(x+side*(a+end)/2,y,z-height/2),(end-a,width,height)),'UNION')
        shelf(start,-8.5,depth,'rear seat')
        shelf(21.9,-2.2,6.7,'return web')
    # A5.3: slide the existing A3 board down from the deck side. Retain
    # both ends outside the plunger flanges. Keep the old holes unused.
    shoulder=box(n+' Shoulder PCB',(x,35.9,-9.5),(35,1.6,12),green)
    for sign in (-1,1):
        boolean(shoulder,cyl('mount',(x+sign*15.5,36,-9.5),1.45,5,side=True))
        # Each guide joins the wall and adjacent screw post without
        # obstructing its pilot. Leave a 2 mm floor below the slot.
        boolean(tub,box('guide',(x+sign*16.6,38.3,-9.45),(7.6,10.4,16.3)),'UNION')
        # Recess the outer guide for the deck's existing M2.5 collar.
        if sign==k:
            boolean(tub,cyl('collar relief',(x+sign*22,39,-1.625),3.97,3.25))
        # 2 mm channel with a flared entry at the deck seam.
        verts=[]
        for z,extra in [(-15.6,0),(-2.1,0),(-.9,.75)]:
            for a,v in [(11,34.85-extra),(17.75+extra,34.85-extra),
                        (17.75+extra,36.85+extra),(11,36.85+extra)]:
                verts.append((x+sign*a,v,z))
        faces=[(3,2,1,0),(8,9,10,11)]
        for i in range(8):
            j=i+1 if i%4!=3 else i-3
            faces.append((i,j,j+4,i+4))
        cut=b.data.meshes.new('slot')
        cut.from_pydata(verts,[],[f if sign>0 else f[::-1] for f in faces])
        cut.update()
        tool=b.data.objects.new('slot',cut);s.collection.objects.link(tool)
        boolean(tub,tool)
        boolean(lid,box('capture',(x+sign*14.9,35.85,-2),(3.6,1.4,2.6),face),'UNION')
    for j,u in enumerate((x-k*7,x+k*7)):
        boolean(palm,cyl('fixed shoulder',(u,46.75,-9.5),4.15,4.5,face,.55,True),'UNION')
        boolean(tub,cyl('shoulder',(u,44,-9.5),4.45,12,side=True))
        box('Shoulder B3F',(u,38.45,-9.5),(6,3.5,6),black,.3)
        cyl('Shoulder actuator',(u,40.6,-9.5),1.75,.8,metal,side=True)
        cap=cyl('Shoulder cap',(u,45.7,-9.5),4.15,6.6,orange if j else face,.55,True)
        boolean(cap,cyl('retainer',(u,42.1,-9.5),5.1,1.8,body,side=True),'UNION')
    sx,sy=x,-5+19*rot
    boolean(dummy,cyl('fixed stick',(sx,sy,3.78),7.5,4.7,black,1.4),'UNION')
    boolean(dummy,cyl('pad crown',(sx,sy,6.13),6,.5,black,.2),'UNION')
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
    ax,ay=x+5*rot,-5-13*rot
    for dx,dy,t in [(0,11,'Y'),(11,0,'B'),(0,-11,'A'),(-11,0,'X'),(0,0,'−' if k<0 else '+')]:
        u,v=(ax+dx,ay+dy) if dx or dy else (x-14*rot,-5-21*rot)
        boolean(dummy,cyl('fixed button',(u,v,3.25),4.15,3.5,black,.55),'UNION')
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
    # Print both broad joining faces on the bed, with the seam exactly at zero.
    palm.rotation_euler.x=m.pi
    palm.location.z=-1
    dummy.location.z=1
    for part in (palm,dummy):
        export(part,quick)
        b.data.objects.remove(part,do_unlink=True)
    export(tub);export(lid)
# Flexible harness, approximate low-profile overmould
box('USB A 4109',(-74,15,-5.25),(20,17,5),black,.6)
box('USB C 4108',(-118,45.3,-19.9),(17,17,3),black,.5)
# Approximate FFC service bend, 10 mm wide. Width follows each end connector.
def ribbon():
    path=[]
    nodes=[(-84,15,-5.25),(-90,15,-5.25),(-87,15,-18),(-85,20,-20),
           (-83,25,-22),(-82,48,-24),(-94,55,-23),
           (-106,62,-22),(-118,62,-19.9),(-118,53.8,-19.9)]
    for j in range(3):
        a,c,d,e=map(Vector,nodes[3*j:3*j+4])
        for i in range(41 if j==2 else 40):
            t=i/40
            path.append(a*(1-t)**3+c*(3*t*(1-t)**2)+d*(3*t*t*(1-t))+e*t**3)
    length=sum((u-v).length for u,v in zip(path,path[1:]))
    assert length<=90
    print('FFC length between exits',round(length,1))
    faces=[];v=[]
    for i,center in enumerate(path):
        tangent=(path[min(i+1,120)]-path[max(0,i-1)]).normalized()
        f=i/120
        direction=Vector((m.sin(f*m.pi/2),m.cos(f*m.pi/2),-.8*m.sin(f*m.pi)))
        width=(direction-tangent*direction.dot(tangent)).normalized()
        v.extend([center-width*5,center+width*5])
        if i:faces.append((2*i-2,2*i-1,2*i+1,2*i))
    mesh=b.data.meshes.new('FFC');mesh.from_pydata(v,[],faces);mesh.update()
    o=b.data.objects.new('FFC USB 3560',mesh);s.collection.objects.link(o)
    finish(o,o.name,black)
    o.modifiers.new('Film','SOLIDIFY').thickness=.18
ribbon()
# A5.1. Coordinates follow the switch-side KiCad datum, right board rotated 180 degrees.
blue=mat('ADC blue','126c97')
gold=mat('Contact gold','eda341',.3,.35)
before=set(s.objects)
rear=json.loads((root/'electrical/Grip/rear.json').read_text())
for ref,(px,py) in rear.items():
    # Right board rotated 180 degrees. Pin 1 is +X, -Y in board coordinates.
    x,y=125-px,py-42
    tag='SMD '+ref
    if ref.startswith('U'):
        w,h,z,count,pitch,span,length,width=(7.6,10.3,2.65,8,1.27,9.3,2,.60) if ref=='U3' else (3.1,3.1,1.1,5,.5,4.4,1.45,.30)
        box(tag,(x,y,-8.5-z/2),(w,h,z),black,.18)
        cyl(tag+' dot',(x-w*.32,y-h*.33,-8.51-z),w*.065,.04,orange)
        for side in (-1,1):
            for i in range(count):
                cy=y+pitch*(i-(count-1)/2)
                box(tag+' land',(x+side*span/2,cy,-8.54),(length,width,.08),gold,.025)
                box(tag+' lead',(x+side*(span+w)/4,cy,-8.69),((span-w)/2+.44,width*.76,.28),metal,.04)
    else:
        box(tag,(x,y,-9.02),(2,1.25,1.04),orange if ref[0]=='C' else black,.09)
        for side in (-1,1):
            box(tag+' end',(x+side*.92,y,-9.04),(.42,1.27,1.08),metal,.05)
box('Grip RN2',(123.2,1.16,-4.76),(2.49,22.81,5.08),blue,.24)
for v in (-29,-24):box('Grip filter',(120.73,v,-4.9),(4.6,2.6,4.8),orange,.3)
for src in [o for o in s.objects if o not in before]:
    o=src.copy();o.data=src.data.copy();s.collection.objects.link(o)
    o.location=(-14-src.location.x,-10-src.location.y,src.location.z)
    o.rotation_euler.z+=m.pi
for x,y in [(-101,11),(87,-21)]:
    for d in (-2,0,2):cyl('Selector pad',(x,y+d,-8.58),.77,.15,gold,.03)
    box('Selector bridge',(x,y+1,-8.85),(.8,2.45,.58),metal,.2)
# Top-entry PH mating pairs. Wire colors identify conductors in the drawings.
def header(name,x,y,z,count,vertical,d):
    w=(count-1)*2+3.9
    a,c=(4.5,w) if vertical else (w,4.5)
    box('PH '+name,(x,y,z+d*2.6),(a,c,5.2),light,.32)
    box('Plug '+name,(x,y,z+d*6.6),(a-.4,c-.5,2.8),face,.3)
header('carrier J1',-124.16,9.27,-25.2,5,False,1)
header('carrier J2',-108.92,9.27,-25.2,5,False,1)
header('left 5',-130.5,20,-8.5,5,True,-1)
header('right 5',116.5,-30,-8.5,5,True,-1)
header('left 3',-101,-27.5,-8.5,3,True,-1)
header('right 3',87,17.5,-8.5,3,True,-1)
# A5.2 nominal pre-crimp harness. Knots store world coordinates and cubic tangent handles in mm.
paths=json.loads((root/'mechanical/paths.json').read_text())
def wire(name,knots,color,start,end):
    pairs=[(Vector(p),Vector(t)) for p,t in knots]
    p,t=pairs[-1]
    tip=Vector(end)
    pairs.append((tip,(tip-p)/3))
    if start:
        p,t=pairs[0]
        pairs.insert(0,(Vector(start),(p-Vector(start))/3))
    cu=b.data.curves.new(name,'CURVE')
    cu.dimensions='3D';cu.bevel_depth=.75;cu.bevel_resolution=3;cu.resolution_u=16
    cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pairs)-1)
    for pt,(p,t) in zip(sp.bezier_points,pairs):
        pt.handle_left_type=pt.handle_right_type='FREE'
        pt.co=p;pt.handle_left=p-t;pt.handle_right=p+t
    o=b.data.objects.new(name,cu);s.collection.objects.link(o);cu.materials.append(color)
colors=(orange,mint,gold,black,mat('Interrupt','ad72ef'))
for i,col in enumerate(colors):
    d=i-2
    left=paths[f'B{i}'];right=paths[f'C{i}']
    _,y,z=left[-1][0]
    trunk=[((x,y,z),(1,0,0)) for x in (-78,-58,54,69)]
    wire('Bus '+['V33','SCL','SDA','GND','INT'][i],left+trunk+right,col,
         (-108.92+2*d,9.27,-17.2),(116.5,-30+2*d,-16.5))
    wire('Local left '+str(i+1),paths[f'L{i}'],col,
         (-124.16+2*d,9.27,-17.2),(-130.5,20-2*d,-16.5))
for i in range(3):
    for side,key,x in [('L','S',-118),('R','R',104)]:
        end=(-101,-25.5-2*i,-16.5) if side=='L' else (87,15.5+2*i,-16.5)
        wire('Local shoulder '+side+str(i+1),paths[key+str(i)],colors[3-i],None,end)
        cyl('Shoulder joint',(x,34.1,-6.96-2.54*i),.72,2.0,metal,.12,True)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(100,-265,470));cam=s.camera=b.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=360;cam.data.clip_end=2500
aim(cam,(-7,-4,-6))
s.world=b.data.worlds.new('Studio');s.world.color=(.48,.52,.63)
for p,e,w in [((-180,-150,310),1550000,210),((120,220,160),1150000,155),((0,-50,-280),900000,180)]:
    b.ops.object.light_add(type='AREA',location=p);o=b.context.object;o.data.energy=e;o.data.shape='DISK';o.data.size=w;aim(o,(0,0,0))
s.render.engine='CYCLES';s.cycles.samples=10;s.cycles.use_denoising=True
s.render.resolution_x=1600;s.render.resolution_y=940
s.render.film_transparent=True;s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath='//../renders/assembled.png'
# Inspect the assembled state, not the exploded render or overlay graphics.
from mathutils.bvhtree import BVHTree
b.context.view_layer.update()
mesh_objects=[o for o in s.objects if o.type=='MESH']
def bounds_tree(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
                                [p.vertices[:] for p in o.data.polygons])
trees={o:bounds_tree(o) for o in mesh_objects if not o.name.startswith(('Knurl','Tick','Axis','Grid','Keys'))}
def clear(a,b):
    one,two=bpy_objects[a],bpy_objects[b]
    assert not trees[one].overlap(trees[two]), f'Collision: {a} / {b}'
bpy_objects=b.data.objects
for obstacle in ('North','South','Left tub','Right tub','Tab5'):
    clear('NP-F550',obstacle)
for obstacle in ('Left tub','Left Grip PCB','Left Shoulder PCB'):
    if obstacle=='Left tub':
        # The PCB intentionally seats on the boss tops. Check just above contact.
        lifted=BVHTree.FromPolygons([carrier.matrix_world@v.co+Vector((0,0,.01)) for v in carrier.data.vertices],
                                     [f.vertices[:] for f in carrier.data.polygons])
        assert not lifted.overlap(trees[bpy_objects[obstacle]])
    else:clear('Carrier',obstacle)
    for o in trees:
        if o.name.startswith(('XIAO','4k7')):
            clear(o.name,obstacle)
for obstacle in ('Left tub','Left Shoulder PCB','North','Tab5','Left Grip PCB'):
    clear('FFC USB 3560',obstacle)
    clear('USB C 4108',obstacle)
for hand in ('Left','Right'):
    clear(hand+' Grip PCB',hand+' Shoulder PCB')
    grip=bpy_objects[hand+' Grip PCB']
    lifted=BVHTree.FromPolygons([grip.matrix_world@v.co+Vector((0,0,.01)) for v in grip.data.vertices],
                                [f.vertices[:] for f in grip.data.polygons])
    assert not lifted.overlap(trees[bpy_objects[hand+' tub']])
    clear(hand+' Shoulder PCB',hand+' deck')
for obstacle in ('Lock','Power','Tab5'):
    clear('North',obstacle)
clear('South','Tab5')
# Export measured assembly datums for comparison with KiCad's placement and drill exports.
def near(prefix,side):
    return [o for o in trees if o.name.split('.')[0]==prefix and o.location.x*side>0]
def datum(o,side):
    return [round(21-side*(o.location.x-(-118 if side<0 else 104)),3),
            round(37+side*(o.location.y+5),3)]
fit={}
for hand,side in [('left',-1),('right',1)]:
    fit[hand]={}
    for ref,tag in [('J1','PH '+hand+' 5'),('J2','PH '+hand+' 3'),
                    *[(ref,'SMD '+ref) for ref in rear],('JS1','Stem')]:
        obj,=near(tag,side)
        fit[hand][ref]=datum(obj,side)
    # Locate the actual underside tip circles of the six printed pins.
    lid=bpy_objects[hand.title()+' deck']
    tips=[lid.matrix_world@v.co for v in lid.data.vertices if abs((lid.matrix_world@v.co).z+8.3)<.001]
    centers=[]
    while tips:
        origin=tips[0]
        group=[p for p in tips if (p-origin).length<3]
        tips=[p for p in tips if (p-origin).length>=3]
        pt=sum(group,Vector())/len(group)
        centers.append([round(21-side*(pt.x-(-118 if side<0 else 104)),3),
                        round(37+side*(pt.y+5),3)])
    assert len(centers)==6,centers
    fit[hand]['mounts']=sorted(centers)
carrier=bpy_objects['Carrier']
fit['carrier']={ref:[round(19.05+o.location.x-carrier.location.x,3),
                     round(15.24+carrier.location.y-o.location.y,3)]
                for ref in ('J1','J2') for o in near('PH carrier '+ref,-1)}
fit['carrier']['mounts']=sorted([round(19.05+o.location.x-carrier.location.x,3),
                                round(15.24+carrier.location.y-o.location.y,3)]
                               for o in near('Carrier M2 head',-1))
(root/'build').mkdir(exist_ok=True)
(root/'build/grip-fit.json').write_text(json.dumps(fit))
# Preserve the mounting axes and keep the cross-grip loom outside the rear lip.
assert (bpy_objects['NP-F550'].location-Vector((36.3,2.4,-16.35))).length<.001
for o in trees:
    if o.name.startswith(('Selector','SMD ','PH right','Grip RN','Grip filter','Plug right')):
        hand='Left' if o.location.x<0 else 'Right'
        for part in (' tub',' deck',' Shoulder PCB'):clear(o.name,hand+part)
        if hand=='Left':
            clear(o.name,'Carrier')
            for q in trees:
                if q.name.startswith(('PH carrier','Plug carrier','XIAO')):clear(o.name,q.name)
    if o.name.startswith(('PH carrier','Plug carrier','Plug left','PH left')):
        for obstacle in ('Left tub','Left Grip PCB' if 'carrier' in o.name else 'Carrier'):clear(o.name,obstacle)
for o in s.objects:
    if o.name.startswith('Bus '):
        print(o.name,o.data.splines[0].calc_length())
        assert all(p.co.z < -16 for p in o.data.splines[0].bezier_points if abs(p.co.x)<91)

for name in ['01 Printed parts','02 Tablet and display','03 Left controls','04 Right controls','05 Wiring and carrier','06 Studio']:
    s.collection.children.link(b.data.collections.new(name))
for o in list(s.collection.objects):
    x,y,z=o.location
    if o.type in ('CAMERA','LIGHT'):idx=5
    elif o.name in ['North','South'] or o.name.endswith((' tub',' deck')):idx=0
    elif o.type=='CURVE' or o.name.startswith(('XIAO','4k7','FFC','Carrier','USB A','USB C')):idx=4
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
cam.location=(-7,-6,500);cam.rotation_euler=(0,0,0);render('front')
cam.location=(-55,210,-500);aim(cam,(-7,-6,-14));cam.data.ortho_scale=375;render('rear')
cam.location=(165,-430,330);aim(cam,(0,0,0));cam.data.ortho_scale=415
for o in s.objects:
    if o.type not in ('MESH','FONT','CURVE'):continue
    if o.name=='North' or (o.name.startswith('Edge stripe') and o.location.y>0):
        o.location.y+=23
        o.location.z+=26
    if o.type=='CURVE' or o.name.startswith(('FFC','USB A')):o.hide_render=True
    if abs(o.location.x)<76 and not o.name.startswith('Dovetail'):
        if o.name.startswith('USB A'):o.hide_render=True
        continue
    if o.name.startswith('Latch spring'):o.location.z+=39
    elif o.name.startswith('Latch button'):o.location.z+=44
    elif o.name.startswith('Dovetail'):o.location.z+=49
    elif o.name.startswith('Carrier M2'):o.location.z+=20
    elif o.name.startswith(('Selector','SMD ','Grip filter','Grip RN','PH right','PH left')):o.location.z+=10
    elif o.name.startswith('Plug '):o.hide_render=True
    elif 'tub' in o.name or 'Shoulder' in o.name or o.name=='USB C 4108':o.location.z-=39
    elif 'Grip PCB' in o.name or o.name.startswith(('B3F','Actuator','JP19')):o.location.z+=10
    elif o.location.z>=-6:
        o.location.z+=52 if o.name.startswith(('M2.','Drive')) else 33
render('exploded')
