"""Generate the carrier in KiCad 10's Python. Units for placement: half a tenth inch."""
import pcbnew as p, uuid, os, heapq, math, collections, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'tab5-gamepad/'+s))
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
    add('C'+str(i+1),'100nF','V33 GND',[(x+6,19),(x+4,19)])
    add('R'+str(i+1),'4k7','V33 '+['SDA','SCL'][i],[(24+2*i,4),(24+2*i,10)])
board=p.BOARD()
mm=p.FromMM
def xy(x,y):return p.VECTOR2I(mm(100+1.27*x),mm(70+1.27*y))
for a,b in zip([(0,0),(30,0),(30,44),(0,44)],[(30,0),(30,44),(0,44),(0,0)]):
    l=p.PCB_SHAPE(board);l.SetShape(p.SHAPE_T_SEGMENT);l.SetStart(xy(*a));l.SetEnd(xy(*b));l.SetWidth(mm(.05));l.SetLayer(p.Edge_Cuts);board.Add(l)
nets={};pads=collections.defaultdict(list)
lib=[];items=[];root=uid('root')
for ref,(name,signals,pos,pins) in parts.items():
    fp=p.FOOTPRINT(board);fp.SetReference(ref);fp.SetValue(name);fp.SetFPID(p.LIB_ID('Tab5',ref))
    x,y=pos[0];fp.SetPosition(xy(x,y));fp.Value().SetVisible(False)
    field=fp.Reference();field.SetTextSize(p.VECTOR2I(mm(.85),mm(.85)));field.SetTextThickness(mm(.14));field.SetPosition(xy(x,y-1.45))
    fp.SetPath(p.KIID_PATH('/'+root+'/'+uid(ref)))
    board.Add(fp)
    X,Y={'U1':(55.88,50.8),'U2':(147.32,50.8),'U3':(238.76,50.8),'J1':(55.88,132.08),'J2':(147.32,132.08),'C1':(226.06,111.76),'C2':(266.7,111.76),'R1':(226.06,139.7),'R2':(266.7,139.7)}[ref]
    h=len(pos)*1.27+1.27;w=12.7 if len(pos)>2 else 6.35
    def prop(key,val,xx,yy,hide=''):
        return f'(property "{key}" "{val}" (at {xx} {yy} 0) (effects (font (size 1.27 1.27)) {hide}))'
    def props(xx,yy):
        return prop('Reference',ref,xx,yy-h-5.08)+prop('Value',name,xx,yy-h-2.54)+prop('Footprint','Tab5:'+ref,xx,yy,'(hide yes)')
    symbol=f'(symbol "Tab5:{ref}" (pin_names (offset 1.016)) (in_bom yes)(on_board yes) '+props(0,0)+f'(symbol "{ref}_0_1" (rectangle (start {-w} {h})(end {w} {-h})(stroke(width 0.254)(type default))(fill(type background)))) (symbol "{ref}_1_1" '
    inst=f'(symbol (lib_id "Tab5:{ref}")(at {X} {Y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {uid(ref)})'+props(X,Y)
    for j,((px,py),net,pin) in enumerate(zip(pos,signals,pins),1):
        pad=p.PAD(fp);pad.SetNumber(str(j));pad.SetShape(p.PAD_SHAPE_CIRCLE if j>1 else p.PAD_SHAPE_ROUNDRECT)
        if j==1:pad.SetRoundRectRadiusRatio(.32)
        pad.SetSize(p.VECTOR2I(mm(1.5),mm(1.5)));pad.SetDrillSize(p.VECTOR2I(mm(.9),mm(.9)));pad.SetAttribute(p.PAD_ATTRIB_PTH);pad.SetLayerSet(p.PAD.PTHMask());pad.SetPosition(xy(px,py));fp.Add(pad)
        dy=h-2.54*j;xx=X-w-5.08;yy=Y-dy
        symbol+=f'(pin passive line(at {-w-5.08} {dy} 0)(length 5.08)(name "{pin}"(effects(font(size 1.016 1.016))))(number "{j}"(effects(font(size 1.016 1.016)))))'
        inst+=f'(pin "{j}" (uuid {uid(ref+str(j))}))'
        if net=='-':
            items.append(f'(no_connect(at {xx} {yy})(uuid {uid("nc"+ref+str(j))}))')
            nc=p.NETINFO_ITEM(board,f"unconnected-({ref}-{pin}-Pad{j})");board.Add(nc);pad.SetNet(nc);continue
        items.append(f'(label "{net}"(at {xx} {yy} 180)(effects(font(size 1.27 1.27))(justify right bottom))(uuid {uid("l"+ref+str(j))}))')
        if net not in nets:
            nets[net]=p.NETINFO_ITEM(board,'/'+net);board.Add(nets[net])
        pad.SetNet(nets[net]);pads[net].append((4*px,4*py))
    lib.append(symbol+'))')
    items.append(inst+f'(instances(project "Tab5"(path "/{root}"(reference "{ref}")(unit 1)))))')
