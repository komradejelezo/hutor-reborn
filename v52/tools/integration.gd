extends SceneTree
var passed=0
var failed=0
var c
func check(ok,label):
    if ok:passed+=1
    else:failed+=1
    print("PASS: " if ok else "FAIL: ",label)
func _initialize():call_deferred("run")
func travel(id):
    c._go(id)
    while c.travel.busy:await process_frame
func run():
    c=root.get_node("ChapterI")
    var S=c.SAVE
    await c.start_new()
    check(c.state.items=={} and c.state.equipment=={} and c.state.points()==0,"no starter gear")
    check(c.save_game(),"normal manual")
    var native=S.read(false,"manual")
    for ver in [1,2,3]:
        for slot in S.SLOTS:
            var key=str(ver)+" "+slot
            var source=S.legacy_path(false,slot,ver)
            var before=FileAccess.get_sha256(source)
            check(before!="" and S.import_legacy(false,slot,ver)==OK,"import "+key)
            var path=S.PREFIX[ver]+slot
            var first=S.read(false,path)
            check(S.import_legacy(false,slot,ver)==OK and first==S.read(false,path),"repeat "+key)
            check(FileAccess.get_sha256(source)==before and FileAccess.get_sha256(S.ROOT+"backups/normal/"+slot+"-"+before+".save")==before,"SHA "+key)
            check(await c.load_game(false,path),"load "+key)
            var s=c.state
            var rich=ver>=2 and slot=="manual"
            check(s.count("axe")==int(rich) and s.count("tincture")==2*int(rich),"old items "+key)
            check(s.experience()==(280 if rich else 0) and s.points()==(6 if rich else 0),"credit once "+key)
            check(s.equipment==({"main_hand":"road_knife","body":"quilted_coat"} if ver==3 and rich else {}),"preserve slots "+key)
            check(s.items.size()==(4 if ver==3 else 0)+(3 if rich else 0) and s.count("hood")==0,"no freebies "+key)
    check(native==S.read(false,"manual"),"native unchanged")
    check(c.state.take("road_knife") and c.save_game() and await c.load_game(false) and c.state.count("road_knife")==0,"removed gear stays gone")
    await c.start_new(true,4)
    var t=c.state
    for id in ["road_knife","lantern","hood","quilted_coat","leggings","boots","charm"]:
        check(t.equip(id) and t.count(id)==1 and not t.take(id),"reserved "+id)
    check(t.equipment.size()==7 and t.stats().total=={"damage":31,"armor":6,"health":108,"accuracy":92,"initiative":13},"combined gear")
    check(t.invest({"hearth":1,"lore":1,"edge":1,"will":1,"endurance":1,"agility":1}),"hybrid")
    var expected=t.pack()
    check(c.save_game() and await c.load_game(true) and c.state.pack()==expected,"seven slots on disk")
    t=c.state
    var file=S.path(true,"manual")
    var value=S.read(true,"manual")
    for fault in ["unknown","overspend","negative","duplicate","missing","type","wrong-slot","quest","health","absent"]:
        var bad=value.duplicate(true)
        match fault:
            "unknown":bad.chapter.development.wrong=1
            "overspend":bad.chapter.development.agility=2
            "negative":bad.chapter.development.will=-1
            "duplicate":bad.chapter.development.edge=2
            "missing":bad.chapter.erase("development")
            "type":bad.chapter.development.edge="1"
            "wrong-slot":bad.chapter.equipment.head="boots"
            "quest":bad.chapter.equipment.main_hand="axe"
            "health":bad.chapter.health=114
            "absent":bad.chapter.items.erase("hood")
        check(S._store(file,bad)==OK and not await c.load_game(true) and c.state==t and c.state.pack()==expected,"reject "+fault)
    S._store(file,value)
    t.health=50
    await travel(&"inn")
    c.apply("wait_night")
    check(t.health==58,"warmth at inn")
    c._go(&"inn",true)
    while c.travel.busy:await process_frame
    await travel(&"logging_camp")
    c.start_encounter()
    var arena=current_scene
    var h=arena.battle.units.hans
    check(h.damage==33 and h.armor==7 and h.max_hp==113 and h.hp==58 and h.initiative==14 and h.accuracy==92,"live growth and equipment")
    check(arena.catalog.data.potion_heal==36,"healing in battle")
    arena._cancel()
    c.finish_encounter("retreated",58,2)
    check(t.experience()==280 and not t.has("wolves_clear"),"no retreat farming")
    print("RESULT: %d integration checks passed, %d failed"%[passed,failed])
    root.get_node("AmbientDirector").request_shutdown()
