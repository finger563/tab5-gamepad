"""Generate the carrier in KiCad 10's Python. Units for placement: half a tenth inch."""
import itertools, sys, pcbnew as p, uuid, os, heapq, math, collections, json
from models import model
import jlcpcb
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
# Optional argument selects Tab5, Grip or Shoulder.
nameplate=sys.argv[1] if len(sys.argv)>1 else "Tab5"
assert nameplate in ("Tab5","Grip","Shoulder")
custom=nameplate!="Tab5"
if custom:
    os.makedirs(nameplate,exist_ok=True)
    os.chdir(nameplate)
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'tab5-gamepad/'+nameplate+s))
parts={}
def add(ref,name,signals,positions,pins=''):
    nets=signals.split()
    parts[ref]=(name,nets,positions,pins.split() if pins else nets)
    assert len(nets)==len(positions)
def dip(x,y,w,n):
    return [(x,y+2*i) for i in range(n)]+[(x+w,y+2*i) for i in reversed(range(n))]
grips=nameplate=='Grip'
rear=set()
smd={}
def ph(ref,nets,x,y,vertical=False):
    count=len(nets.split())
    pitch=2/1.27 if not custom else 2
    add(ref,f'B{count}B-PH-K-S',nets,[(x,y+j*pitch) if vertical else (x+j*pitch,y) for j in range(count)])
    if grips:rear.add(ref)
add('U1','XIAO-ESP32S3','- - - INT SDA SCL - - - - - V33 GND -',dip(9,2,12,7),'D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 D10 3V3 GND 5V')
ph('J1','V33 SCL SDA GND INT',7,21)
ph('J2','V33 SCL SDA GND INT',19,21)
# A6 has two parallel pairs of 4.7k pull-ups. Leave the two bus tuning positions empty.
for i in range(2):
    add('R'+str(i+1),'4k7_DNP','V33 '+['SDA','SCL'][i],[(26+2*i,4),(26+2*i,10)])
