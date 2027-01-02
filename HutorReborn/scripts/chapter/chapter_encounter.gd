extends Control
const B=preload("res://scripts/tactics/battle.gd")
const AI=preload("res://scripts/tactics/brain.gd")
const S=preload("res://scripts/chapter/chapter_state.gd")
const STYLE=preload("res://scripts/combat/ui/style.gd")
const ART=preload("res://scripts/rpg/panel_base.gd")
const ANIM=preload("res://scripts/combat/animation/combat_animation.gd")
const VILLAGE=preload("res://scripts/living/village.gd")
const ORIGIN=Vector2(16,96)
const STEP=Vector2(70,49)
const GOLD="e3be79"
const KEYS="1234MGDCIXWER567"
const COMMANDS=["attack","heavy","quick","aim","move","guard","dodge","counter","item","swap","wait","end","retreat","rend","snare","rally"]
const CASES={"wolves":"Волки","men":"Ратники","forest":"Морок"}
const ARTWORK={"#":preload("res://assets/environment/rock.png"),"c":preload("res://assets/environment/logs.png"),"v":preload("res://assets/environment/grass.png"),"f":preload("res://assets/environment/fire.png")}
var practice=false
var busy=true
var canceled=false
var battle
var catalog
var fast=CheckButton.new()
var views={}
var actions={}
var actors={}
var anim={}
var grid=Control.new()
var info={}
var selection="attack"
var cursor=Vector2i.ZERO
var paths={}
var pop:Panel
var picking=[]
var index=0
var mode=""
var effects=[]
var noise=AudioStreamPlayer.new()
var weapon_icon=TextureRect.new()
var controller
var deck=[]
var aim_path=[]
var marks=[]
func _ready():
    controller=get_node("/root/ChapterI")
    practice=not is_instance_valid(controller._battle_world)
    theme=STYLE.theme()
    STYLE.background(self)
    add_child(noise)
    for i in 4:
        var player=AudioStreamPlayer.new()
        add_child(player)
        effects.append(player)
    compose()
    begin("wolves")
func plate(x,y,w,h):
    var n=Panel.new()
    n.position=Vector2(x,y)
    n.size=Vector2(w,h)
    n.mouse_filter=MOUSE_FILTER_IGNORE
    n.add_theme_stylebox_override("panel",STYLE.box(Color("101713ee"),Color("776442")))
    add_child(n)
    return n
func label(id,x,y,w,h,px=12,color="e3dcc5",serif=false):
    var n=STYLE.label(self,"",Vector2(x,y),Vector2(w,h),px,serif)
    n.add_theme_color_override("font_color",Color(color))
    n.clip_text=true
    info[id]=n
    return n
func button(parent,title,x,y,w,h,cb,tip=""):
    var n=STYLE.button(parent,title,Vector2(x,y),Vector2(w,h),cb,tip)
    n.focus_mode=FOCUS_NONE
    n.add_theme_font_size_override("font_size",12)
    for k in ["normal","disabled","hover","pressed","focus"]:
        var box=n.get_theme_stylebox(k).duplicate()
        for edge in 4:box.set_content_margin(edge,2)
        n.add_theme_stylebox_override(k,box)
    n.size=Vector2(w,h)
    return n
func compose():
    plate(8,7,944,74)
    var portrait=TextureRect.new()
    portrait.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
    portrait.texture=ART.fragment(Rect2(15,510,290,320))
    portrait.position=Vector2(13,10)
    portrait.size=Vector2(62,68)
    add_child(portrait)
    label("hero",83,12,270,24,16,GOLD,true)
    label("weapon",116,41,254,18)
    label("states",83,60,306,18,11,"e9a68b")
    weapon_icon.position=Vector2(83,34)
    weapon_icon.size=Vector2(29,27)
    weapon_icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
    weapon_icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    add_child(weapon_icon)
    label("turn",385,12,416,24,16,GOLD,true)
    label("order",385,38,407,19)
    label("sky",385,59,460,19,11,"abc2bd")
    fast.position=Vector2(824,11)
    fast.text="Быстро"
    fast.focus_mode=FOCUS_NONE
    add_child(fast)
    if practice:
        button(self,"В меню",824,44,115,27,func():
            _cancel()
            get_tree().change_scene_to_file("res://scenes/menu/MainMenu.tscn"))
    plate(730,88,222,309)
    label("foe",742,97,204,24,17,GOLD,true)
    label("detail",742,123,204,59)
    label("caption",742,187,204,19,12,GOLD).text="Х Р О Н И К А"
    label("logbook",742,211,202,183,11)
    plate(8,402,944,131)
    label("hint",19,412,929,26,14,GOLD)
    grid.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    grid.mouse_filter=MOUSE_FILTER_IGNORE
    add_child(grid)
    grid.draw.connect(paint)
    for i in COMMANDS.size():
        var k=COMMANDS[i]
        var row=B.cfg.strikes.get(k,B.cfg.support.get(k))
        var n=button(self,row[0],17+116*(i%8),442+42*int(i/8),113,37,choose.bind(k),row[5 if k in B.cfg.strikes else 2])
        actions[k]=n
    if practice:
        for k in CASES:
            deck.append(button(self,CASES[k],737+70*deck.size(),359,69,29,begin.bind(k)))
