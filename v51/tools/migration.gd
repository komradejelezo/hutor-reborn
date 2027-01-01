extends SceneTree
var checks:=0
var failures:=0
func _initialize():call_deferred("run")
func check(ok:bool,label:String):
    checks+=1
    if not ok:failures+=1
    print("PASS " if ok else "FAIL ",label)
func run():
    var c=root.get_node("ChapterI")
    var S=c.SAVE
    var signatures={}
    for slot in S.SLOTS:
        var src=S.legacy_path(false,slot,2)
        var sha=FileAccess.get_sha256(src)
        signatures[src]=sha
        check(sha!="" and S.path(false,slot)!=src,"separate "+slot)
        var native=FileAccess.get_sha256(S.path(false,slot)) if S.exists(false,slot) else ""
        check(S.import_legacy(false,slot,2)==OK,"import "+slot)
        check(S.import_legacy(false,slot,2)==OK,"repeat "+slot)
        check(FileAccess.get_sha256(S.ROOT+"backups/normal/"+slot+"-"+sha+".save")==sha,"backup "+slot)
        check(not S.exists(false,slot) if native=="" else FileAccess.get_sha256(S.path(false,slot))==native,"non destructive")
        if not await c.load_game(false,"v41_"+slot):
            push_error("failed to load migration")
            quit(1)
            return
        var s=c.state
        check(s.equipment.is_empty() and s.stats().total==s.STATS.base(),"empty loadout")
        for id in s.CATALOG.GEAR:check(s.count(id)==1,"single "+id)
        var rich=slot=="manual"
        check(s.stage()==(4 if rich else 0) and s.count("axe")==int(rich) and s.count("tincture")==2*int(rich) and s.count("root")==int(rich),"original progress")
        check(s.equip("road_knife") and s.equip("quilted_coat"),"wear both")
        var expected=s.pack()
        check(c.save_game(slot),"save")
        var path=S.path(false,slot)
        var value=S.read(false,slot)
        check(S.import_legacy(false,slot,2)==OK and S.read(false,slot)==value,"native unchanged by reimport")
        s.equip("awl")
        check(await c.load_game(false,slot) and c.state.pack()==expected and c.state.stats().total.damage==30 and c.state.stats().total.armor==5,"load equipped")
        var live=c.travel.active_world
        for fault in ["absent","bad_slot","missing","unknown","axe","twice","version","wrong_type"]:
            var bad=value.duplicate(true)
            match fault:
                "absent":bad.chapter.erase("equipment")
                "bad_slot":bad.chapter.equipment.head="awl"
                "missing":bad.chapter.items.erase("road_knife")
                "unknown":bad.chapter.equipment.body="unknown"
                "axe":bad.chapter.equipment.main_hand="axe"
                "twice":bad.chapter.equipment.main_hand="quilted_coat"
                "version":bad.version=4
                "wrong_type":bad.chapter.equipment.body=99
            check(S._store(path,bad)==OK and not await c.load_game(false,slot) and c.travel.active_world==live and c.state.pack()==expected,"reject "+fault)
        check(S._store(path,value)==OK,"restore fixture")
    for path in signatures:
        check(FileAccess.get_sha256(path)==signatures[path],"source untouched")
    print("MIGRATION ",checks," checks ",failures," failed")
    root.get_node("AmbientDirector").request_shutdown()
