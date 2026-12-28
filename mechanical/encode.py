"""Add numbered assembly instructions to Cycles RGBA renders and encode H.264."""
from pathlib import Path
import json
import sys
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'build/video-deps'))
import imageio_ffmpeg

film=sys.argv[1]
assert film in ('assembly','docking')
folder=root/'build'/film
titles={'assembly':'SYSTEM ASSEMBLY','docking':'DOCKING THE TAB5'}
shots=json.loads((folder/'shots.json').read_text(encoding='utf8'))
out=root/'renders'/(film+'.mp4')
width,height=1920,1080
fps=24
pause=16
ink='#151f30'
accent='#fc622c'
def font(size,bold=False):
    for name in (['segoeuib.ttf','DejaVuSans-Bold.ttf'] if bold else ['segoeui.ttf','DejaVuSans.ttf']):
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    raise RuntimeError('Install Segoe UI or DejaVu Sans')
header=font(28,True)
title=font(51,True)
copy=font(33)
small=font(24,True)
base=Image.new('RGB',(width,height),'#eef1f4')
draw=ImageDraw.Draw(base)
for x in list(range(40,160,24))+list(range(1784,1900,24)):
    for y in range(128,880,24):
        draw.ellipse((x,y,x+2,y+2),fill='#ced6df')
draw.rectangle((0,904,width,height),fill=ink)
draw.rounded_rectangle((60,37,85,62),radius=7,fill=accent)
draw.text((105,48),'TAB5   /   A6',font=header,anchor='lm',fill=ink)
draw.text((1860,48),titles[film],font=header,anchor='rm',fill=ink)

def caption(idx):
    first,last,label,note=shots[idx]
    canvas=base.copy()
    d=ImageDraw.Draw(canvas)
    d.rounded_rectangle((60,942,164,1043),radius=24,fill=accent)
    d.text((112,987),f'{idx+1:02}',font=title,anchor='mm',fill='white')
    d.text((207,960),label,font=title,anchor='lm',fill='white')
    assert d.textlength(note,font=copy)<1640
    d.text((209,1027),note,font=copy,anchor='lm',fill='#d4ddeb')
    d.text((1860,958),f'{idx+1:02}   /   {len(shots):02}',font=small,anchor='rm',fill='#aabccc')
    return canvas

def composite(idx,f,canvas):
    first,last,label,note=shots[idx]
    # The last nine shots use the identical stage, timing, and cameras.
    if film=='docking' and 'reuse' in sys.argv and idx>=2:
        assembly=root/'build/assembly'
        shared=json.loads((assembly/'shots.json').read_text(encoding='utf8'))[idx-len(shots)]
        assert shared[1]-shared[0]==last-first and shared[2:]==[label,note]
        path=assembly/f'{shared[0]+f-first:04}.png'
    else:
        path=folder/f'{f:04}.png'
    im=Image.open(path).convert('RGBA')
    assert im.size==(1600,900)
    frame=canvas.copy()
    shade=im.getchannel('A').resize((400,225)).filter(ImageFilter.GaussianBlur(5))
    shade=shade.point(lambda p:p*.22).resize(im.size)
    frame.paste('#566378',(160,28,1760,904),shade.crop((0,0,1600,876)))
    if label in ('Connect USB-A','Connect USB-C'):
        # Let cropped port close-ups fill the frame. Keep the header legible.
        frame.paste(base.crop((0,0,1920,904)),(0,0))
        full=im.resize((1920,1080),Image.Resampling.LANCZOS).crop((0,88,1920,992))
        frame.paste(full,(0,0),full)
        frame.paste(base.crop((0,0,1920,88)),(0,0))
    else:
        frame.paste(im,(160,3),im)
        if label in ('Populate the rear pads','Inspect the deck tabs','Seat both springs','Load the buttons',
                     'Fit the dovetails','Secure the fixed blocks','Press both releases',
                     'Engage the latches'):
            frame.paste(base.crop((0,0,1920,88)),(0,0))
    if label=='Populate the rear pads' and (f-first)/(last-first)>.55:
        overlay=frame.copy()
        d=ImageDraw.Draw(overlay)
        for ref,value,x,y,left in [
            ('U3','PCF8574',1020,232,False),('U4','ADS1015',1072,612,False),
            ('C7','100 nF',809,345,True),('C8','100 nF',876,612,True),
            ('R4 + R5','4.7 kΩ each',1000,736,False)]:
            end=470 if left else 1460
            tx=end-26 if left else end+26
            anchor='rm' if left else 'lm'
            d.line((x,y,end,y),fill=accent,width=4)
            d.ellipse((x-7,y-7,x+7,y+7),fill=accent)
            d.text((tx,y-22),ref,font=header,fill=ink,anchor=anchor)
            d.text((tx,y+20),value,font=copy,fill=ink,anchor=anchor)
        frame=Image.blend(frame,overlay,min(1,((f-first)/(last-first)-.55)*6))
    d=ImageDraw.Draw(frame)
    d.rectangle((0,904,1920,911),fill='#354358')
    d.rectangle((0,904,round(width*(idx+(f-first+1)/(last-first+1))/len(shots)),911),fill=accent)
    return frame

if film=='assembly' and 'sample' not in sys.argv:
    for label,name in [('Check the stops','guide'),('Inspect the deck tabs','capture'),
                       ('Check the locating pins','locators'),('Inspect the rear supports','supports'),
                       ('Populate the rear pads','integrated'),('Fit the dovetails','dovetail'),('Engage the latches','latch')]:
        idx,=[i for i,shot in enumerate(shots) if shot[2]==label]
        frame=shots[idx][0 if name=='locators' else 1]
        still=composite(idx,frame,caption(idx))
        still.resize((1280,720),Image.Resampling.LANCZOS).save(root/'renders'/(name+'.png'))
if 'sample' in sys.argv:
    for idx,(a,z,*_) in enumerate(shots):
        canvas=caption(idx)
        if (folder/f'{a:04}.png').exists():
            composite(idx,a,canvas).resize((960,540)).save(folder/f'sample{idx}.jpg',quality=94)
else:
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-nostdin','-loglevel','error','-y','-f','rawvideo',
         '-pixel_format','rgb24','-video_size','1920x1080','-framerate',str(fps),'-i','-',
         '-an','-c:v','libx264','-threads','6','-preset','fast','-crf','16','-pix_fmt','yuv420p',
         '-movflags','+faststart','-metadata','title=Tab5 A5.5 / '+titles[film],str(out)]
    flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=flags) as p:
        for idx,(first,last,label,note) in enumerate(shots):
            print(label,flush=True)
            canvas=caption(idx)
            for f in range(first,last+1):
                data=composite(idx,f,canvas).tobytes()
                p.stdin.write(data)
            for _ in range(pause):p.stdin.write(data)
        p.stdin.close()
        assert p.wait()==0
    found=imageio_ffmpeg.count_frames_and_secs(str(out))
    assert found[0]==shots[-1][1]+pause*len(shots),found
    print(out,found)
    def timestamp(frame):
        ms=round(frame*1000/fps)
        return f'00:{ms//60000:02}:{ms//1000%60:02}.{ms%1000:03}'
    with out.with_suffix('.vtt').open('w',encoding='utf8') as text:
        print('WEBVTT',file=text)
        for i,(a,z,label,note) in enumerate(shots):
            print('',timestamp(a-1+i*pause)+' --> '+timestamp(z+(i+1)*pause),label,sep='\n',file=text)
