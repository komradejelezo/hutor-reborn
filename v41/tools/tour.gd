extends SceneTree
## External capture driver. The project does not contain a showcase mode.
## Cuts use time seeks and position fixtures. Movement is via the real InputMap.
const FPS=12
var c:Node
var out=""
var recording=false
var work={}
var frame=0
func _initialize():call_deferred("run")
func stamp(s):
    print("TAKE ",snapped(Engine.get_process_frames()/float(FPS),.01)," ",s)
func photo(s):
    stamp(s)
    if not recording:return
    await RenderingServer.frame_post_draw
    root.get_texture().get_image().save_png(out.path_join(s+".png"))
func delay(n):
    for i in roundi(n*FPS):
        await process_frame
        if not c.life.initialized:continue
        for r in c.life.states.values():
            if not r.actor.is_inside_tree():continue
            var screen=r.actor.get_global_transform_with_canvas().origin
            if not Rect2(35,76,890,390).has_point(screen) or c.dialogue.is_active() or c.ui.is_open():continue
            var a:AnimatedSprite2D=r.actor.get_node("AnimatedSprite2D")
            if str(a.animation).begins_with("work_") and a.frame>0:
                var key=str(r.id)+"-"+str(a.animation)
                if not work.has(key):
                    work[key]=true
                    photo(key)
func place(x,y,h=-1.):
    if h>=0:c.life.clock.seek(h*60)
    var hero=c.travel.active_world.player
    hero.position=Vector2(x,y)
    var cam=hero.get_node("Camera2D")
    cam.reset_smoothing()
    cam.force_update_scroll()
    await delay(.25)
func walk(dir,n):
    Input.action_press("move_"+dir)
    await delay(n)
    Input.action_release("move_"+dir)
    await delay(.28)
    stamp([dir,c.travel.active_world.player.position])
func go(id,exit=false):
    c._go(id,exit)
    for i in 150:
        await process_frame
        if not c.travel.busy:break
    stamp(["room",c.travel.active_id])
    await delay(.6)
func reply(key):
    await delay(2.3)
    if not c.dialogue.is_active():return
    c.dialogue.window.reveal_all()
    await delay(.9)
    photo("talk-"+key)
    var choices=c.dialogue.data.nodes[c.dialogue.current_line].get("choices",[])
    for i in choices.size():
        if choices[i].id==key:
            c.dialogue.choose(i)
            await delay(2.6)
            break
    if c.dialogue.is_active():c.dialogue.close_dialogue()
    await delay(.9)
func run():
    var args=OS.get_cmdline_user_args()
    if args.size():
        out=args[0]
        DirAccess.make_dir_recursive_absolute(out)
        recording=true
    c=root.get_node("ChapterI")
    change_scene_to_file("res://scenes/menu/MainMenu.tscn")
    await scene_changed
    await delay(2.5)
    await c.start_new(false)
    await delay(2)
    await walk("up",.44)
    c.speak("woodcutter")
    await reply("greeted")
    await walk("up",.96)
    await walk("right",3.3)
    await place(1688,2326)
    await walk("up",.24)
    await go(&"inn")
    await walk("up",1.15)
    await walk("left",.8)
    await delay(3)
    photo("inn-room")
    await delay(3)
    c.speak("innkeeper")
    await reply("inn_work")
    c.ui.journal()
    await delay(1)
    photo("journal")
    await delay(2)
    c.ui.close()
    await walk("down",.9)
    await walk("left",1.0)
    await place(300,408)
    c.interact("take_dishes")
    await reply("take_dishes")
    await walk("right",1.15)
    await walk("up",1.24)
    await place(430,287)
    c.interact("deliver_dishes")
    await reply("deliver_dishes")
    c.speak("innkeeper")
    await reply("work_paid")
    await place(750,403)
    c.interact("sleep")
    await reply("sleep")
    await delay(5)
    stamp(["night",c.state.stage(),c.life.clock.display_time()])
    if c.state.stage()!=1:quit(1);return
    await walk("left",1.8)
    stamp(["save",c.save_game()])
    await delay(2)
    c.ui.journal()
    await delay(3)
    c.ui.close()
    stamp(["reload",await c.load_game(false)])
    await delay(2)
    await place(480,431)
    await go(&"inn",true)
    await walk("left",2.9)
    await place(1290,1950,10.2)
    await walk("up",3.8)
    await walk("right",1.6)
    await place(1286,1520,12.25)
    await walk("up",3.2)
    await delay(1.2)
    await walk("down",2.)
    await place(1723,1697,14.8)
    await walk("up",.58)
    photo("rain")
    for i in 3:
        var e=InputEventKey.new()
        e.keycode=KEY_F4
        e.pressed=true
        Input.parse_input_event(e)
        await delay(2.1)
        e=InputEventKey.new()
        e.keycode=KEY_F4
        Input.parse_input_event(e)
        stamp(["quality",root.get_node("AmbientDirector").quality])
    await go(&"herbalist")
    await walk("up",.88)
    await delay(3.1)
    photo("herbs-room")
    await delay(3.4)
    await go(&"herbalist",true)
    await place(946,803,11.1)
    await walk("up",.53)
    await go(&"elder")
    await walk("up",.86)
    await delay(3)
    photo("elder-room")
    await delay(3.2)
    await go(&"elder",true)
    await walk("down",1.45)
    await place(1295,1410,16.5)
    c.life.clock.set_speed(43)
    await walk("up",1.8)
    await walk("down",1.75)
    await delay(3.4)
    c.life.clock.set_speed(1)
    # Chapter's own development checkpoint for the wolf encounter.
    await c.start_new(true,4)
    await place(1384,105,16.)
    await walk("up",.38)
    c.interact("north")
    await reply("go_camp")
    await delay(.9)
    await walk("up",2.35)
    await place(613,825)
    photo("forest")
    c.interact("wolves")
    await reply("fight")
    var arena=current_scene
    if not arena is Control or not arena.get("battle"):
        push_error("Encounter failed")
        quit(1)
        return
    var hits=0
    for i in range(560):
        await process_frame
        if arena.battle.result!="":break
        if i==144:arena.fast.button_pressed=true
        if i==12:photo("duel")
        if i==31:photo("contact")
        if not arena.busy and arena.battle.actor().team==0:
            await delay(.45)
            arena._target(arena.battle.targets("attack")[0])
            hits+=1
    stamp(["combat",arena.battle.result,hits])
    await delay(2.4)
    if arena.battle.result=="":
        quit(1)
        return
    arena._cancel()
    c.finish_encounter(arena.battle.result,arena.battle.units.hans.hp,arena.battle.potions)
    await delay(.9)
    c.ui.inventory()
    await delay(1)
    photo("inventory")
    await delay(2.5)
    c.ui.close()
    await go(&"logging_camp",true)
    await place(1285,1430,22.7)
    await walk("up",1.94)
    await walk("down",1.42)
    var spare=198.0-Engine.get_process_frames()/float(FPS)
    if spare>5:
        await place(1576,2340,20.8)
        await walk("right",1.25)
    await delay(maxf(2.,198.0-Engine.get_process_frames()/float(FPS)))
    stamp(["END",work.keys()])
    root.get_node("AmbientDirector").request_shutdown()
