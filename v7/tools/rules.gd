extends SceneTree
const B=preload("res://scripts/tactics/battle.gd")
const S=preload("res://scripts/chapter/chapter_state.gd")
const AI=preload("res://scripts/tactics/brain.gd")
var checks=0
var errors=0
func check(value,title):
    checks+=1
    if not value:
        errors+=1
        print("FAIL ",title)
func _initialize():
    var s=S.new()
    var b=B.new(s)
    var h=b.units.hans
    print(b.active," ",h.ap)
    check(b.actor().initiative>=h.initiative,"queue")
    check(not b.clear(Vector2i(0,1),Vector2i(2,1)),"blocked")
    check(b.clear(Vector2i(0,3),Vector2i(4,3)),"clear")
    while b.active!="hans":b.resolve(AI.decide(b))
    var t=b.units.wolf_a
    h.cell=Vector2i(1,3)
    t.cell=Vector2i(2,3)
    b.units.wolf_b.cell=Vector2i(7,1)
    check(not b.preview("move",t.cell).ok,"occupied")
    var p=b.preview("move",Vector2i(1,4))
    check(p.ok and p.cost==1 and b.resolve(p) and h.ap==5 and "poison" in h.states,"move and poison")
    check(not b.resolve(p) and h.ap==5,"stale")
    h.hp=50
    b.bag={"tincture":1,"club":1,"shield":1}
    var potion=b.preview("item","tincture")
    check(b.resolve(potion) and h.hp==50+b.catalog.data.potion_heal and not h.states and not b.potions and not b.resolve(potion),"heal once")
    check(b.resolve(b.preview("swap","club")) and h.weapon=="club" and h.ap==2,"switch")
    check(not b.preview("heavy",t.id).ok and b.preview("quick",t.id).ok,"budget")
    var light=b.damage_preview(h,t,"attack",h.cell)
    t.armor+=4
    check(b.damage_preview(h,t,"attack",h.cell).low==light.low-4,"armor")
    t.cell=Vector2i(2,2)
    h.weapon="bow"
    var cover=b.damage_preview(h,t,"attack",h.cell)
    t.cell=Vector2i(3,2)
    check(cover.cover and cover.chance<b.damage_preview(h,t,"attack",h.cell).chance,"cover")
    b.night=true
    check(b.sight(h)==5,"dark")
    b.worn.off_hand="lantern"
    check(b.sight(h)==9,"light")
    b.apply_state(h,"stun")
    b.apply_state(h,"bleed")
    var hp=h.hp
    b.tick(h)
    check(h.ap==3 and h.hp==hp-4,"stun bleed")
    h.states.erase("stun")
    b.apply_state(h,"stun")
    check(not h.states.has("stun"),"immunity")
    b.apply_state(h,"slow")
    check(b.cost(h,Vector2i(2,3))==2,"slow")
    t.hp=70
    b.strike(h,t,{"key":"attack","chance":100,"crit":100,"low":10,"high":10})
    check(t.hp==54,"critical")
    h.cell=Vector2i(0,4)
    check(b.resolve(b.preview("retreat")) and b.result=="retreated","withdraw")
    var start=Time.get_ticks_msec()
    for kind in ["wolves","men","forest"]:
        for tool in ["travel","road_knife","sword","spear","club","bow","hatchet"]:
            var results={}
            for i in 10:
                s.development={} if i%2==0 else {"strength":2,"will":1,"vigor":1,"edge":1}
                s.equipment={}
                if tool=="bow":s.development.agility=1
                if tool=="sword":s.development.strength=1
                s.health=s.max_health
                s.items={"tincture":1}
                if tool!="travel":
                    s.items[tool]=1
                    s.equipment.main_hand=tool
                b=B.new(s,kind,{"night":i>5,"mist":float(i>7)},i+1)
                while not b.result and b.actions<400:
                    var plan=AI.decide(b,b.active=="hans")
                    if not plan.ok or not b.resolve(plan):
                        print(plan)
                        quit(1)
                        return
                check(b.result in ["victory","defeat","retreated"] and b.round<=60,"termination "+str([kind,tool,i]))
                results[b.result]=results.get(b.result,0)+1
            print(kind," ",tool," ",results)
    print("210 simulations ms ",Time.get_ticks_msec()-start," checks ",checks," errors ",errors)
    quit(int(errors>0))
