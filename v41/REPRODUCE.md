# Проверка V4.1 из исходников

Окружение проверки — Linux, Godot 4.6.3 stable, Python 3, FFmpeg с libx264 и ffprobe, Bash, Git и GNU coreutils. Отдельный профиль обязателен для контрольных сценариев, так как они пишут тестовые и обычные слоты. Скрипты проверок из v41 не включаются в игру.

## Парная регрессия и импорт

Выполнять из корня репозитория в чистой копии. Команды используют временный каталог в v4/build. Для проверки первой главы используются штатные сюжетные сценарии тестовой среды. Для независимого непрерывного прохождения используйте [отдельный маршрут](CHAPTER.md).

```sh
set -eu
unset XDG_DATA_HOME XDG_CONFIG_HOME XDG_CACHE_HOME
mkdir -p v4/build
export HOME="$(mktemp -d "$PWD/v4/build/import41.XXXXXX")"
old="$(mktemp -d "$PWD/v4/build/base41.XXXXXX")"
git archive cc48e3f HutorReborn v4/tools/regression.sh | tar -xf - -C "$old"
godot --headless --path "$old/HutorReborn" --import
godot --headless --path HutorReborn --import
bash "$old/v4/tools/regression.sh" v40
cp -r "$old/v4/build/v40" v4/build/
bash v4/tools/regression.sh final41
bash v41/tools/extra.sh
python3 v41/tools/compare.py
bash v41/tools/compat.sh "$old/HutorReborn"
```

В поставленной таблице учтён исправленный прогон главы. [Пять отказов промежуточной версии](reports/validator-before.txt) сохранены отдельно. При новой проверке compare.py требует успеха обоих запусков главы и совпадения числа проверок.

Для оригинальной версии повторите подготовку отдельной копии HutorReborn с ревизией 54f92b1 и вызовите для неё compat.sh. В зафиксированном прогоне обычные сохранения V4 создавались также через поставляемый HUTOR.pck из ветки V4. Версия 1 имеет заголовок HTR7 и контрольную сумму, версия 2 использует тот же контейнер. Проверяются типы словарей, координаты и направление игрока, время, место, здоровье, предметы, девять ID жителей, блоки распорядка и состояния. Семантическая проверка не гарантирует обнаружения любого вручную подделанного, с пересчитанной контрольной суммой файла.

## Непрерывное наблюдение, экспорт и запись

```sh
export HOME="$(mktemp -d "$PWD/v4/build/test41.XXXXXX")"
godot --headless --fixed-fps 60 --path HutorReborn --script "$PWD/v41/tools/life.gd"
python3 v41/tools/build.py
v4/build/dist41/HUTOR.x86_64 --headless --quit-after 24
godot --headless --fixed-fps 60 --main-pack "$PWD/v4/build/dist41/HUTOR.pck" --script "$PWD/v41/tools/compat.gd"
```

Сборщик проверяет суммы исходного архива V4, извлекает из него официальные исполняемые шаблоны Godot и лицензию. Новый PCK экспортируется из собственной временной копии проекта. Импортированные данные при наличии копируются вместе с проектом и проверяются редактором. Выходные ZIP-части и их суммы записываются в v41/download. Повторная сборка меняет архив, в том числе его временные метки.

Следующие команды требуют графического дисплея. Для профилирования передайте путь к **старому** файлу HUTOR.pck, извлечённому из [V4](../v4/download). Не запускайте запись одновременно с замером. Для AVI и MP4 понадобится свободное место. Сценарий записи перезаписывает видео.

```sh
bash v41/tools/profile.sh "$PWD/v4/build/bundle/HUTOR.pck"
godot --path HutorReborn --audio-driver Dummy --verbose --fixed-fps 12 --write-movie "$HOME/check.avi" --script "$PWD/v41/tools/audio.gd"
bash v41/tools/record.sh
```

При проверке звука сверить 12 утверждений и окончание verbose-журнала после последнего кадра. Искать ObjectDB, Leaked instance и Resource still in use. Успешный код завершения сам по себе недостаточен. Время боя зависит от случайного исхода. При новом запуске сравнивайте поведение и итог, а не номера кадров.