add('R3','4k7','V33 INT',[(2,4),(2,10)])
holes=[(5,7,2.4),(25,7,2.4),(25,16,2.4)]
width,height,unit,steps=30,24,1.27,4
locations={'R3':(222.25,60.96)}
if custom:
    parts.clear()
    unit,steps=1,4
    if grips:
        width,height=42,74
        # Viewed from component side, unrotated left deck. 5628 pin 1 is north.
        add("JS1","Adafruit_5628","AD1 GND CLICK AD2 GND V33",[(33.6,9.30+2*j) for j in range(6)],"AD1 GND SW AD2 GND VCC")
        holes=[(11.85,25.1,1.25),(28.05,7.05,1.25)]
        holes += [(x,y,2.9) for x in (4,38) for y in (4,70)]
        holes += [(4,28,2.9),(38,28,2.9)]
        keys=[(26,39,"N"),(37,50,"E"),(26,61,"S"),(15,50,"W"),(7,58,"AUX")]
        ph('J1','V33 SCL SDA GND INT',8.5,8,True)
        ph('J2','GND SH1 SH2',38,57.5,True)
        centers=json.load(open('rear.json'))
        # Rear parts mirrored in X when viewed from the switch side. TI DW0016A
        # and DGS0010A recommended copper, pin 1 top right through the board.
        def chip(ref,name,signals,pins,n,pitch,span,land):
            x,y=centers[ref]
            row=[(i-(n-1)/2)*pitch for i in range(n)]
            smd[ref]=land
            add(ref,name,signals,[(x+span/2,y+a) for a in row]+[(x-span/2,y-a) for a in row],pins)
        chip('U3','PCF8574DWR','SIDE GND GND N E S W GND SH2 SH1 CLICK AUX INT SCL SDA V33',
             'A0 A1 A2 P0 P1 P2 P3 GND P4 P5 P6 P7 INT SCL SDA VCC',8,1.27,9.3,(2,.6))
        chip('U4','ADS1015IDGSR','SIDE - GND AD1 AD2 GND GND V33 SDA SCL',
             'ADDR ALERT_RDY GND AIN0 AIN1 AIN2 AIN3 VDD SDA SCL',5,.5,4.4,(1.45,.3))
        for ref,signal in [('C7','GND'),('C8','GND'),('R4','SCL'),('R5','SDA')]:
            x,y=centers[ref]
            smd[ref]=(1.05,1.4)
            add(ref,'100nF_0805' if signal=='GND' else '4k7_0805','V33 '+signal,[(x-1,y),(x+1,y)] if ref=="C7" else [(x+1,y),(x-1,y)])
        rear.update(smd)
        add('C5','100nF','AD1 GND',[(3,13),(5.54,13)])
        add('C6','100nF','AD2 GND',[(3,18),(5.54,18)])
        add('RN2','4609X-101-222LF','V33 N W E S SH2 SH1 CLICK AUX',[(1.8,33+2.54*j) for j in range(9)],'COM R1 R2 R3 R4 R5 R6 R7 R8')
        add('JP1','SIDE_SELECT','GND SIDE V33',[(38,19),(38,21),(38,23)],'LEFT COMMON RIGHT')
    else:
        width,height=35,12
        holes=[(2,6,2.9),(33,6,2.9)]
        keys=[(10.5,6,"ONE"),(24.5,6,"TWO")]
        add("J1","SHOULDER","GND ONE TWO",[(17.5,3.46+2.54*j) for j in range(3)])
    for i,(x,y,signal) in enumerate(keys,1):
        add("SW"+str(i),"B3F-1000",signal+" "+signal+" GND GND",[(x+u,y+v) for v in (-2.25,2.25) for u in (-3.25,3.25)],"A1 A2 B1 B2")
    if grips:
        sourcing=jlcpcb.read_fields('Grip.kicad_sch',smd)
        jlcpcb.selections(sourcing)  # Validate before rewriting any project files.
    sequence='JS1 J1 J2 U3 U4 C7 C8 R4 R5 JP1 C5 C6 RN2 SW1 SW2 SW3 SW4 SW5'.split()
    for i,ref in enumerate(parts):
        if grips:
            k=sequence.index(ref)
            locations[ref]=(40.64+54.61*(k%5),[45.72,100.33,142.24,180.34][k//5])
            continue
        locations[ref]=(50.8+63.5*(i%4),55.88)
actual={}
board=p.BOARD()
if grips:board.GetDesignSettings().SetBoardThickness(p.FromMM(1.2))
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(100+unit*x),mm(70+unit*y))
for a,b in zip([(0,0),(width,0),(width,height),(0,height)],[(width,0),(width,height),(0,height),(0,0)]):
    l=p.PCB_SHAPE(board);l.SetShape(p.SHAPE_T_SEGMENT);l.SetStart(xy(*a));l.SetEnd(xy(*b));l.SetWidth(mm(.05));l.SetLayer(p.Edge_Cuts);board.Add(l)
def legend(text,x,y):
    label=p.PCB_TEXT(board)
    label.SetText(text)
    label.SetPosition(xy(x,y))
    label.SetTextSize(p.VECTOR2I(mm(.88),mm(.88)))
    label.SetTextThickness(mm(.15))
    label.SetLayer(p.B_SilkS)
    label.SetMirrored(True)
    board.Add(label)

if grips:
    legend('A6 GRIP',27,5)
    legend('PCF8574',15,31.9)
    legend('ADS1015',25.5,15.25)
    for ref in ('U3','U4'):
        px,py=parts[ref][2][0]
        legend('1',px+1.65,py-1.65 if ref=='U3' else py)
    legend('3V3',12.5,8)
    legend('INT',12.5,16)
    legend('L',40.3,19)
    legend('R',40.3,23)
    legend('G',33.8,57.5)
elif not custom:
    legend('A5.2',15,10)
    legend('J1',7,18.5)
    legend('J2',19,18.5)
    legend('DNP',27,12.5)
if not custom:
    # Standalone mechanical features, no parts to place and no electrical pins.
    for i,(u,v,dia) in enumerate(holes,1):
        fp=p.FOOTPRINT(board)
        fp.SetFPID(p.LIB_ID('Tab5','M2_Clearance'))
        fp.SetReference('H'+str(i));fp.SetValue('M2 2.4mm')
        fp.SetAttributes(p.FP_BOARD_ONLY|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
        fp.SetPosition(xy(u,v));fp.Value().SetVisible(False)
        field=fp.Reference();field.SetTextSize(p.VECTOR2I(mm(.8),mm(.8)))
        field.SetTextThickness(mm(.13));field.SetPosition(xy(u,v-2.15))
        drill=p.PAD(fp);drill.SetShape(p.PAD_SHAPE_CIRCLE)
        drill.SetAttribute(p.PAD_ATTRIB_NPTH);drill.SetLayerSet(p.PAD.UnplatedHoleMask())
        drill.SetSize(p.VECTOR2I(mm(dia),mm(dia)));drill.SetDrillSize(drill.GetSize())
        drill.SetPosition(xy(u,v));fp.Add(drill)
        ring=p.PCB_SHAPE(fp);ring.SetShape(p.SHAPE_T_CIRCLE)
        ring.SetCenter(xy(u,v));ring.SetEnd(xy(u+2/1.27,v))
        ring.SetWidth(mm(.12));ring.SetLayer(p.F_SilkS);fp.Add(ring)
        board.Add(fp)
nets={};pads=collections.defaultdict(list)
lib=[];items=[];root=uid('root')
if grips:
    for y,title in [(20,'A6    /    Grip     /     Identical hardware on both sides'),
                    (77,'Rear bypass and bus bias     /     JP1 couples U3 A0 to U4 ADDR'),
                    (116,'Stick filters     /     Button bias and active-low switches'),
                    (166,'Remaining switches')]:
        items.append(f'(text "{title}" (exclude_from_sim no) (at 17 {y} 0) (effects (font (size 1.8 1.8) (bold yes)) (justify left bottom)) (uuid {uid(title)}))')
    for y,note in [(80,'Left JP1 1-2     0x20 + 0x48       |       Right JP1 2-3     0x21 + 0x49       |       Leave carrier R1 and R2 open.'),
                   (84,'U3 PCF8574 DW 1.27 mm pitch     /     U4 ADS1015 DGS 0.50 mm pitch     /     V33 = 3.3 V     /     100 kHz I2C')]:
        items.append(f'(text "{note}" (exclude_from_sim no) (at 17 {y} 0) (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid {uid(note)}))')
for ref,(name,signals,pos,pins) in parts.items():
    fp=p.FOOTPRINT(board);fp.SetReference(ref);fp.SetValue(name);fp.SetFPID(p.LIB_ID(nameplate,ref))
    x,y=pos[0]
    center=tuple(sum(axis)/len(pos) for axis in zip(*pos))
    fp.SetPosition(xy(*(center if ref!='JS1' else (21,18))))
    if name.endswith('_DNP'):fp.SetDNP(True)
    if ref in smd:
        fp.SetAttributes(p.FP_SMD)
        fp.SetOrientationDegrees(180) # component-side library has pin 1 at upper left
        w,h={'U3':(11.9,10.9),'U4':(6.4,3.6)}.get(ref,(3.6,1.9))
        for layer,a,b in [(p.B_CrtYd,w,h),(p.B_Fab,*{'U3':(7.6,10.3),'U4':(3.1,3.1)}.get(ref,(2,1.25)))]:
            corners=[xy(center[0]+i*a/2,center[1]+j*b/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            for start,end in zip(corners,corners[1:]+corners[:1]):
                line=p.PCB_SHAPE(fp);line.SetShape(p.SHAPE_T_SEGMENT);line.SetStart(start);line.SetEnd(end)
                line.SetLayer(layer);line.SetWidth(mm(.05 if layer==p.B_CrtYd else .1));fp.Add(line)
    if ref in rear:fp.Flip(fp.GetPosition(),p.FLIP_DIRECTION_TOP_BOTTOM)
    fp.Value().SetVisible(False)
    filename=model(name)
    if filename:
        shape=p.FP_3DMODEL()
        shape.m_Filename=filename
        if name.startswith('B') and '-PH-' in name and grips:
            shape.m_Rotation.z=-90
        fp.Add3DModel(shape)
    field=fp.Reference();field.SetTextSize(p.VECTOR2I(mm(.85),mm(.85)));field.SetTextThickness(mm(.14));field.SetPosition(xy(x,y-1.45))
    if ref.startswith('RN'):field.SetPosition(xy(x,40))
    fp.SetPath(p.KIID_PATH('/'+root+'/'+uid(ref)))
    board.Add(fp)
    if custom:
        field.SetPosition(xy(x+1.8,y-1.9))
        if ref=="J1":
            field.SetPosition(xy(x,y-1.7))
        if ref in ("J1","JS1"):
            for hx,hy,d in holes:
                if (d<2)!=(ref=="JS1"):continue
                drill=p.PAD(fp);drill.SetShape(p.PAD_SHAPE_CIRCLE)
                drill.SetAttribute(p.PAD_ATTRIB_NPTH);drill.SetLayerSet(p.PAD.UnplatedHoleMask())
                drill.SetSize(p.VECTOR2I(mm(d),mm(d)));drill.SetDrillSize(drill.GetSize())
                drill.SetPosition(xy(hx,hy));fp.Add(drill)
        if ref=="JS1":
            field.SetPosition(xy(21,4))
        if ref.startswith("SW") or ref=="JS1":
            cx,cy,r=(21,18,9) if ref=="JS1" else (x+3.25,y+2.25,3)
            corners=[(cx-r,cy-r),(cx+r,cy-r),(cx+r,cy+r),(cx-r,cy+r)]
            for u,v in zip(corners,corners[1:]+corners[:1]):
                line=p.PCB_SHAPE(board);line.SetShape(p.SHAPE_T_SEGMENT);line.SetStart(xy(*u));line.SetEnd(xy(*v));line.SetWidth(mm(.12));line.SetLayer(p.F_Fab);board.Add(line)
    if grips:
        if ref=='J1':field.SetPosition(xy(8.5,5))
        if ref=='J2':field.SetPosition(xy(38,53.8))
        if ref=='JP1':field.SetPosition(xy(38,16.5))
        if ref=='JS1':field.SetPosition(xy(24,4))
        if ref=='SW4':field.SetPosition(xy(15,50))
        if ref in smd:
            field.SetPosition(xy(*{'U3':(15,34),'U4':(21,15.25),'C7':(7.75,34),'C8':(15.5,20),'R4':(20.5,9),'R5':(20.5,12)}[ref]))
        if ref=='RN2':field.SetPosition(xy(2,30.5))
    if ref in rear:
        field.SetLayer(p.B_SilkS);field.SetMirrored(True)
    X,Y=locations[ref] if ref in locations else {'U1':(55.88,50.8),'J1':(55.88,132.08),'J2':(147.32,132.08),'R1':(226.06,139.7),'R2':(266.7,139.7)}[ref]
    h=len(pos)*1.27+1.27;w=12.7 if len(pos)>2 else 6.35
    def prop(key,val,xx,yy,hide=''):
        return f'(property "{key}" "{val}" (at {xx} {yy} 0) (effects (font (size 1.27 1.27)) {hide}))'
    def props(xx,yy):
        return prop('Reference',ref,xx,yy-h-5.08)+prop('Value',name,xx,yy-h-2.54)+prop('Footprint',nameplate+':'+ref,xx,yy,'(hide yes)')
    symbol=f'(symbol "{nameplate}:{ref}" (pin_names (offset 1.016)) (in_bom yes)(on_board yes) '+props(0,0)+f'(symbol "{ref}_0_1" (rectangle (start {-w} {h})(end {w} {-h})(stroke(width 0.254)(type default))(fill(type background)))) (symbol "{ref}_1_1" '
    inst=f'(symbol (lib_id "{nameplate}:{ref}")(at {X} {Y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {uid(ref)})'+props(X,Y)
    if ref in smd:
        for key,value in sourcing[ref].items():
            inst+=prop(key,value.replace('\\','\\\\').replace('"','\\"'),X,Y,'(hide yes)')
    if name.endswith('_DNP'):inst+='(dnp yes)'
    for j,((px,py),net,pin) in enumerate(zip(pos,signals,pins),1):
        pad=p.PAD(fp);pad.SetNumber(str(j));pad.SetShape(p.PAD_SHAPE_CIRCLE if j>1 else p.PAD_SHAPE_ROUNDRECT)
        if j==1:pad.SetRoundRectRadiusRatio(.32)
        pad.SetSize(p.VECTOR2I(mm(1.5),mm(1.5)));pad.SetDrillSize(p.VECTOR2I(mm(.9),mm(.9)));pad.SetAttribute(p.PAD_ATTRIB_PTH);pad.SetLayerSet(p.PAD.PTHMask());pad.SetPosition(xy(px,py));fp.Add(pad)
        if ref=="U1":
            pad.SetDrillSize(p.VECTOR2I(mm(1.05),mm(1.05)))
        if custom:
            dia,bore=(1.8,1.1) if ref.startswith("SW") else (1.55,1.0)
            pad.SetSize(p.VECTOR2I(mm(dia),mm(dia)));pad.SetDrillSize(p.VECTOR2I(mm(bore),mm(bore)))
        if ref in smd:
            pad.SetAttribute(p.PAD_ATTRIB_SMD)
            pad.SetShape(p.PAD_SHAPE_RECT)
            pad.SetDrillSize(p.VECTOR2I(0,0))
            pad.SetSize(p.VECTOR2I(*(mm(v) for v in smd[ref])))
            layers=p.LSET()
            for layer in (p.B_Cu,p.B_Paste,p.B_Mask):layers.AddLayer(layer)
            pad.SetLayerSet(layers)
        if '-PH-' in name:
            pad.SetSize(p.VECTOR2I(mm(1.35),mm(1.35)));pad.SetDrillSize(p.VECTOR2I(mm(.75),mm(.75)))
        dy=h-2.54*j;xx=X-w-5.08;yy=Y-dy
        symbol+=f'(pin passive line(at {-w-5.08} {dy} 0)(length 5.08)(name "{pin}"(effects(font(size 1.016 1.016))))(number "{j}"(effects(font(size 1.016 1.016)))))'
        inst+=f'(pin "{j}" (uuid {uid(ref+str(j))}))'
        if net=='-':
            items.append(f'(no_connect(at {xx} {yy})(uuid {uid("nc"+ref+str(j))}))')
            nc=p.NETINFO_ITEM(board,f"unconnected-({ref}-{pin}-Pad{j})");board.Add(nc);pad.SetNet(nc);continue
        items.append(f'(label "{net}"(at {xx} {yy} 180)(effects(font(size 1.27 1.27))(justify right bottom))(uuid {uid("l"+ref+str(j))}))')
        actual[round(steps*px),round(steps*py)]=xy(px,py)
        if net not in nets:
            nets[net]=p.NETINFO_ITEM(board,'/'+net);board.Add(nets[net])
        pad.SetNet(nets[net]);pads[net].append((round(steps*px),round(steps*py)))
    lib.append(symbol+'))')
    items.append(inst+f'(instances(project "{nameplate}"(path "/{root}"(reference "{ref}")(unit 1)))))')
open(nameplate+'.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "eeschema")(uuid {root})(paper "A4")(title_block(title "Tab5  /  {nameplate}")(rev "{"A3" if nameplate=="Shoulder" else "A6" if grips else "A5.2"}"))(lib_symbols '+ '\n'.join(lib)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
project={'meta':{'filename':nameplate+'.kicad_pro','version':1}}
if grips:
    project['board']={'design_settings':{'rules':{'min_clearance':.18,'min_track_width':.2,
        'min_hole_clearance':.2,'min_via_annular_width':.15,'min_copper_edge_clearance':.4}}}
open(nameplate+'.kicad_pro','w').write(json.dumps(project))
# Prefer through-hole transitions, adding vias only when no single-layer path fits.
blocked=[{},{}]
def mark(layer,x,y,r,net):
    for i in range(-int(r),int(r)+1):
        for j in range(-int(r),int(r)+1):
            if i*i+j*j<=r*r:
                key=x+i,y+j
                if layer.get(key,net)==net:layer[key]=net
                else:layer[key]='!'
surface_nodes=set()
for ref,(_,signals,pos,_) in parts.items():
    for (x,y),net in zip(pos,signals):
        if ref in smd:
            surface_nodes.add((round(steps*x),round(steps*y)))
            w,h=smd[ref]
            for i in range(math.ceil(4*(x-w/2-.31)),math.floor(4*(x+w/2+.31))+1):
                for j in range(math.ceil(4*(y-h/2-.31)),math.floor(4*(y+h/2+.31))+1):
                    blocked[1][i,j]=net
            continue
        for layer in blocked:mark(layer,round(steps*x),round(steps*y),5 if custom else (3.7 if pos[0]==(x,y) else 3.4),net)
for x,y,d in holes:
    for layer in blocked:mark(layer,round(steps*x),round(steps*y),11 if d>2 else 5,'!')
if grips:
    # Keep straight escape lanes at the fine-pitch ADC until all signals clear its pads.
    for (x,y),net in zip(parts['U4'][2],parts['U4'][1]):
        if x>21:
            for i in range(93,102):mark(blocked[1],i,round(4*y),.5,net)
    for (x,y),net in zip(parts['U3'][2],parts['U3'][1]):
        for dx in range(10):
            mark(blocked[1],round(x*4)+dx*(1 if x>15 else -1),round(y*4),1,net)
via_keepout=set()
def reserve(x,y,r):
    for i in range(-int(r),int(r)+1):
        for j in range(-int(r),int(r)+1):
            if i*i+j*j<=r*r:via_keepout.add((x+i,y+j))
for x,y in surface_nodes:reserve(x,y,8)
for x,y in actual:reserve(x,y,7 if custom else 5)
for x,y,d in holes:reserve(round(x*steps),round(y*steps),11 if d>2 else 6)
def path(a,b,net,allow=False):
    def dist(q):return abs(q[0]-b[0])+abs(q[1]-b[1])
    queue=[(dist(a),0,a,l,None) for l in (0,1) if l or a not in surface_nodes]
    prev={}
    while queue:
        _,g,q,l,last=heapq.heappop(queue)
        if (q,l) in prev:continue
        prev[q,l]=last
        if q==b and (l or b not in surface_nodes):
            route=[(q,l)]
            while prev[q,l] is not None:
                q,l=prev[q,l];route.append((q,l))
            return route
        x,y=q
        if allow and q not in via_keepout and (q,1-l) not in prev and min(x,y,width*steps-x,height*steps-y)>4:
            heapq.heappush(queue,(g+24+dist(q),g+24,q,1-l,(q,l)))
        for z in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if grips and min(z[0],z[1],width*steps-z[0],height*steps-z[1])<3:continue
            if not(2<=z[0]<=width*steps-2 and 2<=z[1]<=height*steps-2) or (z,l) in prev or blocked[l].get(z,net)!=net:continue
            cost=g+1+(0.65 if last and (last[0][0]!=z[0] and last[0][1]!=z[1]) else 0)
            heapq.heappush(queue,(cost+dist(z),cost,z,l,(q,l)))
edges=[]
for net,nodes in pads.items():
    seen=[nodes[0]]
    while len(seen)<len(nodes):
        d,a,b=min((math.dist(a,b),a,b) for a in seen for b in nodes if b not in seen)
        seen.append(b)
        if grips and net in ('SCL','SDA') and b[1]>90:a=nodes[0]
        if grips and a in surface_nodes and b not in surface_nodes and net in ('S','N','W','SH1','SH2','AUX','CLICK'):
            candidates=[v for v in seen[:-1] if v not in surface_nodes]
            if candidates:a=min(candidates,key=lambda v:math.dist(v,b))
        edges.append((d,net,a,b))
def order(e):
    length,signal,a,b=e
    if grips:
        priority=['SDA','SCL','GND','AD1','AD2','V33','SIDE']
        # Local bypass connections first, then the fine-pitch ADC, then
        # the two analog filters, expander and through-hole connections.
        if length<13:group=0
        elif signal in ('AD1','AD2') and b[0]<20:group=2
        elif max(a[1],b[1])<90:group=1
        elif a in surface_nodes or b in surface_nodes:group=3
        else:group=4
        return (group,priority.index(signal) if signal in priority else 9,*e)
    if custom:return e
    priority=['INT','SCL','SDA','V33','GND']
    return (0 if length<15 else 1,priority.index(signal) if signal in priority else 9,length,signal)
for d,net,a,b in sorted(edges,key=order):
    result=path(a,b,net,True) if grips else path(a,b,net) or path(a,b,net,True)
    if not result:raise RuntimeError(('UNROUTED',net,a,b))
    for (v,l),(w,r) in zip(result,result[1:]):
        x,y=v
        if l!=r:
            via=p.PCB_VIA(board);via.SetPosition(xy(x/4,y/4));via.SetWidth(mm(.7));via.SetDrill(mm(.35));via.SetNet(nets[net]);board.Add(via)
            reserve(x,y,5)
            for layer in blocked:mark(layer,x,y,3,net)

    for l,seg in itertools.groupby(result,key=lambda state:state[1]):
        line=[v for v,_ in seg]
        for x,y in line:
            reserve(x,y,3 if custom else 2.2)
            mark(blocked[l],x,y,1.8 if grips else (2 if custom else 1),net)
        corners=[line[0]]+[v for u,v,w in zip(line,line[1:],line[2:]) if u[0]!=w[0] and u[1]!=w[1]]+[line[-1]]
        for (x,y),(u,v) in zip(corners,corners[1:]):
            t=p.PCB_TRACK(board);t.SetNet(nets[net]);t.SetLayer([p.F_Cu,p.B_Cu][l]);t.SetWidth(mm(.2));t.SetStart(xy(x/4,y/4) if grips else actual.get((x,y),xy(x/4,y/4)));t.SetEnd(xy(u/4,v/4) if grips else actual.get((u,v),xy(u/4,v/4)));board.Add(t)
if grips:
    for layer in (p.F_Cu,p.B_Cu):
        plane=p.ZONE(board)
        plane.SetLayer(layer)
        plane.SetNet(nets['GND'])
        plane.SetLocalClearance(mm(.25))
        plane.SetMinThickness(mm(.2))
        plane.SetPadConnection(p.ZONE_CONNECTION_THERMAL)
        plane.SetThermalReliefGap(mm(.25))
        plane.SetThermalReliefSpokeWidth(mm(.25))
        poly=plane.Outline()
        poly.NewOutline()
        for a,b in [(.5,.5),(41.5,.5),(41.5,73.5),(.5,73.5)]:poly.Append(xy(a,b))
        board.Add(plane)
    board.BuildConnectivity()
    p.ZONE_FILLER(board).Fill(board.Zones())


os.makedirs(nameplate+'.pretty',exist_ok=True)
for fp in board.GetFootprints():
    p.PCB_IO_MGR.FindPlugin(p.PCB_IO_MGR.KICAD_SEXP).FootprintSave(os.path.abspath(nameplate+'.pretty'),fp)
if grips:
    jlcpcb.sync_board(board,sourcing)
p.SaveBoard(os.path.abspath(nameplate+'.kicad_pcb'),board)
open(nameplate+'.kicad_sym','w').write('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+'\n'.join(lib).replace('(symbol "'+nameplate+':', '(symbol "')+')')
for prefix,suffix in [('sym','kicad_sym'),('fp','pretty')]:
    open(prefix+'-lib-table','w').write('('+prefix+'_lib_table\n (version 7)\n (lib (name "'+nameplate+'")(type "KiCad")(uri "${KIPRJMOD}/'+nameplate+'.'+suffix+'")(options "")(descr "Tab5 carrier")))\n')
