"""Price the two generated Grip BOMs against JLCPCB's public USD catalog."""
import csv
from datetime import datetime, timezone, timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from html import escape
import json
import re
import time
from urllib.request import Request, urlopen
from urllib.error import URLError
from http.client import HTTPException

CATALOG = 'https://jlcpcb.com/partdetail/'
FEES = 'https://jlcpcb.com/help/article/pcb-assembly-price'
PREVIOUS = 'https://finger563.github.io/tab5-gamepad/Grip/JLC-costs.json'
VARIANTS = {'basic-passives': 'Basic passives', 'exact': 'Original parts'}
QUANTITIES = (2, 5, 10)
SETUP, STENCIL, FEEDER, JOINT = map(D, ('8.18','1.53','3.07','0.0016'))
BOARDS = (2, 5)  # USD per batch, estimate only
FAILURES = (OSError, URLError, HTTPException, ValueError, KeyError, TypeError, IndexError)


def fetch(url):
    req = Request(url, headers={'User-Agent':'Tab5-gamepad BOM checker (+https://github.com/finger563/tab5-gamepad)',
                                'Accept-Language':'en-US'})
    with urlopen(req, timeout=12) as reply:
        return reply.read(4000000).decode('utf8')


def parse(page, code, mpn):
    # Public part pages contain additional recommended products. Require an
    # exact code, model and currency before using any supplier numbers.
    page = page.replace(r'\"','"')
    if 'Economic and Standard' not in page or '"priceCurrency":"USD"' not in page:
        raise ValueError('USD Economic assembly listing missing')
    decoder = json.JSONDecoder()
    for m in re.finditer(r'"componentInfo":(?=\{)', page):
        info = decoder.raw_decode(page, m.end())[0]
        if (info.get('componentCode') == code and info.get('componentModelEn') == mpn
                and 'overseasStockCount' in info and 'assemblyMode' in info):
            break
    else:
        raise ValueError('catalog identity mismatch')
    if info['assemblyMode'] != 'smtWeld':
        raise ValueError('not SMT')
    tiers = re.findall(r'"componentCode":"'+re.escape(code)+
                       r'","startNumber":(\d+),"endNumber":(?:\d+|null),"productPrice":([\d.]+)', page)
    return dict(mpn=mpn, stock=info['overseasStockCount'], minimum=info['leastPatchNumber'],
                loss=info['lossNumber'], category={'base':'Basic','expand':'Extended'}[info['componentLibraryType']],
                tiers={n:price for n,price in tiers})


def validate(part, mpn):
    if part['mpn'] != mpn or part['category'] not in ('Basic','Extended'):
        raise ValueError('wrong part or library')
    for field in ('stock','minimum','loss'):
        if type(part[field]) is not int or part[field] < 0:
            raise ValueError('invalid '+field)
    tiers = part['tiers']
    if not isinstance(tiers,dict) or '1' not in tiers:
        raise ValueError('price unavailable')
    for n,price in tiers.items():
        if not n.isdigit() or not re.fullmatch(r'\d+(?:\.\d+)?',price) or D(price)<=0:
            raise ValueError('invalid price')


