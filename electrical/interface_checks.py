"""A4 independent interface tests against KiCad exports. Coordinates are in mm."""
import csv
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
        expected={'Grip':{'J1'},'RightGrip':{'J1','J2','U3','U4'}}.get(name,set())
        assert {r['Ref'] for r in rows if r['Side']=='bottom'}==expected,rows
        coord = {p['Ref']:(round(float(p['PosX'])-100,3),round(-float(p['PosY'])-70,3))
                 for p in rows}

    if name=='Tab5':
        assert coord['J1']==(22.86,35.67)
        assert coord['J2']==(33.02,35.75)
        assert coord['J3']==(33.02,23.59)
        expect('U1','LX LY - INT SDA SCL - - - - - V33 GND -')
        expect('C3','LX GND')
        expect('C4','LY GND')
        expect('J1','V33 GND LX LY LS UP RIGHT DOWN LEFT BACK')
        expect('J2','V33 SCL SDA GND INT')
        expect('J3','GND L1 L2')
        expect('RN1','V33 UP RIGHT DOWN LEFT L1 L2 LS BACK')
        expect('U2','GND GND GND UP RIGHT DOWN LEFT GND L1 L2 LS BACK INT SCL SDA V33')
        expect('C1','V33 GND')
        expect('R1','V33 SDA')
        expect('R2','V33 SCL')
        expect('R3','V33 INT')
    elif name in ('Grip','RightGrip'):
        if name=='Grip':
            assert coord['J1']==(21,67.5)
            expect('J1','V33 GND AD1 AD2 CLICK N E S W AUX')
        else:
            assert coord['J1']==(18,3.5) and coord['J2']==(38,59.5)
            expect('J1','V33 SCL SDA GND INT')
            expect('J2','GND R2 R1')
            expect('C5','AD1 GND')
            expect('C6','AD2 GND')
            expect('RN2','V33 N W E S R1 R2 CLICK AUX')
            expect('U3','V33 GND SCL SDA INT V33 V33 AUX CLICK R2 R1 S E W N GND')
            expect('U4','V33 GND SCL SDA GND - - - - AD2 AD1 -')
            assert coord['U3']==(21,61.35) and coord['U4']==(21,38.35)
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
