"""Rebuild the player-facing tables from the actual V7 balance file."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[2]
def read(name):
    return json.loads((root/f'HutorReborn/data/combat/{name}.json').read_text())
cfg=read('tactics')
gear=read('armory')
lines=['# Числа V7.0','', 'Редактирование в [tactics.json](../HutorReborn/data/combat/tactics.json) и [armory.json](../HutorReborn/data/combat/armory.json). Генератор таблиц — `python v7/tools/tables.py`. Числа предварительные.','','## Оружие','',
'В столбце «Сила удара» указан множитель урона уже экипированного персонажа. В последней колонке показаны требования к итоговым основным характеристикам. Врагам требования Ганса не предъявляются.','',
'|Оружие|ОД|Клетки|Сила удара|Точность, п. п.|Пробой|Крит, %|Состояние|Требование|','|---|---:|---|---:|---:|---:|---:|---|---|']
def row(*xs):lines.append('|'+ '|'.join(map(str,xs))+'|')
attrs={'strength':'Сила','agility':'Ловкость','endurance':'Выносливость'}
for key,w in cfg['weapons'].items():
    req=gear.get(key,{}).get('requires',{})
    row(w['title'],w['cost'],str(w.get('min',1))+'–'+str(w['range']) if w['range']>1 else 1,w['power'],w['hit'],w['pierce'],w['crit'],cfg['states'][w['proc']][0] if 'proc' in w else '—',', '.join(attrs[k]+' '+str(5+n) for k,n in req.items()) or '—')
r=cfg['rules']
lines+=['',f"Круглый щит требует Выносливость 6 и даёт +{gear['shield']['bonus']['armor']} к броне. Под защитой проходит {r['shield_guard']:.0%} урона вместо {r['guard']:.0%}. Слот — вторая рука.",'','## Удары','','Прибавьте поправку ОД к стоимости оружия. Нижняя граница — 2 ОД. Движение оплачивается отдельно.','','|Приём|Поправка ОД|Урон ×|Точность, п. п.|Пробой|Особенность|','|---|---:|---:|---:|---:|---|']
for x in cfg['strikes'].values():row(*x[:6])
lines+=['','## Другие действия','','|Действие|ОД|Назначение|','|---|---:|---|']
for k,x in cfg['support'].items():row(x[0],'по пути' if k=='move' else x[1],x[2])
lines+=['','## Состояния','','|Состояние|Ходы|Действие и помощь|','|---|---:|---|']
for x in cfg['states'].values():row(*x)
lines+=['','Отсчёт идёт по собственным ходам. Стойки пропадают при следующем получении ОД. Ожидание не даёт дополнительных тиков. Все состояния снимаются при выходе из боя.']
(root/'v7/TABLES.md').write_text('\n'.join(lines)+'\n')
