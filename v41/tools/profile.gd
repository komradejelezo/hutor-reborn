extends SceneTree
## Linux /proc, USER_HZ=100. Timing is elapsed time, not simulated time.
var c
var ambient
var results=[]
var hero
var v4
func _initialize():call_deferred("run")
func frames(n):
    for i in n:await process_frame
func cpu():
    var f=FileAccess.open("/proc/self/stat",FileAccess.READ)
    var info=f.get_line().split(")")
    var fields=info[info.size()-1].strip_edges().split(" ")
    return (int(fields[11])+int(fields[12]))*10000
func rss():
    var f=FileAccess.open("/proc/self/status",FileAccess.READ)
    for i in 120:
        var line=f.get_line()
        if line.begins_with("VmRSS:"):return int(line)/1024.0
    return -1
func memory():
    return [rss(),OS.get_static_memory_usage()/1048576.0,Performance.get_monitor(Performance.OBJECT_RESOURCE_COUNT),Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)]
func travel(exiting):
    var before=Time.get_ticks_usec()
    c._go(&"inn",exiting)
    while c.travel.busy:await process_frame
    return (Time.get_ticks_usec()-before)/1000.0
func sample(label,hour,tier):
    if not v4:ambient.quality=tier
    c.life.clock.seek(hour*60)
    hero.position=Vector2(1287,1410)
    hero.get_node("Camera2D").reset_smoothing()
    await frames(10)
    var calls=[]
    var times=[]
    var physics=[]
    var start=Time.get_ticks_usec()
    var before=cpu()
    var prev=start
    for i in 48:
        if i%24==0:Input.action_press("move_up")
        if i%24==12:
            Input.action_release("move_up")
            Input.action_press("move_down")
        await process_frame
        if i%24==23:Input.action_release("move_down")
        var now=Time.get_ticks_usec()
        times.append((now-prev)/1000.0)
        prev=now
        calls.append(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
        physics.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000)
    var pct=(cpu()-before)*100.0/(prev-start)
    times.sort();calls.sort();physics.sort()
    var active=0
    for r in c.life.states.values():
        if r.actor.is_inside_tree():active+=1
    var result={"case":label,"median":times[24],"p95":times[45],"longest":times[-1],"cpu":pct,"calls":calls[24],"memory":memory(),"active":active,"physics":physics[24],"frames":times}
    results.append(result)
    print("TIMING ",label," ",times[24]," ",times[45]," ",memory())
func run():
    c=root.get_node("ChapterI")
    ambient=root.get_node("AmbientDirector")
    v4="--v4" in OS.get_cmdline_user_args()
    await c.start_new(true)
    hero=c.travel.active_world.player
    var w=c.travel.active_world
    c.life.clock.running=false
    await sample("dry_high",12.25,2)
    await sample("rain_high",15,2)
    if not v4:
        await sample("rain_medium",15,1)
        await sample("rain_low",15,0)
        await sample("night",23,2)
        var lights=w.find_children("*","PointLight2D",true,false)
        for light in lights:light.hide()
        await sample("night_lights_hidden",23,2)
        for light in lights:light.show()
        w.atmosphere.set_effects_enabled(false)
        await sample("rain_F3_off",15,2)
        w.atmosphere.set_effects_enabled(true)
        for i in 4:
            var enter=await travel(false)
            await frames(4)
            var exit=await travel(true)
            await frames(4)
            results.append({"cycle":i+1,"enter":enter,"exit":exit,"memory":memory()})
    print("PROFILE ",JSON.stringify(results))
    if v4:quit()
    else:ambient.request_shutdown()
