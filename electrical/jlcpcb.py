"""JLCPCB Economic PCBA upload files for one unpanelized A6 Grip."""
import csv
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

# Exact order codes also drive the generic SMT BOM. Basic changes only passives.
parts = {
    'U3': ('Texas Instruments', 'PCF8574DWR', 'SOIC-16-300mil', 'C2652271'),
    'U4': ('Texas Instruments', 'ADS1015IDGSR', 'VSSOP-10-0.5mm', 'C193969'),
    'C7 C8': ('KEMET', 'C0805C104K5RACTU', '0805', 'C3018562'),
    'R4 R5': ('Yageo', 'RC0805FR-074K7L', '0805', 'C60816'),
}
basic = {
    'C7 C8': ('Yageo', 'CC0805KRX7R9BB104', '0805', 'C49678'),
    'R4 R5': ('UNI-ROYAL', '0805W8F4701T5E', '0805', 'C17673'),
}

def export(folder, gerbers, subset):
    refs = {r for group in parts for r in group.split()}
    assert len(subset) == 6 and {p['Ref'] for p in subset} == refs
    paste = folder/'Grip-B_Paste.gbr'
    data = paste.read_text()
    assert '%FSLAX46Y46*%' in data and '%MOMM*%' in data
    # Derive independent centers in Gerber coordinates. Catch a flipped axis,
    # wrong origin or a changed footprint before publishing the CPL.
    blocks = dict(re.findall(r'%TO\.C,(\w+)\*%(.*?)%TD\*%', data, re.S))
    assert set(blocks) == refs
    cpl = folder/'JLC-CPL.csv'
    with cpl.open('w', newline='', encoding='ascii') as f:
        writer = csv.writer(f)
        writer.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
        for row in subset:
            ref = row['Ref']
            assert row['Side'] == 'bottom' and float(row['Rot']) == 180
            pads = re.findall(r'X(-?\d+)Y(-?\d+)D03\*', blocks[ref])
            assert len(pads) == {'U3':16,'U4':10}.get(ref,2)
            for col,axis in enumerate(('PosX','PosY')):
                center = sum(int(p[col]) for p in pads)/len(pads)/1e6
                assert abs(center-float(row[axis])) < .0001, (ref,axis,center)
            writer.writerow([ref,row['PosX']+'mm',row['PosY']+'mm','Bottom','180'])

    files = [cpl]
    for label, selection in [('exact',parts),('basic-passives',parts | basic)]:
        bom = folder/f'JLC-BOM-{label}.csv'
        with bom.open('w', newline='', encoding='ascii') as f:
            writer = csv.writer(f)
            writer.writerow(['Comment','Designator','Footprint','LCSC Part #'])
            for group,(_,mpn,package,code) in selection.items():
                writer.writerow([mpn,','.join(group.split()),package,code])
        with bom.open(newline='') as f:
            rows = list(csv.DictReader(f))
        assert sorted(r for row in rows for r in row['Designator'].split(',')) == sorted(refs)
        assert len({row['LCSC Part #'] for row in rows}) == 4
        files.append(bom)

    fab = folder/'JLC-Gerbers.zip'
    with ZipFile(gerbers) as source, ZipFile(fab,'w',ZIP_DEFLATED) as dest:
        for name in source.namelist():
            dest.writestr(name,source.read(name))
        dest.write(paste,'Grip.gbp')
    guide = Path(__file__).with_name('JLCPCB.md')
    with ZipFile(folder/'Grip-A6-JLCPCB.zip','w',ZIP_DEFLATED) as kit:
        for path in [fab,*files,guide,folder/'back.png']:
            kit.write(path,path.name)
    print('JLCPCB A6 Grip BOMs and six bottom CPL centers verified against 34 paste flashes')
