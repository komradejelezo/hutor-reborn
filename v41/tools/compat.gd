extends SceneTree
# Run only in a disposable user data directory, against both the original and V4.
var c:Node
var checks:=0
var failures:=0
func _initialize():call_deferred("run")
func check(ok,label):
    if ok:checks+=1
    else:
        failures+=1
        push_error(str(label))
func ticks(n):
    for i in n:await physics_frame
func run():
    c=root.get_node("ChapterI")
    var legacy=OS.get_cmdline_user_args().has("--save-source")
    if legacy:
        await c.start_new(true,4)
        c.life.clock.running=false
        c.life.clock.seek(15*60)
        c.travel.active_world.player.position=Vector2(1287,1410)
        c.travel.active_world.player.facing="left"
        await ticks(4)
        check(c.save_game(),"save")
        print("BASE SAVE ",c.state.stage()," ",c.travel.active_world.player.position)
        quit(failures)
        return
    if OS.get_cmdline_user_args().has("--read-source"):
        check(c.SAVE.import_legacy(true,"manual")==OK,"backup and migrate v1")
        check(await c.load_game(true,"import_manual"),"read Reborn save")
        check(c.state.stage()==4 and c.state.count("tincture")==2 and c.state.count("axe")==1,"progress")
        check(absf(c.life.clock.absolute_minutes-900)<1,"clock")
        check(c.travel.active_world.player.position==Vector2(1287,1410) and c.travel.active_world.player.facing=="left","location")
    else:
        await c.start_new(true,4)
    c.life.clock.running=false
    c.life.clock.seek(900)
    await ticks(6)
    var w=c.travel.active_world
    var p=w.player
    var art=p.sprite
    var cam=p.get_node("Camera2D")
    var wx=w.get_node("Atmosphere/Screen/Autumn")
    check(c.life.states.size()==9,"roster")
    check(is_instance_valid(wx) and wx.wet>.95,"rain")
    check(cam.zoom==Vector2.ONE and cam.position==Vector2(0,-80),"camera")
    check(p.speed==94 and p.collision_mask==1 and p.collision_layer==2,"kinematics")
    var feet=p.get_node("CollisionShape2D")
    check(feet.position==Vector2(0,-3) and feet.shape.radius==6 and feet.shape.height==12,"capsule")
    check(art.offset==Vector2(-64,-86) and art.texture_filter==1,"pivot")
    for k in ["Ground","Ground Details","Extension Ground","New Paths"]:
        var tiles=w.get_node(k).tile_set
        check(tiles.get_source(tiles.get_source_id(0)).texture.resource_path.begins_with("res://assets/roots/"),k)
    check(w.get_node("Actors/Structures/CommonHouse/Art").texture.resource_path=="res://assets/roots/common_house.png","house")
    for dir in ["right","left","up","down"]:
        p.position=Vector2(1287,1410)
        var origin:Vector2=p.position
        Input.action_press("move_"+dir)
        await ticks(12)
        check(art.animation==StringName("walk_"+dir) and not art.flip_h and art.scale==Vector2.ONE,dir)
        check(p.position.distance_to(origin)>13 and p.position.distance_to(origin)<21,"94 px/s")
        Input.action_release("move_"+dir)
        await ticks(4)
        check(art.animation==StringName("idle_"+dir),"idle")
        for clip in ["idle_","walk_"]:
            check(art.sprite_frames.get_frame_count(clip+dir)==8,"8 phases")
    w.atmosphere.set_effects_enabled(false)
    await ticks(3)
    check(not wx.visible and wx.wet==0,"effects off")
    w.atmosphere.set_effects_enabled(true)
    for h in [735,1119,1380]:
        c.life.clock.seek(h)
        await ticks(3)
        print("COLOUR ",h," ",wx.sky.color)
    check(wx.night>.99 and wx.visible,"night")
    var id=p.get_instance_id()
    for room in [&"woodcutter",&"inn",&"elder",&"old_man",&"herbalist",&"storehouse",&"logging_camp",&"abandoned"]:
        for exiting in [false,true]:
            c._go(room,exiting)
            for i in 500:
                await process_frame
                if not c.travel.busy:break
            check(c.travel.active_id==(&"" if exiting else room),room)
            check(c.travel.active_world.player.get_instance_id()==id and art.offset==Vector2(-64,-86),"identity")
            check(cam.zoom.is_equal_approx(Vector2.ONE if exiting or room==&"logging_camp" else Vector2(1.3,1.3)),str(cam.zoom))
    print("COMPAT ",checks," passed ",failures," failed")
    quit(1 if failures else 0)
