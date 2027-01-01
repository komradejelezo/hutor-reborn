extends SceneTree
var c
var count=0
var errors=0
func _initialize():call_deferred("run")
func frames(n):
    for i in n:await process_frame
func verify(ok,what):
    count+=1
    if not ok:errors+=1;push_error(what)
    print("AUDIO ",what," ",ok)
func go(id,out):
    c._go(id,out)
    while c.travel.busy:await process_frame
    await frames(3)
func run():
    c=root.get_node("ChapterI")
    await c.start_new(true,4)
    for id in [&"logging_camp",&"abandoned",&"logging_camp",&"abandoned"]:
        await go(id,false)
        var tone=c.travel.active_world.get_node("RoomTone")
        verify(tone.playing,"active "+id)
        if id==&"logging_camp":
            c.start_encounter()
            await frames(5)
            verify(not tone.playing,"off during battle")
            current_scene._cancel()
            c.finish_encounter("retreated",c.state.health,c.state.count("tincture"))
            await frames(4)
            verify(tone.playing,"restarted on return")
        await go(id,true)
        verify(not tone.playing,"silent in cache "+id)
    print("AUDIO checks ",count," failed ",errors)
    root.get_node("AmbientDirector").request_shutdown()
