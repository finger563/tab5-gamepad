"""Build a standalone static manufacturing guide from the checked-in KiCad projects."""
import csv
import jlcpcb
import jlc_costs
import json
from interface_checks import check_fit, check_carrier_copper, check_shoulder_outline, check_grip_smd
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from fabricate import here, out, run, archive_name  # runs checks and regenerates all fabrication ZIPs

root = here.parent
site = root / 'build' / 'site'
site.mkdir(parents=True, exist_ok=True)
ibom = root / 'build/ibom/InteractiveHtmlBom/generate_interactive_bom.py'
os.environ['INTERACTIVE_HTML_BOM_NO_DISPLAY']='1'
commit = os.environ.get('GITHUB_SHA', 'main')
assert re.fullmatch('main|[a-f0-9]{40}',commit)
repo = 'https://github.com/finger563/tab5-gamepad'
cards = []
for name, title, thickness, dimensions, qty, count in [
        ('Tab5','Controller','1.6','38.1 × 30.48',1,6),
        ('Grip','Universal grip','1.2','42 × 74',2,18),
        ('Shoulder','Shoulder','1.6','35 × 12',2,3)]:
    folder = site/name
    folder.mkdir(exist_ok=True)
    base = (here if name=='Tab5' else here/name)/name
    pcb, sch = base.with_suffix('.kicad_pcb'), base.with_suffix('.kicad_sch')
    target = archive_name(name, thickness)
    shutil.copyfile(out/target,folder/target)
    run('sch','export','pdf','-o',folder/'schematic.pdf',sch)
    run('sch','export','bom','--group-by','Value','--string-delimiter','"','-o',folder/'bom.csv',sch)
    run('pcb','export','pos','--side','both','--units','mm','--format','csv','-o',folder/'placement.csv',pcb)
    run('pcb','export','pdf','--mode-multipage','--layers','F.Silkscreen,B.Silkscreen,F.Cu,B.Cu',
        '--common-layers','Edge.Cuts','--scale','1','-o',folder/'layers.pdf',pcb)
    run('pcb','export','step','--force','--board-only','-o',folder/'board.step',pcb)
    run('pcb','export','ipcd356','-o',folder/'test.d356',pcb)
    for view,side,angle in [('front','top','0,0,0'),('back','bottom','0,0,0'),('angle','top','-25,10,-16')]:
        run('pcb','render','--quality','high','--side',side,'--rotate',angle,'--zoom','0.77',
            '--width','1600','--height','1350','--background','transparent','-o',folder/(view+'.png'),pcb)
    subprocess.run([sys.executable,ibom,pcb,'--no-browser','--name-format','ibom','--dest-dir',folder,
                    '--show-fabrication','--include-tracks','--include-nets','--highlight-row-on-click',
                    '--checkboxes','Sourced,Installed,Tested'],check=True)
    with (folder/'placement.csv').open(encoding='utf-8-sig',newline='') as f:
        positions=list(csv.DictReader(f))
    assert len(positions)==count and len({p['Ref'] for p in positions})==count
    assert all(p['Side'] in ('top','bottom') for p in positions)
    assert (folder/'ibom.html').stat().st_size>30000
    links = [(target,'Gerbers + drills'),('placement.csv','Placement CSV'),('bom.csv','Board BOM'),
             ('schematic.pdf','Schematic'),('layers.pdf','1:1 layers'),('board.step','Bare STEP'),('test.d356','IPC-D-356')]
    if name=='Grip':
        fitted=check_grip_smd(pcb)
        run('pcb','export','gerbers','--layers','B.Paste','--no-protel-ext','-o',folder,pcb)
        paste=(folder/'Grip-B_Paste.gbr').read_text()
        assert 'FileFunction,Paste,Bot' in paste and paste.count('D03*')==34
        (folder/'Grip-job.gbrjob').unlink(missing_ok=True)
        variants=jlcpcb.selections(jlcpcb.read_fields(sch,fitted))
        smt=variants['exact']
        with (folder/'smt-bom.csv').open('w',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['References','Manufacturer','MPN','Qty per PCB','Qty per controller'])
            for group,(mfr,part,_,_) in smt.items():
                n=len(group.split())
                writer.writerow([group,mfr,part,n,2*n])
        with (folder/'smt-placement.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(positions[0]))
            writer.writeheader()
            subset=[p for p in positions if p['Ref'] in fitted]
            assert len(subset)==6 and all(p['Side']=='bottom' for p in subset)
            writer.writerows(subset)
        jlcpcb.export(folder,folder/target,subset,variants)
        links.extend([('Grip-A6-JLCPCB.zip','JLCPCB order kit'),('JLC-Gerbers.zip','JLC Gerbers + paste'),
                      ('JLC-parts.html','JLC parts by variant'),('JLC-CPL.csv','JLC CPL'),('JLC-BOM-basic-passives.csv','JLC BOM · Basic passives'),
                      ('JLC-BOM-exact.csv','JLC BOM · original'),('Grip-B_Paste.gbr','Rear paste'),('smt-bom.csv','SMT BOM'),
                      ('smt-placement.csv','SMT placement')])
    downloads=''.join(f'<a href="{name}/{file}">{label}</a>' for file,label in links)
    views=''.join(f'<a href="{name}/{v}.png">{v.title()}</a>' for v in ['front','back','angle'])
    cards.append(f"""<article><h2>{title} <small>× {qty}</small></h2><p>{dimensions} mm · {thickness} mm FR-4</p>
    <a class="board" href="{name}/ibom.html"><img src="{name}/{'back' if name=='Grip' else 'angle'}.png" alt="{title} board"></a>
    <nav>{views}</nav><a class="action" href="{name}/ibom.html">Interactive BOM ↗</a>
    <div class="files">{downloads}</div></article>""")

check_carrier_copper(here/'Tab5.kicad_pcb')
check_shoulder_outline(here/'Shoulder/Shoulder.kicad_pcb')
check_fit(root/'build',out/archive_name('Grip','1.2'),out/archive_name('Tab5','1.6'))

def archive(dest, files, parent):
    with ZipFile(dest,'w',ZIP_DEFLATED) as z:
        for path in sorted(files):
            if path.is_file() and path!=dest:
                z.write(path,path.relative_to(parent).as_posix())

stls=list((root/'mechanical/print').glob('*.stl'))
assert len(stls)==9
archive(site/'print.zip',stls,root/'mechanical/print')
quick = root/'mechanical/quick'
mockup = list(quick.glob('*.stl'))
assert len(mockup)==8 and (quick/'PRINT.md').is_file()
archive(site/'quick.zip',mockup+[quick/'PRINT.md'],quick)
gauges=root/'mechanical/gauges'
assert len(list(gauges.glob('*.stl')))==7
latch_files=[gauges/name for name in ['Latch base.stl','Receiver sample.stl','FIT.md']]
latch_files+=[root/'mechanical/print'/name for name in ('Dovetail.stl','Latch button.stl')]
archive(site/'latch-fit.zip',latch_files,root/'mechanical')
shutil.copyfile(root/'build/latches.csv',site/'latches.csv')
with (site/'latches.csv').open(newline='') as f:
    rows=list(csv.DictReader(f))
    assert len(rows)==8 and {(r['Spring'],r['Grip'],r['State']) for r in rows}=={
        (part,hand,state) for part in ('LC016A01S','PC012-120-5750-SST-0250-CG-N-IN')
        for hand in ('Left','Right') for state in ('Latched','Pressed')}
archive(site/'shoulder-fit.zip',[gauges/name for name in ('Shoulder gauge.stl','Guide section.stl',
    'Capture deck.stl','FIT.md')]+[root/'mechanical/print/Plunger.stl'],root/'mechanical')
archive(site/'gauges.zip',list(gauges.glob('*.stl'))+[gauges/'FIT.md'],gauges)
for suffix in ('','-short','-inset','-long'):
    report=f'harness{suffix}.csv'
    shutil.copyfile(root/'build'/report,site/report)
shutil.copyfile(root/'build/harness.svg',site/'harness.svg')
shutil.copyfile(root/'build/flex.csv',site/'flex.csv')
shutil.copyfile(root/'build/flex.svg',site/'flex.svg')
with (site/'flex.csv').open(newline='') as f:
    assert len(list(csv.DictReader(f)))==22
with (site/'harness.csv').open(newline='') as f:
    assert len(list(csv.DictReader(f)))==16
for film in ('assembly','docking'):
    shots=json.loads((root/'build'/film/'shots.json').read_text(encoding='utf8'))
    cues=(root/'renders'/f'{film}.vtt').read_text(encoding='utf8').strip().split('\n\n')
    assert [c.splitlines()[-1] for c in cues[1:]]==[shot[2] for shot in shots], film
    for src in [root/'build'/f'{film}.blend',root/'renders'/f'{film}.mp4',root/'renders'/f'{film}.vtt']:
        shutil.copyfile(src,site/src.name)
for source in ('electrical/wiring.svg','electrical/JLCPCB.md','BOM.md','HARDWARE_REVIEW.md','ASSEMBLY.md','mechanical/Tab5.blend','renders/assembled.png','renders/front.png',
               'renders/rear.png','renders/exploded.png','renders/guide.png','renders/capture.png','renders/locators.png','renders/supports.png','renders/integrated.png','renders/dovetail.png','renders/latch.png','LICENSES/CERN-OHL-P-2.0.txt','LICENSES/MIT.txt'):
    shutil.copyfile(root/source,site/Path(source).name)
(site/'index.html').write_text((here/'site.html').read_text(encoding='utf8').replace('@@CARDS@@',''.join(cards))
    .replace('@@COSTS@@',jlc_costs.publish(site/'Grip'))
    .replace('@@SHA@@',commit[:8]).replace('@@SOURCE@@',repo+'/blob/'+commit),encoding='utf8')
for name in re.findall(r'(?:href|src)="([^"]+)"',(site/'index.html').read_text(encoding='utf8')):
    if not name.startswith(('https://','#')) and name not in ('all.zip','SHA256SUMS'):
        assert (site/name).stat().st_size>0, name
archive(site/'all.zip',[p for p in site.rglob('*') if p.name!='SHA256SUMS'],site)
(site/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(site).as_posix()+'\n'
    for p in sorted(site.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
