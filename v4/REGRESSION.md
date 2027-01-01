# Регрессия V4

Godot 4.6.3, headless, фиксированные 60 кадров/с, отдельные профили. В каждой колонке число успешных проверок и число сбоев. Колонка справа показывает дополнительные сообщения FAIL с учётом повторений.

| verify_… | 54f92b1 | V4 | Новые |
|---|---:|---:|---:|
| chapter_access_63 | 61 / 0 | 61 / 0 | 0 |
| chapter_branches_70 | 150 / 0 | 150 / 0 | 0 |
| chapter_flow_70 | 254 / 0 | 254 / 0 | 0 |
| chapter_regressions_63 | 66 / 0 | 66 / 0 | 0 |
| chapter_rules_70 | 132 / 0 | 132 / 0 | 0 |
| combat_61 | 43 / 0 | 43 / 0 | 0 |
| combat_ui_61 | 55 / 0 | 55 / 0 | 0 |
| daily_cycle | 33 / 0 | 33 / 0 | 0 |
| daily_routes | 466 / 2 | 466 / 2 | 0 |
| dialogue | 65 / 0 | 65 / 0 | 0 |
| door_transitions | 335 / 0 | 335 / 0 | 0 |
| hans | 82 / 0 | 82 / 0 | 0 |
| innkeeper_work_546 | 51 / 0 | 51 / 0 | 0 |
| interiors | 164 / 3 | 164 / 3 | 0 |
| npc_obstacles | 13 / 1 | 13 / 1 | 0 |
| npc_work_bindings | 117 / 26 | 117 / 26 | 0 |

В старом тесте npc_obstacles точкой входа служила главная сцена. Теперь это меню Control. В исходном виде тест падает на присваивании Node2D и не завершает работу. Для обоих запусков применена временная копия с явным путём к деревне. Файлы исходных тестов не правились.

Отдельный сценарий compat.gd читает тестовое сохранение от 54f92b1 и проверяет четыре направления, масштаб, капсулу, часы, погоду, состав жителей, камеры и перенос одного героя между локациями. Эти проверки не входят в таблицу.

## Сообщения незакрытых проверок

### daily_routes

```text
ERROR: FAIL: physics clears the entire route: herbalist_brother/household@herbalist
ERROR: FAIL: physics clears the entire route: herbalist_brother/household@herbalist
```

### interiors

```text
ERROR: FAIL: innkeeper_wife indoor E selects talk marker
ERROR: FAIL: original dialogue ID opens indoors
ERROR: FAIL: both actors stop for indoor conversation
```

### npc_obstacles

```text
ERROR: FAIL: closed goal uses bounded backoff rather than continuous search
```

### npc_work_bindings

```text
ERROR: FAIL: bound work starts at real goal: ["elder", "elder", 425, "read_documents"] -> idle_right
ERROR: FAIL: elder alternates reading and writing only at Desk
ERROR: FAIL: same work resumes after dialogue: ["elder", "elder", 425, "read_documents"]
ERROR: FAIL: bound work starts at real goal: ["innkeeper", "inn", 425, "prepare_inn"] -> idle_down
ERROR: FAIL: same work resumes after dialogue: ["innkeeper", "inn", 425, "prepare_inn"]
ERROR: FAIL: bound work starts at real goal: ["innkeeper_wife", "inn", 625, "clean_tables"] -> idle_down
ERROR: FAIL: same work resumes after dialogue: ["innkeeper_wife", "inn", 625, "clean_tables"]
ERROR: FAIL: bound work starts at real goal: ["innkeeper_wife", "inn", 625, "kitchen"] -> idle_left
ERROR: FAIL: missing work surface cannot animate in air: ["innkeeper_wife", "inn", 625, "kitchen"]
ERROR: FAIL: same work resumes after dialogue: ["innkeeper_wife", "inn", 625, "kitchen"]
ERROR: FAIL: bound work starts at real goal: ["innkeeper_wife", "inn", 625, "sweep_floor"] -> idle_right
ERROR: FAIL: same work resumes after dialogue: ["innkeeper_wife", "inn", 625, "sweep_floor"]
ERROR: FAIL: bound work starts at real goal: ["woodcutter_son", "village", 500, "play_stick"] -> idle_right
ERROR: FAIL: same work resumes after dialogue: ["woodcutter_son", "village", 500, "play_stick"]
ERROR: FAIL: bound work starts at real goal: ["woodcutter_son", "village", 500, "kneel_toy"] -> idle_right
ERROR: FAIL: same work resumes after dialogue: ["woodcutter_son", "village", 500, "kneel_toy"]
ERROR: FAIL: bound work starts at real goal: ["old_man", "village", 425, "sit_and_smoke"] -> sit_down
ERROR: FAIL: pipe smoke follows reflected seated pose
ERROR: FAIL: dialogue overrides work: ["old_man", "village", 425, "sit_and_smoke"]
ERROR: FAIL: same work resumes after dialogue: ["old_man", "village", 425, "sit_and_smoke"]
ERROR: FAIL: bound work starts at real goal: ["herbalist", "village", 425, "gather"] -> idle_right
ERROR: FAIL: same work resumes after dialogue: ["herbalist", "village", 425, "gather"]
ERROR: FAIL: bound work starts at real goal: ["herbalist", "herbalist", 665, "sort_herbs"] -> idle_up
ERROR: FAIL: same work resumes after dialogue: ["herbalist", "herbalist", 665, "sort_herbs"]
ERROR: FAIL: bound work starts at real goal: ["herbalist_brother", "herbalist", 425, "household"] -> idle_right
ERROR: FAIL: same work resumes after dialogue: ["herbalist_brother", "herbalist", 425, "household"]
```