func begin(kind):
    if battle and busy:return
    for a in actors.values():a.queue_free()
    actors.clear()
    anim.clear()
    views.clear()
    close_list()
    var s=controller.state
    var weather={}
    if practice:
        s=S.new()
        s.development={"strength":1,"agility":1,"endurance":1,"edge":1,"eye":1,"resolve":1,"step":1}
        s.health=s.max_health
        for k in B.ITEMS.WEAR:s.items[k]=1
        for k in B.cfg.cures:s.items[k]=1
        s.equipment.main_hand={"wolves":"spear","men":"bow","forest":"sword"}[kind]
        weather={"night":kind=="forest","wet":float(kind=="men"),"mist":float(kind=="forest")}
    else:
        var t=int(controller.life.clock.absolute_minutes)
        weather=VILLAGE.weather(t,s.living.seed)
        weather.night=t%1440<360 or t%1440>=1200
    battle=B.new(s,kind,weather)
    catalog=battle.catalog
    noise.stream=load("res://assets/audio/ambient/"+("living_rain" if battle.rain else ("living_crickets" if battle.night else "forest_day"))+".ogg")
    noise.volume_db=-17
    noise.play()
    for u in battle.units.values():
        var root=Node2D.new()
        root.scale=Vector2.ONE*.51
        add_child(root)
        actors[u.id]=root
        var driver=ANIM.new()
        root.add_child(driver)
        var sprite=AnimatedSprite2D.new()
        root.add_child(sprite)
        if driver.configure(sprite,u.kind,u.team):anim[u.id]=driver
        else:
            var art=Sprite2D.new()
            art.texture=load("res://assets/combat/readability/"+u.kind+".png")
            art.position.y=-43
            art.scale=Vector2.ONE*108.0/art.texture.get_height()
            root.add_child(art)
        var view=Button.new()
        root.add_child(view)
        view.flat=true
        view.focus_mode=FOCUS_NONE
        view.position=Vector2(-66,-90)
        view.size=Vector2(132,92)
        view.modulate.a=0
        view.mouse_filter=MOUSE_FILTER_IGNORE
        view.pressed.connect(_target.bind(u.id))
        views[u.id]=view
    selection="attack"
    cursor=battle.enemies(battle.units.hans)[0].cell
    ready_turn()
func center(q):return ORIGIN+STEP*(Vector2(q)+Vector2(.5,.5))
func paint():
    if not battle:return
    var b=battle
    var h=b.units.hans
    var font=STYLE.SANS
    if b.night:grid.draw_rect(Rect2(0,81,729,321),Color("16223350"))
    for y in b.board.size():
        for x in b.board[y].length():
            var q=Vector2i(x,y)
            var t=b.tile(q)
            var r=Rect2(center(q)-STEP*.5,STEP).grow(-1)
            var color=Color(b.cfg.tiles[t][2],.32 if t=="." else .62)
            if q in paths:color=color.lerp(Color("5088775b"),.55)
            if q in aim_path:color=Color("bd964573")
            grid.draw_rect(r,color)
            var edge="cdb88b61"
            if q in marks:edge="cb7654"
            if q==cursor and not busy:edge="ffdd89"
            grid.draw_rect(r,Color(edge),false,2 if q==cursor or q in marks else 1)
            if t in ARTWORK:
                var tex=ARTWORK[t]
                var dim=Vector2(46,32) if t=="#" else Vector2(32,22)
                if t=="f":grid.draw_texture_rect_region(tex,Rect2(center(q)-Vector2(21,28),Vector2(42,42)),Rect2(128,0,64,64))
                else:grid.draw_texture_rect(tex,Rect2(center(q)-dim*.5+Vector2(0,5),dim),false)
            if q in paths and selection=="move":grid.draw_string(font,r.position+Vector2(4,14),str(paths[q]),0,-1,11,Color("e3ddbf"))
    for u in b.units.values():
        if not u.alive():continue
        var at=center(u.cell)+Vector2(0,16)
        grid.draw_circle(at,10,Color("1c17146b"))
        grid.draw_rect(Rect2(at+Vector2(-23,3),Vector2(46,5)),Color("120f0c"))
        grid.draw_rect(Rect2(at+Vector2(-22,4),Vector2(44.0*u.hp/u.max_hp,3)),Color("c96955" if u.team else "acc16e"))
    for i in maxi(6,h.ap):
        grid.draw_rect(Rect2(292+i*11,20,8,10),Color(GOLD if i<h.ap else "413e2f"))
