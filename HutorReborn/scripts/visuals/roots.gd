extends Node2D
## Visual adapter only. The clock, HUD, residents and physics belong to Reborn.
const DIR := "res://assets/roots/"
const MIST := preload("res://assets/roots/smoke.png")
const HALO := preload("res://assets/roots/halo.png")
const POSES := preload("res://assets/roots/hans.png")
const VILLAGE := "res://scenes/world/krivaya_sosna/krivaya_sosna.tscn"
var world: Node2D
var clock: HutorGameClock
var sky: CanvasModulate
var t := 0.0
var watch:=false
var haunt:=false
var mist:=0.0
var wet := 0.0
var night := 0.0
var window_points: Array[Vector2] = []
var lamps := {}
var hero: CharacterBody2D
var last_tick := -1.0
var enabled := true
@onready var ambient:Node = get_node("/root/AmbientDirector")
var quality := -1
var refresh_time := 0.0

func _unhandled_key_input(event:InputEvent) -> void:
    if event.pressed and not event.echo and event.keycode == KEY_F4 and not event.alt_pressed:
        ambient.cycle_quality()
        get_node("/root/ChapterI").ui.notice("Атмосфера · " + ambient.QUALITY_NAMES[ambient.quality])
        get_viewport().set_input_as_handled()

static func attach(location: Node2D) -> void:
    if "--classic" in OS.get_cmdline_user_args():return
    var outside := location.scene_file_path == VILLAGE
    if not outside and location.get("building_id") == null:return
    var body: CharacterBody2D = location.player
    if not body.directional_art:
        var sheet := SpriteFrames.new()
        sheet.remove_animation("default")
        var names := ["down","right","up","left"]
        for row in 8:
            var clip: StringName = ("idle_" if row%2==0 else "walk_")+names[row/2]
            sheet.add_animation(clip)
            sheet.set_animation_speed(clip, 6.0 if row%2==0 else 8.9)
            for col in 8:
                var cell := AtlasTexture.new()
                cell.atlas = POSES
                cell.region = Rect2(col*128,row*128,128,128)
                sheet.add_frame(clip,cell)
        body.directional_art = true
        var actor: AnimatedSprite2D = body.sprite
        actor.sprite_frames = sheet
        actor.scale = Vector2.ONE
        actor.offset = Vector2(-64,-86)
        actor.flip_h = false
        actor.play("idle_"+body.facing)
    if outside:
        var layer := new()
        layer.name = "Autumn"
        layer.world = location
        layer.hero = body
        location.get_node("Atmosphere/Screen").add_child(layer)

func replacement(tex:Texture2D) -> Texture2D:
    if not tex or not tex.resource_path.begins_with("res://assets/environment/"):return tex
    var path := DIR+tex.resource_path.get_file()
    if not ResourceLoader.exists(path):return tex
    var other:Texture2D = load(path)
    return other if other.get_size()==tex.get_size() else tex

func _ready() -> void:
    process_mode = Node.PROCESS_MODE_PAUSABLE
    clock = get_node("/root/VillageLife").clock
    sky = world.get_node("Lighting/Evening")
    # Keep shared resources immutable. One copy per authored set, same source IDs and UVs.
    var sets := {}
    for key in ["Ground","Ground Details","Extension Ground","New Paths"]:
        var layer:TileMapLayer = world.get_node(key)
        var original := layer.tile_set
        if not sets.has(original):
            var local:TileSet = original.duplicate(true)
            for i in original.get_source_count():
                var source_id := original.get_source_id(i)
                var atlas := local.get_source(source_id) as TileSetAtlasSource
                if atlas and atlas != original.get_source(source_id):
                    atlas.texture = replacement(atlas.texture)
            sets[original] = local
        layer.tile_set = sets[original]
    for key in ["Actors/Structures","Actors/Nature","Ground Objects","Foreground"]:
        for art in world.get_node(key).find_children("*","Sprite2D",true,false):
            art.texture = replacement(art.texture)
    for lamp in world.find_children("*","PointLight2D",true,false):
        lamps[lamp] = lamp.color
        if lamp.global_position.y > 0:window_points.append(lamp.global_position)
    # A subtle warm spill on the inn's existing door. Other windows use the old anchors.
    for dx in [-96,0,98]:
        var light := PointLight2D.new()
        light.texture = HALO
        light.position = Vector2(dx,-57)
        light.texture_scale = .94
        light.color = Color("ffc075")
        light.energy = .85
        world.get_node("Actors/Structures/Inn").add_child(light)
        lamps[light] = light.color
        window_points.append(light.global_position)
    _process(0)

