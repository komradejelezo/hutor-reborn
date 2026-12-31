"""Use the portrait's own colour ramps. Original tiles are unretouched crops."""
from pathlib import Path
from functools import lru_cache
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter,median_filter,binary_dilation
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[1]
build=ROOT/'build'
media=ROOT/'media'
src=ROOT.parent/'HutorReborn/assets/npc/stage2/Npc/Путник.png'
original=Image.open(src).convert('RGB').crop((32,508,272,748))
N=Image.Resampling.NEAREST
L=Image.Resampling.LANCZOS
# Fit the colours on a fixed set of samples weighted towards the face.
patch=original.crop((57,97,157,217)).resize((240,240),N)
samples=Image.new('RGB',(240,480))
samples.paste(original)
samples.paste(patch,(0,240))
pal=np.array(samples.quantize(72,dither=0).getpalette()).reshape(-1,3)[:72]
# Keep isolated light accents (bridge of nose, waterline, lip) which the
# median-cut palette would otherwise group with midtone skin.
pool=np.array(original).reshape(-1,3)
targets=np.array([[v,v-37,v-57] for v in range(108,248,8)]+
                 [[v,v-11,v-17] for v in range(48,123,9)])
pal=np.unique(np.vstack((pal,pool[cKDTree(pool).query(targets)[1]])),axis=0)
tree=cKDTree(pal)
ink='#101314'
gold='#c19665'
typecol='#e6dac6'
line='#5a4837'
views=['front','turn','profile']
names=['Анфас','Три четверти','Профиль']
@lru_cache(None)
def font(size,serif):
    f='DejaVuSerif' if serif else 'DejaVuSans'
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+f+'.ttf',size)
def text(im,x,y,word,sz=18,color=typecol,serif=False,anchor='mm'):
    ImageDraw.Draw(im).text((x,y),word,fill=color,font=font(sz,serif),anchor=anchor)
def sheet(w,h,caption,tag):
    im=Image.new('RGB',(w,h),ink)
    text(im,25,41,caption,32,serif=True,anchor='lm')
    text(im,w-25,41,'Х У Т О Р     /     '+tag,15,gold,anchor='rm')
    ImageDraw.Draw(im).line((22,82,w-22,82),line,1)
    return im
def portrait(file):
    # Equal camera framing across the studies. No reference pixels pasted
    # over the render. Quantise after edge-aware detail enhancement.
    img=Image.open(file).convert('RGBA')
    a=np.asarray(img.resize((240,240),L)).astype(float)
    alpha=a[:,:,3]>126
    x=a[:,:,:3]
    x=x*.71+median_filter(x,(3,3,1))*.29
    x[~alpha]=0
    def low(sig):
        return gaussian_filter(x,(sig,sig,0))/np.maximum(.05,gaussian_filter(alpha*1.,sig)[:,:,None])
    enhanced=x+.42*(x-low(1))+.36*(x-low(6))
    enhanced*=np.array([.98,1.045,1.09])
    enhanced+=np.clip((enhanced-68)*.08,0,9)
    enhanced-=np.clip(5-enhanced*.055,0,4)
    p=np.zeros((240,240,4),np.uint8)
    p[binary_dilation(alpha)]=[7,6,6,255]
    p[alpha,:3]=pal[tree.query(enhanced[alpha])[1]]
    return Image.fromarray(p)
def tile(board,x,y,im,w):
    border=ImageDraw.Draw(board)
    border.rectangle((x-1,y-1,x+w,y+w),outline=line)
    if im.mode=='RGB':
        board.paste(im.resize((w,w),N),(x,y))
        return
    sy,sx=np.mgrid[0:1:complex(w),0:1:complex(w)]
    grey=(1-1.3*((sx-.5)**2+(sy-.4)**2))[:,:,None]*np.array([36,36,34])+np.array([9,11,11])
    dest=Image.fromarray(grey.astype('uint8'))
    img=im.resize((w,w),N)
    dest.paste(img,(0,0),img)
    board.paste(dest,(x,y))
def crop(t,view):
    return Image.open(ROOT/'sprites'/t/(view+'.png'))
