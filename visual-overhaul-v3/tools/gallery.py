"""Proof sheets. Every pose in a GIF is a cell from a runtime texture."""
from export import people,clips,art,Path,Image,ImageDraw,np
from PIL import ImageFont
from functools import lru_cache
dst=Path('media')
dst.mkdir(exist_ok=True)
names=['Ганс','Дровосек','Кузнец','Хозяйка','Дозорный','Волк','Леший']
tags=['Лицо A   /   Костюм 03','Топор и овчина','Молот и фартук','Платок и посох','Копьё и щит','Лесная тропа','Страж чащи']
gold='#ddad6d'
milk='#f9e7c6'
dim='#bdb195'
edge='#735436'
@lru_cache(None)
def font(sz,serif=False):
    return ImageFont.truetype('DejaVu'+('Serif' if serif else 'Sans')+'.ttf',sz)
def label(im,x,y,s,sz=16,c=milk,align='la',serif=False):
    ImageDraw.Draw(im).text((x,y),s,font=font(sz,serif),fill=c,anchor=align)
def rule(im,x,y,w):
    d=ImageDraw.Draw(im)
    d.line((x,y,x+w,y),edge)
    for i in [x,x+w]:
        d.polygon([(i-3,y),(i,y+3),(i+3,y),(i,y-3)],gold)
def page(w,h,s,id):
    im=Image.new('RGB',(w,h),'#11161a')
    label(im,28,18,'H U T O R     /     V 3',16,gold)
    label(im,231,14,s,23,milk,'la',True)
    label(im,w-28,21,id,14,dim,'ra')
    rule(im,27,60,w-54)
    return im
@lru_cache(None)
def panel(w,h):
    y,x=np.mgrid[0:h,0:w]
    tone=np.clip(1-((x/w-.51)**2+(y/h-.49)**2)*2.2,0,1)
    layer=np.array([30,33,34])+tone[:,:,None]*[60,50,36]
    return Image.fromarray(layer.astype('uint8'))
def frame(im,x,y,w,h):
    im.paste(panel(w,h),(x,y))
    ImageDraw.Draw(im).rectangle((x,y,x+w-1,y+h-1),outline='#493d32')
@lru_cache(None)
def read(k):
    return Image.open(art/(k+'.png')).convert('RGBA')
