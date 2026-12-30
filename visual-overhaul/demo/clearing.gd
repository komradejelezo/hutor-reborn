extends Node2D

const DIRECTIONS := [Vector2.DOWN, Vector2.RIGHT, Vector2.UP, Vector2.LEFT]
const ROUTE := [1, 0, 3, 2]
# Two stance lengths per 8 poses at 12 fps. Orthographic pitch shortens Y.
const SPEED := Vector2(51.264, 23.273)
const START := Vector2(390, 318)
@onready var hero: Sprite2D = $Hans
@onready var camera: Camera2D = $Camera2D
var clock := 0.0
var phase := 0.0
var point := START
var facing := 1
var tour := true
var magnification := 1
var recording := "--tour" in OS.get_cmdline_user_args()

func _unhandled_key_input(event: InputEvent) -> void:
    if not event.is_pressed() or event.is_echo():
        return
    if event.keycode == KEY_SPACE:
        tour = true
        phase = 0
    if event.keycode == KEY_TAB:
        magnification = magnification % 3 + 1
    if event.keycode == KEY_ESCAPE:
        get_tree().quit()

func _process(delta: float) -> void:
    clock += delta
    var axis := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
    var moving := not axis.is_zero_approx()
    if moving:
        tour = false
        if absf(axis.x) > absf(axis.y):
            facing = 1 if axis.x > 0 else 3
        else:
            facing = 0 if axis.y > 0 else 2
        point = (point + DIRECTIONS[facing] * SPEED * delta).clamp(Vector2(338, 318), Vector2(651, 505))
    if tour or moving:
        phase = fmod(phase + delta, 16.0)
    if tour:
        var leg := int(phase / 4.0)
        facing = ROUTE[leg]
        point = START
        for i in leg:
            point += DIRECTIONS[ROUTE[i]] * SPEED * 4
        point += DIRECTIONS[facing] * SPEED * fmod(phase, 4.0)
    hero.position = point.round()
    hero.frame = facing * 8 + (int(phase * 12 + 0.0001) % 8 if moving or tour else 2)
    if recording:
        magnification = 1 if clock < 4 or clock >= 16 else (3 if clock >= 8 and clock < 12 else 2)
    camera.zoom = Vector2.ONE * magnification
    camera.position = Vector2(480,270) if magnification == 1 else hero.position + Vector2(0,-42)
    queue_redraw()

func glow(p: Vector2, radius: float, intensity: float) -> void:
    for i in range(1, 19):
        draw_circle(p, radius * i / 18, Color(1, .51, .13, intensity * (19-i)/190.0))

func _draw() -> void:
    var flicker := 1.0 + .065*sin(clock*7) + .032*cos(clock*13)
    glow(Vector2(317,340), 54, .58*flicker)
    glow(Vector2(320,239), 38, .42*flicker)
    for p in [Vector2(236,225),Vector2(293,231),Vector2(304,163)]:
        glow(p, 46, .32*flicker)
    for i in 16:
        var f := fmod(clock*.21 + i/16.0,1.0)
        var p := Vector2(269+f*29+sin(clock+f*8)*f*13,33-69*f)
        draw_circle(p.round(),round(5+f*14),Color(.61,.69,.69,.089*(1-f)))
    for i in 28:
        var p := Vector2(41+fmod(i*313.2,873),254+fmod(i*173.0,250))
        p += Vector2(cos(i+clock*.76)*12,sin(i*4+clock)*6)
        var light := pow(maxf(0,sin(clock*1.7+i*3.21)),3)
        draw_circle(p.round(),4,Color(.92,.85,.36,light*.1))
        draw_rect(Rect2(p.round(),Vector2(2,1)), Color(1,.94,.47,light))
    draw_set_transform(hero.position, 0, Vector2(1,.38))
    for i in range(4,14):
        draw_circle(Vector2.ZERO, i, Color(.035,.05,.065,.122))
    draw_set_transform(Vector2.ZERO)
