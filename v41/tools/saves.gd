extends SceneTree
var total=0
var failures=0
const S=preload("res://scripts/chapter/chapter_save.gd")
func check(ok,msg):
    total+=1
    if not ok:failures+=1
    print("PASS " if ok else "FAIL ",msg)
func _initialize():call_deferred("run")
func run():
    var c=root.get_node("ChapterI")
    for slot in S.SLOTS:
        var src=S.legacy_path(false,slot)
        var sig=FileAccess.get_sha256(src)
        check(sig!="" and S.path(false,slot)!=src,"isolated "+slot)
        check(S.import_legacy(false,slot)==OK,"import "+slot)
        check(S.import_legacy(false,slot)==OK,"repeat "+slot)
        check(FileAccess.get_sha256(S.ROOT+"backups/normal/"+slot+"-"+sig+".save")==sig,"verified backup")
        if not S.exists(false,"import_"+slot):quit(1);return
        check(await c.load_game(false,"import_"+slot),"load migrated "+slot)
        check(c.save_game(slot),"save current")
        check(FileAccess.get_sha256(src)==sig,"untouched "+slot)
        check(await c.load_game(false,slot),"reload current")
        var live=c.travel.active_world
        var path=S.path(false,slot)
        var value=S.read(false,slot)
        if value.is_empty():quit(1);return
        for field in ["version","position","people","snapshot","inventory","clock"]:
            var bad=value.duplicate(true)
            match field:
                "version":bad.version=999
                "position":bad.position=Vector2.INF
                "people":bad.people.elder.index=999
                "snapshot":bad.people.elder.snapshot={"state":2}
                "inventory":bad.chapter.items.axe=-2
                "clock":bad.minute="broken"
            S._store(path,bad)
            check(not await c.load_game(false,slot) and c.travel.active_world==live,"reject "+field+" before session reset")
        S._store(path,value)
        check(FileAccess.get_sha256(src)==sig,"original still intact")
    check(S.import_legacy(false,"../manual")==ERR_INVALID_PARAMETER,"reject invalid slot")
    print("SAVE ",total," failed ",failures)
    root.get_node("AmbientDirector").request_shutdown()
