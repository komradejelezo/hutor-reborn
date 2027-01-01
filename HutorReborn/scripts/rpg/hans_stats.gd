extends RefCounted
## The arena's JSON is authoritative. Never write totals back to a catalog or a save.
const ITEMS = preload("res://scripts/rpg/item_catalog.gd")
const COMBAT = preload("res://scripts/combat/combat_catalog.gd")
const NAMES = {"damage":"Урон", "armor":"Броня", "initiative":"Инициатива", "accuracy":"Точность"}
static var _base:Dictionary = {}

static func base() -> Dictionary:
    if _base.is_empty():
        var source:Dictionary = JSON.parse_string(FileAccess.get_file_as_string(COMBAT.PATH)).units.hans
        _base.health = int(source.health)
        for key in NAMES:
            _base[key] = int(source[key])
    return _base.duplicate()

static func calculate(worn:Dictionary, temporary:Dictionary = {}) -> Dictionary:
    var initial := base()
    var total := initial.duplicate()
    var gear := {}
    for key in NAMES:
        gear[key] = 0
        for id in worn.values():
            gear[key] += int(ITEMS.GEAR[id].bonus.get(key,0))
        total[key] += gear[key] + int(temporary.get(key,0))
    total.accuracy = clampi(total.accuracy, 1, 100)
    return {"base":initial, "gear":gear, "temporary":temporary.duplicate(), "total":total}
