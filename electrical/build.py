"""Generate the carrier in KiCad 10's Python. Units for placement: half a tenth inch."""
import sys, pcbnew as p, uuid, os, heapq, math, collections, json
from models import model
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
# Build with "python build.py", "python build.py Grip" or "python build.py Shoulder".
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
add('U1','XIAO-ESP32S3','LX LY - RX SDA SCL - - RY - - V33 GND -',dip(9,2,12,7),'D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 D10 3V3 GND 5V')
for i,(x,signals) in enumerate([(6,'UP RIGHT DOWN LEFT L1 L2 LS BACK'),(18,'A B X Y R1 R2 RS START')]):
    add('U'+str(i+2),'PCF8574N',('V33' if i else 'GND')+' GND GND '+' '.join(signals.split()[:4])+' GND '+' '.join(signals.split()[4:])+' - SCL SDA V33',dip(x,22,6,8),'A0 A1 A2 P0 P1 P2 P3 VSS P4 P5 P6 P7 INT SCL SDA VDD')
    add('J'+str(i+1),['LEFT','RIGHT'][i]+'_LOOM','V33 GND '+['LX LY ','RX RY '][i]+signals,[(2+26*i,16+2*j) for j in range(12)])
    add('RN'+str(i+1),'4609X-101-222LF','V33 '+signals,[(4+22*i,21+2*j) for j in range(9)],'COM R1 R2 R3 R4 R5 R6 R7 R8')
    add('C'+str(i+1),'100nF','V33 GND',[(x+6,19),(x+4,19)])
    add('R'+str(i+1),'4k7','V33 '+['SDA','SCL'][i],[(24+2*i,4),(24+2*i,10)])
# ADC input filters at the controller end of both looms.
for i,(signal,col,row) in enumerate([('LX',4,3),('LY',4,7),('RX',4,11),('RY',24,14)],3):
    add(f'C{i}','100nF',signal+' GND',[(col,row),(col+2,row)])
