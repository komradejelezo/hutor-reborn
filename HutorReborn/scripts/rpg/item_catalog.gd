extends RefCounted
## IDs identify stack types. Ownership and quantities live only in ChapterState.items.
const ECON = preload("res://scripts/economy/data.gd")
const CONTENT = preload("res://scripts/chapter/chapter_content.gd")
const SHEET = "res://assets/npc/stage2/Npc/Путник.png"
const SLOTS = ["main_hand", "off_hand", "head", "body", "legs", "feet", "accessory"]
const ACTIVE = {"main_hand":"Основная рука", "off_hand":"Вторая рука", "head":"Голова",
    "body":"Тело", "legs":"Ноги", "feet":"Обувь", "accessory":"Аксессуар"}
const GEAR = {
    "road_knife": {
        "name":"Дорожный нож", "description":"Однолезвийный нож из тёмной стали. Ганс носит его за голенищем.",
        "slot":"main_hand", "bonus":{"damage":2}, "region":Rect2(1153,565,62,103)},
    "awl": {
        "name":"Сапожное шило", "description":"Тонкое остриё на костяной рукояти. В тесной схватке легче найти щель в защите.",
        "slot":"main_hand", "bonus":{"accuracy":3}, "region":Rect2(1215,567,54,90)},
    "quilted_coat": {
        "name":"Стёганая куртка", "description":"Под вытертой кожей несколько слоёв льна. Плотная подкладка смягчает удар.",
        "slot":"body", "bonus":{"armor":1}, "region":Rect2(1173,118,117,160)},
    "traveller_cloak": {
        "name":"Плащ путника", "description":"Короткий шерстяной плащ. Подхваченные ремнём полы не мешают сделать первый выпад.",
        "slot":"body", "bonus":{"initiative":1}, "region":Rect2(1340,83,133,206)},
    "lantern": {
        "name":"Масляный фонарь", "description":"Медный светильник на короткой дужке. В тусклом свете проще рассмотреть цель.",
        "slot":"off_hand", "bonus":{"accuracy":1}, "region":Rect2(1410,572,50,84)},
    "hood": {
        "name":"Капюшон", "description":"Вощёное сукно с узким козырьком. Дождь больше не заливает глаза.",
        "slot":"head", "bonus":{"accuracy":1}, "region":Rect2(1172,330,93,96)},
    "leggings": {
        "name":"Кожаные поножи", "description":"Полосы дублёной кожи на голенях принимают скользящий удар.",
        "slot":"legs", "bonus":{"armor":1}, "region":Rect2(1206,232,75,71)},
    "boots": {
        "name":"Высокие сапоги", "description":"Подбитые гвоздями подошвы прочно держат на скользкой тропе.",
        "slot":"feet", "bonus":{"initiative":1}, "region":Rect2(1373,704,115,105)},
    "charm": {
        "name":"Зуб на шнурке", "description":"Потемневший клык со старой зарубкой. Придаёт решимости при ударе.",
        "slot":"accessory", "bonus":{"damage":1}, "region":Rect2(1026,875,62,115)}
}

# Keep the original starter kit independent of the village arsenal.
static var WEAR := wardrobe()
static func wardrobe() -> Dictionary:
    var entries=GEAR.duplicate(true)
    var extra=JSON.parse_string(FileAccess.get_file_as_string("res://data/combat/armory.json"))
    for id in extra:
        extra[id].icon="res://assets/economy/"+id+".svg"
        if ECON.goods.has(id):
            extra[id].icon=ECON.goods[id].icon
            extra[id].value=ECON.goods[id].value
        entries[id]=extra[id]
    return entries

static func qualified(id:String,build:Dictionary) -> bool:
    if not WEAR.has(id):return false
    for key in WEAR[id].get("requires",{}):
        if build.get(key,0)<WEAR[id].requires[key]:return false
    return true

static func test_items() -> Dictionary:
    var result := {}
    for id in GEAR:
        result[id] = 1
    return result

static func describe(id:String, quantity:int) -> Dictionary:
    var result := {"id":id, "quantity":quantity, "slot":"", "bonus":{}, "value":0,
        "story":false, "usable":false, "equippable":false}
    if WEAR.has(id):
        result.merge(WEAR[id].duplicate(true), true)
        result.category = {"main_hand":"Оружие", "off_hand":"Снаряжение", "accessory":"Аксессуар","feet":"Обувь","legs":"Защита"}.get(result.slot,"Одежда")
        result.equippable = ACTIVE.has(result.slot)
        if not result.has("icon"):result.icon = SHEET
    elif ECON.goods.has(id):
        result.merge(ECON.goods[id],true)
    elif CONTENT.ITEMS.has(id):
        var old:Array = CONTENT.ITEMS[id]
        result.merge({"name":old[0], "category":old[1], "description":old[2], "icon":old[3]})
        result.story = id not in ["tincture", "bait", "poison"]
        result.usable = id in ["tincture", "bait", "poison"]
    else:
        return {}
    result.value=int(ECON.market.prices.get(id,result.value))
    if id=="tincture":result.category="Лекарства"
    if id=="bait":result.category="Еда"
    return result

static func valid_loadout(owned:Dictionary, worn:Dictionary) -> bool:
    for slot in worn:
        if not slot is String or not ACTIVE.has(slot):
            return false
        var id:Variant = worn[slot]
        if not id is String or not WEAR.has(id) or WEAR[id].slot != slot or owned.get(id,0) < 1:
            return false
    return true