func status(u):
    var list=[]
    for key in u.states:list.append("%s %d" % [battle.cfg.states[key][0],u.states[key]])
    return " · ".join(list)
func refresh():
    var b=battle
    var h=b.units.hans
    info.hero.text="Ганс   %d / %d    %d ОД" % [h.hp,h.max_hp,h.ap]
    info.states.text=status(h)
    info.weapon.text="%s  ·  броня %d  ·  дальн. %d" % [b.weapon(h).title,h.armor,b.weapon(h).range]
    var desc=B.ITEMS.describe(h.weapon,1)
    weapon_icon.texture=ART.fragment(desc.region) if desc.has("region") else (load(desc.icon) if desc else null)
    var u=b.actor()
    info.turn.text="Раунд %d     /     %s   ·   %d ОД" % [b.round,u.name,u.ap]
    var order=[u.name]
    for k in b.order:
        if b.units[k].alive():order.append(b.units[k].name)
    if order.size()==1 and not b.result:
        var alive=b.units.values().filter(func(a):return a.alive())
        alive.sort_custom(func(a,c):return a.initiative>c.initiative)
        order.append("далее  " + "  ›  ".join(alive.map(func(a):return a.name)))
    info.order.text="  ›  ".join(order)
    info.sky.text=("Испытание" if practice else "Вырубка")+"   ·   "+("Ночь" if b.night else "День")+("   ·   Дождь" if b.rain else "")+("   ·   Туман" if b.fog else "")+"   ·   Обзор %d" % b.sight(h)
    info.logbook.text="\n".join(b.log.slice(maxi(0,b.log.size()-(8 if practice else 10))))
    paths.clear()
    marks.clear()
    if not busy and not b.result:
        var discount=int(b.rules.step_discount) if b.build.has("step") and not h.used_step else 0
        var routes=b.routes(h,h.ap+discount)
        for q in routes:
            if q!=h.cell:paths[q]=maxi(1,routes[q].cost-discount)
        if selection in b.cfg.strikes:
            for id in b.targets(selection):marks.append(b.units[id].cell)
    for i in COMMANDS.size():
        var k=COMMANDS[i]
        var row=b.cfg.strikes.get(k,b.cfg.support.get(k))
        var locked=row.size()>(6 if k in b.cfg.strikes else 3) and not b.build.has(row[6 if k in b.cfg.strikes else 3])
        var n=actions[k]
        n.disabled=busy or locked or b.result!=""
        n.text="%s  %s  %s" % [KEYS[i],row[0],"–" if locked else ("·" if k=="move" else b.price(h,k))]
        n.add_theme_color_override("font_color",Color(GOLD if k==selection else "e5dcc8"))
    for n in deck:n.disabled=busy
    for a in b.units.values():
        actors[a.id].position=center(a.cell)+Vector2(0,16)
        actors[a.id].visible=a.alive()
    hover(cursor)
