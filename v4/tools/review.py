from pathlib import Path
import csv,subprocess,collections,json
from PIL import Image,ImageFont,ImageDraw
root=Path(__file__).resolve().parents[1]
media=root/'media'
def read(key):
    return Image.open(media/(key+'.png')).convert('RGB')
def label(d,x,y,s,size,colour='#ebd3a7',serif=False):
    d.text((x,y),s,font=ImageFont.truetype('DejaVu'+('Serif' if serif else 'Sans')+'.ttf',size),fill=colour)
def compose(name,title,groups,w=960,h=540):
    out=Image.new('RGB',(w*len(groups[0])+24*(len(groups[0])+1),86+(h+75)*len(groups)),'#12171a')
    d=ImageDraw.Draw(out)
    label(d,26,17,'H U T O R    /    IV',22,'#c49b65')
    label(d,282,12,title,29,serif=True)
    d.line((24,65,out.width-24,65),'#805c3d')
    for row,pictures in enumerate(groups):
        for col,(key,hint) in enumerate(pictures):
            x=24+col*(w+24)
            y=86+row*(h+75)
            im=read(key)
            out.paste(im if im.size==(w,h) else im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
            label(d,x+2,y+h+9,hint,19)
    out.save(media/(name+'.png'))
compose('comparison','Кривая Сосна и экспериментальная деревня',[
    [('original/inn','Reborn  ·  трактир, 19:06'),('v4/inn','V4  ·  тот же двор и ракурс, 19:06')],
    [('v3','V3  ·  отдельная локация «У медвежьего брода»'),('v4/day','V4  ·  двор общего дома, 12:15')]])
compose('cycle','Погода и свет в деревне',[
    [('v4/day','День  ·  12:15'),('v4/evening','Вечер  ·  18:39')],
    [('v4/night','Ночь  ·  23:00'),('play/rain','Дождь у дома травницы')]],720,405)
compose('life','Жизнь Кривой Сосны',[
    [('play/innkeeper-work_serve','Трактирщик  ·  подача у стойки'),('play/woodcutter_son-work_kneel','Сын дровосека  ·  игра во дворе')],
    [('play/herbs-room','В доме травницы'),('play/elder-room','В доме старосты')]],720,405)
with (root/'legacy.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Путь оригинала','Ширина','Высота','Визуальная замена в V4'])
    for s in sorted((root.parent/'HutorReborn/assets').rglob('*.png')):
        path=str(s.relative_to(root.parent/'HutorReborn'))
        if path.startswith('assets/roots/'):continue
        k='сохранено'
        if path.startswith('assets/characters/hans/frames/'):k='в мире используется roots/hans.png'
        if path.startswith('assets/environment/') and (s.parent.name in ('objects','stage42','surface_polish','visual_fixes_5_3')) and (root.parent/'HutorReborn/assets/roots'/s.name).exists():
            if s.name!='common_house.png' or s.parent.name=='visual_fixes_5_3':
                k='вариант для деревни roots/'+s.name
        with Image.open(s) as im:w.writerow([path,im.width,im.height,k])
print('Catalog and proofs written')
