extends "res://scripts/tactics/field.gd"
const FIGHTER=preload("res://scripts/tactics/fighter.gd")
const STATS=preload("res://scripts/rpg/hans_stats.gd")
const ITEMS=preload("res://scripts/rpg/item_catalog.gd")
const CATALOG=preload("res://scripts/combat/combat_catalog.gd")
var catalog=CATALOG.new()
var rng=RandomNumberGenerator.new()
var order=[]
var round=0
var active=""
var result=""
var actions=0
var log=[]
var bag={}
var potions:int:
    get:return int(bag.get("tincture",0))
var scenario=""
var serial=0
func _init(state,kind="wolves",weather={},seed_value=-1):
    if seed_value<0:rng.randomize()
    else:rng.seed=seed_value
    scenario=kind
    build=state.development.duplicate()
    worn=state.equipment.duplicate()
    bag=state.items.duplicate()
    kit.effect=state.economy.effect
    rain=weather.get("wet",0)>rules.wet
    night=weather.get("night",false)
    fog=weather.get("mist",0)>rules.mist
    catalog.data.units.hans.merge(state.stats().total,true)
    catalog.data.potion_heal=state.stats().heal
    spawn("hans","hans","Ганс",worn.get("main_hand","travel"),cfg.start[0],cfg.start[1])
    units.hans.hp=state.health
    for spec in cfg.encounters[kind]:spawn.callv(spec)
    advance()
func spawn(id,kind,title,tool,x,y):
    var u=FIGHTER.new(catalog.data.units[kind],{"id":id,"kind":kind,"team":int(kind!="hans"),"row":"front","lane":0})
    u.cell=Vector2i(x,y)
    u.name=title
    u.serial=units.size()
    u.weapon=tool
    if kind=="mercenary":
        u.max_hp=int(rules.human_health)
        u.hp=u.max_hp
        u.armor=int(rules.human_armor)
    units[id]=u
func actor():return units.get(active)
func enemies(u):return units.values().filter(func(t):return t.team!=u.team and t.alive())
func note(s):
    log.append(s)
    if log.size()>80:log.pop_front()
func finish():
    if result!="":return true
    if not units.hans.alive():result="defeat"
    elif enemies(units.hans).is_empty():result="victory"
    return result!=""
func apply_state(u,id):
    if u.locks.get(id,0)>0 or (u.kind=="spirit" and id in ["poison","bleed","stun"]):return
    u.states[id]=int(cfg.states[id][1])
    if id=="stun":u.locks[id]=int(rules.immunity)
    note(u.name+" · "+cfg.states[id][0])
func tick(u):
    for key in u.locks:u.locks[key]-=1
    for key in ["guard","dodge","counter"]:u.states.erase(key)
    for key in ["poison","bleed"]:
        if u.states.has(key):
            var amount=int(rules[key])
            u.hp=maxi(0,u.hp-amount)
            note("%s · %s −%d" % [u.name,cfg.states[key][0],amount])
    u.used_step=false
    u.ap=int(rules.ap if u.team==0 else rules.enemy_ap)
    if u.team==0:u.ap+=int(build.get("endurance",0)/rules.stamina_per_ap)
    if u.states.has("stun"):u.ap-=int(rules.stun_loss)
    if u.states.has("fatigue"):u.ap-=maxi(0,int(rules.fatigue_loss)-int(u.team==0 and build.has("vigor"))*int(rules.vigor_resist))
    u.ap=maxi(int(rules.ap_floor),u.ap)
func advance():
    while not finish():
        if order.is_empty():
            round+=1
            if round>rules.max_round:
                result="retreated"
                note("Тропа скрылась в тумане.")
                return
            var living=units.values().filter(func(u):return u.alive())
            living.sort_custom(func(a,b):return a.initiative>b.initiative if a.initiative!=b.initiative else a.serial<b.serial)
            for u in living:
                order.append(u.id)
                u.waited=false
            note("Раунд %d" % round)
        active=order.pop_front()
        var u=actor()
        if not u.alive():continue
        if not u.waited:tick(u)
        if u.alive():return
func end(u,delay=false):
    if delay:
        order.append(u.id)
        u.waited=true
    else:
        for key in u.states.keys():
            if key in ["guard","dodge","counter"]:continue
            if key=="fatigue" and u.locks.get("tired_now",0)>0:continue
            u.states[key]-=1
            if u.states[key]<=0:u.states.erase(key)
    advance()
func targets(action):
    if finish():return []
    return enemies(actor()).filter(func(t):return preview(action,t.id).ok).map(func(t):return t.id)
func price(u,key):
    if cfg.strikes.has(key):return maxi(int(rules.minimum_cost),int(weapon(u).cost+cfg.strikes[key][1]))
    var n=int(cfg.support[key][1])
    if u.team==0 and key=="guard" and build.has("guard"):n-=int(rules.guard_discount)
    return n
