extends SceneTree
## Exercise the shipped PCK with the clean V5.1 manual slot from source.gd.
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
    var source=c.SAVE.legacy_path(false,"manual",3)
    var hash=FileAccess.get_sha256(source)
    if not hash or c.SAVE.exists(false):
        push_error("Expected a disposable profile with only the V5.1 slots")
        quit(1)
        return
    await click_button(current_scene,"V5.1 · вручную")
    await ready_game()
    check(c.state.stage()==4 and not c.test_mode and c.state.count("axe")==1,"menu imports V5.1")
    check(c.state.experience()==280 and c.state.level()==4 and c.state.points()==6,"retroactive progression")
    check(c.state.stats().total.damage==30 and c.state.stats().total.armor==5 and c.state.count("hood")==0,"equipment imported, test set absent")
    await key(KEY_C)
    check(paused and c.ui.panel.tab==0,"C opens growth")
    await click_button(c.ui.panel,"+")
    check(c.ui.panel.unused()==5 and c.state.points()==6 and c.state.stats().total.damage==30,"mouse preview")
    await click_button(c.ui.panel,"Сбросить")
    check(c.ui.panel.draft.is_empty() and c.state.points()==6,"reset plan")
    await key(KEY_RIGHT)
    await click_button(c.ui.panel,"Навыки")
    await key(KEY_RIGHT)
    check(c.ui.panel.tab==1 and c.ui.panel.unused()==4,"shared draft")
    await click_button(c.ui.panel,"Применить")
    check(c.state.stats().total.damage==33 and c.state.points()==4,"apply both bonuses once")
    await key(KEY_RIGHT)
    check(c.ui.panel.draft.is_empty(),"cannot learn twice")
    await click_button(c.ui.panel,"Снаряжение")
    check(c.ui.panel.tab==2 and c.ui.panel.selected=="road_knife","gear tab")
    await click_button(c.ui.panel,"Снять")
    check(c.state.stats().total.damage==31 and c.state.count("road_knife")==1,"unequip keeps growth")
    await key(KEY_ESCAPE)
    check(not paused and not c.ui.is_open(),"resume")
    await key(KEY_F5)
    check(c.SAVE.exists(false),"native manual slot")
    await key(KEY_C)
    await key(KEY_RIGHT)
    await key(KEY_ENTER)
    await key(KEY_ESCAPE)
    check(c.state.points()==3,"different build before reload")
    await key(KEY_F9)
    await ready_game()
    check(c.state.equipment=={"body":"quilted_coat"} and c.state.count("axe")==1,"gear and clue restored")
    check(c.state.experience()==280 and c.state.points()==4 and c.state.stats().total.damage==31,"F9 restores progression")
    check(FileAccess.get_sha256(source)==hash,"V5.1 untouched")
    print("PACK ",n," checks ",failed," failed")
    root.get_node("AmbientDirector").request_shutdown()
