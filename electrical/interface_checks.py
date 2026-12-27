"""A3 independent interface tests against KiCad exports. Coordinates are in mm."""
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
        coord = {p['Ref']:(round(float(p['PosX'])-100,3),round(-float(p['PosY'])-70,3))
                 for p in csv.DictReader(f)}

    if name=='Tab5':
        expect('U1','LX LY - RX SDA SCL - - RY - - V33 GND -')
        for i, signal in enumerate(['LX','LY','RX','RY'],3):
            expect(f'C{i}',signal+' GND')
        for side, keys, axes in [(1,'UP RIGHT DOWN LEFT L1 L2 LS BACK','LX LY'),
                                  (2,'A B X Y R1 R2 RS START','RX RY')]:
            expect(f'J{side}',f'V33 GND {axes} {keys}')
            expect(f'RN{side}','V33 '+keys)
            addr = 'GND' if side==1 else 'V33'
            first, second = keys.split()[:4], keys.split()[4:]
            expect(f'U{side+1}',f'{addr} GND GND '+' '.join(first)+' GND '+' '.join(second)+' - SCL SDA V33')
            expect(f'C{side}','V33 GND')
        expect('R1','V33 SDA')
        expect('R2','V33 SCL')
    elif name=='Grip':
        expect('J1','V33 GND AD1 AD2 CLICK N E S W AUX')
        expect('JS1','AD1 GND CLICK AD2 GND V33')
        assert coord['JS1']==(18,18)
        for i,(key,xy) in enumerate(zip('N E S W AUX'.split(),[(26,39),(37,50),(26,61),(15,50),(7,58)]),1):
            expect(f'SW{i}',f'{key} {key} GND GND')
            assert coord[f'SW{i}']==xy, (i,coord)
    else:
        expect('J1','GND ONE TWO')
        expect('SW1','ONE ONE GND GND')
        expect('SW2','TWO TWO GND GND')
        assert coord['SW1']==(10.5,6) and coord['SW2']==(24.5,6)
    print(name,'pin map and placement checks passed')
