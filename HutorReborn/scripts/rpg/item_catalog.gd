extends RefCounted
## IDs identify stack types. Ownership and quantities live only in ChapterState.items.
const CONTENT = preload("res://scripts/chapter/chapter_content.gd")
const SHEET = "res://assets/npc/stage2/Npc/Путник.png"
const SLOTS = ["main_hand", "off_hand", "head", "body", "legs", "feet", "accessory"]
const ACTIVE = {"main_hand":"Основная рука", "body":"Тело"}
const GEAR = {
    "road_knife": {
        "name":"Дорожный нож", "description":"Однолезвийный нож из тёмной стали. Ганс носит его за голенищем.",
        "slot":"main_hand", "bonus":{"damage":2}, "value":3, "region":Rect2(1153,565,62,103)},
    "awl": {
        "name":"Сапожное шило", "description":"Тонкое остриё на костяной рукояти. В тесной схватке легче найти щель в защите.",
        "slot":"main_hand", "bonus":{"accuracy":3}, "value":1, "region":Rect2(1215,567,54,101)},
    "quilted_coat": {
        "name":"Стёганая куртка", "description":"Под вытертой кожей несколько слоёв льна. Плотная подкладка смягчает удар.",
        "slot":"body", "bonus":{"armor":1}, "value":5, "region":Rect2(1173,118,117,160)},
    "traveller_cloak": {
        "name":"Плащ путника", "description":"Короткий шерстяной плащ. Подхваченные ремнём полы не мешают сделать первый выпад.",
        "slot":"body", "bonus":{"initiative":1}, "value":4, "region":Rect2(1340,83,133,206)}
}

static func starter() -> Dictionary:
    var result := {}
    for id in GEAR:
        result[id] = 1
    return result

static func describe(id:String, quantity:int) -> Dictionary:
    var result := {"id":id, "quantity":quantity, "slot":"", "bonus":{}, "value":0,
        "story":false, "usable":false, "equippable":false}
    if GEAR.has(id):
        result.merge(GEAR[id].duplicate(true), true)
        result.category = "Оружие" if result.slot == "main_hand" else "Одежда"
        result.equippable = ACTIVE.has(result.slot)
        result.icon = SHEET
    elif CONTENT.ITEMS.has(id):
        var old:Array = CONTENT.ITEMS[id]
        result.merge({"name":old[0], "category":old[1], "description":old[2], "icon":old[3]})
        result.story = id not in ["tincture", "bait", "poison"]
        result.usable = id in ["tincture", "bait", "poison"]
    else:
        return {}
    return result

static func valid_loadout(owned:Dictionary, worn:Dictionary) -> bool:
    for slot in worn:
        if not slot is String or not ACTIVE.has(slot):
            return false
        var id:Variant = worn[slot]
        if not id is String or not GEAR.has(id) or GEAR[id].slot != slot or owned.get(id,0) < 1:
            return false
    return true
