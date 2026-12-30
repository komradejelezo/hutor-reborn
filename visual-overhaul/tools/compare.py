"""Read original art only. Run after Godot Movie Maker."""
from pixels import *
import subprocess

def board(size):
    global page,draw
    page=Image.new('RGB',size,'#121719')
    draw=ImageDraw.Draw(page)

def label(text,x,y,size=17,accent=False):
    font=ImageFont.truetype(str(old/'fonts'/('DejaVuSerif.ttf' if accent else 'DejaVuSans.ttf')),size)
    draw.text((x,y),text,fill='#ecc181' if accent else '#ccdad5',font=font,anchor='mm')

subprocess.run(['ffmpeg','-loglevel','error','-y','-ss','2','-i','build/tour.avi','-frames:v','1','media/scene.png'],check=True)
board((1008,1240))
for i,(name,image) in enumerate([
    ('Кривая Сосна   /   архив 5.3','../deliverables/Stage53/screenshots/native-01-village-center.png'),
    ('Вечер у колодца   /   эксперимент',media/'scene.png')]):
    y=620*i
    label(name,504,y+31,24,True)
    page.paste(Image.open(image),(24,y+59))
page.save(media/'compare-world.png')

board((1344,926))
label('ХУТОР    /    предметы и персонаж',672,46,30,True)
label('Исходные PNG и новые спрайты в собственном разрешении. Ганс увеличен в четыре раза.',672,86)
props=old/'environment/krivaya_sosna/objects'
sheet=Image.open(art/'hans.png')
for i,(before,after,name) in enumerate([('elder_house','izba','Изба'),('pine_0','pine','Сосна'),
                                        ('well','well','Колодец'),('walk_down_00','hans','Ганс')]):
    x=[340,660,918,1174][i]
    label(name,x,132,20,True)
    for j in range(2):
        y=171+j*367
        w=[382,247,246,241][i]
        draw.rectangle((x-w//2,y,x+w//2,y+349),fill='#34443e')
        if i==3:
            im=sheet.crop((0,0,96,96)) if j else Image.open(old/'characters/hans/frames/walk_down_00.png').resize((40,56),N)
            im=im.crop(im.getbbox())
            im=im.resize((im.width*4,im.height*4),N)
        else:
            im=Image.open((art/(after+'.png')) if j else props/(before+'.png')).convert('RGBA')
            im=im.crop(im.getbbox())
        page.paste(im,(x-im.width//2,y+330-im.height),im)
for j,name in enumerate(['Раньше','Опыт']):
    label(name,78,344+367*j,21,True)
page.save(media/'compare-sprites.png')
