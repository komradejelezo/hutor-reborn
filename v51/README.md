# HUTOR Reborn · V5.1 · Ганс и снаряжение

[Скачать сборку Windows и Linux](download/README.md) · [Смотреть MP4, 27 секунд](https://github.com/komradejelezo/hutor-reborn/raw/refs/heads/hutor-v5-rpg-core/v51/media/equipment.mp4) · [Инструкция](START.txt) · [Архитектура](ARCHITECTURE.md) · [Протоколы и ограничения](TESTS.md)

Ветка [hutor-v5-rpg-core](https://github.com/komradejelezo/hutor-reborn/tree/hutor-v5-rpg-core) продолжает [V4.1, f84d490](https://github.com/komradejelezo/hutor-reborn/commit/f84d490). Игровой код поставки зафиксирован в [077cb5b](https://github.com/komradejelezo/hutor-reborn/commit/077cb5b). Графические ресурсы и анимации сохранены.

![Сравнение двух предметов в основной руке](media/compare.png)

## Как проверить за минуту

1. Откройте «Начать путь». Для быстрого доступа к волкам подойдёт также «Тест главы I», задание 5. Сохранения этого режима отделены от основной игры.
2. Нажмите **C**. Стрелки ↑ и ↓ меняют выбор. **Enter** надевает вещь, заменяет снаряжение в слоте или снимает выбранный предмет. Можно пользоваться мышью. Правая колонка показывает результат следующего действия с учётом снимаемой вещи.
3. Нажмите **I**, выберите вещь в сумке и вернитесь к сравнению. Метка «Надето» относится к уже учтённой единице. **Esc** возвращает в мир. **F5** записывает прохождение, **F9** восстанавливает оба слота.
4. В пятом задании идите к северному выходу и подойдите к волкам. В правом верхнем углу боя показаны параметры Ганса. Менять экипировку можно до схватки и после возвращения.

| Слот | Предмет | Изменение |
|---|---|---|
| Основная рука | Дорожный нож | +2 урона |
| Основная рука | Сапожное шило | +3 процентных пункта точности |
| Тело | Стёганая куртка | +1 брони |
| Тело | Плащ путника | +1 инициативы |

Чтобы можно было проверить систему сразу, все четыре вещи лежат в сумке с начала новой игры и после импорта. Оба слота изначально свободны. Базовые показатели Ганса сохранены — 108 здоровья, 28 урона, 4 брони, 12 инициативы и 90% точности. Цены справочные. Топор Мирона остаётся уликой.

## Импорт

В главном меню при наличии старых файлов выберите **V4.1 · вручную** или **V4.1 · точка**. Для более ранних версий предусмотрены кнопки Reborn. Игра откроет импортированную копию. Чтобы записать её в основной ручной слот V5.1, нажмите F5. [Каталоги и резервные копии](ARCHITECTURE.md).

## Галерея и проверка

[Сумка](media/bag.png) · [Пустые слоты](media/character.png) · [Замена](media/compare.png) · [Примерка куртки](media/armor.png) · [Оба слота заняты](media/equipped.png) · [Бой](media/battle.png)

![Сражение на вырубке](media/battle.png)

**1 069 проверок прошли в 14 наборах.** Оба [прохождения первой главы](TESTS.md) достигли экрана завершения в обычном режиме. Основной путь использует обход дозора. Альтернативный включает оплату, передачу топора старосте, победу и одиночное посещение дома.

**Границы версии.** Работают основная рука и тело. Пять остальных слотов подготовлены в данных. Переодевание влияет на бой первой главы, визуальный облик остаётся прежним. В самостоятельных испытаниях действуют их исходные параметры. Торговля, ремесло, уровни и новые сюжетные главы не добавлены. Проверен запуск Linux. Windows собрана без запуска на Windows. Программный рендеринг и запись без звука не позволяют оценить производительность на целевом GPU и аппаратный звук.

## Воспроизведение

Из корня отдельной рабочей копии с Godot 4.6.3, Python 3 и Bash. Используйте временный профиль. Сборка обновляет ZIP-части, тесты и запись обновляют соответствующие протоколы и медиа.

```bash
set -eu
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
mkdir -p v4/build/v51
export HOME="$(mktemp -d "$PWD/v4/build/v51/session.XXXXXX")"
godot --headless --path HutorReborn --import
bash v51/tools/regression.sh equipment_51 equipment_battle_51 chapter_rules_70 chapter_branches_70 chapter_flow_70 chapter_access_63 chapter_regressions_63 combat_61 combat_ui_61 hans dialogue
godot --headless --fixed-fps 60 --path HutorReborn --script "$PWD/v41/tools/path.gd"
bash v51/tools/alternate.sh
python3 v51/tools/build.py
```

Для проверки импорта извлеките HUTOR.pck из [архива V4.1](../v41/download) в v4/build/dist41. Для формата 1 используйте [пакет V4](../v4/download) в v4/build/bundle. Каждому исходному формату нужен чистый профиль.

```bash
export HOME="$(mktemp -d "$PWD/v4/build/v51/old.XXXXXX")"
godot --headless --fixed-fps 60 --main-pack "$PWD/v4/build/dist41/HUTOR.pck" --script "$PWD/v51/tools/source.gd"
godot --headless --fixed-fps 60 --path HutorReborn --script "$PWD/v51/tools/migration.gd"
bash v51/tools/pack.sh "$HOME"
export HOME="$(mktemp -d "$PWD/v4/build/v51/legacy.XXXXXX")"
godot --headless --fixed-fps 60 --main-pack "$PWD/v4/build/bundle/HUTOR.pck" --script "$PWD/v41/tools/baseline_save.gd"
godot --headless --fixed-fps 60 --main-pack "$PWD/v4/build/v51/HUTOR-V5.1/HUTOR.pck" --script "$PWD/v41/tools/saves.gd"
```

Для видео на графическом дисплее выполните `bash v51/tools/record.sh` с установленными FFmpeg и ffprobe. Для экономии места при повторной сборке доступен параметр `--in-place` у build.py. В этом режиме Godot обновляет локальный кэш и UID скриптов.
