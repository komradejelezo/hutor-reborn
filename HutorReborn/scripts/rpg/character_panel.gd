extends "res://scripts/rpg/panel_base.gd"

func open(owner_ui:CanvasLayer,focus_id:String) -> void:
    journal = owner_ui
    state = journal.c.state
    theme = STYLE.theme()
    set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    for id in ITEMS.WEAR:
        if state.count(id)>0:ids.append(id)
    selected=focus_id if focus_id in ids else (ids[0] if ids else "")
    if selected!="":slot=ITEMS.WEAR[selected].slot
    change_tab(2 if focus_id in ids else 0)

const P=preload("res://scripts/rpg/progression.gd")
const TABS=["Развитие","Навыки","Снаряжение"]
const VALUES={"health":"Здоровье","damage":"Урон","armor":"Броня","accuracy":"Точность","initiative":"Инициатива","heal":"Настойка","rest":"У печи"}
var tab:=0
var draft:Dictionary={}
var slot:="main_hand"
var focus_key:="strength"
var cursor:=0

func change_tab(index:int) -> void:
    tab=index
    cursor=0
    focus_key="strength" if tab==0 else "edge"
    render()

func unused() -> int:
    var remaining:int=state.points()
    for cost in draft.values():remaining-=cost
    return remaining

func render() -> void:
    if body:
        remove_child(body)
        body.queue_free()
    body=Control.new()
    add_child(body)
    body.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    plate(0,0,960,540,"070b0bcc","070b0bcc")
    plate(31,22,898,496,"101715","946f40")
    plate(36,27,888,486,"101715","453c2c")
    label("Ганс",56,39,100,27,GOLD,true)
    label("П У Т Н И К",145,52,96,11,MUTED)
    for i in TABS.size():
        button(TABS[i],243+134*i,41,127,36,change_tab.bind(i),tab==i)
    button("Сумка  ·  I",655,41,106,36,journal.inventory)
    button("Закрыть  ·  Esc",771,41,132,36,journal.close)
    plate(56,87,848,1,"695739","695739")
    portrait()
    if tab==2:
        equipment()
        label("↑  ↓    Выбор вещи       Enter    Надеть или снять       Tab    Вкладки",58,477,655,12,MUTED)
    else:
        if tab==0:attributes()
        else:skills()
        comparison()
        label("↑  ↓    Выбор       ←  →    Изменить       Enter    Применить       Tab    Вкладки",58,477,686,12,MUTED)
    label("%d монет" % state.money,765,477,135,13,GOLD,false,2)

func portrait() -> void:
    plate(56,102,206,360,"111613","554934")
    image_box(Rect2(15,510,290,320),59,105,200,156)
    plate(59,261,200,25,"44251f","633d32")
    label("Здоровье    %d / %d" % [state.health,state.max_health],61,264,196,12,IVORY,false,1)
    var lvl:int=state.level()
    var xp:int=state.experience()
    var final:=lvl==P.LEVELS.size()
    var goal:int=P.LEVELS[mini(lvl,P.LEVELS.size()-1)]
    var floor_xp:int=P.LEVELS[lvl-1]
    label("Уровень %d" % lvl,70,294,110,15,GOLD,true)
    label("%d / %d" % [xp,goal] if not final else "%d ОП" % xp,167,297,81,12,IVORY,false,2)
    var bar:=ColorRect.new()
    bar.position=Vector2(70,319)
    bar.size=Vector2(178,6)
    bar.color=Color("403a29")
    bar.tooltip_text="Опыт за события главы. Достигнут предел уровня." if final else "До следующего уровня осталось %d опыта." % (goal-xp)
    body.add_child(bar)
    var fill:=ColorRect.new()
    fill.color=Color(GOLD)
    fill.size=Vector2(178 if final else floori(178.0*(xp-floor_xp)/(goal-floor_xp)),6)
    fill.mouse_filter=MOUSE_FILTER_IGNORE
    bar.add_child(fill)
    label("Свободных очков",70,332,160,13,MUTED)
    label(str(unused()),221,331,26,14,GREEN,false,2)
    var stats:Dictionary=state.stats()
    var y:=358
    for key in STATS.NAMES:
        label(STATS.NAMES[key],70,y,110,13,MUTED)
        var extra:int=stats.total[key]-stats.base[key]
        if extra:label("%+d" % extra,159,y,36,12,GREEN,false,2)
        label(number(stats.total[key],key),199,y,49,13,IVORY,false,2)
        y+=24

