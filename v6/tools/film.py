"""Record the living village with the ordinary Chapter I character and inputs."""
from pathlib import Path
import os,subprocess,sys,tempfile
root=Path(__file__).resolve().parents[2]
os.chdir(root)
work=Path(os.environ.get("HUTOR_BUILD","v4/build/v6")).resolve()
home=Path(tempfile.mkdtemp(dir=work))
print(home,flush=True)
script=home/'show.gd'
prefix,tail=Path("v41/tools/path.gd").read_text().split("func run():",1)
s=prefix+Path('v6/tools/tour.gd').read_text()
s=s.replace('    await tap(KEY_ENTER)\n    for i in 64:', '    await frames(11)\n    await tap(KEY_ENTER)\n    for i in 64:')
script.write_text(s)
args=['--headless'] if 'quick' in sys.argv else ['--audio-driver','Dummy','--write-movie',str(home/'demo.avi')]
env=dict(os.environ,HOME=str(home))
env.pop('XDG_DATA_HOME',None)
with (home/'capture.log').open('w') as log:
 result=subprocess.run(['godot','--path','HutorReborn','--fixed-fps','10',*args,'--script',script,'--',Path(os.environ.get('HUTOR_MEDIA',root/'v6/media'))],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1100)
data=(home/'capture.log').read_text()
print(data[-650:])
if result.returncode or 'ERROR:' in data or 'END ' not in data:sys.exit(1)
if not 'quick' in sys.argv:
 Path('v6/reports/show.txt').write_text('\n'.join(line.rstrip() for line in data.splitlines() if line.startswith(('SHOT','E ','JOB','SALE','CRAFT','BOUGHT','GATHER','END ')))+'\n')
