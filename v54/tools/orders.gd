extends SceneTree
## All four household contracts on the shipped chapter graph.
var c
var errors=0
var count=0
func check(ok,title):
    count+=1
    if not ok:errors+=1
    print("PASS " if ok else "FAIL ",title)
func room(id):
    if c.travel.active_id!=&"":
        c._go(c.travel.active_id,true)
        while c.travel.busy:await process_frame
    c._go(StringName(id))
    while c.travel.busy:await process_frame
    for j in 5:await process_frame
func approach(actor,player,entry):
    # The original population manager defers placement while the hero or a
    # different resident occupies the work point. Leave it clear for a tick.
    if not actor.is_inside_tree():
        player.position=entry
        for j in 10:
            await physics_frame
            time_tick()
            if actor.is_inside_tree():break
    check(actor.is_inside_tree(),"resident available "+String(actor.name))
    player.position=actor.get_node("Interaction").global_position+Vector2(0,30)
func time_tick():
    var clock=c.life.clock
    clock.absolute_minutes+=1
    clock._notify()
func _initialize():call_deferred("run")
func run():
    c=root.get_node("ChapterI")
    await c.start_new()
    c.life.clock.running=false
    c.release_all()
    var time=c.life.clock
    var s=c.state
    var ex=c.EXCHANGE.new(c)
    check(not ex.visible_spot("yarrow735"),"secret absent at base perception")
    s.give("flax",6)
    var before=s.pack()
    c.ui.exchange("craft")
    var panel=c.ui.panel
    panel.command(KEY_ENTER)
    c.ui.close()
    check(before==s.pack(),"cancel armed craft")
    c.ui.exchange("craft")
    panel=c.ui.panel
    for j in 6:panel.command(KEY_ENTER)
    check(s.count("rope")==1 and s.count("flax")==4,"six immediate presses commit exactly once")
    check(c.save_game() and await c.load_game(false) and c.state.count("rope")==1 and c.state.count("flax")==4,"craft save restore")
    s=c.state
    time.running=false
    ex=c.EXCHANGE.new(c)
    var day=1
    for vendor in s.ECON.market.shops:
        var home=c.life.states[StringName(vendor)].schedule.home
        time.seek(day*1440+1110)
        await room(home)
        var actor=c.life.states[StringName(vendor)].actor
        var player=c.travel.active_world.player
        var entry=player.position
        await approach(actor,player,entry)
        check(ex.open(vendor),"open evening "+vendor)
        var job=s.ECON.market.shops[vendor].job
        var cash=s.money
        if job.needs:
            check(ex.perform("job",vendor).is_empty() and s.money==cash,"no free work "+vendor)
            for k in job.needs:s.give(k,int(job.needs[k]))
        var t=time.absolute_minutes
        var wallet=ex.ledger(vendor).money
        var p=ex.perform("job",vendor)
        check(not p.is_empty() and s.money==cash+job.wage and ex.ledger(vendor).money==wallet-job.wage,"pay conservation "+vendor)
        check(time.absolute_minutes==t+job.minutes,"duration "+vendor)
        for k in job.needs:check(s.count(k)==0,"materials "+vendor)
        await approach(actor,player,entry)
        check(ex.plan("job",vendor).error.contains("сегодня"),"daily cap "+vendor)
        time.seek(day*1440+1390)
        await approach(actor,player,entry)
        check(not ex.open(vendor),"sleep "+vendor)
        day+=1
        time.seek(day*1440+1110)
        await approach(actor,player,entry)
        check(ex.open(vendor) and not ex.plan("job",vendor).error.contains("сегодня"),"new day "+vendor)
        day+=1
    check(s.experience()==0,"work and crafting cannot farm progression")
    print("ORDERS ",count," checks ",errors," failed")
    quit(int(errors>0))
