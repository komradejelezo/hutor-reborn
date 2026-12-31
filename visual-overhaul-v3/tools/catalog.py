"""Regenerate the inventory from distributed files after a render."""
from export import art,people,clips,Path,Image
from gallery import names
text=['# Каталог ресурсов V3','',
'[Портреты](media/cast.png) · [Масштаб](media/scale.png) · [Предметы](media/kit.png) · [Сравнение](media/comparison.png)','',
'## Актёры','',
'Все размеры указаны в пикселях. В каждой строке атласа восемь поз слева направо. У Ганса четыре группы строк в порядке вниз, вправо, вверх, влево. У жителей один ракурс. Враги разворачиваются отражением. [Описание атласов](sprites/clips.json).','',
'| Роль и модель | Атлас | Портрет 196² | Фигура 324² | Действия по строкам |',
'|---|---|---|---|---|']
def size(k):
    w,h=Image.open(art/(k+'.png')).size
    return f'{w} × {h}'
used=set()
for i,k in enumerate(people):
    text.append(f"| [{names[i]}](source/{k}.blend) | [{size(k)}](demo/art/{k}.png) | [{k}](demo/art/{k}-face.png) | [рост](sprites/{k}-body.png) | {', '.join(clips[i])} |")
    used.update([k,k+'-face'])
text+=['','## Деревня и лес','',
'Указан источник для редактирования. Восемь объектов из Grove перенесены из V1 и V2. Атласы окружения не требуются, каждый PNG загружается отдельно. Два дополнительных куста лещины в Grove служат образцами для моделирования.','',
'| Файл | Размер | Применение | Основа |','|---|---|---|---|']
groups={
'source/Village.blend':('lodge forge gate cart barrel crate charm anvil stove table bench bed shelf candle tools fire','Дом ткачихи|Открытая кузница|Ворота|Телега|Бочка|Ящик и сундук|Солнечный оберег|Наковальня|Печь|Стол с посудой|Лавка|Кровать|Полка с утварью|Свеча|Стойка с инструментами|Кострище'),
'source/Grove.blend':('izba barn well pine birch brush fence lantern','Изба у колодца|Амбар|Колодец|Сосна|Осенняя берёза|Куст|Плетень|Фонарь'),
'tools/land.py':('paths floor logs door window rug herb0 herb1 herb2 halo shade smoke','Площадь и лесные тропы|Дощатый пол|Сруб|Дверь в избе|Окно|Тканый ковёр|Сухоцвет|Красная трава|Светлая трава|Свет и дым|Контактная тень|Полоса тумана')}
for src,(keys,desc) in groups.items():
    for k,caption in zip(keys.split(),desc.split('|'),strict=True):
        text.append(f'| [{k}](demo/art/{k}.png) | {size(k)} | {caption} | [{Path(src).name}]({src}) |')
        used.add(k)
assert {p.stem for p in art.glob('*.png')}==used
text+=['','[Палитра](sprites/palette.png) · [Схема размещения и физика объектов](demo/world.gd) · [Атмосфера и интерфейс](demo/hud.gd) · [Время, бой и камера](demo/village.gd)','']
Path('CATALOG.md').write_text('\n'.join(text))
