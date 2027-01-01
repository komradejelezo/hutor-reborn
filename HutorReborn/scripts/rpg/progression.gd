extends RefCounted
## Permanent chapter flags are the award ledger. No second writable XP counter.
const XP = {
    "night":60, "investigation":75, "herbs_done":65, "ban_known":60,
    "camp_done":70, "finale":90, "axe_decided":20, "wolves_clear":60, "diary_found":40,
    "toy_done":30, "wood_done":30, "mug_done":30, "dry_done":30
}
const LEVELS = [0,60,160,280,480]
const POINTS = 2
const BASE = 5
const LIMIT = 3
const ATTRS = {
    "strength":["Сила","Удар оружием наносит на 1 урона больше.",{"damage":1}],
    "agility":["Ловкость","Инициатива +1. Боец с большей инициативой ходит раньше.",{"initiative":1}],
    "endurance":["Выносливость","Максимум здоровья +5. При развитии запас сил растёт на столько же.",{"health":5}],
    "perception":["Восприятие","Точность +2 п. п. Шанс попасть не превышает 100%.",{"accuracy":2}],
    "intellect":["Интеллект","Точность +1 п. п. Настойка лечит на 3 больше в бою и в пути.",{"accuracy":1,"heal":3}],
    "will":["Воля","Броня +1. Снижает урон каждого попавшего удара до применения защиты.",{"armor":1}]
}
const PATHS = ["Воин","Следопыт","Путник"]
const SKILLS = {
    "edge":["Владение оружием","Урон +2. Действует и с дорожным оружием без экипировки.",{"damage":2},0],
    "guard":["Глухая защита","Броня +1 против каждого удара. Сочетается с действием защиты.",{"armor":1},0],
    "vigor":["Второе дыхание","Здоровье и его предел +7. Сохраняется между боями.",{"health":7},0],
    "eye":["Меткий глаз","Точность +3 п. п. Помогает попасть по цели.",{"accuracy":3},1],
    "step":["Лёгкий шаг","Инициатива +2 в начале каждого раунда.",{"initiative":2},1],
    "survival":["Выживание","Максимум здоровья +3. Настойка лечит на 3 больше.",{"health":3,"heal":3},1],
    "resolve":["Стойкость","Максимум здоровья +4 и точность +1 п. п.",{"health":4,"accuracy":1},2],
    "lore":["Травничество","Настойка восстанавливает ещё 6 здоровья в пути и в бою.",{"heal":6},2],
    "hearth":["Тепло очага","Ожидание вечера или ночи у печи в трактире возвращает 8 здоровья.",{"rest":8},2]
}

static func xp(flags:Dictionary) -> int:
    var amount:=0
    for key in XP:
        if flags.get(key,false):amount+=XP[key]
    return amount

static func level(amount:int) -> int:
    var rank:=1
    while rank<LEVELS.size() and amount>=LEVELS[rank]:rank+=1
    return rank

static func available(flags:Dictionary, spent:Dictionary) -> int:
    var left: int = (level(xp(flags))-1)*POINTS
    for n in spent.values():left-=n
    return left

static func valid(flags:Dictionary, build:Variant) -> bool:
    if not build is Dictionary:return false
    for id in build:
        if not id is String or not build[id] is int:return false
        var cap:int = LIMIT if ATTRS.has(id) else (1 if SKILLS.has(id) else 0)
        if build[id]<1 or build[id]>cap:return false
    return available(flags,build)>=0

static func bonuses(build:Dictionary) -> Dictionary:
    var result:={}
    for id in build:
        var data:Array = ATTRS[id] if ATTRS.has(id) else SKILLS[id]
        for key in data[2]:
            result[key]=result.get(key,0)+data[2][key]*build[id]
    return result
