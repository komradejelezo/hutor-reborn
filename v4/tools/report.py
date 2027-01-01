from pathlib import Path
from collections import Counter
import re
base=Path(__file__).resolve().parents[1]
src=base/'build'
def read(directory):
    results={}
    for p in directory.glob("*.log"):
        if p.name=='npc_obstacles.log' and (directory/'obstacles.log').exists():continue
        text=p.read_text()
        match=re.search(r'RESULT: (\d+).*?passed, (\d+) failed',text)
        if not match:raise RuntimeError((p,text[-220:]))
        key='npc_obstacles' if p.stem=='obstacles' else p.stem
        results[key]=(*map(int,match.groups()),Counter(i for i in text.splitlines() if i.startswith('ERROR: FAIL:')))
    return results
a,b=read(src/'base/v4/build/before'),read(src/'after')
assert set(a)==set(b) and len(a)==16
log=['# Регрессия V4','', 'Godot 4.6.3, headless, фиксированные 60 кадров/с, отдельные профили. В каждой колонке число успешных проверок и число сбоев. Колонка справа показывает дополнительные сообщения FAIL с учётом повторений.','','| verify_… | 54f92b1 | V4 | Новые |','|---|---:|---:|---:|']
details=[]
for key in sorted(a):
    x,y=a[key],b[key]
    log.append(f'| {key} | {x[0]} / {x[1]} | {y[0]} / {y[1]} | {sum((y[2]-x[2]).values())} |')
    if y[1]:
        details+=['','### '+key,'','```text',*y[2].elements(),'```']
    if x!=y:print(key,x[:2],y[:2],x[2]-y[2],y[2]-x[2])
print('total',sum(x[0] for x in b.values()),sum(x[1] for x in b.values()),a==b)
log+=['','В старом тесте npc_obstacles точкой входа служила главная сцена. Теперь это меню Control. В исходном виде тест падает на присваивании Node2D и не завершает работу. Для обоих запусков применена временная копия с явным путём к деревне. Файлы исходных тестов не правились.','', 'Отдельный сценарий compat.gd читает тестовое сохранение от 54f92b1 и проверяет четыре направления, масштаб, капсулу, часы, погоду, состав жителей, камеры и перенос одного героя между локациями. Эти проверки не входят в таблицу.','', '## Сообщения незакрытых проверок',*details,'']
(base/'REGRESSION.md').write_text('\n'.join(log))
