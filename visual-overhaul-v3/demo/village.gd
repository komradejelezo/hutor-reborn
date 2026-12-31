extends "res://world.gd"
const SPEED=94.
const DIRS=[Vector2.DOWN,Vector2.RIGHT,Vector2.UP,Vector2.LEFT]
const ROOMS=["Изба у колодца","Дом ткачихи","Кузница","Амбар"]
var elapsed=0.
var hour=14.2
var auto_time=true
var night=0.
var dusk=0.
var rain=0.
var raining=false
var magnify=1
var facing=0
var state=0
var phase=0.
var hp=6
var strike_done=false
var blocking=false
var last_exit=Vector2.ZERO
var closest=[]
var message=""
var sender=""
var timer=0.
var replay=false
var shots=""
var snaps={}
var hud
var target=Vector2.ZERO
var rush=false
var marks={}
var flash=0.
var swingfx=0.
var test=false
var records=[]
var held=false
var healing=0
var auto_block=false

func _ready():
    for arg in OS.get_cmdline_user_args():
        if arg=="--tour":replay=true
        if arg=="--test":test=true
        if arg.begins_with("--shots="):shots=arg.trim_prefix("--shots=")
    populate()
    spawn()
    var overlay=CanvasLayer.new()
    add_child(overlay)
    hud=preload("res://hud.gd").new()
    hud.world=self
    overlay.add_child(hud)
    cam.position=player.position-Vector2(0,83)
    climate()
    if test:call_deferred("qa")

func note(t):
    records.append(t)
    if replay or test:print("EVENT ",snapped(elapsed,.01)," ",t," ",player.position.round())

func say(words,key=""):
    message=words
    sender=key
    timer=3.1
    note(words)

func _unhandled_key_input(e):
    if replay or not e.pressed or e.echo:return
    match e.physical_keycode:
        KEY_E:use()
        KEY_F,KEY_SPACE:attack()
        KEY_T:auto_time=not auto_time
        KEY_N:hour=fmod(hour+4.,24.)
        KEY_P:raining=not raining
        KEY_1,KEY_2,KEY_3:magnify=e.physical_keycode-KEY_0
        KEY_R:get_tree().reload_current_scene()
        KEY_H:hud.help=not hud.help
        KEY_Q:drink()

func _unhandled_input(e):
    if replay:return
    if e is InputEventMouseButton and e.pressed:
        if e.button_index==MOUSE_BUTTON_LEFT:
            face(get_global_mouse_position()-player.position)
            attack()
        if e.button_index==MOUSE_BUTTON_WHEEL_UP:magnify=min(3,magnify+1)
        if e.button_index==MOUSE_BUTTON_WHEEL_DOWN:magnify=max(1,magnify-1)

func climate():
    var sun=cos((hour-12.)*PI/12.)
    night=1.-smoothstep(-.36,.34,sun)
    dusk=exp(-pow(sun*4.,2.))
    var col=Color(.97,.98,.98).lerp(Color(.34,.45,.67),night)
    col=col.lerp(Color(1.06,.69,.49),dusk*.71)
    if room_id>=0:col=Color(.73,.62,.58).lerp(Color(.42,.40,.49),night)
    sky.color=col.lerp(Color(.48,.59,.68),rain*.37 if room_id<0 else 0.)
    lamp.energy=.07+.59*night+(.27 if room_id>=0 else 0.)
    for l in lights:
        var light=l[0]
        light.enabled=(light.position.x>1900)==(room_id>=0) and light.position.distance_to(cam.position)<730
        if light.enabled:
            var base=.19+night*.91+dusk*.49
            if l[3]==1 or l[3]==2:base=.94+night*.4
            light.energy=l[1]*base*(1.+.063*sin(7.*elapsed+l[2])+.032*cos(17.*elapsed-l[2]))
    for t in trees:
        var n=t[0]
        if n.position.distance_squared_to(cam.position)<480000:
            n.skew=(.013+.018*rain)*sin(elapsed*1.65+t[2])+.005*sin(elapsed*3.+n.position.x*.012)
    for n in cover:
        var hides=occludes(n,player.position)
        for foe in enemies:
            if foe.hp>0 and player.position.distance_squared_to(foe.body.position)<23500:
                hides=hides or occludes(n,foe.body.position)
        n.modulate.a=.16 if hides else 1.

func occludes(n,p):
    var r=p-n.position
    return abs(r.x)<n.texture.get_width()*n.scale.x*.45+4 and r.y<0 and r.y> -n.texture.get_height()*n.scale.y-3

func nearest():
    closest=[]
    var distance=48.
    for a in actions:
        var d=player.position.distance_to(a[0])
        if d<distance:
            distance=d
            closest=a

