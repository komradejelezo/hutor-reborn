extends SceneTree
## Black-box walking driver. Reads geometry to steer the actual player via InputMap.
## No state setters, developer checkpoint, scene jumps, teleports or clock edits.
const SIZE=10
var c
var player
var grids={}
var walked=0.0
var interactions=0
func _initialize():call_deferred("run")
func frames(n=3):
    for i in n:await process_frame
func fail(reason):
    print("FAILED ",reason," @ ",player.position," ",c.travel.active_id," ",c.life.clock.display_time())
    quit(1)
    await tree_changed
func tap(key):
    for down in [true,false]:
        var ev=InputEventKey.new()
        ev.keycode=key
        ev.physical_keycode=key
        ev.pressed=down
        Input.parse_input_event(ev)
        Input.flush_buffered_events()
        await frames(2)
func button(text):
    for b in current_scene.find_children("*","Button",true,false)+c.ui.find_children("*","Button",true,false):
        if b.visible and b.text.begins_with(text):
            b.pressed.emit()
            await frames()
            return
    await fail(text)
func grid():
    var id=c.travel.active_id
    if grids.has(id):return grids[id]
    var g=AStarGrid2D.new()
    var size=Vector2i(300,256) if id==&"" else Vector2i(130,120)
    g.region=Rect2i(Vector2i.ZERO,size)
    g.diagonal_mode=AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
    g.cell_size=Vector2.ONE*SIZE
    g.default_estimate_heuristic=AStarGrid2D.HEURISTIC_OCTILE
    g.default_compute_heuristic=AStarGrid2D.HEURISTIC_OCTILE
    g.update()
    var space=player.get_world_2d().direct_space_state
    var q=PhysicsShapeQueryParameters2D.new()
    q.collision_mask=1
    q.shape=CircleShape2D.new()
    q.shape.radius=7.5
    for x in size.x:
        for y in size.y:
            q.transform=Transform2D(0,Vector2(x,y)*SIZE+Vector2(0,-3))
            if not space.intersect_shape(q,1).is_empty():g.set_point_solid(Vector2i(x,y),true)
    grids[id]=g
    return g
func drive(axis):
    var actions=["move_left","move_right","move_up","move_down"]
    var values=[-axis.x,axis.x,-axis.y,axis.y]
    for i in 4:
        if values[i]>0:Input.action_press(actions[i],values[i])
        else:Input.action_release(actions[i])
func plan(dest,excluded):
    var g=grid()
    var start=Vector2i((player.position/SIZE).round())
    var end=Vector2i((dest/SIZE).round())
    var candidates=[]
    for i in range(-5,6):
        for j in range(-5,6):
            var at=end+Vector2i(i,j)
            if g.is_in_boundsv(at) and not g.is_point_solid(at) and at not in excluded:candidates.append(at)
    candidates.sort_custom(func(a,b):return dest.distance_squared_to(Vector2(a)*SIZE)<dest.distance_squared_to(Vector2(b)*SIZE))
    var solid=g.is_point_solid(start)
    g.set_point_solid(start,false)
    for goal in candidates:
        var route=g.get_point_path(start,goal)
        if route.size():
            g.set_point_solid(start,solid)
            return [route,goal]
    g.set_point_solid(start,solid)
    return []
func walk(node,point=Vector2.ZERO):
    var excluded=[]
    for tries in 48:
        var dest=node.global_position if node else point
        if node and player.sensor.target==node:return
        var route=plan(dest,excluded)
        if route.is_empty():break
        var stale=0
        var i=1 if route[0].size()>1 else 0
        while i<route[0].size():
            var axis=route[0][i]-player.position
            if axis.length()<1.4:
                i+=1
                continue
            if node and (player.sensor.target==node or node.global_position.distance_to(dest)>36):break
            drive(axis.normalized())
            var prev=player.position
            await physics_frame
            var d=prev.distance_to(player.position)
            walked+=d
            stale=stale+1 if d<.25 else 0
            if stale>14:
                var blocked=Vector2i((route[0][i]/SIZE).round())
                grid().set_point_solid(blocked,true)
                break
        drive(Vector2.ZERO)
        await frames(3)
        if not node and player.position.distance_to(point)<18:return
        if node and player.sensor.target==node:return
        if i==route[0].size():excluded.append(route[1])
    await fail(["route",node,point,player.sensor.target])
func answer(key):
    for i in 180:
        if c.dialogue.phase==c.dialogue.Phase.READING:break
        await process_frame
    if not c.dialogue.is_active():await fail("dialogue "+key);return
    if c.dialogue.window.typing:await tap(KEY_ENTER)
    var options=c.dialogue.data.nodes[c.dialogue.current_line].get("choices",[])
    var action=-1
    for i in options.size():
        if options[i].id==key:action=i
    if action<0:await fail(["option",key,options]);return
    for i in options.size():
        if c.dialogue.window.selected==action:break
        await tap(KEY_DOWN)
    await tap(KEY_ENTER)
    for i in 64:
        if c.dialogue.phase!=c.dialogue.Phase.READING:break
        await tap(KEY_ENTER)
    await frames(18)
func settle():
    for i in 600:
        if not (c.travel.busy or c.busy or c.dialogue.is_active()):break
        await process_frame
    await frames(10)
func act(id,reply=""):
    var w=c.travel.active_world
    var node
    if id=="exit":node=w.get_node("Exit")
    elif id.begins_with(">"):node=w.get_node(c.travel.buildings[StringName(id.substr(1))].exterior_anchor).get_node("InteriorDoor")
    elif id.begins_with("@"):
        var r=c.life.states[StringName(id.substr(1))]
        for i in 360:
            if r.actor.is_inside_tree():break
            await process_frame
        if not r.actor.is_inside_tree():await fail(["resident",id,r.scene]);return
        node=r.actor.get_node("Interaction")
    else:node=w.get_node("ChapterWorld").markers[id]
    await walk(node)
    if player.sensor.target!=node:await fail(id);return
    print("E ",c.life.clock.display_time()," ",c.travel.active_id," ",id," ",reply," ",player.position," stage=",c.state.stage())
    interactions+=1
    await tap(KEY_E)
    if not (id=="exit" or id.begins_with(">")):await answer(reply if reply else id)
    await settle()
    if id=="exit" and c.travel.active_id!=&"":await fail("exit")
    if id.begins_with(">") and c.travel.active_id!=StringName(id.substr(1)):await fail("entry")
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
    await act("@innkeeper","inn_work")
    await act("take_dishes")
    await act("deliver_dishes")
    await act("@innkeeper","work_paid")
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
    await tap(KEY_I)
    await button("Топор Мирона")
    await answer("axe_keep")
    await settle()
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
    await act("north","go_camp")
    await walk(null,Vector2(340,875))
    await walk(null,Vector2(360,580))
    for clue in ["handle","struggle","vanishing","cloth"]:await act(clue)
    await act("camp_exit","exit_location")
    await act(">herbalist")
    await act("@herbalist","approach_herbalist")
    await act("exit")
    await act("abandoned","go_house")
    for clue in ["family","house_symbol","floor_cache","cabinet"]:await act(clue)
    await act("house_exit","exit_location")
    await act("finale")
    print("END stage=",c.state.stage()," ending=",c.ui.is_open()," decisions=",c.state.decisions," steps=",interactions," pixels=",walked," test=",c.test_mode)
    if c.state.stage()!=6 or c.test_mode or not c.ui.is_open():quit(1);return
    root.get_node("AmbientDirector").request_shutdown()
