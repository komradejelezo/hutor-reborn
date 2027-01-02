"""Verify evidence counts and trace consistency, without launching Godot."""
from pathlib import Path
import json, re

folder = Path(__file__).resolve().parents[1] / 'reports'
legacy = {
    'chapter_access_63':61, 'chapter_branches_70':150, 'chapter_flow_70':254,
    'chapter_regressions_63':66, 'chapter_rules_70':132, 'combat_61':43,
    'combat_ui_61':55, 'dialogue':65, 'economy':218, 'equipment_51':76,
    'equipment_battle_51':18, 'hans':82, 'integration':76, 'orders':51,
    'pack':17, 'progression_52':96
}
def report(name):
    data = (folder/(name+'.txt')).read_text()
    if re.search(r'ERROR:|^FAIL',data,re.M):
        raise ValueError(name)
    return data

for name, count in {**legacy, 'living':76}.items():
    data=report(name)
    totals=re.findall(r'^(?:RESULT:|PACK|ECONOMY|ORDERS|LIVING) (\d+).*?\b0 failed',data,re.M)
    assert totals==[str(count)],(name,totals)
    passes=len(re.findall(r'^PASS[: ]',data,re.M))
    assert passes==count,(name,passes)
print('V5.4',sum(legacy.values()),'V6',76)

for path, choice in [('main','bypass'),('alternative','fight')]:
    data=report('packed-'+path)
    assert 'END stage=6 ending=true' in data and 'test=false' in data
    assert '"wolves": "'+choice+'"' in data
    assert all('\n'+tag+' ' in data for tag in ('GATHER','JOB','CRAFT','SALE','BOUGHT'))
    if choice=='fight':assert 'Outcome victory' in data
    print(path,data.splitlines()[-1])

data=report('week')
def row(prefix):
    return json.loads(next(line[len(prefix):] for line in data.splitlines() if line.startswith(prefix)))
life=row('LIFE ')
perf=row('PERF ')
assert not life['issues'] and life['minutes']>=10080
assert len(life['residents'])==9 and len(life['phases'])==4
assert perf['conversations']>0 and len(perf['events'])>=12
for name,r in life['residents'].items():
    assert r['required']==r['arrived'] and r['world_hits']==0 and r['physical']>0,name
    assert len(r['days'])==7 and all(r['days']),name
    print(name,len(r['arrived']),r['max_delay'],r['world_hits'],r['recoveries'])
