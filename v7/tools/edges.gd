extends SceneTree
const B=preload("res://scripts/tactics/battle.gd")
const S=preload("res://scripts/chapter/chapter_state.gd")
const AI=preload("res://scripts/tactics/brain.gd")
var count=0
var failed=0
func test(ok,msg):
    count+=1
    if not ok:failed+=1
    print("PASS " if ok else "FAIL ",msg)
func hero(b):
    while b.actor().team==1 and not b.result:b.resolve(b.preview("end"))
func _initialize():
    var s=S.new()
    s.items={"sword":1,"shield":1,"bow":1,"spear":1,"club":1}
    var b=B.new(s,"men",{},0)
    hero(b)
    var h=b.units.hans
    var foe=b.units.guard
    foe.cell=Vector2i(2,3)
    test(not b.preview("swap","bow").ok and not b.preview("swap","shield").ok and not b.preview("swap","sword").ok,"minimum attributes enforced")
    for k in ["rend","snare","rally"]:test(not b.preview(k,foe.id).ok,"lock "+k)
    b.build={"endurance":1,"agility":1,"strength":1,"edge":1,"eye":1,"resolve":1,"guard":1}
    for k in ["rend","snare","rally"]:test(b.preview(k,foe.id).ok,"unlock "+k)
    test(b.resolve(b.preview("swap","shield")) and h.armor==7,"shield with passive")
    test(b.resolve(b.preview("guard")) and h.ap==4,"discount")
    var guarded=b.damage_preview(foe,h,"attack",foe.cell)
    h.states.erase("guard")
    var full=b.damage_preview(foe,h,"attack",foe.cell)
    test(guarded.high<full.high*.5,"shield stance")
    test(b.resolve(b.preview("counter")),"counter ready")
    var strike={"key":"attack","chance":100,"crit":0,"low":1,"high":1}
    var hp=foe.hp
    b.strike(foe,h,strike)
    test(foe.hp<hp and not h.states.has("counter"),"single counter")
    hp=foe.hp
    b.strike(foe,h,strike)
    test(foe.hp==hp,"no second counter")
    b.apply_state(h,"fear")
    b.apply_state(h,"weak")
    b.apply_state(h,"fatigue")
    test(b.resolve(b.preview("rally")) and not h.states.has("fear") and not h.states.has("weak") and not h.states.has("fatigue"),"rally clears three states")
    b=B.new(s,"men",{},10)
    hero(b)
    h=b.units.hans
    var saved=h.ap
    test(b.resolve(b.preview("wait")) and b.order.back()=="hans","delayed")
    hero(b)
    test(h.ap==saved-1 and not b.preview("wait").ok,"no refresh on delay")
    test(b.resolve(b.preview("dodge")),"dodge")
    foe=b.units.guard
    var penalized=b.damage_preview(foe,h,"attack",foe.cell).chance
    h.states.clear()
    test(penalized<b.damage_preview(foe,h,"attack",foe.cell).chance,"evasion")
    test(not b.preview("retreat").ok,"edge required")
    test(not b.preview("move",Vector2i(1,1)).ok,"stone collision")
    b=B.new(s,"forest",{},11)
    var spirit=b.units.wisp
    for key in ["stun","bleed","poison"]:b.apply_state(spirit,key)
    test(not spirit.states,"immunity to physical states")
    h=b.units.hans
    var dim=b.damage_preview(h,spirit,"attack",h.cell).high
    b.kit.effect="torch"
    test(dim<b.damage_preview(h,spirit,"attack",h.cell).high,"torch")
    b=B.new(s,"wolves",{},12)
    var wolf=b.actor()
    wolf.hp=1
    wolf.cell=Vector2i(9,3)
    var plan=AI.decide(b)
    test(plan.key=="retreat" and b.resolve(plan) and wolf.fled,"wolf flees")
    var pair=b.units.wolf_b
    pair.cell=Vector2i(2,3)
    h=b.units.hans
    var solo=b.damage_preview(pair,h,"attack",pair.cell)
    wolf.fled=false
    wolf.cell=Vector2i(0,3)
    var pack=b.damage_preview(pair,h,"attack",pair.cell)
    test(pack.high>solo.high and pack.chance>solo.chance,"flank")
    h.hp=1
    b.strike(pair,h,strike)
    test(b.finish() and b.result=="defeat" and not b.preview("end").ok,"defeat terminal")
    b=B.new(s,"men",{},0)
    hero(b)
    h=b.units.hans
    h.cell=Vector2i(5,5)
    test(b.resolve(b.preview("move",Vector2i(6,5))) and h.hp==s.health-7,"fire")
    b.apply_state(h,"bleed")
    b.bag.dressing=1
    test(b.resolve(b.preview("item","dressing")) and not h.states.has("bleed") and not b.bag.has("dressing"),"crafted dressing spent")
    print("EDGES ",count," checks ",failed," failed")
    quit(int(failed>0))
