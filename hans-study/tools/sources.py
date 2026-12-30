"""Index character art separately from screenshots and diagnostic masks."""
from pathlib import Path
from PIL import Image
import hashlib, csv, re, os
os.chdir(Path(__file__).resolve().parents[1])
paths=[p for p in Path('../HutorReborn/assets').rglob('*.png')
       if re.search('hans|ганс|путник',str(p),re.I)]
idle=Path('../deliverables/hans-reborn-idle-v1')
paths+=list((idle/'frames').glob('*.png'))+[idle/'working/master.png',idle/'working/color_source.png']
paths+=list(Path('../deliverables/hans-dodge-restoration-pilot/manual').glob('*.png'))
sources={}
with open('references.csv','w',encoding='utf8') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['path','width','height','sha256','image_id'])
    for path in sorted(paths):
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        sources.setdefault(digest,(len(sources),path))
        with Image.open(path) as im:
            out.writerow([str(path)[3:],*im.size,digest,sources[digest][0]])
print(len(paths),len(sources))
board=Image.new('RGB',(16*76,96*((len(sources)+15)//16)),(140,135,128))
for i,p in sources.values():
    with Image.open(p) as pic:
        pic.thumbnail((76,96))
        im=pic.convert('RGBA')
        board.paste(im,(i%16*76,i//16*96),im)
board.save('build/refs.jpg',quality=90)
