extends SceneTree
# Outside the shipping project. Fixed poses make before/after comparisons meaningful.
var c:Node
var out:String
func _initialize():call_deferred("run")
func wait_frames(n):
    for i in n:await process_frame
func shot(label:String,pos:Vector2,hour:float):
    c.life.clock.seek(hour*60)
    var p:CharacterBody2D=c.travel.active_world.player
    p.position=pos
    var cam:Camera2D=p.get_node("Camera2D")
    cam.reset_smoothing()
    cam.force_update_scroll()
    await wait_frames(6)
    await RenderingServer.frame_post_draw
    var im=root.get_texture().get_image()
    im.save_png(out.path_join(label+".png"))
    print(label," ",pos," ",cam.zoom," ",im.get_size()," ",c.life.states.size()," NPC")
func run():
    out=OS.get_cmdline_user_args()[0]
    DirAccess.make_dir_recursive_absolute(out)
    c=root.get_node("ChapterI")
    await c.start_new(false)
    c.life.clock.running=false
    await wait_frames(44)
    await shot("arrival",Vector2(1378,2460),17.33)
    var square=Vector2(1378,1330)
    await shot("day",square,12.25)
    var times=[]
    for i in 42:
        var t=Time.get_ticks_usec()
        await process_frame
        times.append((Time.get_ticks_usec()-t)/1000.)
    times.sort()
    print("WALL ms median ",times[21]," p95 ",times[39]," draw calls ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
    await shot("evening",square,18.65)
    await shot("night",square,23)
    await shot("inn",Vector2(1630,2352),19.1)
    await shot("north",Vector2(1030,804),10.5)
    await shot("gate",Vector2(1300,1889),15.3)
    await shot("cottage",Vector2(1672,1696),14.2)
    quit()
