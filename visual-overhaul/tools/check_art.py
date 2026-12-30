"""Validate the delivered PNGs, GIFs and MP4. No engine needed."""
from pathlib import Path
from PIL import Image
import json, subprocess

base = Path(__file__).resolve().parents[1]
art = base/'demo/art'
media = base/'media'
for name, size in {
    'hans': (768,384), 'izba': (384,352), 'pine': (288,384), 'well': (160,176),
    'fence': (208,80), 'lantern': (112,128), 'brush': (128,80),
    'terrain': (960,540), 'clearing': (960,540), 'foreground': (960,540)
}.items():
    with Image.open(art/(name+'.png')) as im:
        assert im.size == size
        im.verify()
    if name not in ('terrain','foreground','clearing'):
        with Image.open(art/(name+'.png')) as im:
            assert im.mode == 'RGBA'
            assert {i for _, i in im.getchannel('A').getcolors()} == {0,255}
            assert len(im.getcolors(128)) <= 128
sheet = Image.open(art/'hans.png')
unique = set()
for i in range(4):
    for j in range(8):
        tile = sheet.crop((j*96,i*96,j*96+96,i*96+96))
        x,y,right,bottom = tile.getbbox()
        assert x>0 and y>0 and right<96 and bottom<96
        unique.add(tile.tobytes())
assert len(unique) == 32
for name in ('down','up','left','right','walk'):
    with Image.open(media/(name+'.gif')) as im:
        assert im.n_frames == 8 and im.info['loop'] == 0
        for i in range(8):
            im.seek(i)
            im.load()
data = subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
    '-show_entries','stream=width,height,nb_read_frames,r_frame_rate','-of','json',str(media/'hutor.mp4')])
stream = json.loads(data)['streams'][0]
assert stream == dict(width=1920,height=1080,nb_read_frames='432',r_frame_rate='24/1')
print('PASS 10 PNGs, 32 unique poses, 5 GIFs, 432 decoded video frames')
