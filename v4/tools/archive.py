"""Split the tested cross-platform archive for normal GitHub Git storage."""
from pathlib import Path
import hashlib,zipfile
here=Path(__file__).resolve().parents[1]
build=here/'build'
target=here/'download'
target.mkdir(exist_ok=True)
zip_path=build/'HUTOR-V4.zip'
with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for ext in ('exe','x86_64','pck'):
        name='HUTOR.'+ext
        z.write(build/'bundle'/name,'HUTOR-V4/'+name)
    for path in ['GODOT-LICENSE.txt','START.txt']:
        z.write(here/path,'HUTOR-V4/'+path)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    z.extractall(build/'unpacked')
for p in (build/'bundle').glob('HUTOR.*'):
    assert p.read_bytes()==(build/'unpacked/HUTOR-V4'/p.name).read_bytes()
parts=[]
with zip_path.open('rb') as f:
    while data:=f.read(48*1024**2):
        dest=target/f'HUTOR-V4.zip.{len(parts)+1:03}'
        dest.write_bytes(data)
        parts.append(dest)
(target/'SHA256SUMS').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in parts))
assert b''.join(p.read_bytes() for p in parts)==zip_path.read_bytes()
print(len(parts),'parts verified',zip_path.stat().st_size)
