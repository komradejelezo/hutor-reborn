"""Verify delivered frames, sprite formats, looping GIFs and full MP4 decode."""
import json, subprocess
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
media=root/'media'
for path in root.rglob('*.png'):
    if 'build' not in path.parts and '.godot' not in path.parts:
        Image.open(path).verify()
for name in ('etched','natural','cinema','motion'):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-count_frames','-show_entries','stream=nb_read_frames,duration,width,height,r_frame_rate',
        '-of','json',str(media/(name+'.mp4'))]))['streams'][0]
    print(name,data)
    assert data['nb_read_frames']=='576' and data['r_frame_rate']=='20/1'
    assert float(data['duration'])==28.8
    if name=='motion':
        assert (data['width'],data['height'])==(1464,568)
        continue
    assert (data['width'],data['height'])==(960,540)
    for t in ['day','dusk','night']:
        im=Image.open(media/f'{name}-{t}.png')
        assert im.size==(960,540)
    with Image.open(media/f'{name}.gif') as im:
        assert im.n_frames==16 and im.info['loop']==0
        for i in range(16):
            im.seek(i)
            im.load()
            assert im.info['duration']==50
print('PASS • nine F5 captures, three GIFs, four videos')