func swap_choices():
    var list=[]
    for k in bag:
        if k in ITEMS.WEAR and (k in cfg.weapons or ITEMS.WEAR[k].slot=="off_hand") and ITEMS.qualified(k,build) and k not in worn.values():list.append(k)
    if worn.has("main_hand"):list.append("travel")
    if worn.has("off_hand"):list.append("empty")
    return list
func items():
    return bag.keys().filter(func(k):return bag[k]>0 and k in cfg.cures)
func refresh_stats():
    var hero=units.hans
    var data=STATS.calculate(worn,ITEMS.ECON.goods.get(kit.effect,{}).get("buff",{}),build)
    for key in STATS.NAMES:hero.set(key,data.total[key])
    hero.weapon=worn.get("main_hand","travel")
func fail(reason):
    return {"ok":false,"reason":reason}
func preview(key,target=""):
    if result!="" or actor()==null:return fail("Бой завершён")
    var u=actor()
    var row=cfg.strikes.get(key,cfg.support.get(key,[]))
    if not row:return fail("Неизвестное действие")
    var unlock=6 if key in cfg.strikes else 3
    if row.size()>unlock and (u.team!=0 or not build.has(row[unlock])):return fail("Требуется навык")
    var p={"ok":true,"key":key,"who":active,"target":target,"cost":price(u,key),"path":[],"serial":serial}
    if key in cfg.strikes:
        var t=units.get(target)
        if not t or not t.alive() or t.team==u.team:return fail("Выберите противника")
        var origin=u.cell
        if not in_range(u,origin,t):
            if key!="attack" or u.team!=0:return fail("Вне досягаемости или за преградой")
            var path=approach(u,t)
            p.path=path.path
            if not p.path:
                p.key="brace"
                p.cost=u.ap
                return p
            origin=p.path.back()
            if not path.arrives or path.cost+p.cost>u.ap:
                p.key="pursue"
                p.cost=path.cost
                return p
            p.cost+=path.cost
        if p.cost>u.ap and key=="attack" and u.team==0:
            p.key="brace"
            p.cost=u.ap
            return p
        p.merge(damage_preview(u,t,key,origin))
    elif key=="move":
        if not target is Vector2i or target==u.cell:return fail("Укажите свободную клетку")
        var path=routes(u,u.ap+int(rules.step_discount)).get(target)
        if not path:return fail("Путь закрыт или слишком далеко")
        p.path=path.path
        p.cost=path.cost
        if u.team==0 and build.has("step") and not u.used_step:p.cost=maxi(1,p.cost-int(rules.step_discount))
    elif key=="item":
        if u.team!=0 or target not in items():return fail("Нет такого запаса")
        var item=ITEMS.describe(target,bag[target])
        var heal=int(item.get("heal",0))
        if target=="tincture":heal=catalog.data.potion_heal
        elif heal and build.has("lore"):heal+=int(rules.lore_extra)
        if target in ["bread","ration","stew","porridge","brew"] and build.has("hearth"):heal+=int(rules.hearth_extra)
        p.heal=mini(heal,u.max_hp-u.hp)
        if not p.heal and not cfg.cures[target].any(func(k):return u.states.has(k)) and (not item.get("buff",{}) or kit.effect==target):return fail("Сейчас не поможет")
    elif key=="swap":
        if u.team!=0 or target not in swap_choices():return fail("Нет подходящей замены")
    elif key=="retreat":
        if u.cell.x!=(0 if u.team==0 else board[0].length()-1):return fail("Отойдите к своему краю поля")
    elif key=="wait":
        if u.waited or order.is_empty() or u.ap<=p.cost:return fail("Уже ждали или некому уступить ход")
    elif key=="counter" and u.weapon=="bow":return fail("Для ответа смените лук")
    elif key in u.states:return fail("Стойка уже действует")
    if p.cost>u.ap:return fail("Нужно %d ОД" % p.cost)
    return p
