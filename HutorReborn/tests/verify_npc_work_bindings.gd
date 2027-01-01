extends "res://tests/verify_interiors.gd"
## Diagnostic placement at real scheduled goals, not evidence of native travel.
var life:Node
# Wait for actual one-shot transitions. Every work case names its authored clips.
const ACTIONS={
    "read_documents":["work_read"],"write_journal":["work_write"],"prepare_inn":["work_wipe"],
    "clean_tables":["work_wipe"],"kitchen":["work_cook"],"sweep_floor":["work_sweep"],
    "cook":["work_cook"],"sweep_yard":["work_sweep"],"household":["work_laundry"],
    "play_stick":["work_ball","work_jump","work_kneel_down"],"kneel_toy":["work_kneel"],
    "sit_and_smoke":["sit_smoke"],"gather":["gather_herbs"],
    "sort_herbs":["sort_herbs","grind_herbs","read_herbal"]}
func observe(npc:HutorResident,r:HutorDailyResidentState,clips:Array) -> String:
    var sprite:AnimatedSprite2D=npc.get_node("AnimatedSprite2D")
    for i in 300:
        if r.id==&"woodcutter_son" and npc.state==npc.State.WAITING:
            npc.set_physics_process(true)
        await physics_frame
        npc.set_physics_process(false)
        npc.activity_controller.visual54.present(npc,r,&"",1.0/60)
        if String(sprite.animation) in clips and sprite.frame>0:return String(sprite.animation)
    return "timeout/"+String(sprite.animation)

