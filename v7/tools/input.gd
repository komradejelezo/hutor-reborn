extends SceneTree
## Exercise V7 via viewport clicks and keys with the exported PCK.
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
func settle(a):
    for i in 600:
        if not a.busy:return
        await process_frame
    check(false,"timeout")
func run():
    change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
    await scene_changed
    await wait_frames()
    await click_button(current_scene,"Тактика")
    var a=current_scene
    await settle(a)
    check(a.practice and a.battle.scenario=="wolves","menu practice")
    await key(KEY_X)
    check(a.mode=="swap" and a.picking.has("shield"),"keyboard swap")
    await click_button(a.pop,"Круглый щит")
    await settle(a)
    check(a.battle.worn.off_hand=="shield" and a.battle.units.hans.ap==5,"mouse equip")
    await key(KEY_I)
    await key(KEY_ESCAPE)
    check(not a.pop and a.battle.potions==1,"cancel item")
    await key(KEY_M)
    check(a.selection=="move" and not a.paths.is_empty(),"reachable")
    await key(KEY_1)
    await key(KEY_ENTER)
    await settle(a)
    check(a.battle.units.hans.ap==2,"keyboard target and attack")
    await click_button(a,"Ратники")
    await settle(a)
    check(a.battle.scenario=="men" and a.battle.units.hans.weapon=="bow","switch encounter")
    await click_button(a,"4  Прицел")
    check(a.selection=="aim","mouse action")
    for down in [true,false]:
        var e=InputEventMouseButton.new()
        e.position=a.center(a.battle.units.hunter.cell)
        e.button_index=MOUSE_BUTTON_LEFT
        e.pressed=down
        root.push_input(e,true)
        await wait_frames(2)
    await settle(a)
    check(a.battle.units.hans.ap==1,"mouse target")
    await click_button(a,"В меню")
    check(current_scene.scene_file_path.ends_with("MainMenu.tscn"),"return")
    print("INPUT ",n," checks ",failed," failed")
    root.get_node("AmbientDirector").request_shutdown()
