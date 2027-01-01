"""Build both release targets with the same verified Godot 4.6.3 templates as V5.1."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import os
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
os.chdir(root)
work = Path(os.environ.get('HUTOR_BUILD',root / 'v4/build/v52')).resolve()
dist = work / 'HUTOR-V5.2'
dist.mkdir(parents=True, exist_ok=True)
download = root / 'v52/download'
download.mkdir(exist_ok=True)
old = root / 'v51/download'
env = dict(os.environ, HOME=str(work))
for key in ('XDG_DATA_HOME', 'XDG_CONFIG_HOME', 'XDG_CACHE_HOME'):
    env.pop(key, None)
templates = ('HUTOR.exe', 'HUTOR.x86_64', 'GODOT-LICENSE.txt')
with TemporaryDirectory(dir=work) as tmp:
    if '--in-place' in sys.argv:
        # For small workspaces. Godot will refresh its local cache and script UIDs.
        stage = root / 'HutorReborn'
    else:
        stage = Path(tmp) / 'project'
        shutil.copytree('HutorReborn', stage)
    preset = stage / 'export_presets.cfg'
    with preset.open('xb') as f:  # Never replace an existing developer preset.
        f.write(Path('v4/tools/export_presets.cfg').read_bytes())
    try:
        for args in [['--import'], ['--export-pack', 'HUTOR data', str(dist / 'HUTOR.pck')]]:
            subprocess.run(['godot', '--headless', '--path', stage, *args], env=env, check=True)
    finally:
        preset.unlink()
with TemporaryDirectory(dir=work) as tmp:
    archive = Path(tmp) / 'old.zip'
    with archive.open('wb') as stream:
        for line in (old/'SHA256SUMS').read_text().splitlines():
            checksum, name = line.split()
            data = (old / name).read_bytes()
            if sha256(data).hexdigest() != checksum:
                raise ValueError(name)
            stream.write(data)
    with ZipFile(archive) as z:
        for name in templates:
            with z.open('HUTOR-V5.1/' + name) as src, (dist/name).open('wb') as dest:
                shutil.copyfileobj(src, dest)
    (dist/'HUTOR.x86_64').chmod(0o755)
    shutil.copy('v52/START.txt', dist)
with TemporaryDirectory(dir=work) as tmp:
    archive = Path(tmp) / (dist.name+'.zip')
    with ZipFile(archive,'w',ZIP_DEFLATED,compresslevel=5) as z:
        for name in (*templates, 'HUTOR.pck', 'START.txt'):
            z.write(dist/name, dist.name+'/'+name)
    with ZipFile(archive) as z:
        if z.testzip() is not None:
            raise ValueError("Corrupt release archive")
    sums = []
    with archive.open('rb') as src:
        while part := src.read(48 * 1024**2):
            name = f'{archive.name}.{len(sums)+1:03}'
            (download/name).write_bytes(part)
            sums.append(sha256(part).hexdigest()+'  '+name)
    (download/'SHA256SUMS').write_text('\n'.join(sums)+'\n')
    print('Verified release ZIP', archive.stat().st_size, 'bytes', len(sums), 'parts')
