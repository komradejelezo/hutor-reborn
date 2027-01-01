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

func image_box(region:Rect2,x:int,y:int,w:int,h:int) -> void:
    var icon := TextureRect.new()
    icon.texture = fragment(region)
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
    b.focus_mode = FOCUS_NONE
    return b

func open(owner_ui:CanvasLayer,focus_id:String) -> void:
    journal = owner_ui
    state = journal.c.state
    theme = STYLE.theme()
    set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    for id in ITEMS.GEAR:
        if state.count(id)>0:ids.append(id)
    select(focus_id if focus_id in ids else (ids[0] if ids else ""))

func select(id:String) -> void:
    selected = id
    if body:
        remove_child(body)
        body.queue_free()
    body = Control.new()
    add_child(body)
    body.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    plate(0,0,960,540,"070b0bcc","070b0bcc")
    plate(31,22,898,496,"101715","946f40")
    plate(36,27,888,486,"101715","453c2c")
    label("Ганс",58,40,142,27,GOLD,true)
    label("П У Т Н И К    /    С Н А Р Я Ж Е Н И Е",155,54,390,11,MUTED)
    button("Сумка  ·  I",639,40,120,36,journal.inventory)
    button("Закрыть  ·  Esc",769,40,134,36,journal.close)
    plate(56,87,848,1,"695739","695739")
    portrait()
    inventory()
    if selected!="":details()
    else:label("В сумке нет снаряжения.",599,180,290)
    label("↑  ↓    Выбор предмета         Enter    Надеть или снять",59,478,645,12,MUTED)
    label("%d монет" % state.money,754,477,146,13,GOLD,false,2)

func portrait() -> void:
    plate(56,103,206,359,"111613","554934")
    image_box(Rect2(13,510,296,390),59,106,200,209)
    plate(59,315,200,27,"3e231f","633d32")
    label("Здоровье    %d / %d" % [state.health,state.max_health],61,319,196,12,IVORY,false,1)
    var stats:Dictionary = state.stats()
    var y := 350
    for key in STATS.NAMES:
        label(STATS.NAMES[key],73,y,110,13,MUTED)
        var extra:int = stats.gear[key]
        if extra:label("%+d" % extra,163,y,36,12,GREEN,false,2)
        label(str(stats.total[key])+("%" if key=="accuracy" else ""),202,y,42,13,IVORY,false,2)
        y+=25

func inventory() -> void:
    var y := 101
    for slot in ITEMS.ACTIVE:
        var worn:String = state.equipment.get(slot,"")
        var b := button("",280,y,280,58,select.bind(worn))
        if worn=="":
            b.mouse_filter=MOUSE_FILTER_IGNORE
        label(ITEMS.ACTIVE[slot].to_upper(),295,y+7,210,10,GOLD)
        label(ITEMS.GEAR[worn].name if worn else "Свободно",295,y+26,210,15,IVORY if worn else MUTED,true)
        if worn:image_box(ITEMS.GEAR[worn].region,513,y+7,32,44)
        y+=65
    label("В С Е   С Н А Р Я Ж Е Н И Е",281,242,280,11,GOLD)
    # A stack is shown once, including its worn copy.
    var sc := ScrollContainer.new()
    sc.position=Vector2(280,268)
    sc.size=Vector2(280,194)
    sc.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
    body.add_child(sc)
    var list := VBoxContainer.new()
    list.size_flags_horizontal=SIZE_EXPAND_FILL
    list.add_theme_constant_override("separation",5)
    sc.add_child(list)
    for id in ids:
        var item:Dictionary = state.item(id)
        var row := button("",0,0,270,44,select.bind(id),id==selected)
        row.custom_minimum_size.y=44
        row.reparent(list,false)
        var icon_start := body.get_child_count()
        image_box(item.region,8,5,28,34)
        label(item.name,46,11,172,13)
        label("Надето" if id in state.equipment.values() else "×"+str(item.quantity),205,12,58,11,GREEN if id in state.equipment.values() else MUTED,false,2)
        for n in body.get_children().slice(icon_start):n.reparent(row,false)
        if id==selected and ids.size()>4:sc.ensure_control_visible.call_deferred(row)

func details() -> void:
    var item:Dictionary = state.item(selected)
    var current:String = state.equipment.get(item.slot,"")
    var worn := current==selected
    plate(578,103,326,359,"171b17","665238")
    label(item.category.to_upper()+"    /    "+ITEMS.ACTIVE[item.slot].to_upper(),597,120,292,10,GOLD)
    label(item.name,597,145,292,21,IVORY,true)
    var desc := label(item.description,597,182,288,13,MUTED)
    desc.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
    label("Оценка   %d мон." % item.value,597,248,180,12,GOLD)
    label("В сумке   ×%d" % item.quantity,760,248,124,12,MUTED,false,2)
    plate(597,278,287,1,"504834","504834")
    label("СРАВНЕНИЕ",597,292,128,10,GOLD)
    label("Сейчас      После",747,292,134,11,MUTED,false,2)
    var before:Dictionary = state.stats().total
    var after:Dictionary = state.preview(selected).total
    var y := 318
    for key in STATS.NAMES:
        if before[key]==after[key]:continue
        var diff:int=after[key]-before[key]
        var suffix:String="%" if key=="accuracy" else ""
        label(STATS.NAMES[key],597,y,115)
        label("%+d" % diff,710,y,46,13,GREEN if diff>0 else RED)
        label(str(before[key])+suffix,764,y,42,13,MUTED,false,2)
        label("→",815,y,20,13,GOLD)
        label(str(after[key])+suffix,836,y,44,13,IVORY,false,2)
        y+=25
    var caption := "Снять" if worn else ("Заменить" if current else "Надеть")
    label("В слоте   ·   "+(ITEMS.GEAR[current].name if current else "свободно"),597,379,293,12,MUTED)
    button(caption,597,405,287,40,apply_selection,true)

func apply_selection() -> void:
    if selected=="" or journal.panel!=self:return
    var slot:String=ITEMS.GEAR[selected].slot
    if state.equipment.get(slot)==selected:state.unequip(slot)
    else:state.equip(selected)
    select(selected)

func command(key:int) -> void:
    if ids.is_empty():return
    match key:
        KEY_UP,KEY_DOWN:select(ids[posmod(ids.find(selected)+(1 if key==KEY_DOWN else -1),ids.size())])
        KEY_ENTER,KEY_KP_ENTER:apply_selection()