def read_boms(folder):
    models, boms = {}, {}
    for variant in VARIANTS:
        bom = boms[variant] = {}
        with (folder/f'JLC-BOM-{variant}.csv').open(newline='',encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                code, mpn = row['LCSC Part #'], row['Comment']
                if not re.fullmatch('C[1-9][0-9]*',code) or models.setdefault(code,mpn)!=mpn or code in bom:
                    raise ValueError('invalid or conflicting catalog code')
                bom[code] = row['Designator'].split(',')
        if sorted(r for refs in bom.values() for r in refs)!=['C7','C8','R4','R5','U3','U4']:
            raise ValueError('unexpected Grip population')
    return models,boms


def lookup(models, now):
    parts, previous = {}, None
    for code,mpn in models.items():
        for attempt in range(2):
            try:
                item = parse(fetch(CATALOG+code),code,mpn)
                validate(item,mpn)
                parts[code] = dict(item,checked=now.isoformat(),status='checked')
                break
            except FAILURES as error:
                if attempt == 0:
                    time.sleep(2)
                    continue
                print(f'::warning::JLCPCB check unavailable for {code} ({type(error).__name__})')
        if code in parts:
            continue
        if previous is None:
            previous = {}
            try:
                previous = json.loads(fetch(PREVIOUS))['parts']
            except FAILURES:
                pass
        try:
            old = previous[code]
            validate(old,mpn)
            if not timedelta(0) <= now-datetime.fromisoformat(old['checked']) <= timedelta(days=7):
                raise ValueError('expired')
            parts[code] = dict(old,status='cached')
        except FAILURES:
            parts[code] = dict(status='unknown',mpn=mpn)
    return parts


def money(value):
    return str(value.quantize(D('0.01'),rounding=ROUND_HALF_UP))


def estimate(bom, parts, qty, joints):
    lines = {}
    total = D(0)
    feeders = 0
    for code,refs in bom.items():
        part = parts[code]
        if part['status']=='unknown':
            continue
        need = max(part['minimum'],qty*len(refs)+part['loss'])
        tier = max(int(n) for n in part['tiers'] if int(n)<=need)
        unit = D(part['tiers'][str(tier)])
        lines[code] = dict(required=need,unit=str(unit),short=part['stock']<need)
        feeders += part['category']=='Extended'
        total += unit*need
    if len(lines)!=len(bom):
        return dict(status='Unavailable',lines=lines)
    fees = SETUP+STENCIL+FEEDER*feeders+qty*joints*JOINT
    short = any(line['short'] for line in lines.values())
    cached = any(parts[c]['status']=='cached' for c in bom)
    status = 'Shortage' if short else 'In stock'
    if cached:
        status = 'Cached shortage' if short else 'Cached estimate'
    return dict(status=status,lines=lines,parts=money(total),assembly=money(fees),
                order=[money(total+fees+b) for b in BOARDS],
                per_board=[money((total+fees+b)/qty) for b in BOARDS])


def report(folder, now):
    models,boms = read_boms(folder)
    joints = (folder/'Grip-B_Paste.gbr').read_text().count('D03*')
    if joints != 34:
        raise ValueError('Grip paste count changed')
    parts = lookup(models,now)
    orders = {v:{str(q):estimate(bom,parts,q,joints) for q in QUANTITIES} for v,bom in boms.items()}
    return dict(attempted=now.isoformat(),parts=parts,boms=boms,orders=orders,
                assumptions=dict(setup=str(SETUP),stencil=str(STENCIL),extended=str(FEEDER),
                                 joint=str(JOINT),joints=joints,boards=BOARDS,currency='USD'))


def render(data):
    def price(pair):
        return f'${pair[0]}–${pair[1]}' if pair else '—'

    def table(headings, rows):
        return ('<div class="scroll"><table><thead><tr>'+
                ''.join(f'<th>{h}</th>' for h in headings)+'</tr></thead><tbody>'+
                ''.join('<tr>'+''.join(f'<td>{value}</td>' for value in row)+'</tr>' for row in rows)+
                '</tbody></table></div>')

    def stamp(iso):
        return datetime.fromisoformat(iso).strftime('%d %b %Y · %H:%M UTC')

    rows = []
    for q in QUANTITIES:
        for key,title in VARIANTS.items():
            order = data['orders'][key][str(q)]
            ok = order['status']=='In stock'
            def cost(field):
                return '$'+order[field] if field in order else '—'
            status = '<span class="'+('available' if ok else 'notice')+'">'+order['status']+'</span>'
            rows.append([q,f'<a href="Grip/JLC-BOM-{key}.csv">{title}</a>',
                         '<strong>'+price(order.get('order'))+'</strong>',price(order.get('per_board')),
                         cost('parts'),cost('assembly'),status])
    summary = table(['Grips','BOM ↓','Order total','Per Grip','Parts','Assembly','Stock'],rows)
    stock = []
    for code,part in data['parts'].items():
        variant = next(v for v,b in data['boms'].items() if code in b)
        refs = ', '.join(data['boms'][variant][code])
        link = f'<a href="{CATALOG}{code}">{code}</a>'
        cells = [refs,escape(part['mpn']),link,escape(part.get('category','—'))]
        cells.append(format(part['stock'],',') if 'stock' in part else 'Unknown')
        for q in QUANTITIES:
            line = data['orders'][variant][str(q)].get('lines',{}).get(code)
            label = '—'
            if line:
                label = f"{line['required']} × ${line['unit']}"
                if line['short']:
                    label = '<span class="notice">'+label+' · short</span>'
            cells.append(label)
        cells.append(('Cached ' if part['status']=='cached' else '')+stamp(part['checked'])
                     if 'checked' in part else 'Unavailable')
        stock.append(cells)
    details = table(['Refs','Part','JLCPCB','Class','Stock','2 Grips','5 Grips','10 Grips','Checked'],stock)
    return f"""<article id="costs">
<small>JLCPCB · ECONOMIC PCBA · USD</small>
<h2>Grip assembly costs</h2>
<p>Two identical Grips make one gamepad. Last check attempted {stamp(data['attempted'])}.</p>
{summary}
<p>Totals include a ${BOARDS[0]}–${BOARDS[1]} bare board allowance per order. Excludes shipping, tax, import charges, optional services and hand-installed parts. Stock is unreserved. Confirm the final quote at checkout.</p>
<details><summary>Component stock, price breaks and assumptions</summary>
<p>Each cell shows the estimated purchase quantity × unit price. The quantity is the greater of the catalog minimum and fitted quantity plus the listed loss allowance.</p>
{details}
<p>Bottom side only. <a href="{FEES}">Economic assembly rates</a> used here are ${SETUP} setup, ${STENCIL} stencil, ${FEEDER} per distinct Extended part and ${JOINT} per joint for {data['assumptions']['joints']} joints per Grip. Rates and board allowance are fixed assumptions. Component prices refresh with CI. Cached entries are at most seven days old at build time.</p>
</details><nav><a href="Grip/Grip-A6-JLCPCB.zip">Order kit</a><a href="Grip/JLC-costs.json">Cost data (JSON)</a></nav>
</article>"""


def publish(folder):
    data = report(folder,datetime.now(timezone.utc).replace(microsecond=0))
    (folder/'JLC-costs.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    for variant,orders in data['orders'].items():
        for count,row in orders.items():
            print(variant,count,row['status'],row.get('order','unknown'))
            if 'shortage' in row['status'].lower():
                print(f'::warning::Insufficient JLCPCB stock for {count} Grips ({variant})')
    return render(data)
