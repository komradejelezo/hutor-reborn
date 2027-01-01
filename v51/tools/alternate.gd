# Appended by alternate.sh to the unchanged movement and dialogue driver of V4.1.
func wolves():
    await act("wolves","fight")
    var arena=current_scene
    var h=arena.battle.units.hans
    print("Encounter ",h.hp," damage=",h.damage," armor=",h.armor," potions=",arena.battle.potions)
    if h.damage!=30 or h.armor!=5:await fail("equipment missing in encounter")
    arena.fast.button_pressed=true
    for i in 6000:
        await process_frame
        if arena.busy:continue
        if arena.battle.result!="":break
        if arena.battle.actor().team!=0:continue
        if h.hp<=48 and arena.battle.potions>0:
            arena.actions.item.pressed.emit()
            arena.views.hans.pressed.emit()
        else:
            arena.actions.attack.pressed.emit()
            var choices=arena.battle.targets("attack")
            arena.views[choices[0]].pressed.emit()
    print("Outcome ",arena.battle.result," HP=",h.hp," potions=",arena.battle.potions," actions=",arena.battle.actions)
    if arena.battle.result!="victory":
        await fail("victory required")
        return
    await button("Вернуться в лес")
    await settle()
    if not c.state.has("wolves_clear"):await fail("camp blocked")

func run():
    c=root.get_node("ChapterI")
    change_scene_to_file(ProjectSettings.get_setting("application/run/main_scene"))
    await scene_changed
    await frames()
    await button("Начать путь")
    await settle()
    player=c.travel.active_world.player
    await act("@woodcutter","greeted")
    await act(">inn")
    await act("@innkeeper","pay")
    await act("sleep")
    await act("wait","wait_night")
    await act("exit")
    await act(">woodcutter")
    for id in ["woodcutter_son","woodcutter_wife","woodcutter"]:await act("@"+id,"w_"+id)
    await act("exit")
    await act(">herbalist")
    await act("@herbalist_brother","w_herbalist_brother")
    await act("exit")
    for clue in ["tools","axe_found","tracks"]:await act(clue)
    await act(">elder")
    await act("@elder","axe_elder")
    await act("exit")
    if c.state.count("axe")!=0:await fail("axe was not transferred")
    await act(">herbalist")
    await act("@herbalist","herbs_started")
    await act("exit")
    await act("thyme")
    await act("valerian")
    await act(">herbalist")
    await act("@herbalist","herbs_done")
    await act("exit")
    await act(">old_man")
    await act("@old_man","warning")
    await act("exit")
    await act("pine_symbol")
    await tap(KEY_C)
    await tap(KEY_ENTER)
    await tap(KEY_DOWN)
    await tap(KEY_DOWN)
    await tap(KEY_ENTER)
    await tap(KEY_ESCAPE)
    await act("north","go_camp")
    await wolves()
    for clue in ["handle","struggle","vanishing","cloth"]:await act(clue)
    await act("camp_exit","exit_location")
    await act("abandoned","approach_alone")
    await act("abandoned","go_house")
    for clue in ["family","house_symbol","floor_cache","cabinet"]:await act(clue)
    await act("house_exit","exit_location")
    await act("finale")
    print("END stage=",c.state.stage()," ending=",c.ui.is_open()," decisions=",c.state.decisions," steps=",interactions," pixels=",walked," test=",c.test_mode," gear=",c.state.equipment)
    if c.state.stage()!=6 or c.test_mode or not c.ui.is_open() or c.state.decisions!={"lodging":"pay","axe":"elder","wolves":"fight","approach":"alone"} or c.state.count("axe")!=0 or c.state.equipment.size()!=2:
        quit(1)
        return
    root.get_node("AmbientDirector").request_shutdown()