func number(value:int,key:String) -> String:
    return str(value)+("%" if key=="accuracy" else "")

func focus_entry(key:String) -> void:
    focus_key=key
    cursor=(P.ATTRS if tab==0 else P.SKILLS).keys().find(key)
    render()

func change(key:String,delta:int) -> void:
    var count:int=draft.get(key,0)+delta
    var cap:int=P.LIMIT if P.ATTRS.has(key) else 1
    if count>=0 and count+state.development.get(key,0)<=cap and unused()>=delta:
        if count==0:draft.erase(key)
        else:draft[key]=count
    focus_entry(key)

func reset() -> void:
    draft.clear()
    render()

func commit() -> void:
    if journal.panel==self and state.invest(draft):reset()

const OUTDOORS={
    "strength":"Ускоряет тяжёлую работу и сбор.",
    "endurance":"Сокращает время труда и работы на верстаке.",
    "agility":"Ускоряет ремесло.",
    "perception":"Помогает заметить скрытый тысячелистник.",
    "intellect":"Открывает рецепт горького сбора.",
    "lore":"Ускоряет приготовление лекарств у стола травницы.",
    "survival":"Даёт больше сырья с каждой точки."
}

func attributes() -> void:
    label("О С Н О В Н Ы Е   Ч Е Р Т Ы",281,103,280,11,GOLD)
    var y:=131
    for key in P.ATTRS:
        var entry:Array=P.ATTRS[key]
        var n:int=state.development.get(key,0)
        var plus:int=draft.get(key,0)
        var row:=button("",280,y,206,47,focus_entry.bind(key),focus_key==key)
        row.tooltip_text=entry[1]+"  Предел — 8. "+OUTDOORS.get(key,"")
        label(entry[0],292,y+12,132,14,IVORY,true)
        label(str(P.BASE+n)+(" → %d" % (P.BASE+n+plus) if plus else ""),415,y+13,58,13,GREEN if plus else GOLD,false,2)
        button("−",491,y+4,40,39,change.bind(key,-1)).disabled=plus==0
        button("+",536,y+4,40,39,change.bind(key,1)).disabled=unused()==0 or n+plus>=P.LIMIT
        y+=56

func skills() -> void:
    var y:=98
    for i in P.PATHS.size():
        label(P.PATHS[i],282,y,280,15,GOLD,true)
        y+=24
        for key in P.SKILLS:
            var data:Array=P.SKILLS[key]
            if data[3]!=i:continue
            var known:bool=state.development.has(key)
            var pending:=draft.has(key)
            var row:=button("",280,y,245,30,focus_entry.bind(key),focus_key==key)
            row.tooltip_text=data[1]+" "+OUTDOORS.get(key,"")
            label(data[0],290,y+6,203,13,GREEN if known or pending else IVORY)
            if known:label("✓",489,y+4,28,14,GREEN)
            var add:=button("−" if pending else "+",533,y,43,30,change.bind(key,-1 if pending else 1))
            add.disabled=known or (not pending and unused()==0)
            y+=33

func comparison() -> void:
    plate(592,102,312,360,"181c18","655338")
    var info:Array=(P.ATTRS if tab==0 else P.SKILLS)[focus_key]
    label(info[0],609,114,280,18,GOLD,true)
    var hint:=label(info[1],609,144,277,12,IVORY)
    hint.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
    label("ПАРАМЕТР",609,205,120,10,MUTED)
    label("Сейчас         После",729,202,156,12,MUTED,false,2)
    var before:Dictionary=state.stats()
    var after:Dictionary=state.planned(draft)
    var y:=225
    for key in VALUES:
        var a:int=before.total.get(key,before.get(key,0))
        var b:int=after.total.get(key,after.get(key,0))
        label(VALUES[key],609,y,117,13,MUTED)
        label(number(a,key),722,y,79,13,IVORY,false,2)
        label("→",810,y,24,12,GOLD)
        label(number(b,key),830,y,54,13,GREEN if b>a else IVORY,false,2)
        y+=21
    plate(609,376,276,1,"534633","534633")
    label("К трате   %d   ·   После принятия без отмены" % (state.points()-unused()),608,384,280,11,MUTED)
    button("Сбросить",608,411,117,38,reset).disabled=draft.is_empty()
    button("Применить",732,411,154,38,commit,true).disabled=draft.is_empty()

