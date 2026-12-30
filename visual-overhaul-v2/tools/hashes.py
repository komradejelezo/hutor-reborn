from pathlib import Path
from PIL import Image
from hashlib import sha256
for f in sorted(Path('build').glob('*.png')):
    print(f.name,sha256(Image.open(f).tobytes()).hexdigest())