func use():
    if hp<=0:return
    nearest()
    if closest.is_empty():return
    var a=closest
    match a[1]:
        'door':
            last_exit=a[0]+Vector2(0,19)
            room_id=a[2]
            player.position=EXIT-Vector2(0,26)
            facing=2
            for n in furniture:n.visible=room_id>=2
            for n in home_stuff:n.visible=room_id<2
            rugs.modulate=TINT[room_id].lightened(.52)
            timer=0.
            note(ROOMS[room_id])
        'exit':
            room_id=-1
            player.position=last_exit
            facing=0
            timer=0.
            note("Наружу")
        'well':
            hp=6
            say("Студёная вода возвращает силы.")
        'chest':
            if not has_cache:
                has_cache=true
                healing+=1
                closed_chest.modulate=Color(.61,.54,.47)
                say("Взята настойка. Нажмите Q, чтобы выпить.")
            else:say("Сундук пуст.")
        'fire':
            hp=6
            say("У костра можно перевести дух.")
        'charm':say("На дереве вырезано солнце. Под ним — свежие следы.")
        'table':say("В глиняном кувшине пахнет полынью.")
        'cart':say("На ободе колеса засохла чёрная смола.")
        _:say(a[2],a[1])
    nearest()
    focus(true)

func drink():
    if hp>0 and healing>0 and hp<6:
        hp=6
        healing-=1
        say("Настойка восстановила силы.")

func face(d):
    if d.length_squared()<.00001:return
    facing=(1 if d.x>0 else 3) if abs(d.x)>abs(d.y) else (0 if d.y>0 else 2)

func change(s):
    if state!=s:phase=0.
    state=s

func attack():
    if hp<=0 or state in [3,5]:return
    strike_done=false
    change(3)

func strike():
    swingfx=.14
    for e in enemies:
        var d=e.body.position-player.position
        if e.hp>0 and d.length()<73 and DIRS[facing].dot(d.normalized())>.1:
            e.hp-=1
            e.red=.15
            note("Попадание "+e.key+" "+str(e.hp))
            if e.hp<=0:
                e.fall=0.
                say(NAMES[e.key]+" повержен.")
                if enemies[0].hp<=0 and enemies[1].hp<=0:say("Лесная тропа свободна.")

func damage(d):
    if hp<=0:return
    if state==4 and DIRS[facing].dot(d.normalized())>0:
        flash=.1
        note("Блок")
        return
    hp-=1
    flash=.29
    note("Урон "+str(hp))
    change(6 if hp<=0 else 5)

func foes(dt):
    for e in enemies:
        e.red=maxf(0.,e.red-dt)
        var n=e.sprite
        n.modulate=Color(1.9,.54,.33) if e.red>0 else Color.WHITE
        if e.hp<=0:
            e.fall+=dt
            n.frame=24+mini(7,int(e.fall*10))
            continue
        var d=player.position-e.body.position
        var dist=d.length()
        var pursuing=dist<153 and player.position.y>806 and room_id<0 and hp>0
        var vector=d.normalized() if pursuing else (e.home-e.body.position).normalized()
        var action=0
        e.cool-=dt
        if e.swing>0:
            action=2
            var prev=e.swing
            e.swing-=dt
            if prev>.34 and e.swing<=.34 and dist<59:damage(-d)
        elif pursuing and dist<43:
            if e.cool<=0:
                e.swing=.77
                e.cool=1.81
        elif pursuing or e.body.position.distance_to(e.home)>3:
            action=1
            e.body.velocity=vector*(61 if e.key=='wolf' else 46)
            e.body.move_and_slide()
        if abs(vector.x)>.1:n.flip_h=vector.x<0
        n.frame=8*action+(clampi(int((.77-e.swing)*10),0,7) if action==2 else int(elapsed*(10 if action==1 else 6))%8)

func focus(snap=false):
    var z=float(magnify)
    var p=player.position-Vector2(0,83./z)
    if room_id>=0:
        z=maxf(1.5,z)
        p=ROOM-Vector2(0,22) if z<=1.5 else player.position-Vector2(0,56./z)
    else:
        p.x=clampf(p.x,480/z,1664-480/z)
        p.y=clampf(p.y,270/z,1216-270/z)
    if snap or cam.zoom.x!=z:cam.position=p.round()
    else:cam.position=cam.position.lerp(p,.16)
    cam.zoom=Vector2.ONE*z

func axis():
    return Vector2(int(Input.is_physical_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-int(Input.is_physical_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)),int(Input.is_physical_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN))-int(Input.is_physical_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP))).normalized()

func _physics_process(dt):
    elapsed+=dt
    if auto_time:hour=fmod(hour+dt*(1./3. if replay else .13),24.)
    rain=move_toward(rain,float(raining),dt*.52)
    timer=maxf(0,timer-dt)
    flash=maxf(0,flash-dt)
    swingfx=maxf(0,swingfx-dt)
    var d=axis()
    rush=Input.is_key_pressed(KEY_SHIFT)
    blocking=Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) or Input.is_physical_key_pressed(KEY_B)
    if replay:d=tour()
    phase+=dt
    if state==3 and phase>=.315 and not strike_done:
        strike_done=true
        strike()
    if (state==3 and phase>.68) or (state==5 and phase>.45):change(0)
    if state not in [3,5,6]:
        if not blocking:face(d)
        change(4 if blocking else (0 if d.is_zero_approx() else (2 if rush else 1)))
        player.velocity=d*SPEED*(.33 if blocking else (1.63 if rush else 1.))
        player.move_and_slide()
    var fps=[6.,8.9,13.,11.8,7.,17.,9.]
    var index=int(phase*fps[state])
    hero.frame=(facing*7+state)*8+(mini(7,index) if state in [3,5,6] else index%8)
    hero.modulate=Color(1.8,.62,.56) if flash>.14 else Color(1.15,1.13,1.09)
    for i in range(npcs.size()):
        var beat=int(elapsed*7+i*6)
        npcs[i].frame=beat%8+(8 if int(beat/8)%3!=0 else 0)
    foes(dt)
    nearest()
    focus()
    climate()
    hud.queue_redraw()

