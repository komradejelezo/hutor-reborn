extends SceneTree
func _initialize():call_deferred("run")
func run():
    var c=root.get_node("ChapterI")
    if c.SAVE.VERSION!=2 or c.SAVE.exists(false) or c.SAVE.exists(false,"checkpoint"):
        quit(1)
        return
    await c.start_new()
    c.life.clock.running=false
    var ok=c.save_game("checkpoint")
    # Produce a richer fixture via V4.1's chapter rules and its own disk writer.
    c.state.prepare(4)
    ok=ok and c.save_game()
    print("V4.1 fixture ",ok," ",c.state.items," stage ",c.state.stage())
    quit(0 if ok else 1)
