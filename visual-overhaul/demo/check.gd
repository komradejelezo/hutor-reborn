extends SceneTree

func _initialize() -> void:
    check.call_deferred()

func check() -> void:
    var demo = load("res://Clearing.tscn").instantiate()
    root.add_child(demo)
    demo.set_process(false)
    var frames := {}
    for i in range(384):
        demo._process(1.0 / 24)
        frames[demo.hero.frame] = true
    assert(frames.size() == 32)
    assert(demo.hero.position == Vector2(390,318))
    for direction in ["ui_left", "ui_up", "ui_right", "ui_down"]:
        Input.action_press(direction)
        var before: Vector2 = demo.hero.position
        demo.point = Vector2(492,370)
        demo._process(0.25)
        assert(not demo.tour)
        assert(demo.hero.position != before)
        assert(demo.hero.position == (Vector2(492,370) + demo.DIRECTIONS[demo.facing] * demo.SPEED * 0.25).round())
        Input.action_release(direction)
    for code in [KEY_SPACE, KEY_TAB]:
        var evt := InputEventKey.new()
        evt.keycode = code
        evt.pressed = true
        demo._unhandled_key_input(evt)
    demo._process(0)
    assert(demo.tour and demo.hero.position == Vector2(390,318))
    assert(demo.camera.zoom == Vector2(2,2))
    print("PASS 32 poses, closed route, manual input, reset and zoom")
    quit()