func damage_preview(u,t,key,origin):
    var w=weapon(u)
    var strike=cfg.strikes[key]
    var distance=dist(origin,t.cell)
    var covered=distance>1 and tile(t.cell)=="c"
    var chance=u.accuracy+w.hit+strike[3]
    var power=float(u.damage)*w.power*strike[2]
    var crit=w.crit+(rules.aim_crit if key=="aim" else 0)
    if u.states.has("weak"):power*=rules.weak
    if u.states.has("fear"):chance-=rules.fear
    if covered:chance-=rules.cover
    if distance>1:
        chance-=(distance-1)*rules.range_penalty
        if rain:chance-=rules.rain_hit
        if fog:chance-=rules.fog_hit
        if night and u.kind in ["hans","mercenary"] and not (u.team==0 and (worn.get("off_hand")=="lantern" or kit.effect=="torch")):chance-=rules.dark_hit
    if u.weapon=="spear" and distance==1:chance-=rules.spear_close
    if t.states.has("dodge"):chance-=rules.dodge
    if u.kind=="wolf":
        if units.values().any(func(a):return a!=u and a.kind=="wolf" and a.alive() and dist(a.cell,t.cell)==1):chance+=rules.pack;power+=rules.flank
        if t.hp<t.max_hp*rules.wolf_hunt:chance+=rules.pack
    if t.kind in ["spirit","beast"] and u.team==0:
        if kit.effect=="torch":power*=rules.magic_fire
        elif t.kind=="spirit":power*=rules.spirit_physical
    var armor=maxi(0,int(t.armor+(rules.cover_armor if covered else 0)-w.pierce-strike[4]))
    var guard=1.0
    if t.states.has("guard"):guard=rules.shield_guard if t.team==0 and worn.get("off_hand")=="shield" else rules.guard
    var low=maxi(1,roundi((power*(1-rules.spread)-armor)*guard))
    var high=maxi(low,roundi((power*(1+rules.spread)-armor)*guard))
    return {"chance":clampi(int(chance),int(rules.min_hit),int(rules.max_hit)),"low":low,"high":high,"crit":int(crit),"cover":covered,"armor":armor}
func resolve(p):
    if not p.get("ok",false) or p.serial!=serial or p.who!=active or result!="":return false
    serial+=1
    actions+=1
    var u=actor()
    u.ap-=p.cost
    var key=p.key
    for q in p.path:
        u.cell=q
        if tile(q)=="v":apply_state(u,"poison")
        if tile(q)=="f":
            u.hp=maxi(0,u.hp-int(rules.burn))
            note(u.name+" · ожог −%d" % rules.burn)
        if finish() or not u.alive():break
    if finish():return true
    if not u.alive():advance();return true
    if key in cfg.strikes:
        strike(u,units[p.target],p)
        if key=="heavy":
            apply_state(u,"fatigue")
            u.locks.tired_now=1
    else:
        match key:
            "move","pursue":
                u.used_step=true
                note(u.name+" · шагов %d" % p.path.size())
            "brace":
                # Intentional fallback for the basic attack when only a partial turn remains.
                note(u.name+" · бережёт силы")
                u.states.erase("fatigue")
            "item":
                var k=p.target
                bag[k]-=1
                if not bag[k]:bag.erase(k)
                u.hp+=p.heal
                for effect in cfg.cures[k]:u.states.erase(effect)
                if ITEMS.ECON.goods.get(k,{}).get("buff",{}):kit.effect=k;refresh_stats()
                note(ITEMS.describe(k,1).name+" · +%d" % p.heal)
            "swap":
                var k=p.target
                if k in ["travel","empty"]:worn.erase("main_hand" if k=="travel" else "off_hand")
                else:worn[ITEMS.WEAR[k].slot]=k
                refresh_stats()
                note("Снаряжение · "+weapon(u).title)
            "rally":
                for k in ["weak","fear","fatigue"]:u.states.erase(k)
                note("Ганс собрался с духом")
            "guard","dodge","counter":apply_state(u,key)
            "retreat":
                if u.team==0:result="retreated"
                else:u.fled=true;note(u.name+" бежит")
            "wait":note(u.name+" выжидает")
    if not finish() and (not u.alive() or key in ["end","wait","pursue"] or u.ap==0):end(u,key=="wait")
    return true
func strike(u,t,p):
    if rng.randi_range(1,100)>p.chance:
        note(u.name+" · промах")
        return
    var crit=rng.randi_range(1,100)<=p.crit
    var damage=roundi(rng.randi_range(p.low,p.high)*(rules.critical if crit else 1))
    t.hp=maxi(0,t.hp-damage)
    note("%s → %s  −%d%s" % [u.name,t.name,damage," !" if crit else ""])
    if not t.alive():return
    var weapon_effect=weapon(u).get("proc","")
    var roll=rules.heavy_proc if p.key=="heavy" else (rules.wolf_proc if u.kind=="wolf" else rules.proc)
    if u.kind=="spirit":
        roll=rules.enemy_fear-build.get("will",0)*rules.will_resist-int(build.has("resolve"))*rules.resolve_resist
    if cfg.strikes[p.key].size()>7:apply_state(t,cfg.strikes[p.key][7])
    elif weapon_effect!="" and rng.randi_range(1,100)<=roll:apply_state(t,weapon_effect)
    if t.states.has("counter") and dist(u.cell,t.cell)==1:
        t.states.erase("counter")
        var back=maxi(1,roundi((t.damage-u.armor)*rules.counter))
        u.hp=maxi(0,u.hp-back)
        note("Ответ · −%d" % back)