func _exit_tree() -> void:
    if is_instance_valid(hero):hero.sprite.self_modulate = Color.WHITE
    last_tick = -1.0

func _process(delta:float) -> void:
    if not is_instance_valid(hero) or not hero.is_inside_tree():return
    t += delta
    # Sub-second light updates are indistinguishable within a game minute.
    var h := floorf(clock.minute_of_day()*4.0)/240.0
    if quality != ambient.quality:
        quality = ambient.quality
        refresh_time = 0.0
    var effects:bool = world.atmosphere.effects_enabled
    if last_tick != h or effects != enabled:
        enabled = effects
        last_tick = h
        var day := smoothstep(5.4,8.2,h)*(1.0-smoothstep(17.0,21.0,h))
        night = 1.0-day
        var dusk := exp(-pow((h-18.4)/1.4,2.0))+.47*exp(-pow((h-6.8)/1.1,2.0))
        var memory=get_node("/root/ChapterI").state.living
        var front=preload("res://scripts/living/village.gd").weather(clock.absolute_minutes,memory.seed)
        wet=front.wet if enabled else 0.0
        mist=front.mist
        watch=memory.requests.get("watch",0)>clock.absolute_minutes
        haunt=memory.requests.get("knocks",0)>clock.absolute_minutes
        var colour := Color(.97,1.01,1.05).lerp(Color(.48,.61,.83),night)
        colour = colour.lerp(Color(1.02,.73,.6),.66*dusk)
        sky.color = colour.lerp(Color(.67,.78,.92),(.13*front.cloud+wet*.42)*day)
        hero.sprite.self_modulate = Color(1.04+.58*night,1.02+.42*night,1.0+.19*night)
        for light in lamps:
            light.color = lamps[light]*Color(.66+night+.5*dusk,.61+.84*night+.41*dusk,.56+.55*night+.22*dusk,1)
    visible = enabled
    refresh_time -= delta
    if enabled and refresh_time <= 0:
        refresh_time = [1.0/20,1.0/30,0.0][quality]
        queue_redraw()

func _draw() -> void:
    var cam:Camera2D = hero.get_node("Camera2D")
    var shift := cam.get_screen_center_position()
    var view := world.get_canvas_transform()
    if haunt:
        var ghost:Vector2=view*Vector2(2700,1018)
        draw_texture_rect(HALO,Rect2(ghost-Vector2(41,34),Vector2(82,68)),false,Color(.8,.91,1,.24+.12*sin(t*4)))
    for p in window_points:
        var q:Vector2 = view*p
        if q.x < -70 or q.x > 1030 or q.y < -70 or q.y > 610:continue
        draw_texture_rect(HALO,Rect2(q-Vector2(47,42),Vector2(94,84)),false,Color(1,.61,.24,.05+.21*night+(.12 if watch else 0.0)))
    for j in [5,9,13][quality]:
        var x := fposmod(j*241.7+t*(6+j*.31)-shift.x*.68,1580)-310
        var y := fposmod(103*j+sin(t*.24+j)*16-shift.y*.57,710)-85
        if x < -322 or x > 1282 or y < -70 or y > 610:continue
        draw_texture_rect(MIST,Rect2(x-322,y-70,644,140),false,Color(.6,.73,.84,.09+.08*mist+.11*night+.04*wet))
    for j in [8,15,21][quality]:
        var p := Vector2(fposmod(179*j+t*12+sin(j+t*1.14)*16-shift.x,997),fposmod(59*j+t*19-shift.y,555))
        var a := .31+.22*sin(t+j)
        draw_line(p.round(),p.round()+Vector2(2,signf(cos(j+t*3))),Color(.79,.47,.19,a))
    if wet > .01:
        for j in [96,180,290][quality]:
            var p := Vector2(fposmod(137.2*j+t*66-shift.x,975),fposmod(79*j+t*(285+j%7*14)-shift.y,556)).round()
            draw_line(p,p+Vector2(2,6+j%5),Color(.72,.83,.91,.25*wet))
