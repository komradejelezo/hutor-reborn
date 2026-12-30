extends SceneTree

func _initialize() -> void:
    check.call_deferred()

func key(demo, code: Key) -> void:
    var event := InputEventKey.new()
    event.keycode = code
    event.pressed = true
    demo._unhandled_key_input(event)

func check() -> void:
    var demo = load("res://Clearing.tscn").instantiate()
    root.add_child(demo)
    demo.set_process(false)
    var scenes := {}
    for i in range(3):
        key(demo, KEY_1 + i)
        assert(demo.style == i)
        assert(demo.hero.texture.get_size() == Vector2(1536,384))
        for j in range(3):
            var frames := {}
            assert(demo.hour == j)
            assert(demo.get_node("Glade").texture.get_size()==Vector2(960,540))
            scenes[demo.get_node("Glade").texture.resource_path] = true
            key(demo,KEY_SPACE)
            for f in range(192):
                demo._process(.05)
                frames[demo.hero.frame] = true
            assert(frames.size() == 64 and demo.hero.position == demo.START)
            key(demo,KEY_T)
    assert(scenes.size()==9)
    for direction in ["ui_left","ui_up","ui_right","ui_down"]:
        Input.action_press(direction)
        demo.location=Vector2(494,390)
        demo._process(.25)
        assert(not demo.automatic and demo.hero.position!=Vector2(494,390))
        Input.action_release(direction)
    key(demo,KEY_TAB)
    demo._process(0)
    assert(demo.camera.zoom == Vector2(2,2))
    print("PASS • 9 scenes, 64 poses per scene, closed tour, manual walk, zoom")
    quit()
