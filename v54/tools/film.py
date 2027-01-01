"""Record the economy loop with the ordinary Chapter I character and inputs."""
from pathlib import Path
import os,subprocess,sys,tempfile
root=Path(__file__).resolve().parents[2]
os.chdir(root)
work=Path(os.environ.get("HUTOR_BUILD","v4/build/v54")).resolve()
home=Path(tempfile.mkdtemp(dir=work))
print(home,flush=True)
script=home/'show.gd'
prefix,tail=Path("v41/tools/path.gd").read_text().split("func run():",1)
s=prefix+'''
func shot(tag,n=21):
    print("SHOT ",tag," ",Engine.get_process_frames())
    if DisplayServer.get_name()!="headless":
        await RenderingServer.frame_post_draw
        root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0].path_join(tag+".png"))
    await frames(n)
'''+Path("v54/tools/loop.gd").read_text()+'func run():'+tail.split('    await act("wait"')[0]+'''
    await shot("morning",24)
    await tap(KEY_J)
    await shot("quest",30)
    await tap(KEY_ESCAPE)
    print("END ",Engine.get_process_frames())
    quit()
'''
s=s.replace('    await act(">inn")\n    await act("@innkeeper"', '''    await shot("village")
    await gather()
    await act(">inn")
    await act("@innkeeper"''').replace('    await act("sleep")','    await business()\n    await act("sleep")')
s=s.replace('    await tap(KEY_ENTER)\n    await tap(KEY_ENTER)\n    await settle()', '''    await tap(KEY_ENTER)
    await frames(18)
    await tap(KEY_ENTER)
    await settle()
    await frames(12)''')
for t in ['gather','job','craft','sell','buy']:
 s=s.replace('    await accept_order()', '    await shot("'+t+'")\n    await accept_order_matched()',1)
s=s.replace("accept_order_matched","accept_order").replace('    await shot("job")','    await shot("job")').replace('    await shot("craft")','''    await shot("craft")''')
s=s.replace('    await tap(KEY_K)\n    await tap(KEY_TAB)','''    await tap(KEY_K)
    await shot("camp")
    await tap(KEY_TAB)
    await tap(KEY_TAB)
    await shot("kitchen",12)
    await tap(KEY_TAB)
    await shot("bench",12)
    await tap(KEY_TAB)
    await tap(KEY_TAB)''')
s=s.replace('    print("BOUGHT "', '    await shot("equipped",30)\n    print("BOUGHT "').replace('    await shot("sell")','    await shot("sell")\n    await tap(KEY_ENTER)\n    await shot("confirm",12)\n    await tap(KEY_LEFT)\n    await tap(KEY_RIGHT)')
s=s.replace('    await tap(KEY_E)\n    if not c.ui', '    await shot("road",18)\n    await tap(KEY_E)\n    if not c.ui')
script.write_text(s)
args=['--headless'] if 'quick' in sys.argv else ['--audio-driver','Dummy','--write-movie',str(home/'demo.avi')]
env=dict(os.environ,HOME=str(home))
env.pop('XDG_DATA_HOME',None)
with (home/'capture.log').open('w') as log:
 result=subprocess.run(['godot','--path','HutorReborn','--fixed-fps','12',*args,'--script',script,'--',root/'v54/media'],env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1100)
data=(home/'capture.log').read_text()
print(data[-650:])
if result.returncode or 'ERROR:' in data or 'END ' not in data:sys.exit(1)
if not 'quick' in sys.argv:
 Path('v54/reports/show.txt').write_text('\n'.join(line for line in data.splitlines() if line.startswith(('SHOT','E ','JOB','SALE','CRAFT','BOUGHT','GATHER','END ')))+'\n')
