"""Aligned, enlarged nearest-neighbour excerpts from three Godot takes."""
from boards import *
import subprocess
canvas=Image.new('RGB',(1464,568),'#101920')
d=ImageDraw.Draw(canvas)
def caption(x,y,s,n,serif=False):
    font=ImageFont.truetype(str(fonts/('DejaVuSerif.ttf' if serif else 'DejaVuSans.ttf')),n)
    d.text((x,y),s,fill='#edc28b' if serif else '#b5caca',font=font,anchor='mm')
caption(732,44,'ХУТОР    /    Край леса',32,True)
caption(732,93,'V2      •      ГАНС      /      ОДИН МАРШРУТ      /      ФРАГМЕНТЫ  2×',17)
for i,label in enumerate(labels):
    caption(252+480*i,524,label,21,True)
canvas.save(build/'plate.png')
args=['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','20','-i','build/plate.png']
graph=[]
bg='0:v'
for i,style in enumerate(names):
    args+=['-i',str(media/f'{style}.mp4')]
    graph.append(f'[{i+1}:v]crop=232:180:362:230,scale=464:360:flags=neighbor[c{i}]')
    graph.append(f'[{bg}][c{i}]overlay={20+480*i}:130:shortest=1[b{i}]')
    bg=f'b{i}'
subprocess.run(args+['-filter_complex_threads','1','-filter_complex',';'.join(graph),'-map','[b2]','-frames:v','576',
    '-an','-c:v','libx264','-threads','2','-crf','15','-pix_fmt','yuv420p','-preset','veryfast',
    '-movflags','+faststart','media/motion.mp4'],check=True)
