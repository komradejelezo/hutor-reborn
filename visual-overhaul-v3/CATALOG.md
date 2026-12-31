# Каталог ресурсов V3

[Портреты](media/cast.png) · [Масштаб](media/scale.png) · [Предметы](media/kit.png) · [Сравнение](media/comparison.png)

## Актёры

Все размеры указаны в пикселях. В каждой строке атласа восемь поз слева направо. У Ганса четыре группы строк в порядке вниз, вправо, вверх, влево. У жителей один ракурс. Враги разворачиваются отражением. [Описание атласов](sprites/clips.json).

| Роль и модель | Атлас | Портрет 196² | Фигура 324² | Действия по строкам |
|---|---|---|---|---|
| [Ганс](source/hans.blend) | [1024 × 3584](demo/art/hans.png) | [hans](demo/art/hans-face.png) | [рост](sprites/hans-body.png) | idle, walk, run, attack, block, hurt, death |
| [Дровосек](source/wood.blend) | [1024 × 256](demo/art/wood.png) | [wood](demo/art/wood-face.png) | [рост](sprites/wood-body.png) | idle, chop |
| [Кузнец](source/smith.blend) | [1024 × 256](demo/art/smith.png) | [smith](demo/art/smith-face.png) | [рост](sprites/smith-body.png) | idle, forge |
| [Хозяйка](source/elder.blend) | [1024 × 256](demo/art/elder.png) | [elder](demo/art/elder-face.png) | [рост](sprites/elder-body.png) | idle, bless |
| [Дозорный](source/guard.blend) | [1024 × 256](demo/art/guard.png) | [guard](demo/art/guard-face.png) | [рост](sprites/guard-body.png) | idle, watch |
| [Волк](source/wolf.blend) | [1024 × 512](demo/art/wolf.png) | [wolf](demo/art/wolf-face.png) | [рост](sprites/wolf-body.png) | idle, advance, strike, fall |
| [Леший](source/leshy.blend) | [1024 × 512](demo/art/leshy.png) | [leshy](demo/art/leshy-face.png) | [рост](sprites/leshy-body.png) | idle, advance, strike, fall |

## Деревня и лес

Указан источник для редактирования. Восемь объектов из Grove перенесены из V1 и V2. Атласы окружения не требуются, каждый PNG загружается отдельно. Два дополнительных куста лещины в Grove служат образцами для моделирования.

| Файл | Размер | Применение | Основа |
|---|---|---|---|
| [lodge](demo/art/lodge.png) | 255 × 245 | Дом ткачихи | [Village.blend](source/Village.blend) |
| [forge](demo/art/forge.png) | 301 × 267 | Открытая кузница | [Village.blend](source/Village.blend) |
| [gate](demo/art/gate.png) | 234 × 101 | Ворота | [Village.blend](source/Village.blend) |
| [cart](demo/art/cart.png) | 135 × 76 | Телега | [Village.blend](source/Village.blend) |
| [barrel](demo/art/barrel.png) | 30 × 43 | Бочка | [Village.blend](source/Village.blend) |
| [crate](demo/art/crate.png) | 40 × 44 | Ящик и сундук | [Village.blend](source/Village.blend) |
| [charm](demo/art/charm.png) | 46 × 75 | Солнечный оберег | [Village.blend](source/Village.blend) |
| [anvil](demo/art/anvil.png) | 38 × 39 | Наковальня | [Village.blend](source/Village.blend) |
| [stove](demo/art/stove.png) | 56 × 106 | Печь | [Village.blend](source/Village.blend) |
| [table](demo/art/table.png) | 74 × 48 | Стол с посудой | [Village.blend](source/Village.blend) |
| [bench](demo/art/bench.png) | 73 × 24 | Лавка | [Village.blend](source/Village.blend) |
| [bed](demo/art/bed.png) | 56 × 67 | Кровать | [Village.blend](source/Village.blend) |
| [shelf](demo/art/shelf.png) | 76 × 70 | Полка с утварью | [Village.blend](source/Village.blend) |
| [candle](demo/art/candle.png) | 10 × 20 | Свеча | [Village.blend](source/Village.blend) |
| [tools](demo/art/tools.png) | 47 × 61 | Стойка с инструментами | [Village.blend](source/Village.blend) |
| [fire](demo/art/fire.png) | 53 × 36 | Кострище | [Village.blend](source/Village.blend) |
| [izba](demo/art/izba.png) | 314 × 294 | Изба у колодца | [Grove.blend](source/Grove.blend) |
| [barn](demo/art/barn.png) | 219 × 236 | Амбар | [Grove.blend](source/Grove.blend) |
| [well](demo/art/well.png) | 133 × 152 | Колодец | [Grove.blend](source/Grove.blend) |
| [pine](demo/art/pine.png) | 220 × 290 | Сосна | [Grove.blend](source/Grove.blend) |
| [birch](demo/art/birch.png) | 214 × 255 | Осенняя берёза | [Grove.blend](source/Grove.blend) |
| [brush](demo/art/brush.png) | 89 × 47 | Куст | [Grove.blend](source/Grove.blend) |
| [fence](demo/art/fence.png) | 189 × 36 | Плетень | [Grove.blend](source/Grove.blend) |
| [lantern](demo/art/lantern.png) | 49 × 86 | Фонарь | [Grove.blend](source/Grove.blend) |
| [paths](demo/art/paths.png) | 1664 × 1216 | Площадь и лесные тропы | [land.py](tools/land.py) |
| [floor](demo/art/floor.png) | 620 × 376 | Дощатый пол | [land.py](tools/land.py) |
| [logs](demo/art/logs.png) | 154 × 121 | Сруб | [land.py](tools/land.py) |
| [door](demo/art/door.png) | 56 × 79 | Дверь в избе | [land.py](tools/land.py) |
| [window](demo/art/window.png) | 51 × 67 | Окно | [land.py](tools/land.py) |
| [rug](demo/art/rug.png) | 191 × 94 | Тканый ковёр | [land.py](tools/land.py) |
| [herb0](demo/art/herb0.png) | 48 × 24 | Сухоцвет | [land.py](tools/land.py) |
| [herb1](demo/art/herb1.png) | 48 × 24 | Красная трава | [land.py](tools/land.py) |
| [herb2](demo/art/herb2.png) | 48 × 24 | Светлая трава | [land.py](tools/land.py) |
| [halo](demo/art/halo.png) | 192 × 192 | Свет и дым | [land.py](tools/land.py) |
| [shade](demo/art/shade.png) | 192 × 192 | Контактная тень | [land.py](tools/land.py) |
| [smoke](demo/art/smoke.png) | 192 × 192 | Полоса тумана | [land.py](tools/land.py) |

[Палитра](sprites/palette.png) · [Схема размещения и физика объектов](demo/world.gd) · [Атмосфера и интерфейс](demo/hud.gd) · [Время, бой и камера](demo/village.gd)
