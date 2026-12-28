"""JLCPCB Economic PCBA upload files for one unpanelized A6 Grip."""
import csv
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from html import escape
import os
import shutil
import subprocess
from tempfile import TemporaryDirectory

EXACT = ('Manufacturer', 'MPN', 'JLCPCB Package', 'JLCPCB Part #')
BASIC = ('Basic Manufacturer', 'Basic MPN', 'Basic JLCPCB Part #')


def read_fields(schematic, refs):
    """Read saved Grip symbol properties using KiCad, also before regeneration."""
    cli = os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
    columns = ','.join(('Reference', 'Value', *EXACT, *BASIC))
    with TemporaryDirectory() as work:
        dest = Path(work)/'fields.csv'
        subprocess.run([cli, 'sch', 'export', 'bom', '--exclude-dnp', '--fields', columns,
                        '--labels', columns, '-o', dest, schematic], check=True)
        with dest.open(encoding='utf-8-sig', newline='') as f:
            rows = list(csv.DictReader(f))
    result = {}
    for row in rows:
        ref = row['Reference']
        fields = {k: row[k].strip() for k in EXACT+BASIC if row[k].strip()}
        if ref not in refs:
            if any(k in fields for k in ('JLCPCB Part #','Basic JLCPCB Part #')):
                raise ValueError(f'{ref}: unexpected JLCPCB part outside rear SMT set')
            continue
        keys = EXACT+BASIC if ref.startswith(('C','R')) else EXACT
        if ref in result or set(fields) != set(keys):
            raise ValueError(f'{ref}: duplicate or incomplete Grip fields, expected {keys}')
        for key in keys:
            if key.endswith('Part #') and not re.fullmatch(r'C[1-9][0-9]*',fields[key]):
                raise ValueError(f'{ref}: invalid {key}')
        if ref.startswith('U') and fields['MPN'] != row['Value']:
            raise ValueError(f'{ref}: chip MPN must match schematic value')
        result[ref] = fields
    if set(result) != set(refs):
        raise ValueError(f'Missing populated Grip references: {set(refs)-set(result)}')
    return result


def sync_board(board, fields):
    """Mirror symbol metadata for KiCad parity, never source the BOM from it."""
    import pcbnew
    for ref, row in fields.items():
        fp = board.FindFootprintByReference(ref)
        for key,value in row.items():
            fp.SetField(key,value)
            field = fp.GetField(key)
            field.SetVisible(False)
            field.SetLayer(pcbnew.B_Fab)
            field.SetMirrored(True)
            field.SetPosition(fp.GetPosition())


def selections(fields):
    """Group identical parts while retaining the schematic's per-symbol choices."""
    variants = {}
    codes = {}
    for label in ('exact','basic-passives'):
        groups = {}
        for ref in sorted(fields, key=lambda r: (not r.startswith('U'),r)):
            row = fields[ref]
            mfr,mpn,package,code = (row[k] for k in EXACT)
            if label == 'basic-passives' and BASIC[0] in row:
                mfr,mpn,code = (row[k] for k in BASIC)
                if code == row[EXACT[-1]]:
                    raise ValueError(f'{ref}: repeated original part in Basic option')
            if codes.setdefault(code,(mfr,mpn,package)) != (mfr,mpn,package):
                raise ValueError(f'{ref}: conflicting part for {code}')
            groups.setdefault((mfr,mpn,package,code),[]).append(ref)
        if sorted(map(' '.join,groups.values())) != ['C7 C8','R4 R5','U3','U4']:
            raise ValueError(f'{label}: expected two chips and two matched passive pairs')
        variants[label] = {' '.join(group): part for part,group in groups.items()}
    return variants


def catalog(folder, variants):
    page = folder/'JLC-parts.html'
    lines = ['<!doctype html><meta charset="utf-8"><title>A6 Grip parts</title>',
             '<style>body{font:16px system-ui;margin:3em}td,th{padding:.5em;text-align:left;border-bottom:1px solid #ccc}</style>',
             '<h1>A6 Grip · JLCPCB parts per board</h1>']
    for label,groups in variants.items():
        lines.append(f'<h2>{label}</h2><table><tr><th>Refs<th>Manufacturer<th>MPN<th>Package<th>JLCPCB')
        for group,(mfr,mpn,package,code) in groups.items():
            lines.append('<tr>'+''.join('<td>'+escape(v) for v in (group,mfr,mpn,package))+
                         f'<td><a href="https://jlcpcb.com/partdetail/{code}">{code}</a>')
        lines.append('</table>')
    page.write_text('\n'.join(lines),encoding='utf8')
    return page


def export(folder, gerbers, subset, variants):
    parts = variants["exact"]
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

    files = [cpl,catalog(folder,variants)]
    for label, selection in variants.items():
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
