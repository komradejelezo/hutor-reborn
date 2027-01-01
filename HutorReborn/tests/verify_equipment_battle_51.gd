extends SceneTree
## Compare the catalog actually installed by ChapterEncounter, with identical rolls.
const BATTLE = preload("res://scripts/combat/combat_battle.gd")
const CATALOG = preload("res://scripts/combat/combat_catalog.gd")
var passed:=0
var failed:=0
var chapter:Node
func check(ok:bool,label:String):
    if ok:passed+=1
    else:failed+=1
    print("PASS: " if ok else "FAIL: ",label)
func _initialize():call_deferred("run")
func sample(tag:String) -> Dictionary:
    var s:RefCounted=chapter.state
    var before:Dictionary=s.pack()
    chapter.start_encounter()
    var arena:Control=current_scene
    var h:RefCounted=arena.battle.units.hans
    var numbers:Dictionary=s.stats().total
    check(h.damage==numbers.damage and h.armor==numbers.armor and h.initiative==numbers.initiative and h.accuracy==numbers.accuracy and h.hp==s.health,tag+" live unit")
    check(arena.battle.potions==2 and chapter.busy and not chapter.life.clock.running,tag+" chapter is locked")
    # Use the encounter's own definitions, without changing its RNG or skipping any story decisions.
    var b:=BATTLE.new(arena.catalog,"ambush",51)
    var result:={"dealt":0,"taken":0,"accuracy":h.accuracy,"initiative":h.initiative}
    for i in 3:
        b.advance()
        var from_hans:bool=b.active=="hans"
        var evt:Dictionary=b.act("attack","wolf_a" if from_hans else "hans").events[0]
        result["dealt" if from_hans else "taken"]+=evt.damage
    print("METRICS: ",tag," ",result)
    arena._cancel()
    chapter.finish_encounter("retreated",s.health,b.potions)
    check(s.pack()==before,tag+" return without inventory changes")
    return result
func run():
    chapter=root.get_node("ChapterI")
    await chapter.start_new(true,4)
    chapter._go(&"logging_camp")
    while chapter.travel.busy:await process_frame
    var s:RefCounted=chapter.state
    var base:=sample("base")
    s.equip("road_knife")
    s.equip("quilted_coat")
    var heavy:=sample("knife+coat")
    check(heavy.dealt>base.dealt,"knife deals more damage")
    check(heavy.taken<base.taken,"jacket reduces damage")
    s.equip("awl")
    s.equip("traveller_cloak")
    var light:=sample("awl+cloak")
    check(light.initiative==13 and light.accuracy==93,"replacement affects both new stats")
    check(light.taken==base.taken and light.dealt==base.dealt,"old bonuses absent")
    s.unequip("body")
    s.unequip("main_hand")
    check(sample("empty")==base,"return to same rolls and stats")
    var clean:=CATALOG.new()
    check(clean.data.units.hans.damage==28 and clean.data.units.hans.armor==4,"standalone arena unaffected")
    print("RESULT: %d battle equipment checks passed, %d failed" % [passed,failed])
    root.get_node("AmbientDirector").request_shutdown()
