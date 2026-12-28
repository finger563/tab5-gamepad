"""A6 independent interface tests against KiCad exports. Coordinates are in mm."""
import csv
import json
import re
from zipfile import ZipFile
from xml.etree import ElementTree

def check(name, directory):
    pins = {}
    for net in ElementTree.parse(directory/'net.xml').findall('nets/net'):
        for node in net.findall('node'):
            pins[node.get('ref'), int(node.get('pin'))] = net.get('name').lstrip('/')

    def expect(ref, pattern):
        for i, label in enumerate(pattern.split(), 1):
            actual = pins[ref, i]
            if label == '-':
                assert actual.startswith('unconnected-'), (ref,i,actual)
            else:
                assert actual == label, (ref,i,label,actual)

    with (directory/'pos.csv').open(encoding='utf-8-sig',newline='') as f:
        # KiCad Y is positive up, PCB datum is the upper left of Edge.Cuts.
        rows=list(csv.DictReader(f))
        expected={'Grip':{'J1','J2','U3','U4','C7','C8','R4','R5'}}.get(name,set())
        assert {r['Ref'] for r in rows if r['Side']=='bottom'}==expected,rows
        coord = {p['Ref']:(round(float(p['PosX'])-100,3),round(-float(p['PosY'])-70,3))
                 for p in rows}

    if name=='Tab5':
        assert coord['J1']==(12.89,26.67) and coord['J2']==(28.13,26.67)
        dnp = {c.get('ref') for c in ElementTree.parse(directory/'net.xml').findall(
            "components/comp[property]") if c.find("property[@name='dnp']") is not None}
        assert dnp == {'R1','R2'}
        expect('U1','- - - INT SDA SCL - - - - - V33 GND -')
        for j in ('J1','J2'):expect(j,'V33 SCL SDA GND INT')
        expect('R1','V33 SDA')
        expect('R2','V33 SCL')
        expect('R3','V33 INT')
    elif name=='Grip':
        assert coord['J1']==(8.5,12) and coord['J2']==(38,59.5)
        assert coord['JP1']==(38,21)
        expect('J1','V33 SCL SDA GND INT')
        expect('J2','GND SH1 SH2')
        expect('JP1','GND SIDE V33')
        expect('C5','AD1 GND')
        expect('C6','AD2 GND')
        assert coord['C5']==(4.27,13) and coord['C6']==(4.27,18)
        expect('RN2','V33 N W E S SH2 SH1 CLICK AUX')
        expect('U3','SIDE GND GND N E S W GND SH2 SH1 CLICK AUX INT SCL SDA V33')
        expect('U4','SIDE - GND AD1 AD2 GND GND V33 SDA SCL')
        for ref in ('C7','C8'):expect(ref,'V33 GND')
        expect('R4','V33 SCL')
        expect('R5','V33 SDA')
        assert coord['U3']==(15,40.75) and coord['U4']==(21,18)
        expect('JS1','AD1 GND CLICK AD2 GND V33')
        assert coord['JS1']==(21,18)
        for i,(key,xy) in enumerate(zip('N E S W AUX'.split(),[(26,39),(37,50),(26,61),(15,50),(7,58)]),1):
            expect(f'SW{i}',f'{key} {key} GND GND')
            assert coord[f'SW{i}']==xy, (i,coord)
    else:
        expect('J1','GND ONE TWO')
        expect('SW1','ONE ONE GND GND')
        expect('SW2','TWO TWO GND GND')
        assert coord['SW1']==(10.5,6) and coord['SW2']==(24.5,6)
    print(name,'pin map and placement checks passed')

def _drills(path, diameter, plated=False):
    with ZipFile(path) as archive:
        suffix='-PTH.drl' if plated else '-NPTH.drl'
        drills, = (p for p in archive.namelist() if p.endswith(suffix))
        data = archive.read(drills).decode()
        assert 'METRIC' in data
        tool, = re.findall(r'(T\d+)C'+re.escape(diameter)+r'\b', data)
        mounts = []
        current = None
        for line in data.splitlines():
            if re.fullmatch(r'T\d+', line):
                current = line
            hole = re.fullmatch(r'X([\d.]+)Y-([\d.]+)',line)
            if hole and current == tool:
                mounts.append([round(float(hole[1])-100,3),round(float(hole[2])-70,3)])
        return sorted(mounts)

def _mounts(path, diameter, count):
    holes=_drills(path,diameter)
    assert len(holes)==count,holes
    return holes

