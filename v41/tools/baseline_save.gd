extends SceneTree
# Run on original code in a new, temporary HOME only.
func _initialize():call_deferred("run")
func run():
    var c=root.get_node("ChapterI")
    if c.SAVE.path(false,"manual")!="user://chapter_i/normal/manual.save" or c.SAVE.exists(false) or c.SAVE.exists(false,"checkpoint"):
        push_error("Expected a clean original profile")
        quit(1)
        return
    await c.start_new()
    var ok=c.save_game() and c.save_game("checkpoint")
    print("LEGACY manual and checkpoint ",ok)
    quit(0 if ok else 1)
