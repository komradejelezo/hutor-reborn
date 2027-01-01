extends SceneTree
## Exercise the shipped PCK with the clean V4.1 manual slot from source.gd.
var c
var n=0
var failed=0
func _initialize():call_deferred("run")
func check(ok,label):
    n+=1
    print("PASS " if ok else "FAIL ",label)
    if not ok:failed+=1
func wait_frames(k=4):
    for i in k:await process_frame
func key(code):
    for down in [true,false]:
        var e=InputEventKey.new()
        e.keycode=code
        e.pressed=down
        Input.parse_input_event(e)
        Input.flush_buffered_events()
        await wait_frames(2)
func click_button(node,title):
    for b in node.find_children("*","Button",true,false):
        if not b.is_visible_in_tree() or not b.text.begins_with(title):continue
        var at=b.get_global_rect().get_center()
        var move=InputEventMouseMotion.new()
        move.position=at
        root.push_input(move,true)
        for down in [true,false]:
            var e=InputEventMouseButton.new()
            e.position=at
            e.global_position=at
            e.button_index=MOUSE_BUTTON_LEFT
            e.pressed=down
            root.push_input(e,true)
            await wait_frames(2)
        return
    push_error("Button not found "+title)
    quit(1)
func ready_game():
    for i in 500:
        if c.active and not c.busy and not c.travel.busy:return
        await process_frame
    push_error("Chapter did not load")
    quit(1)
func run():
    c=root.get_node("ChapterI")
    change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
    await scene_changed
    await wait_frames()
    var source=c.SAVE.legacy_path(false,"manual",2)
    var hash=FileAccess.get_sha256(source)
    if not hash or c.SAVE.exists(false):
        push_error("Expected a disposable profile with only the V4.1 slots")
        quit(1)
        return
    await click_button(current_scene,"V4.1 · вручную")
    await ready_game()
    check(c.state.stage()==4 and not c.test_mode and c.state.count("axe")==1,"menu imports V4.1")
    await key(KEY_C)
    check(paused and c.ui.panel.selected=="road_knife","C opens paused character")
    await click_button(c.ui.panel,"Надеть")
    check(c.state.stats().total.damage==30,"mouse equip")
    await key(KEY_I)
    check(paused and c.ui.is_open(),"I opens bag")
    await click_button(c.ui.panel,"Стёганая куртка")
    check(c.ui.panel.selected=="quilted_coat","bag passes selected ID")
    await key(KEY_ENTER)
    check(c.state.stats().total.armor==5,"keyboard equip")
    await key(KEY_DOWN)
    await click_button(c.ui.panel,"Заменить")
    check(c.state.stats().total.armor==4 and c.state.stats().total.initiative==13,"replace from comparison")
    await key(KEY_ESCAPE)
    check(not paused and not c.ui.is_open(),"Esc restores game")
    await key(KEY_F5)
    check(c.SAVE.exists(false),"new manual slot")
    await key(KEY_C)
    await key(KEY_ENTER)
    check(c.state.stats().total.damage==28,"unequip")
    await key(KEY_ESCAPE)
    await key(KEY_F9)
    await ready_game()
    check(c.state.equipment=={"main_hand":"road_knife","body":"traveller_cloak"} and c.state.count("axe")==1,"F9 restores both slots and clue")
    check(FileAccess.get_sha256(source)==hash,"V4.1 untouched")
    print("PACK ",n," checks ",failed," failed")
    root.get_node("AmbientDirector").request_shutdown()
