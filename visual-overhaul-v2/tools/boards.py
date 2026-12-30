"""Matched Godot captures, untouched native crops, sprite previews and magnified details."""
from compose import *
from PIL import ImageFont
fonts=root.parent/'HutorReborn/assets/fonts'
def card(w,h):
    global board,pen
    board=Image.new('RGB',(w,h),'#111a20')
    pen=ImageDraw.Draw(board)
def text(x,y,value,size,serif=False,align='lm'):
    font=ImageFont.truetype(str(fonts/('DejaVuSerif.ttf' if serif else 'DejaVuSans.ttf')),size)
    pen.text((x,y),value,anchor=align,font=font,fill='#edc28b' if serif else '#b5caca')
def title(w,sub):
    text(34,36,'ХУТОР    /    Край леса',32,True)
    text(w-33,39,sub,18,False,'rm')
    pen.line((35,73,w-35,73),'#42605f')
def capture(i,j):return Image.open(media/(names[i]+'-'+times[j]+'.png')).convert('RGB')
labels=['Детализированный пиксель-арт','Реалистичный пиксель-арт','Кинематографическое фэнтези']
def grid():
    card(1800,1260)
    title(1800,'V2     •     ОДИН РАКУРС     /     ДЕВЯТЬ КАДРОВ GODOT')
    for j,h in enumerate(['ДЕНЬ','ВЕЧЕР','НОЧЬ']):text(315+j*585,112,h,20,False,'mm')
    for i in range(3):
        y=159+i*368
        text(32,y,'0%d     %s'%(i+1,labels[i]),21,True)
        for j in range(3):
            board.paste(capture(i,j).resize((564,317),L),(32+j*585,y+23))
    board.save(media/'grid.png')
    card(1490,785)
    title(1490,'960 × 540    /    ФРАГМЕНТЫ 1:1    •    БЕЗ МАСШТАБИРОВАНИЯ')
    for j,h in enumerate(['ДЕНЬ','ВЕЧЕР','НОЧЬ']):text(264+j*482,108,h,17,False,'mm')
    for i in range(3):
        y=145+i*208
        text(33,y,labels[i],18,True)
        for j in range(3):
            im=capture(i,j)
            for shift,r in [(0,(182,143,344,308)),(167,(470,223,587,388)),(289,(599,192,776,357))]:
                board.paste(im.crop(r),(33+j*482+shift,y+19))
    board.save(media/'native.png')
    card(1024,1284)
    title(1024,'V1    /    V2      •      ВЕЧЕР')
    for i,im in enumerate([Image.open(root.parent/'visual-overhaul/media/scene.png'),capture(1,1)]):
        y=109+i*595
        text(32,y,['V1    Вечер у колодца','V2    Край леса    /    Реалистичный пиксель-арт'][i],21,True)
        board.paste(im,(32,y+21))
    board.save(media/'v1-v2.png')

def actor():
    card(1420,871)
    title(1420,'ГАНС     /     ОДНА МОДЕЛЬ     •     26 КОСТЕЙ')
    for x,y,key,size in [(24,126,'figure',(412,731)),(462,126,'portrait',(453,510))]:
        im=load(key)
        bg=Image.new('RGB',im.size,'#39474a')
        bg.paste(im,(0,0),im)
        # Small median blend reduces Cycles noise without softening silhouettes.
        bg=Image.blend(bg,bg.filter(ImageFilter.MedianFilter(3)),.54)
        board.paste(bg.resize(size,L),(x,y))
    text(27,104,'Полный рост   /   Cycles',18,True)
    text(462,104,'Лицо и костюм   /   Cycles',18,True)
    text(462,681,'8 поз V1  →  16 поз V2',19)
    text(462,727,'Плащ   •   6 костей с весами вершин',19)
    text(462,773,'Ножны, сумка и ранец   •   3 кости',19)
    text(462,819,'4 ракурса   /   20 кадров в секунду',19)
    for i,name in enumerate(names):
        text(947,105+i*253,labels[i],18,True)
        sheet=Image.open(art/('hans-'+name+'.png'))
        panel=Image.new('RGB',(144,74),'#565949')
        for j in range(4):
            im=sheet.crop((0,j*96,96,j*96+96))
            panel.paste(im,(18+j*36-48,-18),im)
        board.paste(panel.resize((432,222),N),(947,126+253*i))
    board.save(media/'hans.png')
    for i,name in enumerate(names):
        sheet=Image.open(art/('hans-'+name+'.png'))
        seq=[]
        for k in range(16):
            panel=Image.new('RGB',(204,80),'#626456')
            draw=ImageDraw.Draw(panel)
            for j in range(4):
                im=sheet.crop((k*96,j*96,(k+1)*96,j*96+96))
                x=j*51+25
                draw.ellipse((x-14,61,x+14,70),fill='#323a33')
                panel.paste(im,(x-48,-16),im)
            seq.append(panel.resize((1020,400),N))
        seq[0].save(media/(name+'.gif'),save_all=True,append_images=seq[1:],duration=50,loop=0,disposal=2)
if __name__=='__main__':
    grid()
    actor()
