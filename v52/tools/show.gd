extends SceneTree
## Real input and turn commands, with the chapter's fifth-task fixture and camp transition.
var c
var out
var quick=false
func _initialize():call_deferred("run")
func frames(n):
    for i in n:await process_frame
func hold(n):
    await frames(1 if quick else n)
func tap(code):
    for down in [true,false]:
        var e=InputEventKey.new()
        e.keycode=code
        e.physical_keycode=code
        e.pressed=down
        Input.parse_input_event(e)
        Input.flush_buffered_events()
        await process_frame
func shot(tag):
    print("SHOT ",tag," frame=",Engine.get_process_frames()," XP=",c.state.experience()," points=",c.state.points()," stats=",c.state.stats().total)
    if DisplayServer.get_name()=="headless":return
    await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png(out.path_join(tag+".png"))
func run():
    var args=OS.get_cmdline_user_args()
    out=args[0]
    quick="quick" in args
    c=root.get_node("ChapterI")
    await c.start_new(true,4)
    await frames(3)
    await tap(KEY_C)
    await shot("character")
    await hold(21)
    await tap(KEY_RIGHT)
    await hold(8)
    await tap(KEY_DOWN)
    await tap(KEY_DOWN)
    await tap(KEY_RIGHT)
    await shot("preview")
    await hold(21)
    await tap(KEY_TAB)
    await tap(KEY_RIGHT)
    await hold(12)
    await tap(KEY_DOWN)
    await tap(KEY_RIGHT)
    await hold(9)
    for i in 4:await tap(KEY_DOWN)
    await tap(KEY_RIGHT)
    await hold(12)
    for i in 3:await tap(KEY_DOWN)
    await tap(KEY_RIGHT)
    await shot("skills")
    await hold(25)
    await tap(KEY_ENTER)
    await shot("learned")
    await hold(13)
    await tap(KEY_TAB)
    await shot("slots")
    await hold(10)
    for i in 9:
        if i>0:await tap(KEY_DOWN)
        if i in [1,3]:continue
        await tap(KEY_ENTER)
        await hold(7)
    await shot("equipped")
    await hold(16)
    if c.state.equipment.size()!=7 or c.state.points()!=0 or c.state.max_health!=116:
        push_error("unexpected build")
        quit(1)
        return
    await tap(KEY_ESCAPE)
    if quick:
        root.get_node("AmbientDirector").request_shutdown()
        return
    c._go(&"logging_camp")
    while c.travel.busy:await process_frame
    await frames(6)
    var hero=c.travel.active_world.player
    var marker=c.travel.active_world.get_node("ChapterWorld").markers["wolves"]
    Input.action_press("move_up")
    for i in 34:
        if hero.sensor.target==marker:break
        await process_frame
    Input.action_release("move_up")
    await frames(3)
    print("FOCUS ",hero.position," ",hero.sensor.target==marker)
    if hero.sensor.target!=marker:quit(1);return
    await tap(KEY_E)
    await frames(13)
    for i in 8:
        if not c.dialogue.is_active():break
        await tap(KEY_ENTER)
        await frames(3)
    await frames(5)
    var arena=current_scene
    if not arena.get("battle"):quit(1);return
    arena.fast.button_pressed=true
    var h=arena.battle.units.hans
    print("BATTLE ",h.damage," ",h.armor," ",h.max_hp)
    await shot("battle")
    var turns=0
    for i in 350:
        await process_frame
        if Engine.get_process_frames()>609:break
        if arena.busy:continue
        if arena.battle.result!="":break
        if arena.battle.actor().team==0:
            if h.hp<=45 and arena.battle.potions>0:
                arena.actions.item.pressed.emit()
                arena.views.hans.pressed.emit()
            else:
                arena.actions.attack.pressed.emit()
                arena.views[arena.battle.targets("attack")[0]].pressed.emit()
            turns+=1
    print("FIGHT ",arena.battle.result," turns=",turns," frame=",Engine.get_process_frames())
    if turns<1:quit(1);return
    if not arena.busy and arena.battle.result!="":
        await frames(9)
        for b in arena.find_children("*","Button",true,false):
            if b.text=="Вернуться в лес":
                b.pressed.emit()
                break
        await frames(7)
        await tap(KEY_C)
        await shot("after")
        await frames(27)
        await tap(KEY_ESCAPE)
    else:
        arena._cancel()
        c.finish_encounter("retreated",h.hp,arena.battle.potions)
    root.get_node("AmbientDirector").request_shutdown()