open('Tab5.kicad_sch','w').write(f'(kicad_sch(version 20231120)(generator "eeschema")(uuid {root})(paper "A4")(title_block(title "Tab5  /  USB gamepad")(rev "A1"))(lib_symbols '+ '\n'.join(lib)+')\n'+'\n'.join(items)+'(sheet_instances(path "/"(page "1"))))')
open('Tab5.kicad_pro','w').write(json.dumps({'meta':{'filename':'Tab5.kicad_pro','version':1}}))
# Route through-hole pairs on two copper layers, changing sides at pads only.
blocked=[{},{}]
def mark(layer,x,y,r,net):
    for i in range(-r,r+1):
        for j in range(-r,r+1):
            if i*i+j*j<=r*r:
                key=x+i,y+j
                if layer.get(key,net)==net:layer[key]=net
                else:layer[key]='!'
for ref,(_,signals,pos,_) in parts.items():
    for (x,y),net in zip(pos,signals):
        for layer in blocked:mark(layer,4*x,4*y,3,net)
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
            if not(2<=z[0]<=118 and 2<=z[1]<=174) or (z,l) in prev or blocked[l].get(z,net)!=net:continue
            cost=g+1+(0.65 if last and (last[0]!=z[0] and last[1]!=z[1]) else 0)
            heapq.heappush(queue,(cost+dist(z),cost,z,l,q))
edges=[]
for net,nodes in pads.items():
    seen=[nodes[0]]
    while len(seen)<len(nodes):
        d,a,b=min((math.dist(a,b),a,b) for a in seen for b in nodes if b not in seen)
        seen.append(b);edges.append((d,net,a,b))
for d,net,a,b in sorted(edges):
    result=path(a,b,net)
    if not result:print('UNROUTED',net,a,b);continue
    line,l=result
    for x,y in line:mark(blocked[l],x,y,1,net)
    corners=[line[0]]+[v for u,v,w in zip(line,line[1:],line[2:]) if u[0]!=w[0] and u[1]!=w[1]]+[line[-1]]
    for (x,y),(u,v) in zip(corners,corners[1:]):
        t=p.PCB_TRACK(board);t.SetNet(nets[net]);t.SetLayer([p.F_Cu,p.B_Cu][l]);t.SetWidth(mm(.2));t.SetStart(xy(x/4,y/4));t.SetEnd(xy(u/4,v/4));board.Add(t)
p.SaveBoard(os.path.abspath('Tab5.kicad_pcb'),board)

os.makedirs('Tab5.pretty',exist_ok=True)
for fp in board.GetFootprints():
    p.PCB_IO_MGR.FindPlugin(p.PCB_IO_MGR.KICAD_SEXP).FootprintSave(os.path.abspath('Tab5.pretty'),fp)
open('Tab5.kicad_sym','w').write('(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n'+'\n'.join(lib).replace('(symbol "Tab5:', '(symbol "')+')')
for prefix,suffix in [('sym','kicad_sym'),('fp','pretty')]:
    open(prefix+'-lib-table','w').write('('+prefix+'_lib_table\n (version 7)\n (lib (name "Tab5")(type "KiCad")(uri "${KIPRJMOD}/Tab5.'+suffix+'")(options "")(descr "Tab5 carrier")))\n')
