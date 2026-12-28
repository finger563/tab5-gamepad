"""Project checked Blender centerlines, looking from the screen through the decks."""
from pathlib import Path
import json

def render(points, dest: Path):
    rear=json.loads((Path(__file__).resolve().parents[1]/'electrical/Grip/rear.json').read_text())
    elements=[]
    add=elements.append
    add("""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1000" viewBox="0 0 1200 1000">
<title>A6 installed wire routes and lower saddle section</title>
<style>text{font:18px Arial,sans-serif;fill:#162437}.head{font-size:30px;font-weight:700}.sub{font-size:22px;font-weight:bold}.tag{font:bold 16px monospace;fill:#235754}</style>
<rect width="1200" height="1000" rx="20" fill="#f1f4f4"/>
<text x="46" y="52" class="head">A6   /   Wire routing</text>
<text x="46" y="86">Looking through the decks from the screen side  ·  Shoulders up  ·  Tablet span omitted  ·  Three M2 × 4 screws on carrier</text>""")
    colors=['#f16c28','#16978c','#e8ad16','#252935','#9454cc']
    for center,origin,hand in [(-118,300,'Left'),(104,900,'Right')]:
        s=-1 if center<0 else 1
        def xy(x,y):return origin+6.35*(x-center),395-6.35*y
        def rect(x,y,w,h,col,stroke='#adc3c2'):
            u,v=xy(x-w/2,y+h/2)
            add(f'<rect x="{u}" y="{v}" width="{w*6.35}" height="{h*6.35}" rx="5" fill="{col}" stroke="{stroke}"/>')
        def label(x,y,t):
            u,v=xy(x,y)
            add(f'<text class="tag" text-anchor="middle" x="{u}" y="{v+5}">{t}</text>')
        add(f'<text x="{origin}" y="126" class="sub" text-anchor="middle">{hand} Grip</text>')
        rect(center,-9,53,96,'#fff')
        rect(center,-5,42,74,'#ecf4f3')
        rect(center,35.9,35,2,'#93aaa9')
        if s<0:
            rect(center,20.7,38.1,30.48,'#e7eaf0')
            rect(center,25.78,17.8,21,'#bfcdd8')
            label(center,23,'XIAO')
            for u,v in [(-130.7,27.05),(-105.3,27.05),(-105.3,15.62)]:
                x,y=xy(u,v)
                add(f'<g transform="translate({x},{y})"><circle r="12" fill="#535e70"/><path fill="white" d="M-5 0l2.5-4.33h5L5 0 2.5 4.33h-5Z"/></g>')
        for ref,(u,v) in rear.items():
            x,y=center+s*(21-u),-5+s*(v-37)
            w,h={'U3':(11.3,10.3),'U4':(5.85,3.1)}.get(ref,(3.05,1.4))
            rect(x,y,w,h,'#bfddd0' if ref=='U3' else '#c0dcee' if ref=='U4' else '#f1b48c')
            if ref.startswith('U'):label(x,y,ref)
        for dx in (-17,17):
            for dy in (-33,33,-9*s):
                x,y=xy(center+dx,-5+dy)
                add(f'<circle cx="{x}" cy="{y}" r="14" fill="#b6bbbf" stroke="#818990"/>')
        rect(center+s*12.5,-5-s*25,4.5,11.9,'#fff7dc')
        rect(center-s*17,-5+s*22.5,4.5,7.9,'#fff7dc')
        if s<0:
            for x in (-124.16,-108.92):rect(x,9.27,11.9,4.5,'#fff7dc')
        # Draw far segments first. Projected crossings are resolved by the Z coordinate.
        segments=[]
        for (name,pin),path in points.items():
            color=colors[pin-1] if 'shoulder' not in name else colors[4-pin]
            seq=path[::5]+[path[-1]]
            for a,b in zip(seq,seq[1:]):
                if max(abs(a.x-center),abs(b.x-center))>32:continue
                x,y=xy(a.x,a.y)
                u,v=xy(b.x,b.y)
                segments.append(((a.z+b.z)/2,f'M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}',color))
        add('<g fill="none" stroke-linecap="round">')
        for z,line,col in sorted(segments):
            add(f'<path stroke="{col}" stroke-width="8" d="{line}"/>')
        add('</g>')
        label(center+29*s,-5-25*s,'J1')
        label(center-29*s,-5+22.5*s,'J2')
        if s<0:
            label(-124.16,4,'J1')
            label(-113,4,'J2')
    add('<text x="600" y="763" text-anchor="middle">U3 · PCF8574     /     U4 · ADS1015     /     Orange · 0805 passives</text>')
    add('<text x="46" y="811" class="sub">South rail  /  end view</text>')
    add('<path d="M61 846V953H294V846" stroke="#526a72" stroke-width="17" fill="none"/>')
    for i,(signal,col) in enumerate(zip(('3.3 V','SCL','SDA','GND','INT'),colors)):
        x=100+i*39;y=916-(i%2)*52
        ink='black' if i in (0,2) else 'white'
        add(f'<circle cx="{x}" cy="{y}" r="25" fill="{col}"/><text x="{x}" y="{y+6}" style="fill:{ink}" text-anchor="middle">{i+1}</text>')
        x=400+142*i
        add(f'<circle cx="{x}" cy="847" r="9" fill="{col}"/><text x="{x+18}" y="853">{i+1} {signal}</text>')
    add("""<text x="60" y="990">Edge</text><text x="240" y="990">Screen</text>
<text x="388" y="898">The rail takes three wires against the bed and two in the valleys.</text>
<text x="388" y="934">Shoulder leads use black, gold and teal in pin order. Label both ends.</text>
<text x="388" y="970">Projected crossings occur at different depths. Use the animation for bends.</text>
</svg>""")
    dest.write_text('\n'.join(elements),encoding='utf8')
