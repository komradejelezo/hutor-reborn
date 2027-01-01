extends SceneTree
## Capture the real chapter UI and encounter. The initial fixture is chapter task five.
var c
var out
var quick=false
func _initialize():call_deferred("run")
func frames(count):
    for n in count:await process_frame
func hold(n):
    await frames(2 if quick else n)
func tap(key):
    for down in [true,false]:
        var e=InputEventKey.new()
        e.keycode=key
        e.physical_keycode=key
        e.pressed=down
        Input.parse_input_event(e)
        Input.flush_buffered_events()
        await frames(2)
func photo(tag):
    print("SHOT ",tag," ",c.state.equipment," ",c.state.stats().total)
    if DisplayServer.get_name()=="headless":return
    await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png(out.path_join(tag+".png"))
func click(title):
    for b in c.ui.panel.find_children("*","Button",true,false):
        if b.text.begins_with(title) and b.is_visible_in_tree():
            b.pressed.emit()
            await frames(3)
            return
    push_error("missing control "+title)
    quit(1)
func run():
    out=OS.get_cmdline_user_args()[0]
    quick="quick" in OS.get_cmdline_user_args()
    c=root.get_node("ChapterI")
    await c.start_new(true,4)
    await frames(5)
    await tap(KEY_I)
    await photo("bag")
    await hold(14)
    await click("Дорожный нож")
    await photo("character")
    await hold(20)
    await click("Надеть")
    await hold(14)
    await tap(KEY_DOWN)
    await photo("compare")
    await hold(20)
    await tap(KEY_ENTER)
    await hold(12)
    await tap(KEY_UP)
    await click("Заменить")
    await tap(KEY_DOWN)
    await tap(KEY_DOWN)
    await photo("armor")
    await hold(16)
    await tap(KEY_ENTER)
    await photo("equipped")
    await hold(14)
    await click("Снять")
    await hold(9)
    await tap(KEY_ENTER)
    await hold(9)
    await tap(KEY_ESCAPE)
    if paused or c.state.equipment!={"main_hand":"road_knife","body":"quilted_coat"}:
        push_error("equipment or pause")
        quit(1)
        return
    if quick:
        root.get_node("AmbientDirector").request_shutdown()
        return
    await frames(4)
    c._go(&"logging_camp")
    while c.travel.busy:await process_frame
    await frames(8)
    c.start_encounter()
    var arena=current_scene
    var h=arena.battle.units.hans
    print("BATTLE ",h.damage," ",h.armor," ",h.accuracy," ",h.initiative)
    if h.damage!=30 or h.armor!=5 or h.accuracy!=90 or h.initiative!=12:
        quit(1)
        return
    await frames(9)
    await photo("battle")
    var attacks=0
    for i in 150:
        await process_frame
        if not arena.busy and arena.battle.result=="" and arena.battle.actor().team==0:
            arena._target(arena.battle.targets("attack")[0])
            attacks+=1
        if attacks>=2:break
    await frames(12)
    print("ATTACKS ",attacks)
    if attacks==0:quit(1);return
    arena._cancel()
    c.finish_encounter("retreated",h.hp,arena.battle.potions)
    root.get_node("AmbientDirector").request_shutdown()
