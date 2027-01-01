extends SceneTree
func _initialize():call_deferred("run")
func run():
    var c=root.get_node("ChapterI")
    if c.SAVE.VERSION!=4 or c.SAVE.exists(false) or c.SAVE.exists(false,"checkpoint"):
        quit(1)
        return
    await c.start_new()
    c.life.clock.running=false
    var ok=c.save_game("checkpoint")
    c.state.prepare(4)
    c.state.invest({"lore":1,"perception":1})
    c.state.give("road_knife")
    c.state.equip("road_knife")

    ok=ok and c.save_game()
    print("V5.2 fixture ",ok," ",c.state.items," ",c.state.equipment," stage ",c.state.stage())
    quit(0 if ok else 1)
