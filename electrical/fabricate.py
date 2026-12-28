"""Run with any Python 3.10+ and KiCad 10 CLI. Reject violations before plotting."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import os
import shutil
import subprocess
from interface_checks import check

here = Path(__file__).resolve().parent
out = here / 'fabrication'
out.mkdir(exist_ok=True)
cli = os.environ.get('KICAD_CLI') or shutil.which('kicad-cli') or r'C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'

def run(*args):
    subprocess.run([cli,*args],check=True)

def archive_name(name, thickness):
    revision = 'A3' if name == 'Shoulder' else 'A4'
    return f'{name}-{revision}-{thickness}mm.zip'

for name, thickness in [('Tab5','1.6'),('Grip','1.2'),('RightGrip','1.2'),('Shoulder','1.6')]:
    base = (here if name == 'Tab5' else here / name) / name
    pcb = base.with_suffix('.kicad_pcb')
    assert f'(thickness {thickness})' in pcb.read_text()
    with TemporaryDirectory() as directory:
        work=Path(directory)
        run('sch','erc','--exit-code-violations','-o',work/'erc.txt',base.with_suffix('.kicad_sch'))
        run('pcb','drc','--schematic-parity','--exit-code-violations','-o',work/'drc.txt',pcb)
        run('sch','export','netlist','--format','kicadxml','-o',work/'net.xml',base.with_suffix('.kicad_sch'))
        run('pcb','export','pos','--format','csv','--units','mm','-o',work/'pos.csv',pcb)
        check(name,work)
        plots=work/'gerbers'
        plots.mkdir()
        run('pcb','export','gerbers','--layers','F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts','-o',plots,pcb)
        run('pcb','export','drill','--excellon-separate-th','-o',plots,pcb)
        files=[file for file in plots.iterdir() if file.suffix!='.gbrjob']
        assert {'.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.drl'} <= {p.suffix.lower() for p in files},files
        if name!='Tab5':
            assert any('NPTH' in p.name for p in files)
        with ZipFile(out/archive_name(name, thickness),'w',ZIP_DEFLATED) as archive:
            for path in sorted(files):
                archive.write(path,path.name)
