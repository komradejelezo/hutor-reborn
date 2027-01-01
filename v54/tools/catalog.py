"""Export the rules actually loaded by the Godot runtime as Russian tables."""
import json, subprocess, os, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
os.chdir(root)
with tempfile.TemporaryDirectory() as d:
    dest=Path(d)/'items.json'
    subprocess.run(['godot','--headless','--path','HutorReborn','--script',root/'v54/tools/catalog.gd','--',dest],env=dict(os.environ,HOME=d),check=True,timeout=60)
    meta=json.loads(dest.read_text())
def read(file):
    return json.loads(Path('HutorReborn/data/economy/'+file+'.json').read_text())
def table(header,rows):
    return '\n'.join('| '+' | '.join(map(str,row))+' |' for row in [header,['---']*len(header),*rows])
def needs(data):
    return ', '.join(f'{names[k]} ×{n}' for k,n in data.items()) or '—'
names=meta['names']
names['']='—'
market=read('market')
craft=read('craft')
spots=read('spots')
assert len(meta['rows'])==57
items=table(['Предмет','ID','Категория','База','Купить','Продать','На прилавке','Принимают','Назначение'],meta['rows'])
people=table(['Житель','Лавка','Монеты','Поручение','Сырьё','Минуты','Оплата'],[[who,shop['title'],shop['money'],shop['job']['title'],needs(shop['job']['needs']),shop['job']['minutes'],shop['job']['wage']] for who,shop in market['shops'].items()])
recipes=table(['Место','Результат ×1','Материалы','Инструмент','Минуты','Интеллект сверх базы'],[[craft['stations'][r['station']][0],names[key],needs(r['needs']),names[r['tool']],r['minutes'],r['intellect'] or '—'] for key,r in craft['recipes'].items()])
places=table(['Мир','X, Y','Ресурс','Запас','Минуты','Повтор','Условие'],[['Лесозаготовки' if s['area'] else 'Деревня',str(s['x'])+', '+str(s['y']),names[s['item']],s['quantity'],s['minutes'],str(s['renew']//60)+' ч' if s['renew'] else 'Один раз','Восприятие +1' if s['hidden'] else names[s['tool']]] for s in spots.values()])
Path('v54/CATALOG.md').write_text(f"""# Хутор · Справочник V5.4

[Торговцы](#торговцы) · [Предметы](#предметы) · [Рецепты](#рецепты) · [Ресурсные точки](#ресурсные-точки)

Документ получен из данных и расчётов игры командой `python v54/tools/catalog.py`. Здесь приведены исходные цены и длительности перед большим тестированием.

## Торговцы

{people}

Трактирщик также предоставляет сюжетный ночлег за {market['lodging']} монеты или уборку посуды. Эта договорённость не расходует суточное поручение. За завершение поручений «Дрова к зиме» и «Последняя кружка» герой получает по {market['wood_done']} монеты. Поражение отнимает до {market['defeat']} монет.

| Параметр | Значение |
|---|---|
| Деньги в начале | {market['start']} |
| Пополнение | Каждые {market['refresh_minutes']} минут с начала календаря, при первом обращении |
| Базовая наценка | ×{market['ask']} |
| Базовый выкуп | ×{market['bid']} |
| Шаг и предел доверия | {market['trust_step']} за единицу, от −{market['trust_limit']} до +{market['trust_limit']} |
| Минимум для покупки / продажи | {market['minimum_buy']} / {market['minimum_sell']} |
| Заказы | Один на хозяина за календарный день |

Пусть B — базовая цена, T — доверие в пределах таблицы, D = T × {market['trust_step']}. Ганс покупает за max(2, ⌈B × (1,15 − D)⌉). Продавец выкупает за max(1, ⌊B × (0,5 + D)⌋), но всегда хотя бы на монету дешевле собственной розницы. Округление выполняется до умножения на количество. Мелкие цены при изменении доверия могут оставаться прежними. Проданные вещи попадают на прилавок до следующего пополнения. Пополнение возвращает шаблонный запас и кошель, без накопления за пропущенные дни.

## Предметы

{len(meta['rows'])} типов. Цены указаны со стороны Ганса при нейтральном отношении. «Купить» учитывает и обратную покупку с прилавка. Прочерк означает отсутствие сделки. Улики, обязательные материалы и болиголов имеют нулевую торговую стоимость. Дубликат надетой вещи можно продать, один экземпляр всегда остаётся за героем.

{items}

## Рецепты

{len(craft['recipes'])} рецепта. Инструмент остаётся у Ганса. Все изделия дают по одному экземпляру. Стол, печь или верстак должны находиться не дальше {craft['reach']} пикселей. Время уменьшается на {craft['agility_percent']}% за каждую прибавку ловкости. Травничество дополнительно сокращает приготовление у травницы на {craft['lore_percent']}%. На верстаке, при сборе и на работе каждое очко силы и выносливости сверх стартовых даёт ещё {craft['physical_percent']}%. Проценты складываются, результат округляется вверх до целой минуты. Ремесло и суточные заказы опыта не дают.

{recipes}

## Ресурсные точки

{len(spots)} точек. Координаты в пикселях локальной карты до автоматического смещения с препятствия. Сбор исчерпывает весь запас. Выживание добавляет {craft['survival_extra']} единицу. Указанное время восстановления считается от начала сбора.

{places}
""")
