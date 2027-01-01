extends SceneTree
const STATE=preload("res://scripts/chapter/chapter_state.gd")
const RULES=preload("res://scripts/rpg/progression.gd")
const ACTIONS=preload("res://scripts/chapter/chapter_actions.gd")
var passed:=0
var failed:=0
func check(ok:bool,label:String):
    if ok:passed+=1
    else:failed+=1
    print("PASS: " if ok else "FAIL: ",label)
func _initialize():
    var s:=STATE.new()
    check(s.level()==1 and s.points()==0 and s.experience()==0 and s.stats().total==s.STATS.base(),"fresh baseline")
    check(not s.invest({"strength":1}),"no free point")
    for tuple in [["night",60,2],["axe_decided",80,2],["investigation",155,2],["herbs_done",220,3],["ban_known",280,4],["wolves_clear",340,4],["camp_done",410,4],["diary_found",450,4],["finale",540,5]]:
        var key:String=tuple[0]
        check(s.mark(key) and s.experience()==tuple[1] and s.level()==tuple[2],key)
        check(not s.mark(key) and s.experience()==tuple[1],"repeat "+key)
    for quest in s.SIDES:
        var before:=s.experience()
        check(s.mark(quest[3]) and not s.mark(quest[3]) and s.experience()==before+30,quest[3])
    check(s.experience()==660 and s.points()==8 and s.level()==5,"cap retains surplus")
    var initial:=s.pack()
    for id in RULES.ATTRS.keys()+RULES.SKILLS.keys():
        var fixture:=STATE.new()
        check(fixture.unpack(initial),"restore "+id)
        var draft:={id:1}
        var preview:=fixture.planned(draft)
        check(fixture.pack()==initial and fixture.invest(draft) and fixture.stats()==preview,"atomic preview "+id)
        var effect:Dictionary=RULES.bonuses(draft)
        for stat in effect:
            var stats:=fixture.stats()
            var actual:int=stats.total.get(stat,stats.get(stat,0))
            var base:int=s.stats().total.get(stat,s.stats().get(stat,0))
            check(actual==base+effect[stat] and fixture.points()==7,id+" "+stat)
        if RULES.SKILLS.has(id):check(not fixture.invest(draft),"no duplicate "+id)
    for bad in [{"bad":1},{"strength":-1},{"edge":2},{"will":4},{"will":1.5},{"will":3,"strength":3,"agility":3}]:
        check(not s.invest(bad) and s.pack()==initial,"reject "+str(bad))
    s.health=70
    check(s.invest({"strength":2,"will":1,"endurance":1,"intellect":1,"survival":1,"lore":1,"step":1}),"mixed build")
    check(s.health==78 and s.max_health==116 and s.points()==0,"missing HP conserved")
    check(s.stats().total=={"health":116,"damage":30,"initiative":14,"armor":5,"accuracy":91},"mixed totals")
    s.health=25
    s.give("tincture")
    check(ACTIONS.apply(s,"tincture").ok and s.health==67,"42 point tincture")
    var loaded:=STATE.new()
    check(loaded.unpack(s.pack()) and loaded.stats()==s.stats() and not loaded.mark("wolves_clear") and loaded.points()==0,"earned once after load")
    for option in ["fight","bait","bypass"]:
        var branch:=STATE.new()
        if option=="fight":branch.mark("wolves_clear");branch.choose("wolves","fight")
        else:
            branch.give("bait")
            ACTIONS.apply(branch,option)
        check(branch.experience()==60 and not branch.mark("wolves_clear"),"equal XP "+option)
    print("RESULT: %d progression checks passed, %d failed" % [passed,failed])
    quit(int(failed>0))
