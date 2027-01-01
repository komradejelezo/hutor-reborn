extends RefCounted
const C=preload("res://scripts/living/community.gd")
static var props:=C.read("objects")
const TIMES={"water":4,"seat":25,"yard":20,"barrel":4,"stove":10,"warming":12,"campfire":18}
const RECOVERY={"water":3,"seat":3,"yard":3,"barrel":2,"stove":5,"warming":3,"campfire":8}

static func install(layer:Node) -> void:
    for key in props:
        var spec=props[key]
        if spec[0]!=layer.scene_id:continue
        layer.anchored("home_"+key,spec[2],spec[1])
    if layer.scene_id=="logging_camp":
        layer.point("home_campfire","Развести костёр из хвороста",Vector2(475,954))
        var ring=layer.markers.home_campfire
        layer.object_art(ring,load("res://assets/environment/krivaya_sosna/objects/logs.png"),Vector2(0,-6),.35)
        var flame=AnimatedSprite2D.new()
        flame.name="Flame"
        flame.sprite_frames=load("res://assets/environment/fire_frames.tres")
        flame.position=Vector2(0,-28)
        ring.add_child(flame)
        flame.play()
        var glow=PointLight2D.new()
        glow.texture=load("res://assets/roots/halo.png")
        glow.energy=.9
        glow.texture_scale=1.4
        glow.color=Color("f5ae63")
        flame.add_child(glow)

static func active(c:Node,id:String) -> bool:
    var w=c.state.living
    var t=int(c.life.clock.absolute_minutes)
    match id:
        "barrel":return w.requests.get("water",0)>t
        "purse":return w.requests.get("purse",0)>t and not w.objects.has("purse")
        "crate":return w.requests.get("scraps",0)>t and w.objects.get("crate",-1)<w.events.get("caravan",0)
    return true

static func near(c:Node,id:String) -> bool:
    var w=c.travel.active_world
    if not is_instance_valid(w) or not w.has_node("ChapterWorld"):return false
    var m=w.get_node("ChapterWorld").markers.get("home_"+id)
    return is_instance_valid(m) and active(c,id) and w.player.global_position.distance_to(m.global_position)<=m.reach+3

static func interact(c:Node,id:String) -> void:
    if not near(c,id):return
    var s=c.state
    if id in ["fire","bench","herbs"]:
        c.ui.exchange("craft")
        c.ui.panel.choose(s.ECON.craft.stations.keys().find(id))
        return
    if id=="supper":
        c.ui.inventory()
        return
    var order="home:"+id
    var text=""
    var label=""
    match id:
        "rack":
            if s.living.objects.has("loan"):
                text="У склада есть зарубка о залоге."
                label="Вернуть молоток и забрать 3 монеты."
            else:
                text="Залог за молоток вернут здесь же."
                label="Оставить 3 монеты и взять молоток."
        "crate":
            text="Под крышкой лежит железная стружка с телеги."
            label="Взять обрезки."
        "purse":
            text="Кожаный кошель с синей нитью. На поясе у хозяйки такой же шнур."
            label="Подобрать и спросить у хозяйки."
        _:
            text="Можно отдохнуть и восстановить до %d здоровья." % RECOVERY[id]
            label="%s · %d мин." % [("Потратить хворост" if id in ["stove","campfire"] else "Отдохнуть"),TIMES[id]]
    c.talk("Ганс",text,[[order,label,"Ганс оглядывается по сторонам."]])

static func apply(c:Node,id:String) -> void:
    if not near(c,id):return
    var s=c.state
    var objects=s.living.objects
    var t=int(c.life.clock.absolute_minutes)
    var result=""
    match id:
        "rack":
            if objects.has("loan"):
                if s.count("hammer")<1:c.ui.notice("Сначала принесите молоток.");return
                objects.erase("loan")
                s.money+=3
                s.take("hammer")
                result="Залог возвращён · 3 монеты"
            else:
                if s.money<3:c.ui.notice("Для залога нужны 3 монеты.");return
                s.money-=3
                objects.loan=t
                s.give("hammer")
                result="Получен молоток под залог"
        "purse":
            objects.purse=t
            result="Кошель с синей нитью · поговорите с хозяйкой"
        "crate":
            objects.crate=t
            s.give("scrap")
            result="Лом железа ×1"
        _:
            if not TIMES.has(id):return
            if objects.get(id,0)>t:c.ui.notice("Ещё рано. Вернитесь через %d мин." % (objects[id]-t));return
            if id in ["campfire","stove"] and not s.take("twigs"):c.ui.notice("Нужна связка хвороста.");return
            var audio=c.get_node("/root/AmbientDirector")
            if audio._audio_allowed():
                audio.mixer.play_detail("water" if id in ["water","barrel"] else "wood",c.travel.active_world.player.global_position,"outdoor" if c.travel.active_id==&"" else "interior")
            objects[id]=t+TIMES[id]+90
            var hp:int=s.health
            s.health=mini(s.max_health,hp+RECOVERY[id])
            c.life.clock.seek(c.life.clock.absolute_minutes+TIMES[id])
            result="Прошло %d мин.  ·  Здоровье +%d" % [TIMES[id],s.health-hp]
    s.changed.emit()
    c.ui.notice(result)
