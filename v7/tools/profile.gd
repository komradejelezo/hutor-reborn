extends SceneTree
const NAV=preload("res://scripts/npc/navigation_service.gd")
var c
var navs=[]
func _initialize():call_deferred("run")
func snapshot():
    var x=[0,0,0,0,0,0]
    for n in root.find_children("*","Node",true,false):
        if n is NAV and not navs.has(n):navs.append(n)
    for n in navs:
        if not is_instance_valid(n):continue
        x[0]+=n.solve_count
        x[1]+=n.cache_hits
        x[2]+=n.dynamic_solves
        x[3]+=n.dynamic_probes
        x[4]=maxi(x[4],n.max_solves_in_tick)
    for row in c.life.states.values():x[5]+=row.actor.recovery_count
    return x
func measure(title,n):
    var initial=OS.get_static_memory_usage()
    var peak=initial
    var start=c.life.clock.absolute_minutes
    var before=snapshot()
    var then=Time.get_ticks_usec()
    var frames=[]
    for i in n:
        await process_frame
        var now=Time.get_ticks_usec()
        frames.append(now-then)
        then=now
        peak=maxi(peak,OS.get_static_memory_usage())
    frames.sort()
    var after=snapshot()
    print(title," frames ",n," minutes ",c.life.clock.absolute_minutes-start," navigation ",before," -> ",after," bytes ",initial," ",peak," p50/p95/max us ",[frames[int(n*.5)],frames[int(n*.95)],frames.back()])
func run():
    c=root.get_node("ChapterI")
    await c.start_new(true,4)
    c.life.clock.set_speed(8)
    await measure("village",1800)
    c._go(&"logging_camp")
    while c.travel.busy:await process_frame
    await measure("camp",300)
    c.start_encounter()
    var a=current_scene
    a.fast.button_pressed=true
    while a.busy:await process_frame
    await measure("hero_input",300)
    var h=a.battle.units.hans
    var then=Time.get_ticks_usec()
    for i in 500:
        a.hover(Vector2i(i%10,int(i/10)%6))
    print("500 hover previews us ",Time.get_ticks_usec()-then)
    a.choose("move")
    a.activate(Vector2i(0,h.cell.y))
    while a.busy:await process_frame
    a.choose("retreat")
    while a.busy:await process_frame
    print("outcome ",a.battle.result)
    if a.battle.result!="retreated":quit(1);return
    a.leave()
    await measure("resumed",300)
    print("population ",c.life.states.size())
    root.get_node("AmbientDirector").request_shutdown()
