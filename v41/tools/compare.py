"""Compare the same 16 named suites. Require completion and reject script errors."""
import re
from pathlib import Path
base=Path(__file__).resolve().parents[1]
build=base.parent/'v4/build'
def read(folder):
    rows={}
    for p in (build/folder).glob("*.log"):
        # V4 stored the actual village fixture as obstacles.log in some runs.
        if p.stem=='npc_obstacles' and (p.parent/'obstacles.log').exists():continue
        s=p.read_text()
        m=re.search(r'RESULT: (\d+).*?passed, (\d+) failed',s)
        if not m or 'SCRIPT ERROR:' in s:raise RuntimeError(p)
        key='npc_obstacles' if p.stem=='obstacles' else p.stem
        rows[key]=(int(m[1]),int(m[2]),s)
    return rows
before=read('v40')
after=read('final41')
extras=read('additional')
if len(before)!=16 or set(before)!=set(after):
    raise RuntimeError("Missing or unmatched regression suites")
# Fresh comparisons must check BOTH chapter runs. A retry must never mask a failure.
for key,(passed,failed,log) in [*after.items(), *extras.items()]:
    if failed or 'ERROR:' in log or passed==0:
        raise RuntimeError(f"{key}: {passed} passed, {failed} failed. Check the logs.")
for key in ['chapter_flow_70','chapter_branches_70']:
    repeat=extras.pop(key)
    if repeat[:2]!=after[key][:2]:
        raise RuntimeError(f"Inconsistent repeat for {key}")
if len(extras)!=7:
    raise RuntimeError("Missing additional suites")
def table(data):
    return [f'| {key} | {data[key][0]} | {data[key][1]} |' for key in sorted(data)]
def total(data):
    return [sum(r[i] for r in data.values()) for i in range(2)]
if total(before)!=[2087,32]:
    raise RuntimeError(f'Unexpected V4 baseline: {total(before)}')
for name,rows in [('v4',before),('v41',{**after,**extras})]:
    lines=[]
    for k,(a,b,s) in sorted(rows.items()):
        lines+=['## '+k]
        lines+=[x.rstrip() for x in s.splitlines() if x.startswith(('PASS:', 'FAIL:', 'ERROR:', 'RESULT:', 'CLOSED GOAL', 'METRICS:'))]
    (base/'reports'/f'{name}-checks.txt').write_text('\n'.join(lines)+'\n')
a,b=total(after)
e,f=total(extras)
text=['# Регрессия V4 → V4.1','',f'**{a} успешных проверок, {b} отказов** в 16 сопоставляемых наборах. На V4 было 2 087 успешных и 32 неуспешных. Отдельно прошли ещё {e} проверок в семи наборах. Систематический прогон охватывает перечисленные сценарии, без заявления о полной проверке каждого старого инструмента в tests.','','[Протокол V4](reports/v4-checks.txt) · [Протокол V4.1](reports/v41-checks.txt) · [Разбор по всем 32 сообщениям](FIXES.md)','','Godot 4.6.3, headless, фиксированный шаг 60 кадров/с. У каждого прогона собственный профиль. В таблице приведены числа успешных проверок и отказов.','','| verify_… | V4, пройдено | V4, отказов | V4.1, пройдено | V4.1, отказов |','|---|---:|---:|---:|---:|']
for key in sorted(after):
    x,y,_=before[key]
    u,v,_=after[key]
    text.append(f'| {key} | {x} | {y} | {u} | {v} |')
text += [f'| **Всего** | **2087** | **32** | **{a}** | **{b}** |','','В двух тестовых файлах изменена методика. В тесте маршрутов с препятствиями сохранено 14 утверждений, в тесте рабочих привязок стало 187 вместо 143. Прирост на 44 учитывается отдельно от устранения 32 отказов. В V4 для npc_obstacles применялась временная копия с правильной сценой деревни, как в принятом отчёте V4.','','Во время разработки новый валидатор отверг корректный ключ типа StringName. В [первом запуске chapter_flow_70](reports/validator-before.txt) было 249 успешных и пять отказов. После разрешения ключей String и StringName при сохранении строгих типов значений повторены оба сценария главы. В таблице приведены результаты повторного запуска. Последняя правка звука в кэшируемой локации проверялась отдельным сценарием после основного прогона.','','## Дополнительные тесты','','| Набор | Пройдено | Отказов |','|---|---:|---:|',*table(extras),'',f'Итого в 23 наборах — {a+e} успешных проверок. Проверки пакета, сохранений, трёх суток и сквозного прохождения в это число не добавлены.','','## Независимые проверки','','* [Оригинал, импорт и совместимость](reports/import-original.txt) — 86 проверок, включая сохранение четвёртого этапа, и 31 проверка миграции двух слотов. [Импорт из пакета V4](reports/import-v4.txt) проверен отдельно.','* [Жизнь девяти жителей](NPC.md) за 72 часа, [обычное прохождение](CHAPTER.md) от меню до финала, [проверка звука](reports/audio.txt) при повторных переходах.','* [Сценарии контроля](tools) находятся вне каталога игры и не попадают в экспорт.','']
(base/'REGRESSION.md').write_text('\n'.join(text))
print(a,b,e,f)
