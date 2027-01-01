"""Reuse the actual walking driver and decisions from the two approved routes."""
from pathlib import Path
import os, subprocess, tempfile, sys
root = Path(__file__).resolve().parents[2]
os.chdir(root)
work = root / 'v4/build/v54'
work.mkdir(parents=True,exist_ok=True)
driver = Path('v41/tools/path.gd').read_text()
prefix, normal = driver.split('func run():',1)
alt = Path('v51/tools/alternate.gd').read_text()
# V5.2 ordinary mode no longer supplies the V5.1 test kit. Spend earned points instead.
allocate = '''
    if c.state.experience()!=280 or c.state.level()!=4 or c.state.points()!=6:await fail("pre-camp XP")
    await tap(KEY_C)
    await tap(KEY_RIGHT)
    for i in 5:await tap(KEY_DOWN)
    await tap(KEY_RIGHT)
    await tap(KEY_RIGHT)
    await tap(KEY_TAB)
    await tap(KEY_RIGHT)
    await tap(KEY_DOWN)
    await tap(KEY_RIGHT)
    await tap(KEY_DOWN)
    await tap(KEY_RIGHT)
    if c.state.points()!=6 or c.ui.panel.unused()!=0:await fail("draft mutated state")
    await tap(KEY_ENTER)
    await tap(KEY_ESCAPE)
    print("GROWTH ",c.state.development," ",c.state.stats().total)
    if c.state.points()!=0 or c.state.max_health!=115:await fail("investment")
'''
alt = alt[:alt.index('    await tap(KEY_C)')] + allocate + alt[alt.index('    await act("north"'):]
alt = alt.replace('h.damage!=30 or h.armor!=5','h.damage!=33 or h.armor!=7 or h.max_hp!=115')
alt = alt.replace('equipment missing in encounter','progression missing in encounter').replace('c.state.equipment.size()!=2','c.state.equipment.get("main_hand")!="road_knife"')
normal = 'func run():' + normal.replace('    await act("north"', allocate+'    await act("north"')
pack=os.getenv('HUTOR_PCK')
launch=['--main-pack',pack] if pack else ['--path','HutorReborn']
for mode in sys.argv[1:] or ['main','alternative']:
    expected = '{"lodging":"work","axe":"keep","wolves":"bypass","approach":"herbalist"}' if mode=='main' else '{"lodging":"pay","axe":"elder","wolves":"fight","approach":"alone"}'
    code=prefix+Path("v54/tools/loop.gd").read_text()+(normal if mode=='main' else alt)
    code=code.replace('    await act(">inn")\n    await act("@innkeeper"', '    await gather()\n    await act(">inn")\n    await act("@innkeeper"').replace('    await act("sleep")','    await business()\n    await act("sleep")')
    code=code.replace('    print("END', '''    print("XP ",c.state.experience()," level ",c.state.level()," unspent ",c.state.points())
    if c.state.experience()!=540 or c.state.level()!=5 or c.state.points()!=2:await fail("wrong progression")
    if c.state.decisions!='''+expected+''':await fail("wrong decisions")
    for id in c.state.CATALOG.GEAR:
        if c.state.count(id)!=int(id=="road_knife"):await fail("normal mode received test equipment")
    print("END''')
    home=Path(tempfile.mkdtemp(dir=work))
    script=home/'route.gd'
    script.write_text(code)
    log=Path('v54/reports/'+('packed-' if pack else '')+mode+'.txt')
    env=dict(os.environ,HOME=str(home))
    env.pop('XDG_DATA_HOME',None)
    with log.open('w') as out:
        result=subprocess.run(['godot','--headless','--fixed-fps','60',*launch,'--script',script],env=env,stdout=out,stderr=subprocess.STDOUT,timeout=540)
    data=log.read_text()
    print(mode, data[-400:],flush=True)
    if result.returncode or 'ERROR:' in data or 'END stage=6 ending=true' not in data or 'test=false' not in data:
        raise SystemExit(1)
