"""Comparison sheets and silent walk tests. Run after pixels.py."""
from pixels import hero, dirs, palette
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np
from functools import lru_cache
from pathlib import Path
import subprocess

N,L=Image.Resampling.NEAREST,Image.Resampling.LANCZOS
ink='#151a1c'
typecolor='#e3daca'
accent='#d2a16b'
dark='#292724'
labels=['Оригинал','V1','V2','01   Силуэт','02   Швы','03   Фактура']
names=['Анфас','Справа','Со спины','Слева']
@lru_cache(None)
def font(sz,title):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+('Serif' if title else 'Sans')+'.ttf',sz)
def text(im,x,y,word,sz=18,colour=typecolor,title=False,align='mm'):
    ImageDraw.Draw(im).text((x,y),word,fill=colour,font=font(sz,title),anchor=align)
def sheet(w,h,name,tag,top=94):
    im=Image.new('RGB',(w,h),ink)
    text(im,28,top//2,name,32,typecolor,True,'lm')
    text(im,w-28,top//2,'Х У Т О Р    /    '+tag,15,accent,False,'rm')
    ImageDraw.Draw(im).line((0,top-2,w,top-2),accent,2)
    return im
@lru_cache(None)
def paper(w,h):
    y,x=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
    k=1-.159*x*x-.18*y*y+.025*np.cos(y*4)-.015*x
    a=k[:,:,None]*np.array([164,157,142])+np.random.default_rng(8).normal(0,1.5,(h,w,1))
    return Image.fromarray(a.astype('uint8'))
def put(im,s,x,y):
    im.paste(s,(round(x-s.width/2),round(y-s.height/2)),s)
def draw(im,s,x,y,scale=1,shadow=True):
    if shadow:
        r=round(s.height*scale*.19)
        ImageDraw.Draw(im).ellipse((x-r,y-r*.077,x+r,y+r*.089),fill='#4a4137')
    if scale!=1:s=s.resize((round(scale*s.width),round(scale*s.height)),N)
    put(im,s,x,y-s.height*.45)
@lru_cache(None)
def get(path):
    return Image.open(path).convert('RGBA')
def orig(j,i=2):
    d=('down','right','up','right')[j]
    a=get(hero/f'walk_{d}_{i:02d}.png')
    return ImageOps.mirror(a) if j==3 else a
def new(t,d):
    return get(f'sprites/0{t}/{d}.png')
def previous(k,j):
    im=get(('../visual-overhaul/demo/art/hans.png','../visual-overhaul-v2/demo/art/hans-natural.png')[k-1])
    return im.crop((0,j*96,96,j*96+96))
def compare():
    # Preserve native scale for all six columns, including V1 and V2.
    bg=get('../deliverables/Hans-original-preview.png').crop((238,246,388,340))
    im=sheet(960,540,'Ганс   /   игровой масштаб','960 × 540    •    1 : 1',76)
    for k,label in enumerate(labels):
        x=90+156*k
        text(im,x,106,label,16,accent if k>=3 else typecolor)
        for j,d in enumerate(dirs):
            y=177+100*j
            im.paste(bg,(x-75,y-47))
            if k==0:put(im,orig(j).resize((40,56),N),x,y)
            elif k<3:put(im,previous(k,j),x,y-9)
            else:
                s=new(k-2,'stand').crop((0,56*j,40,56*(j+1)))
                draw(im,s,x,y+25)
    im.save('media/game-1x.png')
    comp=sheet(1440,1696,'Ганс   /   четыре ракурса','СРАВНЕНИЕ   •   РОСТ ВЫРОВНЕН')
    for k,label in enumerate(labels):
        x=120+k*240
        text(comp,x,129,label,21,accent if k>=3 else typecolor)
        for j,d in enumerate(dirs):
            y=160+384*j
            comp.paste(paper(238,382),(x-119,y))
            if k==0:s=orig(j)
            elif k<3:s=previous(k,j)
            else:s=new(k-2,d)
            s=s.crop(s.getbbox())
            s=s.resize((round(s.width*331/s.height),331),L if k==0 else N)
            put(comp,s,x,y+189)
    comp.save('media/lineup.png')
    out=sheet(1440,928,'Ганс   /   облик путника','ОРИГИНАЛ И ТРИ СТЕПЕНИ ДЕТАЛИЗАЦИИ')
    for k,label in enumerate([labels[0]]+labels[3:]):
        x=180+k*360
        text(out,x,126,label,22,accent if k else typecolor)
        out.paste(paper(358,490),(x-179,158))
        out.paste(paper(358,264),(x-179,651))
        if k:
            s=new(k,'front')
            draw(out,s,x,611,450/s.height)
            p=new(k,'face')
        else:
            p=orig(0).crop((285,92,675,482))
            draw(out,orig(0).resize((332,465),L),x,608,1,False)
        p=p.resize((328,328),N if k else L)
        put(out,p.crop((0,0,328,264)),x,783)
    out.save('media/identity.png')

def detail(t):
    sc=(4,2,1)[t-1]
    out=sheet(1536,724,'Ганс   /   '+labels[t+2],f'ЧЕТЫРЕ РАКУРСА   •   ×{sc}')
    for j,d in enumerate(dirs):
        x=192+j*384
        out.paste(paper(382,480),(x-191,94))
        draw(out,new(t,d),x,502,sc)
        text(out,x,606,names[j],21)
        draw(out,new(t,'stand').crop((0,j*56,40,j*56+56)),x,697,1,False)
        text(out,x-46,671,'1 : 1',14,accent,align='rm')
    out.save(f'media/views-0{t}.png')

def portraits():
    out=sheet(1536,1116,'Лицо   /   капюшон и ворот','ФРАГМЕНТ ИГРОВОГО КАДРА   •   ТРИ МОДЕЛИ')
    for k,label in enumerate([labels[0]]+labels[3:]):
        x=192+k*384
        text(out,x,126,label,22,accent if k else typecolor)
        out.paste(paper(382,382),(x-191,162))
        if k:
            s=new(k,'face')
            p=new(k,'angle')
        else:
            s=orig(0).crop((285,92,675,482))
            p=get(hero/'idle_right_01.png')
        put(out,s.resize((384,384),N if k else L),x,353)
        out.paste(paper(382,550),(x-191,550))
        p=p.crop(p.getbbox())
        put(out,p.resize((round(p.width*488/p.height),488),N if k else L),x,823)
    out.save('media/portrait.png')
    out=sheet(1600,936,'Ганс   /   модель в Blender','CYCLES    •    03    /    БЕЗ ПИКСЕЛИЗАЦИИ')
    for j,d in enumerate(['front','angle','right','back']):
        x=200+400*j
        out.paste(paper(398,610),(x-199,94))
        draw(out,get('build/3-'+d+'.png'),x,666)
    put(out,get('build/3-face.png').resize((220,220),L),206,821)
    text(out,415,786,'Путник',32,typecolor,True,'lm')
    text(out,415,840,'Тёмное сукно, вытертая кожа, старая латунь',21,accent,align='lm')
    for i,c in enumerate(palette(3).data[:12]):
        x=1100+36*i
        ImageDraw.Draw(out).rectangle((x,794,x+32,834),tuple(map(int,c)))
    out.save('media/model.png')

def cell(t,j,i,name='study',w=80,h=120):
    return new(t,name).crop((i*w,j*h,(i+1)*w,(j+1)*h))
def gifs():
    for t in [1,2,3]:
        base=sheet(800,396,'Ганс   /   '+labels[t+2],'ШАГ   •   16 КАДРОВ',68)
        for j in range(4):
            base.paste(paper(198,270),(j*200+1,68))
            text(base,100+200*j,366,names[j],17)
        frames=[]
        for i in range(16):
            out=base.copy()
            for j in range(4):draw(out,cell(t,j,i),100+200*j,313,2)
            frames.append(out)
        # Single palette for the whole loop, no temporal error diffusion.
        pal=frames[0].quantize(208,dither=0)
        seq=[im.quantize(palette=pal,dither=0) for im in frames]
        seq[0].save(f'media/walk-0{t}.gif',save_all=True,append_images=seq[1:],duration=50,loop=0,disposal=2)
def movie():
    # 4 directions, 5 complete cycles each. Original time normalised to 0.8 s.
    pipe=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
        '-s','1280x720','-r','20','-i','-','-an','-c:v','libx264','-threads','2','-preset','fast',
        '-pix_fmt','yuv420p','-crf','15','-movflags','+faststart','media/walk.mp4'],stdin=subprocess.PIPE)
    for j in [0,1,2,3]:
        base=sheet(1280,720,'Ганс   /   ходьба',names[j].upper(),80)
        for k,label in enumerate([labels[0]]+labels[3:]):
            x=160+k*320
            base.paste(paper(318,489),(x-159,140))
            text(base,x,111,label,21,accent if k else typecolor)
            base.paste(get('../deliverables/Hans-original-preview.png').crop((238,246,388,330)),(x-75,632))
        frames=[]
        for i in range(16):
            out=base.copy()
            for k in range(4):
                x=160+k*320
                if k:
                    draw(out,cell(k,j,i),x,600,4)
                    draw(out,cell(k,j,i,'game',40,56),x,699)
                else:
                    s=orig(j,i*(8 if j%2 else 6)//16)
                    put(out,s.resize((343,480),L),x,384)
                    put(out,s.resize((40,56),N),x,674)
            frames.append(out.tobytes())
        for fr in frames*5:pipe.stdin.write(fr)
    pipe.stdin.close()
    assert pipe.wait()==0

if __name__=='__main__':
    compare()
    portraits()
    for t in [1,2,3]:detail(t)
    gifs()
    movie()
