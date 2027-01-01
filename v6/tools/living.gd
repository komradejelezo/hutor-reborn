extends SceneTree
## Rule, integration and migration tests. Use only with disposable HOME.
const C=preload("res://scripts/living/community.gd")
const S=preload("res://scripts/chapter/chapter_save.gd")
const V=preload("res://scripts/living/village.gd")
const H=preload("res://scripts/living/household.gd")
const STATE=preload("res://scripts/chapter/chapter_state.gd")
var count=0
var failures=0
var c
func check(ok,title):
    count+=1
    if not ok:failures+=1
    print("PASS " if ok else "FAIL ",title)
func frames(n):
    for i in n:await process_frame
func _initialize():call_deferred("run")
func run():
    c=root.get_node("ChapterI")
    var path=S.legacy_path(false,"manual",5)
    var hash54=FileAccess.get_sha256(path)
    var original=S._decode(path,5)
    check(not original.is_empty() and hash54!="","V5.4 original")
    if original.is_empty():quit(1);return
    check(S.import_legacy(false,"manual",5)==OK,"migration")
    check(FileAccess.get_sha256(S.ROOT+"backups/normal/manual-"+hash54+".save")==hash54,"backup")
    check(await c.load_game(false,"v54_manual"),"load converted V5.4")
    for key in ["economy","flags","items","development","equipment","decisions","money","trust"]:
        check(original.chapter[key]==c.state.pack()[key],"retained "+key)
    check(FileAccess.get_sha256(path)==hash54,"source unchanged")
    await c.start_new(false)
    c.release_all()
    var clock=c.life.clock
    clock.running=false
    var s=c.state
    var w=s.living
    var ex=c.EXCHANGE.new(c)
    for id in c.life.states:
        check(C.voices.has(id) and V.visits.has(id) and C.greeting(s,id)!="","profile "+id)
    var bad=STATE.new()
    bad.living.objects.purse=1
    check(C.resolve(bad,"deed:lied",2) and C.attitude(bad,"innkeeper_wife")<0,"lie remembered")
    check(not C.resolve(bad,"deed:returned",3) and not C.resolve(bad,"deed:lied",3),"exclusive choice")
    bad.living.requests.fuel=20
    check(C.resolve(bad,"deed:refused",5) and not C.resolve(bad,"deed:kindling",6),"refusal")
    var hidden=STATE.new()
    hidden.mark("axe_found")
    c.ACTIONS.apply(hidden,"axe_keep")
    C.observe(hidden,8)
    check(C.attitude(hidden,"elder")==0 and not C.hear(hidden.living,"elder","axe_keep",7),"private decision")
    check(C.resolve(hidden,"tell:elder:axe_keep",10) and C.attitude(hidden,"elder")<0,"disclosure")
    var clock_start=1040
    clock.seek(clock_start+8)
    check(H.active(c,"purse"),"purse appears")
    w.objects.purse=1048
    var price=ex.price("innkeeper","stew",true)
    check(C.resolve(s,"deed:returned",1050) and s.count("bread")==1,"return reward")
    check(C.reputation(w)==0 and C.spread(w,"innkeeper_wife","innkeeper",1079)=="","not instant public knowledge")
    check(C.spread(w,"innkeeper_wife","innkeeper",1080)=="returned" and C.reputation(w)==2,"first report")
    check(C.spread(w,"innkeeper","elder",1109)=="" and C.spread(w,"innkeeper","elder",1110)=="returned","delay per hop")
    check(ex.price("innkeeper","stew",true)<price,"better trade")
    check(C.resolve(s,"aid:innkeeper",1111) and not C.resolve(s,"aid:innkeeper",1112),"aid once")
    clock.seek(1120)
    s.give("twigs")
    check(C.resolve(s,"deed:kindling",1120) and s.count("twigs")==0,"kindling delivered")
    var grain=ex.ledger("innkeeper").stock.grain
    clock.seek(1160)
    check(ex.ledger("innkeeper").stock.grain==grain-1,"argument reduces stock")
    clock.seek(1160)
    check(ex.ledger("innkeeper").stock.grain==grain-1,"no replay")
    var a=c.life.states.elder
    var b=c.life.states.innkeeper
    a.activity=&"lend_hand"
    check(c.village.cooperate("elder|innkeeper",a,b,1160)!="" and c.village.cooperate("elder|innkeeper",a,b,1160)=="","bounded partnership")
    var old=s.health-5
    s.health=old
    c.travel.active_world.player.position=c.travel.active_world.get_node("ChapterWorld").markers.home_water.position
    H.apply(c,"water")
    H.apply(c,"water")
    check(s.health==old+3 and int(clock.absolute_minutes)==1164,"well time and cooldown")
    check(c.save_game(),"V6 write")
    var stored=s.pack().duplicate(true)
    var image=S.read(false,"manual")
    check(not image.is_empty() and image.people.size()==9,"decode all residents")
    check(await c.load_game(false,"manual"),"restore")
    clock.running=false
    check(stored==c.state.pack(),"restore world, state, markets, memory")
    check(int(clock.absolute_minutes)==1164 and c.life.states.elder.scene==&"inn","time and visit restored")
    check(not C.resolve(c.state,"deed:returned",1164),"no reload reward")
    s=c.state
    w=s.living
    ex=c.EXCHANGE.new(c)
    clock.seek(1440+555)
    s.give("scrap")
    check(not C.resolve(s,"repair_order:herbalist_brother",1995),"stranger denied")
    s.relate("herbalist_brother",1)
    var before=s.money
    check(C.resolve(s,"repair_order:herbalist_brother",1996) and s.money==before+3 and s.count("scrap")==0,"paid repair")
    s.give("scrap")
    check(not C.resolve(s,"repair_order:herbalist_brother",1997),"single repair")
    clock.seek(1440+870)
    await frames(26)
    check(H.active(c,"barrel") and V.weather(2310,17).wet>.17,"weather event")
    check(root.get_node("AmbientDirector").mixer._bed_key=="rain","rain soundtrack")
    s.choose("wolves","bypass")
    s.mark("wolves_clear")
    C.observe(s,2310)
    check(not V.condition(s,"wolves_clear",2310),"no omniscient elder")
    check(C.resolve(s,"tell:elder:wolves_bypass",2311),"notify elder")
    clock.seek(1440+1220)
    check(w.requests.get("watch",0)>2660,"watch after report")
    for minute in [2880+720,4320+620,5760+990]:
        clock.seek(minute)
        for station in ["bench","fire","herbs"]:
            if w.requests.get(station,0)<=minute:continue
            for key in s.ECON.craft.recipes:
                if s.ECON.craft.recipes[key].station==station:
                    check(ex.plan("craft",key).error.begins_with("Место занято"),station+" in use")
                    break
    clock.seek(7*1440+1200)
    for name in V.events:check(w.events.has(name),"calendar "+name)
    check(w.events.purse==1048,"unique find")
    check(c.save_game() and not S.read(false,"manual").is_empty(),"late save")
    var malformed=w.duplicate(true)
    malformed.known.elder.returned=0
    check(not C.valid(malformed),"chronology validation")
    check(FileAccess.get_sha256(path)==hash54,"old source intact after new saves")
    print("LIVING ",count," checks ",failures," failed")
    quit(int(failures>0))