def check_grip_smd(path):
    """Verify rear copper and pin numbering independently of the layout generator."""
    import pcbnew as pcb
    board=pcb.LoadBoard(str(path))
    assert board.GetDesignSettings().GetBoardThickness()==pcb.FromMM(1.2)
    assert {z.GetLayer() for z in board.Zones() if z.GetNetname()=='/GND' and z.IsFilled()}=={pcb.F_Cu,pcb.B_Cu}
    parts={fp.GetReference():fp for fp in board.GetFootprints() if fp.GetAttributes() & pcb.FP_SMD}
    assert set(parts)=={'U3','U4','C7','C8','R4','R5'}
    for ref,fp in parts.items():
        assert fp.GetLayer()==pcb.B_Cu
        # Coordinates relative to package center, looking through the switch side.
        if ref=='U3':
            n,pitch,span,w,h=8,1.27,9.3,2,.6
            assert fp.GetValue()=='PCF8574DWR'
        elif ref=='U4':
            n,pitch,span,w,h=5,.5,4.4,1.45,.30
            assert fp.GetValue()=='ADS1015IDGSR'
        else:
            n,pitch,span,w,h=1,0,2,1.05,1.4
            assert fp.GetValue()==('100nF_0805' if ref.startswith('C') else '4k7_0805')
        assert len(list(fp.Pads()))==2*n
        for pad in fp.Pads():
            assert pad.GetAttribute()==pcb.PAD_ATTRIB_SMD and pad.GetDrillSize().x==0
            assert all(pad.IsOnLayer(layer) for layer in (pcb.B_Cu,pcb.B_Paste,pcb.B_Mask))
            assert not pad.IsOnLayer(pcb.F_Cu)
            index=int(pad.GetNumber())-1
            side=1 if index<n else -1
            if ref=='C7':side=-side
            point=pad.GetPosition()-fp.GetPosition()
            assert abs(pcb.ToMM(point.x)-side*span/2)<.001,(ref,index)
            assert abs(pcb.ToMM(point.y)-side*((index%n)-(n-1)/2)*pitch)<.001,(ref,index)
            assert pad.GetSize()==pcb.VECTOR2I(pcb.FromMM(w),pcb.FromMM(h))
            # No untented holes in the paste area.
            for via in board.GetTracks():
                if isinstance(via,pcb.PCB_VIA):
                    d=via.GetPosition()-pad.GetPosition()
                    assert abs(pcb.ToMM(d.x))>w/2+.35 or abs(pcb.ToMM(d.y))>h/2+.35
    print('A6 rear SMD pin order, lands, paste, vias and ground pours passed')
    return set(parts)

def check_filters(grip_archive):
    # TDK FG18: 2.50 mm lead pitch, leads up to 0.60 mm. At the pitch
    # tolerance extremes pre-form the leads to 2.54 mm before insertion.
    holes=_drills(grip_archive,'1.000',plated=True)
    for y in (13,18):
        for x in (3,5.54):
            assert [x,y] in holes,('Missing Grip filter drill',x,y)
    print('C5/C6 plated drills confirmed: 1.00 mm on 2.54 mm pitch')

def check_fit(build, grip_archive, carrier_archive):
    """Compare actual assembled part centers and screws with manufacturing data."""
    check_filters(grip_archive)
    fit = json.loads((build/'grip-fit.json').read_text())
    mounts = {'Grip':_mounts(grip_archive,'2.900',6),
              'Tab5':_mounts(carrier_archive,'2.400',3)}
    for hand in ('left','right','carrier'):
        name = 'Tab5' if hand=='carrier' else 'Grip'
        with (build/'site'/name/'placement.csv').open(encoding='utf-8-sig',newline='') as file:
            pos = {p['Ref']:[round(float(p['PosX'])-100,3),round(-float(p['PosY'])-70,3)]
                   for p in csv.DictReader(file)}
        refs = ['J1','J2','mounts']
        if hand!='carrier':
            refs += ['JS1','U3','U4','C7','C8','R4','R5']
        pos['mounts'] = mounts[name]
        for ref in refs:
            assert fit[hand][ref]==pos[ref], (hand,ref,fit[hand][ref],pos[ref])
    print('Both decks and carrier match placement coordinates and mounting drills')

def check_carrier_copper(path):
    """Check the larger of the boss and head footprints plus 0.2 mm for hole play."""
    import pcbnew as pcb
    board = pcb.LoadBoard(str(path))
    def xy(v):
        return complex(v.x,v.y)/1e6

    def trace_gap(track,center):
        if isinstance(track,pcb.PCB_VIA):
            width=max(track.GetWidth(layer) for layer in (pcb.F_Cu,pcb.B_Cu))
            return abs(xy(track.GetPosition())-center)-width/2e6
        assert not isinstance(track,pcb.PCB_ARC), 'Mount check expects straight tracks'
        a = xy(track.GetStart())
        d = xy(track.GetEnd())-a
        t = max(0,min(1,((center-a)/d).real)) if d else 0
        return abs(a+t*d-center)-track.GetWidth()/2e6

    assert board.GetAreaCount()==0, 'Recheck carrier mounting clearances for zone fills'
    holes = [fp for fp in board.GetFootprints() if fp.GetReference().startswith('H')]
    assert len(holes)==3
    for fp in holes:
        center=xy(fp.GetPosition())
        traces=min(trace_gap(track,center) for track in board.GetTracks())
        # Circumscribed circles cover rotated and rectangular pads conservatively.
        pads=min(abs(xy(pad.GetPosition())-center)-abs(xy(pad.GetSize()))/2
                 for pad in board.GetPads() if pad.GetNumber())
        print(fp.GetReference(),'trace and pad radial clearance',round(traces,3),round(pads,3))
        assert min(traces,pads)>2.8,(fp.GetReference(),traces,pads)

def check_shoulder_outline(path):
    """Use Edge.Cuts centerlines, excluding plot stroke width."""
    import pcbnew as pcb
    board=pcb.LoadBoard(str(path))
    assert board.GetDesignSettings().GetBoardThickness()==pcb.FromMM(1.6)
    def point(p):
        return (pcb.ToMM(p.x),pcb.ToMM(p.y))
    edges=[d for d in board.GetDrawings() if d.GetLayer()==pcb.Edge_Cuts]
    assert len(edges)==4 and all(d.GetShape()==pcb.SHAPE_T_SEGMENT for d in edges)
    corners=[(100,70),(135,70),(135,82),(100,82)]
    expected={frozenset((corners[i-1],corners[i])) for i in range(4)}
    assert {frozenset((point(d.GetStart()),point(d.GetEnd()))) for d in edges}==expected
    print('Shoulder outline and thickness match the 35 x 12 x 1.6 mm deck capture')