func hover(q):
    cursor=q
    aim_path=[]
    grid.queue_redraw()
    var b=battle
    var u=b.occupant(q)
    if u:
        info.foe.text="%s    %d / %d" % [u.name,u.hp,u.max_hp]
        info.detail.text="%s · броня %d\nИнициатива %d · урон %d\n%s" % [b.weapon(u).title,u.armor,u.initiative,u.damage,status(u)]
    else:
        info.foe.text=b.cfg.tiles[b.tile(q)][0]
        info.detail.text={"#":"Преграда для стрел и пути","c":"Защита от дальних атак","f":"Ожог при каждом шаге","v":"При входе накладывает яд"}.get(b.tile(q),"Цена шага  ·  %d ОД" % b.cost(b.units.hans,q))
    if busy or b.result or pop:return
    var p=b.preview(selection,u.id if u else "") if u and selection!="move" else b.preview("move",q)
    if not p.ok:info.hint.text=p.reason;return
    aim_path=p.path
    var text="%d ОД    " % p.cost
    if p.has("chance"):
        text+="Попадание %d%%    ·    Урон %d–%d    ·    Крит. %d%%    ·    Броня %d%s" % [p.chance,p.low,p.high,p.crit,p.armor,"    ·    Укрытие" if p.cover else ""]
    elif p.key=="brace":text+="Перевести дух и закончить ход"
    elif p.key=="pursue":text+="Только сближение, ход закончится"
    else:text+="Перейти   ·   "+b.cfg.tiles[b.tile(q)][0]
    if aim_path.any(func(tile):return b.tile(tile) in ["v","f"]):text+="    /    Опасный путь!"
    info.hint.text=text
func close_list():
    if pop:
        pop.hide()
        pop.queue_free()
    pop=null
    picking=[]
    mode=""
func choose(k):
    if busy or battle.result or actions[k].disabled:return
    close_list()
    if k in battle.cfg.strikes or k=="move":
        selection=k
        refresh()
    elif k in ["swap","item"]:
        picking=battle.swap_choices() if k=="swap" else battle.items()
        if not picking:info.hint.text="Нет подходящих вещей";return
        mode=k
        index=maxi(0,picking.find("tincture"))
        pop=plate(222,112,508,255)
        STYLE.label(pop,"Снаряжение     /     %d ОД" % battle.price(battle.actor(),k),Vector2(16,13),Vector2(348,26),16,true)
        button(pop,"Закрыть",383,10,110,28,close_list)
        for i in picking.size():
            var id=picking[i]
            var item=B.ITEMS.describe(id,battle.bag.get(id,0))
            var name_tag=item.get("name","Походный клинок" if id=="travel" else "Освободить руку")
            if k=="item":name_tag+="  ×%d" % battle.bag[id]
            var n=button(pop,name_tag,13+244*(i%2),47+39*int(i/2),238,34,confirm.bind(i),item.get("description",""))
            n.mouse_entered.connect(highlight.bind(i))
        highlight(index)
    else:execute(battle.preview(k))
func highlight(i):
    if not pop:return
    index=i
    for j in picking.size():pop.get_child(j+2).add_theme_color_override("font_color",Color(GOLD if j==index else "ded9c4"))
    var p=battle.preview(mode,picking[i])
    info.hint.text=p.reason if not p.ok else ("Лечение +%d   ·   " % p.heal if p.has("heal") else "")+B.ITEMS.describe(picking[i],1).get("description","Снять снаряжение")
func confirm(i):
    if not pop or i>=picking.size():return
    var p=battle.preview(mode,picking[i])
    close_list()
    execute(p)
func _target(id):
    if busy or battle.result:return
    if mode=="item" and id=="hans":confirm(index);return
    if not pop:execute(battle.preview(selection,id))
func _input(event):
    if not battle or busy or battle.result:return
    if event is InputEventKey and event.pressed and not event.echo:
        var key=event.physical_keycode if event.physical_keycode else event.keycode
        if key==KEY_ESCAPE:close_list();choose("attack");return
        var delta={KEY_UP:Vector2i.UP,KEY_DOWN:Vector2i.DOWN,KEY_LEFT:Vector2i.LEFT,KEY_RIGHT:Vector2i.RIGHT}.get(key,Vector2i.ZERO)
        if pop:
            if key==KEY_ENTER:confirm(index)
            else:highlight(posmod(index+delta.x+2*delta.y,picking.size()))
        elif key==KEY_ENTER:activate(cursor)
        elif delta: hover((cursor+delta).clamp(Vector2i.ZERO,Vector2i(9,5)))
        else:
            var i=KEYS.find(char(key)) if key<128 else -1
            if i>=0:choose(COMMANDS[i])
    if pop:return
    if event is InputEventMouse:
        var q=Vector2i(((event.position-ORIGIN)/STEP).floor())
        if q.x<0 or q.y<0 or q.x>=10 or q.y>=6:return
        if event is InputEventMouseMotion and q!=cursor:hover(q)
        if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:activate(q)
