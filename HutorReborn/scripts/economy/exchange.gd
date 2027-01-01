extends RefCounted
## Each confirmation rechecks the same rules as the preview. No pending transaction
## is serialised. Commit the whole item/cash diff before notifying any listeners.
const DB=preload("res://scripts/economy/data.gd")
var c:Node
var s:RefCounted
var committing:=false

func _init(chapter:Node):
    c=chapter
    s=c.state

func now() -> int:
    return int(c.life.clock.absolute_minutes)

func open(id:String) -> bool:
    if not DB.market.shops.has(id) or c.busy or c.travel.busy:return false
    var r=c.life.states.get(StringName(id))
    if not r or not r.actor.is_inside_tree() or r.actor.has_meta("chapter_reserved"):return false
    var scene=String(c.travel.active_id)
    if scene=="":scene="village"
    var block=r.schedule.blocks[c.life._block_index(r.schedule)]
    if String(r.scene)!=scene or String(block.scene)!=scene or r.activity==&"rest_night":return false
    if block.activities[0].id=="rest_night":return false
    # Points of contact can be on the customer side of a counter.
    var contact=r.actor.get_node("Interaction")
    var player=c.travel.active_world.player.global_position
    return contact.global_position.distance_to(player)<=contact.reach or r.actor.global_position.distance_to(player)<=contact.reach

func ledger(id:String) -> Dictionary:
    var template=DB.market.shops[id]
    var period:=floori(now()/DB.market.refresh_minutes)
    var row:Dictionary=s.economy.shops.get(id,{})
    if row.get("period",-1)<period:
        row={"period":period,"money":int(template.money),"stock":{}}
        for key in template.stock:row.stock[key]=int(template.stock[key])
        s.economy.shops[id]=row
    return row

func price(id:String,key:String,buy:bool) -> int:
    var cfg=DB.market
    var value:int=s.item(key).value
    var favor:float=clampf(s.COMMUNITY.attitude(s,id),-cfg.trust_limit,cfg.trust_limit)*cfg.trust_step
    var ask:=maxi(cfg.minimum_buy,ceili(value*(cfg.ask-favor)))
    return ask if buy else mini(ask-1,maxi(cfg.minimum_sell,floori(value*(cfg.bid+favor))))

func trade(id:String,key:String,buy:bool,n:int,commit:=false) -> String:
    if committing or c.state!=s or not open(id):return "Торговец недоступен."
    var item:Dictionary=s.item(key)
    if item.is_empty() or item.story or item.value<=0:return "Важная вещь. Торг запрещён."
    var row:=ledger(id)
    if n<1 or n>999:return "Проверьте количество."
    if not buy:
        if s.count(key)-int(key in s.equipment.values())<n:return "Снимите вещь или уменьшите число."
        if key not in DB.market.shops[id].accept:return "Здесь такое не покупают."
    elif row.stock.get(key,0)<n:return "Товара не хватает."
    var cost:=price(id,key,buy)*n
    if buy and cost>s.money:return "Не хватает монет."
    if not buy and cost>row.money:return "У торговца мало монет."
    if commit:
        committing=true
        var delta:=n if buy else -n
        row.stock[key]=row.stock.get(key,0)-delta
        row.money+=delta*price(id,key,buy)
        s.money+=-cost if buy else cost
        add(key,delta)
        s.changed.emit()
        committing=false
    return ""

func add(key:String,n:int) -> void:
    var total:int=s.count(key)+n
    if total==0:s.items.erase(key)
    else:s.items[key]=total

func visible_spot(id:String) -> bool:
    var spot=DB.spots[id]
    if spot.hidden and not s.development.get("perception",0):return false
    var ready:int=s.economy.depleted.get(id,-1)
    return ready<0 or (ready>0 and now()>=ready)

func plan(kind:String,id:String) -> Dictionary:
    var craft=DB.craft
    var d=s.development
    var p={"needs":{},"tool":"","quantity":1,"minutes":0,"output":"","wage":0,"error":"","place":""}
    var reduction:int=0
    match kind:
        "job":
            var job=DB.market.shops[id].job
            p.merge(job,true)
            p.wage=int(job.wage)
            if not open(id):p.error="Заказчик недоступен."
            elif s.economy.jobs.get(id,-1)==floori(now()/1440.0):p.error="На сегодня работа закончена."
            elif ledger(id).money<p.wage:p.error="У заказчика мало монет."
        "gather":
            var spot=DB.spots[id]
            p.merge(spot,true)
            p.output=spot.item
            p.quantity=int(spot.quantity)+int(d.get("survival",0)*craft.survival_extra)
            var pos:=Vector2(spot.x,spot.y)
            if not visible_spot(id):p.error="Здесь пока пусто."
            elif spot.area!=String(c.travel.active_id) or c.travel.active_world.player.position.distance_to(pos)>80:
                p.error="Подойдите ближе."
        "craft":
            var recipe=craft.recipes[id]
            p.merge(recipe,true)
            p.output=id
            var place=craft.stations[recipe.station]
            p.place=place[0]
            if recipe.station!="camp" and s.living.requests.get(recipe.station,0)>now():
                p.error="Место занято ещё %d мин." % (s.living.requests[recipe.station]-now())
            elif recipe.intellect>d.get("intellect",0):p.error="Требуется Интеллект +%d." % int(recipe.intellect)
            elif recipe.station!="camp":
                var w=c.travel.active_world
                var prop=w.get_node_or_null("Actors/Props/"+place[2])
                if place[1]!=String(c.travel.active_id) or not prop or prop.position.distance_to(w.player.position)>craft.reach:
                    p.error="Подойдите ближе · "+p.place
            reduction=int(d.get("agility",0)*craft.agility_percent)
            if recipe.station=="herbs":reduction+=int(d.get("lore",0)*craft.lore_percent)
        _:
            p.error="Неизвестное действие."
            return p
    if kind!="craft" or p.station=="bench":
        reduction+=int((d.get("strength",0)+d.get("endurance",0))*craft.physical_percent)
    p.minutes=maxi(1,ceili(p.minutes*(100-reduction)/100.0))
    if p.error=="" and p.tool!="" and s.count(p.tool)==0:p.error="Нужен инструмент."
    for key in p.needs:
        if p.error=="" and s.count(key)-int(key in s.equipment.values())<p.needs[key]:
            p.error="Не хватает материалов."
    return p

func perform(kind:String,id:String) -> Dictionary:
    if committing or s!=c.state or c.busy or c.travel.busy:return {}
    var p:=plan(kind,id)
    if p.error!="":return {}
    committing=true
    for key in p.needs:add(key,-int(p.needs[key]))
    if kind=="job":
        s.economy.jobs[id]=floori(now()/1440.0)
        ledger(id).money-=p.wage
        s.money+=p.wage
    else:
        add(p.output,p.quantity)
        if kind=="gather":
            s.economy.depleted[id]=now()+int(p.renew) if p.renew>0 else 0
    c.life.clock.seek(c.life.clock.absolute_minutes+p.minutes)
    s.changed.emit()
    committing=false
    return p

func consume(id:String) -> bool:
    if s!=c.state or committing or s.count(id)<1 or not DB.goods.has(id):return false
    var item=DB.goods[id]
    if not item.usable:return false
    if item.heal>0:
        if s.health>=s.max_health:return false
        s.health=mini(s.max_health,s.health+int(item.heal))
    else:
        if s.economy.effect==id:return false
        s.economy.effect=id
    add(id,-1)
    s.changed.emit()
    return true
