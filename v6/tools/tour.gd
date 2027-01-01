func shot(tag,n=26):
    print("SHOT ",tag," ",Engine.get_process_frames()," ",c.life.clock.display_time()," ",c.village.caption.text)
    if DisplayServer.get_name()!="headless":
        await RenderingServer.frame_post_draw
        root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0].path_join(tag+".png"))
    await frames(n)

func run():
    c=root.get_node("ChapterI")
    change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
    await scene_changed
    await frames(14)
    await button("Начать путь")
    await settle()
    player=c.travel.active_world.player
    await act("@woodcutter","greeted")
    await shot("evening")
    await act(">inn")
    await act("home_purse","home:purse")
    await act("@innkeeper_wife","deed:returned")
    if not c.state.living.facts.has("returned"):
        await frames(22)
        await act("@innkeeper_wife","deed:returned")
    if not c.state.living.facts.has("returned"):await fail("purse")
    if not c.save_game():await fail("save")
    if c.SAVE.read(false,"manual").is_empty():await fail("invalid save")
    await act("@innkeeper","inn_work")
    await act("take_dishes")
    await act("deliver_dishes")
    await act("@innkeeper","work_paid")
    await walk(null,Vector2(440,400))
    var clock=c.life.clock
    clock.set_speed(2)
    var photos=0
    for i in 900:
        if clock.absolute_minutes>=1175:break
        if c.village.caption.visible and c.village.ttl>5:
            if "\n" in c.village.caption.text and photos<2:
                photos+=1
                await shot("talk"+str(photos))
            elif "растопк" in c.village.caption.text:await shot("fuel")
            elif "крупы" in c.village.caption.text:await shot("argument")
        await process_frame
    await tap(KEY_J)
    await button("Жители")
    await shot("reputation",58)
    await tap(KEY_ESCAPE)
    await act("exit")
    await act("home_water","home:water")
    clock.set_speed(6)
    while clock.absolute_minutes<1325:await process_frame
    clock.set_speed(1)
    await shot("night",38)
    await walk(null,Vector2(1380,2100))
    clock.seek(1440+715)
    await frames(16)
    await shot("day",38)
    await act("home_seat","home:seat")
    clock.seek(1440+865)
    await frames(15)
    await walk(null,Vector2(1380,2100))
    await shot("rain",40)
    print("END ",Engine.get_process_frames()," ",c.state.living)
    root.get_node("AmbientDirector").request_shutdown()
