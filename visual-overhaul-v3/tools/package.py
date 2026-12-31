"""Small, reproducible Godot source archive without editor caches."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import os
os.chdir(Path(__file__).resolve().parents[1])
archive='media/HUTOR-V3-Godot.zip'
files=sorted(p for p in Path('demo').rglob('*') if p.is_file() and not any(k.startswith('.') for k in p.parts))
assert all(p.suffix in ('.godot','.gd','.uid','.import','.png','.tscn') for p in files)
with ZipFile(archive,'w') as z:
    for p in files:
        entry=ZipInfo(p.as_posix())
        entry.external_attr=0o100644<<16
        z.writestr(entry,p.read_bytes(),compress_type=ZIP_DEFLATED)
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(z.read(p.as_posix())==p.read_bytes() for p in files)
    print('Verified',len(files),'files')
