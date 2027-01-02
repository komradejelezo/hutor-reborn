"""Verify evidence counts and trace consistency, without launching Godot."""
from pathlib import Path
import json, re

folder = Path(__file__).resolve().parents[1] / 'reports'
legacy = {
    'chapter_access_63':61, 'chapter_branches_70':150, 'chapter_flow_70':254,
    'chapter_regressions_63':66, 'chapter_rules_70':132, 'combat_61':43,
    'combat_ui_61':55, 'dialogue':65, 'economy':228, 'equipment_51':76,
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
print("V6 legacy + additional price checks",sum(legacy.values())+76)

for path, choice in [('main','bypass'),('alternative','fight')]:
    data=report('packed-'+path)
    assert 'END stage=6 ending=true' in data and 'test=false' in data
    assert '"wolves": "'+choice+'"' in data
    assert all('\n'+tag+' ' in data for tag in ('GATHER','JOB','CRAFT','SALE','BOUGHT'))
    if choice=='fight':assert 'Outcome victory' in data
    print(path,data.splitlines()[-1])

assert 'checks 228 errors 0' in report('rules')
world=report('world')
assert f"WORLD {world.count('PASS ')} checks 0 failed" in world
assert 'PASS V6 source intact' in world
print('V7 rules 228, world',world.count('PASS '))
edges=report("edges")
assert edges.count("PASS ")==27 and "EDGES 27 checks 0 failed" in edges
control=report("input")
assert control.count("PASS ")==10 and "INPUT 10 checks 0 failed" in control
print("Edges 27, input 10, total",sum(legacy.values())+76+228+27+10+world.count("PASS "))
assert 'Identical PCK and complete MP4 decode OK' in report('readback')