func once(name,at):
    if elapsed<at or marks.has(name):return false
    marks[name]=true
    return true

func go(x,y,fast=false):
    rush=fast
    var d=Vector2(x,y)-player.position
    return d.normalized() if d.length()>3.3 else Vector2.ZERO

func duel(e,start):
    if e.hp<=0:return Vector2.ZERO
    var d=e.body.position-player.position
    face(d)
    if d.length()>49:return go(e.body.position.x,e.body.position.y,true)
    if elapsed<start+1.4:
        blocking=true
    elif e.swing>.32 and e.swing<.7 and state!=3:
        blocking=true
    else:attack()
    return Vector2.ZERO

# Deterministic input driver, same movement, interactions and combat as manual play.
func tour():
    if once("zoom",3.1):magnify=2
    if once("wood",5.8):use()
    if once("close",7.4):magnify=3
    if once("talk",8.55):use()
    if once("z1",10.1):magnify=1
    if once("inside",11.4):use()
    if once("chest",14.1):use()
    if once("out",18.9):use()
    if once("heal",23.3):use()
    if once("evening",24.7):magnify=2
    if once("smith",27.45):use()
    if once("wide",29.5):magnify=1
    if once("rain",30.):raining=true
    if once("guard",34.4):use()
    if once("forest",37.7):magnify=2
    if once("dry",41.5):raining=false
    if once("wide2",52.5):magnify=1
    if once("tonic",55.):drink()
    if once("road",60.):magnify=2
    if once("back",65.):magnify=1
    if elapsed<3.3:return Vector2.ZERO
    if elapsed<5.5:return go(562,570)
    if elapsed<7.:return Vector2.ZERO
    if elapsed<9.7:return go(579,506)
    if elapsed<11.4:return go(542,481)
    if elapsed<11.9:return Vector2.ZERO
    if elapsed<13.5:return go(2283,678,true)
    if elapsed<15.8:return Vector2.ZERO
    if elapsed<18.8:return go(2440,731)
    if elapsed<19.8:return Vector2.ZERO
    if elapsed<20.7:return go(570,537)
    if elapsed<23.9:return go(816,570)
    if elapsed<25.4:return go(974,554,true)
    if elapsed<29.6:return go(1019,526)
    if elapsed<31.:return go(882,599,true)
    if elapsed<34.6:return go(864,735)
    if elapsed<36.1:return go(839,827)
    if elapsed<37.5:return go(974,917,true)
    if elapsed<43.1:return duel(enemies[0],37.5)
    if elapsed<45.6:return go(1235,921,true)
    if elapsed<52.6:return duel(enemies[1],45.6)
    if elapsed<53.7:return Vector2.ZERO
    if elapsed<57.5:return go(848,898,true)
    if elapsed<59.1:return go(835,717,true)
    if elapsed<61.3:return go(759,602)
    if elapsed<62.8:return go(687,551)
    if elapsed<65.:return go(547,510)
    if elapsed<68.:return go(704,549)
    facing=0
    return Vector2.ZERO

func _process(_dt):
    if shots!="" and replay:
        for entry in [[2,"square"],[6.1,"wood"],[8.8,"zoom3"],[13.6,"interior"],[22.9,"dusk"],[27.8,"smith"],[33.1,"rain"],[38.6,"wolf"],[46.7,"leshy"],[55.1,"dawn"],[69.5,"return"]]:
            if elapsed>=entry[0] and not snaps.has(entry[1]):
                snaps[entry[1]]=true
                shoot(entry[1])

func shoot(key):
    await RenderingServer.frame_post_draw
    var img=get_viewport().get_texture().get_image()
    img.save_png(shots+"/"+key+".png")

func qa():
    # Test positions are used only by --test, never in a recorded tour.
    set_physics_process(false)
    await get_tree().physics_frame
    var checks=[]
    for i in range(4):
        player.position=[HUT,LODGE,FORGE,BARN][i]
        use()
        checks.append(room_id==i)
        player.position=EXIT
        use()
        checks.append(room_id==-1)
    player.position=Vector2(500,473)
    checks.append(player.test_move(player.global_transform,Vector2(0,-55)))
    facing=1
    change(4)
    damage(Vector2.RIGHT)
    checks.append(hp==6)
    change(0)
    for i in range(6):damage(Vector2.RIGHT)
    checks.append(hp==0 and state==6)
    for i in [1,2,3]:
        magnify=i
        focus(true)
        checks.append(cam.zoom.x==i)
    print("QA ",checks)
    get_tree().quit(1 if false in checks else 0)