def body(i):return Image.open('sprites/'+people[i]+'-body.png').convert('RGBA')
def trim(a):return a.crop(a.getbbox())
def place(im,a,x,y,w,h,center=False):
    a=trim(a)
    m=min(w/a.width,h/a.height)
    a=a.resize((round(a.width*m),round(a.height*m)),Image.Resampling.NEAREST)
    im.paste(a,(x-a.width//2,y-(a.height//2 if center else a.height)),a)
def cell(i,row=0,j=0):
    x=j*128
    y=128*row
    return read(people[i]).crop((x,y,x+128,y+128))
def pose(im,i,x,y,row=0,j=0,m=1):
    a=cell(i,row,j)
    if m>1:a=a.resize((128*m,)*2,Image.Resampling.NEAREST)
    im.paste(a,(x-64*m,y-86*m),a)
def cast():
    im=page(1672,868,'У медвежьего брода','01    /    ЛИЦА И СИЛУЭТЫ')
    for i,name in enumerate(names):
        x,y=24+408*(i%4),82+i//4*393
        frame(im,x,y,397,371)
        label(im,x+16,y+14,name,25,milk,'la',True)
        label(im,x+17,y+49,tags[i],15,gold)
        a=read(people[i]+'-face')
        im.paste(a,(x+2,y+174),a)
        place(im,body(i),x+294,y+350,186,276)
        rule(im,x+17,y+81,361)
    x,y=1248,475
    frame(im,x,y,397,371)
    label(im,x+20,y+18,'Палитра',25,milk,'la',True)
    label(im,x+20,y+54,'Лес  /  земля  /  огонь  /  сталь',15,gold)
    a=Image.open('sprites/palette.png')
    for i,c in enumerate(a.getdata() if not hasattr(a,'get_flattened_data') else a.get_flattened_data()):
        l=x+20+i%13*27
        t=y+98+i//13*29
        ImageDraw.Draw(im).rectangle((l,t,l+24,t+26),fill=c)
    im.save(dst/'cast.png')
def scale():
    im=page(960,540,'Читаемость фигур','02    /    960 × 540')
    for y,m in [(95,1),(248,3)]:
        label(im,28,y-19,'Игровой размер   ×1' if m==1 else 'Те же кадры   ×3',15,gold)
        b=read('paths').crop((166,464,1070,464+(93 if m==1 else 232)))
        im.paste(b,(28,y),b)
        for i in range(7):
            x=[79,191,299,402,509,656,809][i]
            pose(im,i,x,y+24+60*m,m=m)
            if m==1:label(im,x,y+96,names[i],14,milk,'ma')
    label(im,30,504,'Атласы без игрового освещения     /     Ячейка 128 × 128     /     Опора 64, 86',15,dim)
    im.save(dst/'scale.png')
def compare():
    im=page(1460,854,'Из основной игры в прототип','03    /    СРАВНЕНИЕ')
    orig=Path('../HutorReborn/assets')
    old=[Image.open(orig/'characters/hans/frames/walk_down_02.png'),Image.open(orig/'npc/woodcutter542/source/idle_v2.png').crop((0,0,443,443))]
    for k in ['wolf','leshy']:old.append(Image.open(orig/f'combat/forest_v2/prepared/{k.title()}/Idle/{k}_idle_01.png'))
    for j,i in enumerate([0,1,5,6]):
        x=24+353*j
        frame(im,x,81,346,308)
        label(im,x+173,92,names[i],21,milk,'ma',True)
        for p,a in enumerate([old[j].convert('RGBA'),body(i)]):
            place(im,a,x+87+p*172,339,162,199,False)
            label(im,x+87+p*172,353,['Оригинал','V3'][p],16,gold,'ma')
    for j,p in enumerate(['../deliverables/Hans-original-preview.png','media/square.png']):
        im.paste(Image.open(p).resize((700,394),Image.Resampling.LANCZOS),(24+710*j,404))
    label(im,24,812,'Исходный кадр HUTOR',16)
    label(im,734,812,'V3    /    Другая локация. Фигуры вверху вписаны в рамку.',16)
    im.save(dst/'comparison.png')
def inventory():
    keys='izba lodge forge barn pine birch well gate cart fence lantern charm barrel crate anvil tools fire brush herb0 herb1 herb2 bed stove table bench candle shelf door window logs rug floor paths'.split()
    im=page(1440,1308,'Двор, чаща и изба','04    /    ОБЪЕКТЫ')
    for i,k in enumerate(keys):
        cols=4 if i<8 else 7
        step=1392//cols
        x=24+step*(i%4 if i<8 else (i-8)%7)
        y=80+292*(i//4) if i<8 else 666+158*((i-8)//7)
        h=283 if i<8 else 150
        frame(im,x,y,step-7,h)
        place(im,read(k),x+step//2,y+h//2-13,step-29,h-45,True)
        label(im,x+13,y+h-26,k,15,gold)
    im.save(dst/'kit.png')
def gif(name,heading,items,cols,scale):
    step=210 if cols>=4 else 276
    height=257 if scale==3 else 208
    frames=[]
    for j in range(8):
        im=page(step*cols+30,94+height*((len(items)+cols-1)//cols),heading,'')
        for idx,(i,row,tag) in enumerate(items):
            x=19+idx%cols*step
            y=78+height*(idx//cols)
            frame(im,x,y,step-9,height-8)
            pose(im,i,x+step//2-(33 if i==0 and row==10 else 27 if i==6 else 0),y+height-51,row,j,scale)
            label(im,x+step//2,y+height-36,tag,16,milk,'ma')
        frames.append(im.quantize(colors=240,dither=Image.Dither.NONE))
    frames[0].save(dst/(name+'.gif'),save_all=True,append_images=frames[1:],loop=0,duration=130,disposal=2)
if __name__=='__main__':
    cast()
    scale()
    compare()
    inventory()
    gif('hans','Ганс   /   A · 03',[(0,r,t) for r,t in zip([0,1,8,9,10,11,5,13],['Покой','Шаг','Шаг сбоку','Бег','Атака','Блок','Ранение','Смерть'])],4,3)
    gif('villagers','Жители',[(i,1,names[i]) for i in range(1,5)],4,3)
    gif('forest','За воротами',[(i,r,t) for i in [5,6] for r,t in enumerate(['Покой','Шаг','Удар','Падение'])],4,2)
