extends SceneTree
var a
var start=0
var frames=0
var out=""
func _initialize():call_deferred("play")
func pause(n):
    for i in n:
        frames+=1
        await process_frame
func snap(tag):
    if not out:return
    await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png(out.path_join(tag+".png"))
func play():
    if OS.get_cmdline_user_args():out=OS.get_cmdline_user_args()[0]
    start=Time.get_ticks_msec()
    change_scene_to_file("res://scenes/chapter/ForestEncounter.tscn")
    await scene_changed
    a=current_scene
    for kind in ["wolves","men","forest"]:
        if kind!="wolves":a.begin(kind)
        print("START ",kind," frame ",frames)
        var b=a.battle
        b.rng.seed=709
        var turn=0
        while not b.result and turn<65:
            await pause(1)
            if a.busy:continue
            a.hover(b.enemies(b.units.hans)[0].cell)
            if turn==0:
                await pause(9)
                await snap(kind)
                a.choose("move")
                await pause(13)
                await snap(kind+"-move")
                a.choose("attack")
            if turn==1:
                a.choose("swap")
                await pause(9)
                await snap(kind+"-gear")
                a.close_list()
            var plan=preload("res://scripts/tactics/brain.gd").decide(b,true)
            var target=b.enemies(b.units.hans)[0].id
            var weapon={"wolves":"club","men":"road_knife","forest":"hatchet"}[kind]
            if turn>=1 and weapon in b.swap_choices() and b.units.hans.ap>=3 and (kind!="men" or b.round>1):plan=b.preview("swap",weapon)
            elif kind=="forest" and b.preview("item","torch").ok:plan=b.preview("item","torch")
            elif plan.key in ["brace","pursue"] and b.preview("guard").ok and not plan.path:plan=b.preview("guard")
            elif turn%2 and b.preview("quick",target).ok:plan=b.preview("quick",target)
            elif turn==0 and b.preview("aim",target).ok:plan=b.preview("aim",target)
            elif b.preview("rend",target).ok:plan=b.preview("rend",target)
            print(kind," ",frames," ",plan.key," ",plan.target)
            if plan.key in ["swap","item"]:
                a.choose(plan.key)
                var i=a.picking.find(plan.target)
                a.highlight(i)
                await pause(19)
                a.confirm(i)
            elif plan.key in ["pursue","brace"] or plan.key in b.cfg.strikes:
                a.choose("attack" if plan.key in ["pursue","brace"] else plan.key)
                a.hover(b.units[plan.target].cell)
                await pause(19)
                if turn==3:await snap(kind+"-strike")
                a.views[plan.target].pressed.emit()
            else:
                await pause(11)
                a.choose(plan.key)
            turn+=1
        while a.busy:await pause(1)
        await pause(20)
        print("END ",kind," ",frames," ",b.result," ",b.actions)
    print("END FILM ",frames," elapsed ms ",Time.get_ticks_msec()-start," static bytes ",Performance.get_monitor(Performance.MEMORY_STATIC))
    root.get_node("AmbientDirector").request_shutdown()
