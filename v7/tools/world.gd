extends SceneTree
const S=preload("res://scripts/chapter/chapter_save.gd")
const AI=preload("res://scripts/tactics/brain.gd")
var count=0
var failures=0
func check(ok,title):
    count+=1
    if not ok:failures+=1
    print("PASS " if ok else "FAIL ",title)
func _initialize():call_deferred("run")
func run():
    var c=root.get_node("ChapterI")
    var path=S.legacy_path(false,"manual",6)
    var checksum=FileAccess.get_sha256(path)
    var source=S._decode(path,6)
    check(not source.is_empty() and S.import_legacy(false,"manual",6)==OK,"V6 import")
    if not source:quit(1);return
    check(FileAccess.get_sha256(S.ROOT+"backups/normal/manual-"+checksum+".save")==checksum,"V6 backup")
    var copy=S.read(false,"v60_manual")
    for k in ["development","equipment","economy","living","flags","items","decisions","money","trust","health"]:
        check(source.chapter[k]==copy.chapter[k],"V6 "+k)
    check(await c.load_game(false,"v60_manual"),"loaded V6")
    await c.start_new(true)
    check(S.write(c,"manual")==OK and await c.load_game(true),"early roundtrip")
    var worker=c.life.states[&"woodcutter"].actor
    check(worker.has_meta("chapter_reserved") and worker.position.distance_to(Vector2(1410,2410))<2,"opening post restored")
    c.release("woodcutter")
    check(not worker.has_meta("chapter_reserved") and worker.is_physics_processing(),"release after greeting")
    await c.start_new(true,4)
    c._go(&"logging_camp")
    while c.travel.busy:await process_frame
    var s=c.state
    s.health=65
    var before=s.experience()
    var time=c.life.clock.absolute_minutes
    var world=current_scene
    c.start_encounter()
    var a=current_scene
    a.fast.button_pressed=true
    var b=a.battle
    b.rng.seed=42
    var inputs=0
    var peak=0
    var begin=Time.get_ticks_msec()
    for i in 5000:
        await process_frame
        peak=maxi(peak,int(Performance.get_monitor(Performance.MEMORY_STATIC)))
        if a.busy:continue
        if b.result:break
        if inputs==0:
            a.choose("swap")
            a.confirm(a.picking.find("road_knife"))
        elif inputs==1:
            a.choose("item")
            a.confirm(a.picking.find("tincture"))
        else:
            var p=AI.decide(b,true)
            a.execute(p)
        inputs+=1
    print("HEADLESS fixed60 ms ",Time.get_ticks_msec()-begin," actions ",b.actions," static peak ",peak)
    check(b.result=="victory","chapter victory")
    check(not c.life.clock.running and time==c.life.clock.absolute_minutes,"village time frozen")
    check(s.count("tincture")==2 and s.equipment.is_empty(),"isolated until return")
    a.leave()
    check(current_scene==world and c.life.clock.running and c.life.states.size()==9,"cached world and residents")
    check(s.health==b.units.hans.hp and s.equipment.main_hand=="road_knife" and s.count("tincture")==1,"combat writeback")
    check(s.count("hide")==1 and s.count("bone")==1 and s.count("axe")==1,"loot and clue")
    check(s.experience()==before+60 and s.living.facts.has("wolves_fight"),"XP and rumor")
    c.finish_encounter("victory",99,2)
    check(s.count("hide")==1 and s.experience()==before+60 and s.count("tincture")==1,"duplicate finish ignored")
    check(S.write(c,"manual")==OK and await c.load_game(true),"after battle reload")
    check(c.state.items==s.items and c.state.equipment==s.equipment and c.state.health==s.health and c.state.living.facts.has("wolves_fight"),"persisted outcome")
    check(FileAccess.get_sha256(path)==checksum,"V6 source intact")
    print("WORLD ",count," checks ",failures," failed")
    root.get_node("AmbientDirector").request_shutdown()
