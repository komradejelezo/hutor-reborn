extends SceneTree
# Uncapped frame *wall* times on the same route. Ignore texture load & warmup.
func _initialize():call_deferred("run")
func run():
    var c=root.get_node("ChapterI")
    await c.start_new(true)
    c.life.clock.seek(735)
    c.life.clock.running=false
    if "--no-fx" in OS.get_cmdline_user_args():c.travel.active_world.atmosphere.set_effects_enabled(false)
    var hero=c.travel.active_world.player
    hero.position=Vector2(1287,1410)
    hero.get_node("Camera2D").reset_smoothing()
    for i in 16:await process_frame
    var times=[]
    var calls=[]
    var t=Time.get_ticks_usec()
    for i in 72:
        if i%24==0:Input.action_press("move_up")
        if i%24==12:
            Input.action_release("move_up")
            Input.action_press("move_down")
        await process_frame
        if i%24==23:Input.action_release("move_down")
        var u=Time.get_ticks_usec()
        times.append((u-t)/1000.)
        calls.append(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
        t=u
    times.sort()
    calls.sort()
    print("BENCHMARK samples=",times.size()," median=",times[36]," p95=",times[68]," calls=",calls[36]," final=",hero.position)
    quit()
