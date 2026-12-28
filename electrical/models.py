"""Local VRML component envelopes. Millimetre coordinates relative to placement anchor."""
from pathlib import Path
from math import cos, sin, tau

def model(name):
    shapes = ['#VRML V2.0 utf8']
    steel, ink, pcb, resin = (.65,.68,.71), (.085,.098,.125), (.04,.29,.26), (.82,.49,.19)
    def solid(x,y,z,w,h,t,color=ink,n=4):
        if n==4:
            profile=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
        else:
            profile=[(w*cos(tau*i/n)/2,h*sin(tau*i/n)/2) for i in range(n)]
        verts=' '.join(f'{(x+a)/2.54:.5f} {(y+b)/2.54:.5f} {l/2.54:.5f},'
                      for l in (z,z+t) for a,b in profile)
        faces=[list(reversed(range(n))),list(range(n,n*2))]
        faces += [[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
        inds=' '.join(' '.join(map(str,face))+' -1,' for face in faces)
        rgb=' '.join(map(str,color))
        shapes.append(f'Shape {{ appearance Appearance {{ material Material {{ diffuseColor {rgb} }} }} geometry IndexedFaceSet {{ coord Coordinate {{ point [ {verts} ] }} coordIndex [ {inds} ] }} }}')
    if '-PH-' in name:
        pins=int(name[1:name.index('B-',1)])
        w=2*(pins-1)+3.9
        ivory=(.94,.93,.84)
        solid(0,.55,0,w,4.5,1.2,ivory)
        for y in [-1.45,2.55]:solid(0,y,1.2,w,.5,4,ivory)
        for x in [-(w-.5)/2,(w-.5)/2]:solid(x,.55,1.2,.5,4.5,4,ivory)
        for i in range(pins):solid(2*i-pins+1,0,-3.4,.5,.5,7.6,steel)
    elif name in ('Adafruit_5545','Adafruit_1083'):
        pcf=name.endswith('5545')
        for y,n in [(-6.35,6),(6.35,10 if pcf else 6)]:
            solid(0,y,0,n*2.54,2.54,8.5)
            solid(0,y,8.5,n*2.54,2.54,2.54,steel)
        solid(0,0,11.04,25.4,17.78,1.6,pcb if pcf else (.08,.2,.4))
        solid(0,0,12.64,6,6,1.6)
        for x in (-10,10):solid(x,0,12.64,5,6,3)
        solid(-6.35,-6.35,12.64,1,1,.2,resin,12)
    elif name=='B3F-1000':
        solid(0,0,0,6,6,3.2)
        solid(0,0,3.2,5.8,5.8,.3,steel)
        solid(0,0,3.5,3.5,3.5,.8,ink,24)
        for x in [-2.3,2.3]:
            for y in [-2.3,2.3]:solid(x,y,3.5,.75,.75,.2,ink,12)
    elif name=='Adafruit_5628':
        solid(.8,0,0,17,19,5.2,steel)
        solid(11,3.7,0,3.9,13,3.9)
        solid(0,0,5.2,14,14,1.7,ink,36)
        solid(0,0,6.9,6,6,3.4,ink,32)
        solid(0,0,10.3,15,15,3.38,ink,48)
        solid(0,0,13.68,12,12,.12,(.16,.18,.21),48)
    elif name=='XIAO-ESP32S3':
        for x in [-7.62,7.62]:
            solid(x,0,0,2.54,17.78,2.54)
            for i in range(7):solid(x,2.54*(i-3),-1.9,.64,.64,6.5,steel)
        solid(0,0,2.54,17.8,21,1.2,pcb)
        solid(0,-3,3.74,12,12,1.8,steel)
        solid(0,8.2,3.74,9,7.3,3.2,steel)
        solid(0,11.87,4.15,7.8,.1,2.3)
    elif name=='PCF8574N':
        solid(0,0,.8,6.5,19.5,3.6)
        solid(-2,8,4.4,1,1,.1,steel,12)
        for side in (-1,1):
            for i in range(8):
                y=2.54*(i-3.5)
                solid(side*3.81,y,-1.9,.35,.55,4,steel)
                solid(side*3.5,y,1.9,.8,.55,.3,steel)
    elif name=='4609X-101-222LF':
        solid(0,0,.3,2.49,22.8,4.78,(.22,.35,.63))
        solid(0,10.16,5.08,.8,.8,.06,steel,12)
        for i in range(9):solid(0,2.54*(i-4),-1.9,.4,.5,2.3,steel)
    elif name=='100nF':
        solid(0,0,.4,4.6,2.6,4.4,resin)
    elif name=='4k7':
        solid(0,0,.25,2.3,6.3,2.3,(.82,.7,.5))
        for y,c in zip([-2,-1,0,1.8],[(1,.8,.05),(.62,.1,.6),(.8,.08,.04),(.81,.58,.18)]):
            solid(0,y,.2,2.4,.4,2.4,c)
    else:
        return None # soldered wire lands
    folder=Path('models')
    folder.mkdir(exist_ok=True)
    file=folder/(name+'.wrl')
    file.write_text('\n'.join(shapes)+'\n')
    return '${KIPRJMOD}/'+file.as_posix()