func activate(q):
    var u=battle.occupant(q)
    if u:_target(u.id)
    else:execute(battle.preview("move",q))
func sound(id):
    var player=effects.pop_front()
    effects.append(player)
    player.stream=load("res://assets/audio/ambient/"+id+".ogg")
    player.volume_db=-5
    player.play()
func _cancel():
    canceled=true
    busy=true
func ready_turn():
    if canceled:return
    busy=not battle.result and battle.actor().team!=0
    refresh()
    if battle.result:
        info.hint.text={"victory":"Победа","defeat":"Поражение","retreated":"Отход"}[battle.result]+"    /    "+("Выберите следующее испытание" if practice else "Столкновение на вырубке окончено")
        if not practice:button(self,"Вернуться в лес",736,405,209,31,leave)
    elif busy:enemy_turn.call_deferred()
func leave():
    _cancel()
    controller.finish_encounter(battle.result,battle.units.hans.hp,battle.potions)
func enemy_turn():
    if canceled or not is_inside_tree():return
    info.hint.text=battle.actor().name+" выбирает позицию…"
    await get_tree().create_timer(.04 if fast.button_pressed else .38).timeout
    if not canceled and is_inside_tree():execute(AI.decide(battle))
func execute(p):
    if not p.ok:info.hint.text=p.reason;return
    busy=true
    refresh()
    var b=battle
    var u=b.actor()
    var node=actors[u.id]
    var speed=3.0 if fast.button_pressed else 1.0
    var hit=p.key in b.cfg.strikes
    var victim=b.units[p.target] if hit else u
    var driver=anim.get(u.id)
    var clip="attack" if hit else ("dodge" if p.key=="dodge" else "use_invoke")
    info.hint.text="%s    /    %s    ·    %d ОД" % [u.name,b.cfg.strikes.get(p.key,b.cfg.support.get(p.key,["Сближение" if p.key=="pursue" else "Передышка"]))[0],p.cost]
    for q in p.path:
        sound("living_mud0" if b.tile(q)=="m" else "living_trail0")
        await create_tween().tween_property(node,"position",center(q)+Vector2(0,16),.17/speed).finished
        if canceled:return
    var pos=node.position
    var duration=0.0
    if hit or p.key in ["item","dodge","rally"]:
        if driver and driver.has(clip):
            duration=driver.play(clip,speed,true)
            while driver.key_pending and not canceled:await get_tree().process_frame
            if canceled:return
            duration-=driver.key_time(clip,speed)
            driver.release_key()
        elif hit:
            await create_tween().tween_property(node,"position",pos+pos.direction_to(actors[victim.id].position)*16,.19/speed).finished
            if canceled:return
            create_tween().tween_property(node,"position",pos,.23/speed)
    var hp={}
    for a in b.units.values():hp[a.id]=a.hp
    b.resolve(p)
    if hit:
        var landed=hp[victim.id]>victim.hp
        sound(("wood_1" if u.weapon in ["club","branch","fang"] else ("living_dishes" if "guard" in victim.states else "axe_1")) if landed else "leaves_2")
        if victim.id in anim:anim[victim.id].play("death" if not victim.alive() else ("hit" if landed else "dodge"),speed)
        if not landed:float_text(victim,"Мимо",speed)
    elif p.key=="item":sound("living_brew")
    elif p.key in ["guard","swap","counter"]:sound("living_dishes")
    for a in b.units.values():
        var diff=a.hp-hp[a.id]
        if diff:
            float_text(a,"%+d" % diff,speed)
            if diff<0:
                actors[a.id].modulate=Color("ed947d")
                create_tween().tween_property(actors[a.id],"modulate",Color.WHITE,.32/speed)
    info.logbook.text="\n".join(b.log.slice(maxi(0,b.log.size()-(8 if practice else 10))))
    await get_tree().create_timer(maxf(duration,(.68 if hit or p.key=="item" else .23)/speed)).timeout
    if canceled:return
    selection="attack"
    if not b.result and b.actor().team==0:cursor=b.enemies(b.units.hans)[0].cell
    ready_turn()
func float_text(u,value,speed):
    var at=actors[u.id].position-Vector2(20,73)
    var msg=STYLE.label(self,value,at,Vector2(94,28),18,true)
    msg.modulate=Color("ffe0ab")
    var tween=create_tween()
    tween.tween_property(msg,"position",at-Vector2(0,23),.64/speed)
    tween.tween_callback(msg.queue_free)
