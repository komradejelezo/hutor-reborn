extends SceneTree
const STATE = preload("res://scripts/chapter/chapter_state.gd")
const ITEMS = preload("res://scripts/rpg/item_catalog.gd")
const STATS = preload("res://scripts/rpg/hans_stats.gd")
var passed := 0
var failed := 0
func check(ok:bool, label:String) -> void:
    if ok:passed+=1
    else:failed+=1
    print("PASS: " if ok else "FAIL: ", label)

func _initialize() -> void:
    var s := STATE.new()
    check(s.items.is_empty(),"normal state starts without test gear")
    s.items.merge(ITEMS.test_items())
    check(ITEMS.SLOTS.size()==7 and ITEMS.ACTIVE.size()==7 and ITEMS.SLOTS.all(func(k):return ITEMS.ACTIVE.has(k)),"all seven supported slots")
    for id in ITEMS.CONTENT.ITEMS:
        var data := s.item(id)
        check(data.id==id and not data.equippable and data.quantity==0 and ResourceLoader.exists(data.icon),id)
    var start := s.pack()
    var baseline := STATS.base()
    check(s.stats().total==baseline and s.health==108,"no automatic bonus")
    check(not s.equip("axe") and not s.equip("other"),"unknown or absent")
    s.give("axe")
    check(s.item("axe").story and not s.equip("axe"),"Miron clue stays in bag")
    check(s.take("axe"),"story transfer")
    for id in ITEMS.GEAR:
        var info := s.item(id)
        var before := s.preview(id)
        check(info.quantity==1 and info.equippable and not info.story and info.value>0 and info.bonus.size()==1,id)
        check(s.equip(id) and s.stats()==before,"preview matches "+id)
        check(not s.equip(id) and not s.take(id) and s.count(id)==1,"reserved "+id)
        check(s.preview(id).total==baseline and s.unequip(info.slot) and not s.unequip(info.slot),"remove "+id)
        check(s.take(id) and not s.equip(id),"missing "+id)
        s.give(id)
    for i in 100:
        s.equip("road_knife")
        s.equip("quilted_coat")
        s.equip("awl")
        s.equip("traveller_cloak")
    check(s.stats().total=={"damage":28,"armor":4,"accuracy":93,"initiative":13,"health":108},"no stacking after 400 changes")
    check(STATS.calculate(s.equipment,{"damage":-3}).total.damage==25 and s.stats().total.damage==28,"temporary effects isolated")
    var restored := STATE.new()
    check(restored.unpack(s.pack()) and restored.stats()==s.stats(),"restore")
    s.unequip("main_hand")
    s.unequip("body")
    check(s.pack()==start,"exact round trip")
    s.give("road_knife")
    s.equip("road_knife")
    check(s.take("road_knife") and not s.take("road_knife") and s.count("road_knife")==1,"spare in stack")
    check(not s.take("road_knife",-1) and s.count("road_knife")==1,"negative spend")
    print("RESULT: %d equipment checks passed, %d failed" % [passed,failed])
    quit(int(failed>0))
