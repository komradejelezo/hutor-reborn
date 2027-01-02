extends Control
## Paused chapter overlay. There is no independent inventory or stat cache here.
const STYLE = preload("res://scripts/combat/ui/style.gd")
const ITEMS = preload("res://scripts/rpg/item_catalog.gd")
const STATS = preload("res://scripts/rpg/hans_stats.gd")
const SHEET = preload("res://assets/npc/stage2/Npc/Путник.png")
const GOLD = "d8b678"
const IVORY = "eee1bf"
const MUTED = "aba693"
const GREEN = "b8cf94"
const RED = "df9178"
var journal:CanvasLayer
var state:RefCounted
var selected:String
var body:Control
var ids:Array[String] = []

static func fragment(region:Rect2) -> AtlasTexture:
    var atlas := AtlasTexture.new()
    atlas.atlas = SHEET
    atlas.region = region
    atlas.filter_clip = true
    return atlas

func plate(x:int,y:int,w:int,h:int,fill:String,edge:String) -> void:
    var p := Panel.new()
    p.position = Vector2(x,y)
    p.size = Vector2(w,h)
    p.add_theme_stylebox_override("panel",STYLE.box(Color(fill),Color(edge)))
    p.mouse_filter = MOUSE_FILTER_IGNORE
    body.add_child(p)

func label(value:String,x:int,y:int,w:int,size_px:int=13,ink:String=IVORY,serif:bool=false,align:int=0) -> Label:
    var l := STYLE.label(body,value,Vector2(x,y),Vector2(w,size_px+9),size_px,serif)
    l.add_theme_color_override("font_color",Color(ink))
    l.horizontal_alignment = align
    return l

func image_box(region:Variant,x:int,y:int,w:int,h:int) -> void:
    var icon := TextureRect.new()
    icon.texture = fragment(region) if region is Rect2 else load(region)
    icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
    icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
    icon.texture_filter = TEXTURE_FILTER_NEAREST
    icon.position = Vector2(x,y)
    icon.size = Vector2(w,h)
    icon.mouse_filter = MOUSE_FILTER_IGNORE
    body.add_child(icon)

func button(value:String,x:int,y:int,w:int,h:int,callback:Callable,accent:bool=false) -> Button:
    var b := STYLE.button(body,value,Vector2(x,y),Vector2(w,h),callback)
    b.add_theme_stylebox_override("normal",STYLE.box(Color("343223" if accent else "19211e"),Color("b59153" if accent else "4b4c3b")))
    b.add_theme_color_override("font_color",Color(IVORY if accent else "cfccb9"))
    if h<34:
        for mode in ["normal","hover","pressed","disabled"]:
            var box:StyleBoxFlat=b.get_theme_stylebox(mode).duplicate()
            box.content_margin_top=4
            box.content_margin_bottom=4
            b.add_theme_stylebox_override(mode,box)
    b.focus_mode = FOCUS_NONE
    return b
