extends Node2D

const STYLES := ["etched", "natural", "cinema"]
const HOURS := ["day", "dusk", "night"]
const VELOCITY := Vector2(42.24, 19.177) # 1.056 m per cycle at 32 px/m and 27° elevation
const AXES := [Vector2.DOWN, Vector2.RIGHT, Vector2.UP, Vector2.LEFT]
const LEGS := [1, 0, 3, 2]
const START := Vector2(428,337)
const STEP := 48 # 3 cycles of 16 animation poses
const PERIOD := STEP * 4
@onready var hero := $Hans
@onready var camera := $Camera2D
var style := 0
var hour := 0
var tick := 0.0
var take := -1
var automatic := true
var location := START
var direction := 1
var zoom := 1
var capture := ""

func _ready() -> void:
    for arg in OS.get_cmdline_user_args():
        if arg.begins_with("--movie="):
            style = STYLES.find(arg.get_slice("=",1))
            assert(style >= 0)
            take = 0
        if arg.begins_with("--shots="):
            capture = arg.trim_prefix("--shots=")
    lighting()

func lighting() -> void:
    $Glade.texture = load("res://art/%s-%s.png" % [STYLES[style],HOURS[hour]])
    hero.texture = load("res://art/hans-%s.png" % STYLES[style])
    hero.modulate = [Color.WHITE, Color(1,.92,.91), Color(.86,.96,1.12)][hour]
    DisplayServer.window_set_title("HUTOR   /   %s   /   %s" % [STYLES[style], HOURS[hour]])

func _unhandled_key_input(event: InputEvent) -> void:
    if not event.is_pressed() or event.is_echo() or take >= 0:
        return
    match event.keycode:
        KEY_1, KEY_2, KEY_3:
            style = event.keycode - KEY_1
            lighting()
        KEY_T:
            hour = (hour+1)%3
            lighting()
        KEY_TAB:
            zoom = zoom%3+1
        KEY_SPACE:
            tick = 0
            automatic = true
        KEY_ESCAPE:
            get_tree().quit()

func snapshot(path: String) -> void:
    var img := get_viewport().get_texture().get_image()
    assert(img.get_size()==Vector2i(960,540))
    var error := img.save_png(path)
    assert(error==OK)
    print(path, "   ", hero.position, "   ", hero.frame)

func _process(delta: float) -> void:
    var axis := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
    if take >= 0:
        var next := int(take / PERIOD) % 3
        if hour != next:
            hour = next
            lighting()
        tick = take % PERIOD
        if int(tick) == STEP and not capture.is_empty():
            var path := capture.path_join("%s-%s.png" % [STYLES[style],HOURS[hour]])
            RenderingServer.frame_post_draw.connect(snapshot.bind(path), CONNECT_ONE_SHOT)
        take += 1
    else:
        if not axis.is_zero_approx():
            automatic = false
            if absf(axis.x)>absf(axis.y):
                direction = 1 if axis.x > 0 else 3
            else:
                direction = 0 if axis.y > 0 else 2
            location = (location+AXES[direction]*VELOCITY*delta).clamp(Vector2(358,323),Vector2(646,505))
        if automatic or not axis.is_zero_approx():
            tick = fmod(tick+delta*20,PERIOD)
    if automatic:
        var leg := int(tick / STEP)
        location = START
        direction = LEGS[leg]
        for i in leg:
            location += AXES[LEGS[i]]*VELOCITY*STEP/20
        location += AXES[direction]*VELOCITY*fmod(tick,STEP)/20
    hero.position = location.round()
    hero.frame = direction*16+(int(tick)%16 if automatic or not axis.is_zero_approx() else 4)
    camera.zoom = Vector2.ONE*zoom
    camera.position = Vector2(480,270) if zoom==1 else hero.position-Vector2(0,35)
    queue_redraw()

func _draw() -> void:
    var t := tick/20.0
    for i in 21:
        var f := fmod(t/4.8 + i/21.0,1.0)
        var p := Vector2(246+f*56+sin(t*TAU/4.8+f*9)*f*13,34-61*f)
        draw_circle(p.round(),round(4+f*13),Color(.66,.73,.71,.092*(1-f)))
    for i in 32:
        var p := Vector2(68+fmod(i*317.1,821),212+fmod(i*129.1,274))
        p += Vector2(12*cos(i+t*TAU/9.6),7*sin(i*4+t*TAU/4.8))
        var intensity := pow(maxf(0,sin(t*TAU/3.2+i*3.21)),3)
        draw_circle(p.round(),4,Color(.91,.86,.28,intensity*.06*hour))
        draw_rect(Rect2(p.round(),Vector2(2,1)),Color(1,.94,.56,intensity*(.36+.32*hour)))
    if hour:
        for p in [Vector2(333,349),Vector2(604,165),Vector2(296,225)]:
            for i in range(1,14):
                draw_circle(p,i*2,Color(1,.54,.13,(.022+.008*sin(t*TAU*8/9.6))*(1-i/14.0)))
    draw_set_transform(hero.position,0,Vector2(1,.39))
    for i in range(4,14):
        draw_circle(Vector2.ZERO,i,Color(.024,.03,.048,.132))
    draw_set_transform(Vector2.ZERO)
