"""Build using official release templates from the checked-in V4 download."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import zipfile, subprocess, os, shutil
repo=Path(__file__).resolve().parents[2]
os.chdir(repo)
dest=repo/'v41/download'
dest.mkdir(exist_ok=True)
out=repo/'v4/build/dist41'
out.mkdir(exist_ok=True,parents=True)
parts=sorted(Path('v4/download').glob('HUTOR-V4.zip.0*'))
subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd='v4/download',check=True)
with TemporaryDirectory(dir=out.parent) as temp:
    temp=Path(temp)
    archive=temp/'V4.zip'
    with archive.open('wb') as f:
        for part in parts:
            with part.open('rb') as src:shutil.copyfileobj(src,f)
    with zipfile.ZipFile(archive) as src:
        for name in ['HUTOR.exe','HUTOR.x86_64','GODOT-LICENSE.txt']:
            with src.open('HUTOR-V4/'+name) as member,(out/name).open('wb') as target:
                shutil.copyfileobj(member,target)
    (out/'HUTOR.x86_64').chmod(0o755)
    shutil.copyfile('v41/START.txt',out/'START.txt')
    stage=temp/'project'
    shutil.copytree('HutorReborn',stage)  # Reuse the project's imported assets when present. Godot revalidates them.
    shutil.copy('v4/tools/export_presets.cfg',stage)
    for args in [['--import'],['--export-pack','HUTOR data',str(out/'HUTOR.pck')]]:
        subprocess.run(['godot','--headless','--path',stage,*args],check=True)
    bundle=temp/'V41.zip'
    with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for name in ['HUTOR.exe','HUTOR.x86_64','HUTOR.pck','GODOT-LICENSE.txt','START.txt']:
            z.write(out/name,'HUTOR-V4.1/'+name)
    with zipfile.ZipFile(bundle) as z:assert z.testzip() is None
    sums=[]
    with bundle.open('rb') as stream:
        while data:=stream.read(48*1024**2):
            part=dest/f'HUTOR-V4.1.zip.{len(sums)+1:03}'
            part.write_bytes(data)
            sums.append(sha256(data).hexdigest()+'  '+part.name)
    (dest/'SHA256SUMS').write_text('\n'.join(sums)+'\n')
    print(bundle.stat().st_size,len(sums),'archive verified')