holes=[]
width,height,unit,steps=30,44,1.27,4
locations={f'C{i+3}':(40.64+45.72*i,180.34) for i in range(4)}
locations.update({'RN1':(43.18,93.98),'RN2':(104.14,93.98)})
if custom:
    parts.clear()
    unit,steps=1,4
    if nameplate=="Grip":
        width,height=42,74
        # Viewed from component side, unrotated left deck. 5628 pin 1 is north.
        add("JS1","Adafruit_5628","AD1 GND CLICK AD2 GND V33",[(33.6,9.30+2*j) for j in range(6)],"AD1 GND SW AD2 GND VCC")
        holes=[(11.85,25.1,1.25),(28.05,7.05,1.25)]
        holes += [(x,y,2.9) for x in (4,38) for y in (4,70)]
        holes += [(8,33,2.9),(35,33,2.9)]
        keys=[(26,39,"N"),(37,50,"E"),(26,61,"S"),(15,50,"W"),(7,58,"AUX")]
        add("J1","GRIP","V33 GND AD1 AD2 CLICK N E S W AUX",[(2.5,25+2.54*i) for i in range(10)])
    else:
        width,height=35,12
        holes=[(2,6,2.9),(33,6,2.9)]
        keys=[(10.5,6,"ONE"),(24.5,6,"TWO")]
        add("J1","SHOULDER","GND ONE TWO",[(17.5,3.46+2.54*j) for j in range(3)])
    for i,(x,y,signal) in enumerate(keys,1):
        add("SW"+str(i),"B3F-1000",signal+" "+signal+" GND GND",[(x+u,y+v) for v in (-2.25,2.25) for u in (-3.25,3.25)],"A1 A2 B1 B2")
    for i,ref in enumerate(parts):
        locations[ref]=(50.8+63.5*(i%4),55.88+63.5*(i//4))
actual={}
board=p.BOARD()
if nameplate=="Grip":board.GetDesignSettings().SetBoardThickness(p.FromMM(1.2))
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(100+unit*x),mm(70+unit*y))
for a,b in zip([(0,0),(width,0),(width,height),(0,height)],[(width,0),(width,height),(0,height),(0,0)]):
    l=p.PCB_SHAPE(board);l.SetShape(p.SHAPE_T_SEGMENT);l.SetStart(xy(*a));l.SetEnd(xy(*b));l.SetWidth(mm(.05));l.SetLayer(p.Edge_Cuts);board.Add(l)
nets={};pads=collections.defaultdict(list)
lib=[];items=[];root=uid('root')
for ref,(name,signals,pos,pins) in parts.items():
    fp=p.FOOTPRINT(board);fp.SetReference(ref);fp.SetValue(name);fp.SetFPID(p.LIB_ID(nameplate,ref))
    x,y=pos[0]
    center=tuple(sum(axis)/len(pos) for axis in zip(*pos))
    fp.SetPosition(xy(*(center if ref!='JS1' else (21,18))))
    fp.Value().SetVisible(False)
    filename=model(name)
    if filename:
        shape=p.FP_3DMODEL()
        shape.m_Filename=filename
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
    X,Y=locations[ref] if ref in locations else {'U1':(55.88,50.8),'U2':(147.32,50.8),'U3':(238.76,50.8),'J1':(55.88,132.08),'J2':(147.32,132.08),'C1':(226.06,111.76),'C2':(266.7,111.76),'R1':(226.06,139.7),'R2':(266.7,139.7)}[ref]
    h=len(pos)*1.27+1.27;w=12.7 if len(pos)>2 else 6.35
    def prop(key,val,xx,yy,hide=''):
        return f'(property "{key}" "{val}" (at {xx} {yy} 0) (effects (font (size 1.27 1.27)) {hide}))'
    def props(xx,yy):
        return prop('Reference',ref,xx,yy-h-5.08)+prop('Value',name,xx,yy-h-2.54)+prop('Footprint',nameplate+':'+ref,xx,yy,'(hide yes)')
    symbol=f'(symbol "{nameplate}:{ref}" (pin_names (offset 1.016)) (in_bom yes)(on_board yes) '+props(0,0)+f'(symbol "{ref}_0_1" (rectangle (start {-w} {h})(end {w} {-h})(stroke(width 0.254)(type default))(fill(type background)))) (symbol "{ref}_1_1" '
    inst=f'(symbol (lib_id "{nameplate}:{ref}")(at {X} {Y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {uid(ref)})'+props(X,Y)
    for j,((px,py),net,pin) in enumerate(zip(pos,signals,pins),1):
        pad=p.PAD(fp);pad.SetNumber(str(j));pad.SetShape(p.PAD_SHAPE_CIRCLE if j>1 else p.PAD_SHAPE_ROUNDRECT)
        if j==1:pad.SetRoundRectRadiusRatio(.32)
        pad.SetSize(p.VECTOR2I(mm(1.5),mm(1.5)));pad.SetDrillSize(p.VECTOR2I(mm(.9),mm(.9)));pad.SetAttribute(p.PAD_ATTRIB_PTH);pad.SetLayerSet(p.PAD.PTHMask());pad.SetPosition(xy(px,py));fp.Add(pad)
        if ref=="U1":
            pad.SetDrillSize(p.VECTOR2I(mm(1.05),mm(1.05)))
        if custom:
            dia,bore=(1.8,1.1) if ref.startswith("SW") else (1.55,1.0)
            pad.SetSize(p.VECTOR2I(mm(dia),mm(dia)));pad.SetDrillSize(p.VECTOR2I(mm(bore),mm(bore)))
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
open(nameplate+'.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "eeschema")(uuid {root})(paper "A4")(title_block(title "Tab5  /  {nameplate}")(rev "{"A3.1" if nameplate=="Grip" else "A3"}"))(lib_symbols '+ '\n'.join(lib)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
open(nameplate+'.kicad_pro','w').write(json.dumps({'meta':{'filename':nameplate+'.kicad_pro','version':1}}))
# Route through-hole pairs on two copper layers, changing sides at pads only.
blocked=[{},{}]
def mark(layer,x,y,r,net):
    for i in range(-int(r),int(r)+1):
        for j in range(-int(r),int(r)+1):
            if i*i+j*j<=r*r:
                key=x+i,y+j
                if layer.get(key,net)==net:layer[key]=net
                else:layer[key]='!'
for ref,(_,signals,pos,_) in parts.items():
    for (x,y),net in zip(pos,signals):
        for layer in blocked:mark(layer,round(steps*x),round(steps*y),5 if custom else (3.7 if pos[0]==(x,y) else 3.4),net)
for x,y,d in holes:
    for layer in blocked:mark(layer,round(steps*x),round(steps*y),11 if d>2 else 5,'!')
def path(a,b,net):
    def dist(q):return abs(q[0]-b[0])+abs(q[1]-b[1])
    queue=[(dist(a),0,a,l,None) for l in (0,1)]
    prev={}
    while queue:
        _,g,q,l,last=heapq.heappop(queue)
        if (q,l) in prev:continue
        prev[q,l]=last
        if q==b:
            route=[q]
            while q!=a:
                q=prev[q,l];route.append(q)
            return route,l
        x,y=q
        for z in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if not(2<=z[0]<=width*steps-2 and 2<=z[1]<=height*steps-2) or (z,l) in prev or blocked[l].get(z,net)!=net:continue
            cost=g+1+(0.65 if last and (last[0]!=z[0] and last[1]!=z[1]) else 0)
            heapq.heappush(queue,(cost+dist(z),cost,z,l,q))
edges=[]
for net,nodes in pads.items():
    seen=[nodes[0]]
    while len(seen)<len(nodes):
        d,a,b=min((math.dist(a,b),a,b) for a in seen for b in nodes if b not in seen)
        seen.append(b);edges.append((d,net,a,b))
def order(e):
    length,signal,*_=e
    if custom:return e
    priority=['LX','V33','SCL','RX','LY','GND','RY','SDA']
    return (0 if length<15 else 1,priority.index(signal) if signal in priority else 9,length,signal)
for d,net,a,b in sorted(edges,key=order):
    result=path(a,b,net)
    if not result:raise RuntimeError(('UNROUTED',net,a,b))
    line,l=result
    for x,y in line:mark(blocked[l],x,y,2 if custom else 1,net)
    corners=[line[0]]+[v for u,v,w in zip(line,line[1:],line[2:]) if u[0]!=w[0] and u[1]!=w[1]]+[line[-1]]
    for (x,y),(u,v) in zip(corners,corners[1:]):
        t=p.PCB_TRACK(board);t.SetNet(nets[net]);t.SetLayer([p.F_Cu,p.B_Cu][l]);t.SetWidth(mm(.2));t.SetStart(actual.get((x,y),xy(x/4,y/4)));t.SetEnd(actual.get((u,v),xy(u/4,v/4)));board.Add(t)
p.SaveBoard(os.path.abspath(nameplate+'.kicad_pcb'),board)

os.makedirs(nameplate+'.pretty',exist_ok=True)
for fp in board.GetFootprints():
    p.PCB_IO_MGR.FindPlugin(p.PCB_IO_MGR.KICAD_SEXP).FootprintSave(os.path.abspath(nameplate+'.pretty'),fp)
open(nameplate+'.kicad_sym','w').write('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+'\n'.join(lib).replace('(symbol "'+nameplate+':', '(symbol "')+')')
for prefix,suffix in [('sym','kicad_sym'),('fp','pretty')]:
    open(prefix+'-lib-table','w').write('('+prefix+'_lib_table\n (version 7)\n (lib (name "'+nameplate+'")(type "KiCad")(uri "${KIPRJMOD}/'+nameplate+'.'+suffix+'")(options "")(descr "Tab5 carrier")))\n')