func run() -> void:
    travel=root.get_node("InteriorTravel")
    var village:Node2D=load(travel.VILLAGE).instantiate()
    root.add_child(village);current_scene=village;await frames(10)
    life=root.get_node("VillageLife");life.clock.running=false
    var cases:Array=[
        ["elder","elder",425,"read_documents"],
        ["elder","elder",425,"write_journal"],
        ["innkeeper","inn",425,"prepare_inn"],
        ["innkeeper_wife","inn",625,"clean_tables"],
        ["innkeeper_wife","inn",625,"kitchen"],
        ["innkeeper_wife","inn",625,"sweep_floor"],
        ["woodcutter_wife","woodcutter",425,"cook"],
        ["woodcutter_wife","village",625,"sweep_yard"],
        ["woodcutter_wife","village",625,"household"],
        ["woodcutter_son","village",500,"play_stick"],
        ["woodcutter_son","village",500,"kneel_toy"],
        ["old_man","village",425,"sit_and_smoke"],
        ["herbalist","village",425,"gather"],
        ["herbalist","herbalist",665,"sort_herbs"],
        ["herbalist_brother","herbalist",425,"household"]]
    for row in cases:
        life.enabled=true;life.clock.seek(row[2])
        var room_id:StringName=StringName(row[1])
        if travel.active_id!=&"":travel.request_transition(travel.active_id,true);await wait_transition()
        if room_id!=&"village":travel.request_transition(room_id);await wait_transition()
        var r:HutorDailyResidentState=life.states[StringName(row[0])]
        var room:Node2D=travel.active_world
        life.enabled=false
        for rr in life.states.values():rr.actor.set_physics_process(false)
        r.scene=room_id;r.mode=&"local"
        for block in r.schedule.blocks:
            if block.scene==row[1] and block.start<=row[2]:r.block=block
        life._apply_local(r,r.actor.position)
        var npc:HutorResident=r.actor;npc.set_physics_process(false)
        var index:=-1
        for i in npc.definition.routine.size():
            if npc.definition.routine[i].label==row[3]:index=i
        check(index>=0,"original scheduled activity exists: "+str(row))
        if index<0:continue
        npc.step_index=index
        var step:HutorNpcRoutineStep=npc.current_step()
        check(free_at(room,step.position,npc.definition.foot_radius),"work goal has physical clearance: "+str(row))
        if room_id!=&"village":
            var nav:HutorNpcNavigation=room.get_node("Actors/Residents/Navigation")
            var grid:=nav.grid_for(Rect2())
            check(not grid.get_point_path(nav.cell(room.get_node("Entry").position),nav.cell(step.position)).is_empty(),"work goal connected to room entrance: "+str(row))
        # Let the real path callback resolve the final swept approach to the station.
        npc.position=step.position
        npc._request_path()
        await frames(5)
        check(npc.state==npc.State.MOVING,"approach accepted: "+str(row))
        npc.position=step.position
        npc._arrive()
        npc.velocity=Vector2.ZERO
        var expected:Array=ACTIONS[step.label]
        if row[0]=="herbalist_brother":expected=["chop_wood","split_logs"]
        check(free_at(room,npc.position,npc.definition.foot_radius),"final contact clear: "+str(row))
        var pos:=npc.position
        var renderer:RefCounted=npc.activity_controller.visual54
        var clip:=await observe(npc,r,expected)
        check(clip in expected,"bound work starts at real goal: "+str(row)+" -> "+clip)
        check(npc.position==pos,"presentation never teleports body: "+str(row))
        if DisplayServer.get_name()!="headless" and not OS.get_cmdline_user_args().is_empty():
            var prefix:String=OS.get_cmdline_user_args()[0]
            var camera:Camera2D=room.player.get_node("Camera2D")
            camera.set_as_top_level(true);camera.position_smoothing_enabled=false
            camera.global_position=room.room_bounds.get_center() if room.get("room_bounds")!=null else npc.global_position
            camera.force_update_scroll();room.hud.hide()
            await create_timer(.35).timeout
            await RenderingServer.frame_post_draw
            root.get_texture().get_image().save_png(prefix+"-"+row[0]+"-"+row[3]+".png")
            await create_timer(1.0).timeout
            camera.set_as_top_level(false)
        if row[0]=="old_man":
            # 5.4.9 has a fixed right-handed pipe, including when facing left.
            var smoke:CPUParticles2D=npc.get_node("PipeSmoke")
            var sprite:AnimatedSprite2D=npc.get_node("AnimatedSprite2D")
            var previous:=npc.facing
            npc.facing=&"left"
            for i in 100:
                renderer.present(npc,r,&"",1.0/60)
                if smoke.emitting:break
                await physics_frame
            check(smoke.emitting and sprite.frame in [4,5] and not sprite.flip_h and smoke.position==Vector2(10,-24),"pipe smoke follows authored seated exhale")
            npc.facing=previous
        if row[0]=="elder":
            check(clip==("work_write" if row[3]=="write_journal" else "work_read") and npc.position.distance_to(room.get_node("Actors/Props/Desk").position)<50,"scheduled writing and reading only at Desk")
        npc.begin_conversation()
        var talk:=await observe(npc,r,["talk_up","talk_down","talk_left","talk_right"])
        check(talk.begins_with("talk_") and npc.state==npc.State.TALKING,"dialogue overrides work: "+str(row))
        npc.end_conversation()
        var resumed:=await observe(npc,r,expected)
        check(resumed in expected and npc.step_index==index,"same work resumes after dialogue: "+str(row)+" -> "+resumed)
        var spec:Dictionary=HutorNpcWorkBindings54.specification(r.id,r.scene,step.label)
        if step.label=="write_journal":spec={"object":"Actors/Props/Desk"}
        if spec.has("object"):
            var surface:Node2D=room.get_node(spec.object)
            var saved:=surface.position;surface.position+=Vector2(500,0)
            renderer.present(npc,r,&"",.1)
            check(String(npc.get_node("AnimatedSprite2D").animation).begins_with("idle_"),"missing work surface cannot animate in air: "+str(row))
            surface.position=saved
        var props:Node=room.get_node_or_null("Actors/NpcWorkProps54")
        var count:int=props.get_child_count() if props else 0
        for i in 20:renderer.present(npc,r,&"",.1)
        check(props==null or props.get_child_count()==count,"work prop is reused: "+str(row))
        npc.position+=Vector2(150,0);renderer.present(npc,r,&"",.1)
        check(String(npc.get_node("AnimatedSprite2D").animation).begins_with("idle_"),"work stops outside goal: "+str(row))
        npc.position=pos
    print("RESULT: ",passed," work binding checks passed, ",failed," failed")
    quit(0 if failed==0 else 1)
