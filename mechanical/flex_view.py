"""SVG comparison of displacement under the same two loads on both grips."""
from itertools import groupby
from html import escape
import numpy as np

def draw(dest,fields,contacts):
    svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="810" viewBox="0 0 1200 810">
<title>A5.4 modeled Grip PCB movement, face view</title>
<style>text{font:18px Arial,sans-serif;fill:#1b3341}.title{font-size:32px;font-weight:bold}.item{font-size:21px;font-weight:bold}.small{font-size:16px}</style>
<rect width="1200" height="810" rx="22" fill="#eff3f4"/>
<text x="46" y="55" class="title">A5.4   /   Grip PCB movement</text>
<text x="46" y="91">Peak absolute displacement   ·   1.2 mm plate   ·   All supports fitted   ·   Screen side facing you</text>''']
    add=svg.append
    colors=['#132e49','#184562','#1b657a','#18878d','#38a398','#72bc94','#b1ce80',
            '#e1db72','#f9ca5b','#fda83e','#fd8232','#f65e29','#d43d28','#9b252f']
    for i,(hand,label) in enumerate([('Left','SW4'),('Right','SW4'),('Left','Click'),('Right','Click')]):
        field,x,y=fields[hand,label]
        sign=1 if hand=='Left' else -1
        if sign<0:field=field[::-1,::-1]
        field=abs(field[::-1])
        z=np.minimum(13,(field*200).astype(int))
        cx=176+282*i
        load='2 N · SW4' if label=='SW4' else '5 N · click'
        add(f'<text x="{cx}" y="145" text-anchor="middle" class="item">{escape(hand)}   /   {load}</text>')
        add(f'<g transform="translate({cx-127.5} 168)" shape-rendering="crispEdges">')
        paths=['' for _ in colors]
        for j,row in enumerate(z):
            a=0
            for k,group in groupby(row):
                b=a+len(list(group))
                paths[k]+=f'M{3*a} {3*j}h{3*(b-a)}v3H{3*a}Z'
                a=b
        for color,d in zip(colors,paths):
            if d:add(f'<path fill="{color}" d="{d}"/>')
        add('</g>')
        def mark(a,b,r,fill):
            add(f'<circle cx="{cx+6*a*sign}" cy="{391.5-6*b*sign}" r="{r}" fill="{fill}" stroke="white" stroke-width="2"/>')
        for u,v,_ in contacts[hand]:mark(u,v,4,'#19303e')
        mark(x,y,11,'none')
        mark(x,y,2,'white')
        add(f'<text x="{cx}" y="653" text-anchor="middle" class="item">{field.max():.4f} mm</text>')
    for i,color in enumerate(colors):
        add(f'<rect x="{49+34*i}" y="697" width="34" height="17" fill="{color}"/>')
    for i,t in [(0,'0'),(4,'0.02'),(8,'0.04'),(12,'0.06 mm')]:
        add(f'<text x="{49+34*i}" y="737" class="small">{t}</text>')
    add('''<text x="590" y="710">Small dots   /   rear seats      ·      Ring   /   applied load</text>
<text x="590" y="739">Same color scale for both loads and both grips</text>
<text x="48" y="782">Plate model with elastic supports. Actual print fit and switch travel require a bench test.</text>
</svg>''')
    dest.write_text('\n'.join(svg),encoding='utf8')
