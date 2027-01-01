extends SceneTree
## Run with a disposable HOME containing a V5.2 manual and checkpoint.
var c
var s
var ex
var cfg
var n=0
var bad=0
func check(ok,msg):
    n+=1
    if not ok:bad+=1
    print("PASS " if ok else "FAIL ",msg)
func frames(num=5):
    for i in num:await process_frame
func _initialize():call_deferred("run")
func room(id):
    if c.travel.active_id!=&"":
        c._go(c.travel.active_id,true)
        while c.travel.busy:await process_frame
    if id!="":
        c._go(StringName(id))
        while c.travel.busy:await process_frame
    await frames()
func here(pos):
    c.travel.active_world.player.position=pos
func click(title):
    for b in c.ui.find_children("*","Button",true,false):
        if not b.is_visible_in_tree() or b.text!=title:continue
        var at=b.get_global_rect().get_center()
        var motion=InputEventMouseMotion.new()
        motion.position=at
        root.push_input(motion,true)
        for down in [true,false]:
            var e=InputEventMouseButton.new()
            e.position=at
            e.global_position=at
            e.button_index=MOUSE_BUTTON_LEFT
            e.pressed=down
            root.push_input(e,true)
            await frames(2)
        return
    check(false,"button "+title)
func run():
    c=root.get_node("ChapterI")
    var save=c.SAVE
    for slot in save.SLOTS:
        var src=save.legacy_path(false,slot,4)
        var hash=FileAccess.get_sha256(src)
        check(hash!="" and save.import_legacy(false,slot,4)==OK,"import V5.2 "+slot)
        check(FileAccess.get_sha256(src)==hash and FileAccess.get_sha256(save.ROOT+"backups/normal/"+slot+"-"+hash+".save")==hash,"backup "+slot)
    check(await c.load_game(false,"v52_manual"),"restore V5.2 manual")
    s=c.state
    cfg=s.ECON
    check(s.economy==cfg.fresh() and s.equipment=={"main_hand":"road_knife"} and s.development=={"perception":1,"lore":1} and s.points()==4,"no reset of V5.2 equipment or points")
    c.life.clock.running=false
    var time=c.life.clock
    ex=c.EXCHANGE.new(c)
    var cat=s.CATALOG
    var ids=cat.CONTENT.ITEMS.keys()+cat.GEAR.keys()+cfg.goods.keys()
    check(ids.size()==57,"complete catalogue")
    for id in ids:
        var entry=s.item(id)
        check(entry.name!="" and entry.description!="" and ResourceLoader.exists(entry.icon) and (entry.value>0 or entry.story or id=="poison"),"data "+id)
    for shop in cfg.market.shops:
        for key in cfg.market.shops[shop].accept+cfg.market.shops[shop].stock.keys():
            s.trust[shop]=99
            check(ex.price(shop,key,true)>ex.price(shop,key,false) and not s.item(key).story,"spread "+shop+" "+key)
        s.trust[shop]=0
    check(not ex.open("innkeeper"),"no remote shopping")
    var node=c.travel.active_world.get_node("ChapterWorld")
    for id in cfg.spots:
        var pt=cfg.spots[id]
        if pt.area!="":continue
        var m=node.markers["gather_"+id]
        here(m.position)
        await frames()
        check(c.travel.active_world.player.sensor.target==m,"sensor "+id)
    here(node.markers.gather_leaf1500.position)
    var before=s.pack()
    c.ui.exchange("gather","leaf1500")
    await frames()
    await click("Собрать")
    await click("Закрыть  ·  Esc")
    check(not c.ui.is_open() and s.pack()==before,"mouse cancel no changes")
    c.ui.exchange("gather","leaf1500")
    await frames()
    await click("Собрать")
    await click("Подтвердить")
    check(s.count("leaf")==4 and not c.ui.is_open(),"mouse gather")
    check(ex.perform("gather","leaf1500").is_empty() and s.count("leaf")==4,"no repeated harvest")
    here(node.markers.gather_stone1300.position)
    check(ex.perform("gather","stone1300").quantity==2,"finite find")
    here(node.markers.gather_timber950.position)
    check(ex.perform("gather","timber950").is_empty(),"required tool")
    s.give("hatchet")
    check(ex.perform("gather","timber950").quantity==2 and s.count("hatchet")==1,"tool retained")
    check(ex.visible_spot("yarrow735"),"perception discovers")
    var duration=ex.plan("gather","timber950").minutes
    check(s.invest({"survival":1,"agility":1,"strength":1,"endurance":1}),"skills")
    check(ex.plan("gather","leaf1500").quantity==5 and ex.plan("gather","timber950").minutes<duration,"survival and labour")
    check(ex.plan("craft","tincture").minutes<20,"herbalism")
    check(ex.plan("craft","tea").error.contains("Интеллект"),"knowledge gate")
    check(ex.plan("craft","road_knife").minutes<28 and ex.plan("craft","coal").minutes<30,"dexterity")
    check(ex.perform("craft","tincture").is_empty() and s.count("leaf")==4,"requires station")
    check(ex.perform("craft","rope").is_empty(),"requires materials")
    time.seek(1440+1040)
    check(ex.visible_spot("leaf1500") and not ex.visible_spot("stone1300"),"renewable versus finite")
    await room("inn")
    var vendor="innkeeper"
    here(c.life.states[&"innkeeper"].actor.position)
    check(ex.open(vendor),"physical seller")
    var actor=c.life.states[&"innkeeper"].actor
    var contact=actor.get_node("Interaction")
    here(contact.global_position+Vector2(0,45))
    check(ex.open(vendor),"contact on guest side of counter")
    here(actor.position+Vector2(230,0))
    check(not ex.open(vendor),"reject same room at distance")
    here(actor.position)
    var row=ex.ledger(vendor)
    check(ex.trade(vendor,"axe",false,1,true)!="" and s.count("axe")==1,"quest item protected")
    check(ex.trade(vendor,"road_knife",false,1,true).contains("Снимите"),"equipped copy protected")
    check(ex.trade(vendor,"leaf",false,1,true)!="","specialty")
    check(ex.trade(vendor,"grain",true,4,true)!="","out of stock")
    check(ex.trade(vendor,"bread",true,4,true)!="","insufficient coins")
    check(ex.trade(vendor,"bread",true,-1,true)!="","negative amount")
    c.ui.exchange("market",vendor)
    await frames()
    await click("+")
    # Distinguish the footer action from the tab with the same caption.
    c.ui.panel.command(KEY_ENTER)
    check(s.money==6 and s.count("bread")==0 and c.ui.panel.armed,"quantity and preview only")
    await click("Подтвердить")
    check(s.money==0 and row.money==17 and row.stock.bread==2 and s.count("bread")==2,"buy conservation")
    await click("Закрыть  ·  Esc")
    row.money=0
    check(ex.trade(vendor,"bread",false,2,true)!="" and s.count("bread")==2,"limited purse")
    row.money=17
    check(ex.trade(vendor,"bread",false,1,true)=="" and s.money==1 and row.money==16 and row.stock.bread==3,"sell conservation")
    var cost=ex.price(vendor,"bait",true)
    s.relate(vendor,2)
    check(ex.price(vendor,"bait",true)<cost,"trust discount")
    check(not ex.perform("job",vendor).is_empty() and s.money==3,"paid work")
    here(c.life.states[&"innkeeper"].actor.position)
    check(ex.open(vendor) and ex.perform("job",vendor).is_empty() and s.money==3,"once per day")
    s.give("porridge",2)
    var damage=s.stats().total.damage
    check(ex.consume("porridge") and not ex.consume("porridge") and s.stats().total.damage==damage+1 and s.count("porridge")==1,"meal no stacking")
    var snap=s.pack()
    check(c.save_game() and await c.load_game(false) and c.state.pack()==snap,"save load stock, jobs, cash, gear, nodes and effect")
    s=c.state
    c.life.clock.running=false
    ex=c.EXCHANGE.new(c)
    var corrupt=s.pack()
    corrupt.economy.shops.innkeeper.money=-1
    check(not s.unpack(corrupt) and s.pack()==snap,"reject negative cash atomically")
    time.seek(1440+1350)
    await frames()
    here(c.life.states[&"innkeeper"].actor.position)
    check(not ex.open(vendor) and ex.trade(vendor,"bread",true,1,true)!="","night closed")
    time.seek(2880+660)
    check(ex.ledger(vendor).money==11 and ex.ledger(vendor).stock.bread==4,"cash and stock restored")
    s.flags.finale=true
    s.flags.camp_done=true
    s.flags.wolves_clear=true
    check(s.invest({"intellect":1}),"knowledge")
    var xp=s.experience()
    for station in cfg.craft.stations:
        var place=cfg.craft.stations[station]
        await room(place[1])
        if place[1]!="":here(c.travel.active_world.get_node("Actors/Props/"+place[2]).position+Vector2(0,65))
        for id in cfg.craft.recipes:
            var recipe=cfg.craft.recipes[id]
            if recipe.station!=station:continue
            for key in recipe.needs:s.give(key,int(recipe.needs[key]))
            if recipe.tool!="":s.give(recipe.tool)
            var start=s.items.duplicate()
            var clock=time.absolute_minutes
            var result=ex.perform("craft",id)
            var correct=s.count(id)==start.get(id,0)+1 and time.absolute_minutes>clock
            for key in recipe.needs:correct=correct and start[key]-s.count(key)==recipe.needs[key]
            check(correct and not result.is_empty(),"recipe "+id)
    s.health=1
    var bandages=s.count("dressing")
    check(ex.consume("dressing") and s.health==11 and s.count("dressing")==bandages-1,"field medicine")
    check(xp==s.experience(),"no craft XP")
    await room("logging_camp")
    for id in cfg.spots:
        if cfg.spots[id].area!="logging_camp":continue
        var marker=c.travel.active_world.get_node("ChapterWorld").markers["gather_"+id]
        here(marker.position)
        await frames()
        check(c.travel.active_world.player.sensor.target==marker,"camp sensor "+id)
    c.start_encounter()
    check(current_scene.battle.units.hans.damage==damage+1,"food applied to encounter")
    c.finish_encounter("retreated",s.health,s.count("tincture"))
    check(s.stats().total.damage==damage and s.economy.effect=="","food expires")
    await frames()
    print("ECONOMY ",n," checks ",bad," failed")
    quit(int(bad>0))