func choose_slot(key:String) -> void:
    slot=key
    selected=state.equipment.get(slot,"")
    if selected=="":
        for id in ids:
            if ITEMS.WEAR[id].slot==slot:
                selected=id
                break
    render()

func select(id:String) -> void:
    if not id in ids:return
    selected=id
    slot=ITEMS.WEAR[id].slot
    render()

func equipment() -> void:
    var y:=102
    for key in ITEMS.SLOTS:
        var worn:String=state.equipment.get(key,"")
        button("",280,y,296,47,choose_slot.bind(key),key==slot)
        label(ITEMS.ACTIVE[key].to_upper(),294,y+4,230,10,GOLD)
        label(ITEMS.WEAR[worn].name if worn else "Свободно",294,y+21,228,14,IVORY if worn else MUTED,true)
        if worn:image_box(ITEMS.WEAR[worn].get("region",state.item(worn).icon),532,y+4,32,39)
        y+=52
    plate(592,102,312,360,"181c18","655338")
    label(ITEMS.ACTIVE[slot],608,114,283,18,GOLD,true)
    if selected=="":
        var empty:=label("В сумке нет подходящих вещей. Выберите другой слот или осмотрите находки в сумке.",609,165,273,14,MUTED)
        empty.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
        return
    y=146
    var options=ids.filter(func(key):return ITEMS.WEAR[key].slot==slot)
    if options.size()>2:
        var at=options.find(selected)
        button("‹",805,107,38,30,select.bind(options[posmod(at-1,options.size())]))
        button("›",849,107,38,30,select.bind(options[(at+1)%options.size()]))
        options=options.slice(at/2*2,at/2*2+2)
    for id in options:
        var data:Dictionary=state.item(id)
        var row:=button("",608,y,280,39,select.bind(id),selected==id)
        row.tooltip_text=data.description
        image_box(data.get("region",data.icon),615,y+4,25,31)
        label(data.name,649,y+10,172,13)
        label("Надето" if id in state.equipment.values() else "×%d" % data.quantity,815,y+11,60,11,GREEN,false,2)
        y+=42
    var item:Dictionary=state.item(selected)
    var desc:=label(item.description,609,235,273,13,IVORY)
    desc.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
    label("%s   ·   %d мон." % [item.category,item.value],609,299,281,12,GOLD)
    label("СРАВНЕНИЕ",609,326,136,10,MUTED)
    label("Сейчас      После",730,323,154,12,MUTED,false,2)
    var before:Dictionary=state.stats().total
    var after:Dictionary=state.preview(selected).total
    y=348
    for key in STATS.NAMES:
        if before[key]==after[key]:continue
        label(STATS.NAMES[key],609,y,121)
        label(number(before[key],key),737,y,65,13,IVORY,false,2)
        label("→",813,y,21,13,GOLD)
        label(number(after[key],key),834,y,50,13,GREEN if after[key]>before[key] else RED,false,2)
        y+=23
    var current:String=state.equipment.get(slot,"")
    var caption:="Снять" if current==selected else ("Заменить" if current else "Надеть")
    var eligible=ITEMS.qualified(selected,state.development)
    button(caption if eligible else "Не хватает характеристик",608,409,279,39,apply_selection,true).disabled=not eligible

func apply_selection() -> void:
    if selected=="" or journal.panel!=self:return
    if state.equipment.get(slot)==selected:state.unequip(slot)
    else:state.equip(selected)
    render()

func command(key:int) -> void:
    if key==KEY_TAB:
        change_tab((tab+1)%3)
        return
    if tab==2:
        if ids.is_empty():return
        match key:
            KEY_UP,KEY_DOWN:select(ids[posmod(ids.find(selected)+(1 if key==KEY_DOWN else -1),ids.size())])
            KEY_ENTER,KEY_KP_ENTER:apply_selection()
        return
    var keys:Array=(P.ATTRS if tab==0 else P.SKILLS).keys()
    match key:
        KEY_UP,KEY_DOWN:focus_entry(keys[posmod(cursor+(1 if key==KEY_DOWN else -1),keys.size())])
        KEY_RIGHT:change(focus_key,1)
        KEY_LEFT:change(focus_key,-1)
        KEY_ENTER,KEY_KP_ENTER:commit()