def make(t):
    dest=ROOT/'sprites'/t
    dest.mkdir(exist_ok=True)
    for name in views+['near','open']:
        portrait(build/(t+'-'+name+'.png')).save(dest/(name+'.png'))
    # 480 px panels, two display pixels per original portrait pixel.
    out=sheet(2000,662,'Ганс   /   вариант '+t,'СРАВНЕНИЕ С ПОРТРЕТОМ')
    for j,im in enumerate([original]+[crop(t,k) for k in views]):
        x=23+491*j
        text(out,x+240,119,(['Оригинал']+names)[j],23,gold if not j else typecol)
        tile(out,x,155,im,480)
    out.save(media/('face-'+t+'.png'))
def compare():
    for name,desc,tag in [('near','Ганс   /   три варианта лица','ПОВОРОТ НА 23°'),
                          ('open','Ганс   /   черты лица','БЕЗ КАПЮШОНА И ПРЯДЕЙ')]:
        out=sheet(2000,677,desc,tag)
        for j,im in enumerate([original]+[crop(t,name) for t in 'ABC']):
            x=23+491*j
            text(out,x+240,119,['Оригинал','A   /   Портрет','B   /   Скулы','C   /   Челюсть'][j],23,gold if not j else typecol)
            tile(out,x,155,im,480)
        out.save(media/(name+'.png'))
    # Same eye-line, raw close-ups at the native Cycles sampling density.
    out=sheet(1440,514,'Ганс   /   лицо вблизи','CYCLES    •    ДО ПИКСЕЛИЗАЦИИ')
    for j,t in enumerate(['original','A','B','C']):
        x=21+j*354
        text(out,x+168,117,'Оригинал' if not j else t,22,gold if not j else typecol)
        im=original.crop((12,68,180,236)) if not j else Image.open(build/f'{t}-near.png').crop((40,98,376,434))
        tile(out,x,151,im,336)
    out.save(media/'close.png')
    # Neutral clay shows the eyelid, nostril and lip loops without pigment.
    out=sheet(1600,543,'Ганс   /   анатомия','ФОРМА БЕЗ ТЕКСТУР')
    for j,t in enumerate(['original','A','B','C']):
        x=24+j*392
        text(out,x+188,118,'Оригинал' if not j else t,22,gold if not j else typecol)
        tile(out,x,150,original if not j else Image.open(build/f'{t}-clay.png'),376)
    out.save(media/'clay.png')
    # All three views together, with the original in every row.
    out=sheet(1600,1330,'Ганс   /   сравнение головы','ОСНОВА 03')
    for j,name in enumerate(['Оригинал']+names):text(out,231+384*j,122,name,23,gold if not j else typecol)
    for i,t in enumerate('ABC'):
        y=161+383*i
        text(out,22,y+180,t,24,gold,True)
        for j,im in enumerate([original]+[crop(t,k) for k in views]):
            tile(out,48+384*j,y,im,366)
    out.save(media/'angles.png')
def game():
    # Use exactly the same finish and 54-pixel internal sampling as study 03.
    sys.path.insert(0,str(ROOT.parent/'hans-study/tools'))
    import pixels
    out=sheet(960,540,'Ганс   /   игровой масштаб','960 × 540   •   1 : 1')
    tile(out,26,150,original,240)
    text(out,146,120,'Оригинал',18,gold)
    text(out,146,424,'Путник',21,serif=True)
    text(out,146,456,'Фрагмент листа 1 : 1',14,gold)
    bg=Image.open(ROOT.parent/'deliverables/Hans-original-preview.png').crop((261,249,379,341))
    for j,title in enumerate(names):
        x=348+211*j
        text(out,x+52,120,title,18)
    for i,t in enumerate('ABC'):
        y=150+i*119
        text(out,302,y+46,t,25,gold,True)
        atlas=Image.new('RGBA',(120,56))
        for j,d in enumerate(views):
            raw=Image.open(build/f'{t}-game-{d}.png')
            im=pixels.finish(raw,3,54)
            sprite=im.crop((7,-1,47,55))
            atlas.paste(sprite,(40*j,0))
            x=332+211*j
            out.paste(bg,(x,y))
            ImageDraw.Draw(out).ellipse((x+49,y+70,x+69,y+73),fill='#49372a')
            out.paste(sprite,(x+39,y+18),sprite)
            detail=sprite.crop((12,0,28,16)).resize((80,80),N)
            out.paste(detail,(x+116,y+6),detail)
        atlas.save(ROOT/'sprites'/t/'game.png')
    text(out,625,514,'Фигура 1 : 1      /      фрагмент головы ×5',15,gold)
    out.save(media/'game.png')
if __name__=='__main__':
    for t in 'ABC':make(t)
    compare()
    game()
