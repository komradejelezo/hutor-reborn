extends SceneTree
# Continuous 168 game hours, sampling logic once a minute and feet every physics tick.
var c:Node
var stats={}
var issues={}
var phases={}
var wet_minutes=0
func _initialize():call_deferred("run")
func issue(label):
    if not issues.has(label):print("ISSUE ",c.life.clock.absolute_minutes," ",label)
    issues[label]=issues.get(label,0)+1
func run():
    c=root.get_node("ChapterI")
    await c.start_new(false)
    c.speak("woodcutter")
    await c.dialogue.window.opened
    c.dialogue.window.reveal_all()
    var choices=c.dialogue.data.nodes[c.dialogue.current_line].choices
    for i in choices.size():
        if choices[i].id=="greeted":c.dialogue.choose(i);break
    c.dialogue.close_dialogue()
    for i in 35:await process_frame
    if not c.state.has("greeted") or c.life.states.size()!=9:quit(1);return
    var clock=c.life.clock
    var start=clock.absolute_minutes
    clock.set_speed(1)
    var speeds=[1,8,12,8,12,8,12,8]
    var max_objects=0
    var peak=0
    var initial=OS.get_static_memory_usage()
    var measured=0
    var wall=Time.get_ticks_msec()
    var done=0
    for id in c.life.states:
        var r=c.life.states[id]
        stats[id]={"instance":r.actor.get_instance_id(),"days":[{},{},{},{},{},{},{}],"required":{},"arrived":{},"tasks":{},"max_delay":0,"delay":0,"physical":0,"clips":{},"world_hits":0}
    var last=-1
    var visits=[[42,"inn"],[345,""],[760,"woodcutter"],[875,""],[1440+335,"elder"],[1440+495,""],[1440+800,"herbalist"],[1440+1040,""],[2880+12,"inn"],[2880+180,""],[2880+790,"old_man"],[2880+930,""]]
    for d in range(3,7):
        visits.append_array([[d*1440+120,"inn"],[d*1440+280,""],[d*1440+820,"woodcutter"],[d*1440+1000,""]])
    var q=PhysicsShapeQueryParameters2D.new()
    q.shape=CircleShape2D.new();q.collision_mask=1
    while clock.absolute_minutes<start+10080:
        await physics_frame
        var m=int(clock.absolute_minutes-start)
        if m>=10080:break
        if m>=30 and done<1+int(m/1440):
            done+=1
            clock.set_speed(speeds[done])
            print("SAMPLE ",m," ",OS.get_static_memory_usage()," ",Performance.get_monitor(Performance.OBJECT_COUNT)," ",c.village.conversations)
        peak=max(peak,OS.get_static_memory_usage())
        max_objects=max(max_objects,Performance.get_monitor(Performance.OBJECT_COUNT))
        measured+=1
        if c.travel.busy:continue
        if visits and m>=visits[0][0]:
            var visit=visits.pop_front()
            c._go(visit[1] if visit[1] else c.travel.active_id,visit[1]=="")
            continue
        var seen=[]
        for id in stats:
            var r=c.life.states[id]
            var a=r.actor
            var s=stats[id]
            if a.get_instance_id()!=s.instance:issue(str(id," identity"))
            if a.is_inside_tree():
                if r.scene!=c.life.active_scene():issue(str(id," scene"))
                if r.mode not in [&"boundary_out",&"boundary_in"]:
                    q.shape.radius=a.definition.foot_radius
                    q.transform=Transform2D(0,a.position+Vector2(0,-3))
                    var hits=a.get_world_2d().direct_space_state.intersect_shape(q,1)
                    if hits:
                        s.world_hits+=1
                        issue(str(id," ",hits[0].collider.get_parent().name))
                for other in seen:
                    if other.position.distance_to(a.position)<other.definition.foot_radius+a.definition.foot_radius-.5:issue(str(id," overlap ",other.definition.id))
                seen.append(a)
                var clip=String(a.get_node("AnimatedSprite2D").animation)
                if not clip.begins_with("idle") and not clip.begins_with("walk"):s.clips[clip]=1
            if m==last:continue
            var scheduled=r.schedule.blocks[c.life._block_index(r.schedule)]
            s.required[str(scheduled.start)]=1
            if r.desired_scene!=StringName(scheduled.scene):issue(str(id," schedule"))
            var day=int(m/1440)
            s.days[day][r.scene]=1
            if r.scene==r.desired_scene and r.mode in [&"local",&"offsite"]:
                s.arrived[str(scheduled.start)]=1
                s.delay=0
            else:
                s.delay+=1
                if s.delay in [90,175]:print("DELAY ",id," ",clock.absolute_minutes," ",r.scene," ",r.mode," ",r.desired_scene," ",r.position," ",r.pending_entry," ",a.position)
                s.max_delay=maxi(s.delay,s.max_delay)
            s.tasks[r.activity]=1
            if a.is_inside_tree():s.physical+=1
        if m!=last:
            phases[clock.phase_name()]=1
            if c.travel.active_id==&"" and c.travel.active_world.get_node("Atmosphere/Screen/Autumn").wet>.1:wet_minutes+=1
        last=m
    for id in stats:
        var r=c.life.states[id]
        var s=stats[id]
        s.events=r.event_counts
        s.recoveries=r.actor.recovery_count
        s.blocks=r.schedule.blocks.size()
        s.erase("instance")
        if s.arrived.size()!=s.required.size():issue(str(id," incomplete blocks"))
        if s.max_delay>180:issue(str(id," delay"))
    if c.state.living.events.size()<12:issue("missing calendar")
    if not stats.elder.arrived.has("1085.0"):issue("missing weekly visit")
    print("PERF ",JSON.stringify({"frames":measured,"wall_ms":Time.get_ticks_msec()-wall,"static_start":initial,"static_end":OS.get_static_memory_usage(),"peak":peak,"objects":max_objects,"conversations":c.village.conversations,"events":c.state.living.events}))
    print("LIFE ",JSON.stringify({"residents":stats,"issues":issues,"phases":phases,"rain":wet_minutes,"minutes":clock.absolute_minutes-start}))
    quit(int(not issues.is_empty()))
