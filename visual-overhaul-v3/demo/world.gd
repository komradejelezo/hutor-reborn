extends Node2D
# Every prop has a foot pivot. The shared sorting parent also contains the actors.
const HUT = Vector2(538,469)
const LODGE = Vector2(246,739)
const FORGE = Vector2(1042,464)
const BARN = Vector2(1300,377)
const ROOM = Vector2(2440,600)
const EXIT = ROOM + Vector2(0,145)
const TINT = [Color("a15533"),Color("934938"),Color("ebad60"),Color("866446")]
const NAMES = {"wood":"Дровосек","elder":"Хозяйка","smith":"Кузнец","guard":"Дозорный","wolf":"Серый волк","leshy":"Леший"}
var rng=RandomNumberGenerator.new()
var sky=CanvasModulate.new()
var lights=[]
var trees=[]
var houses=[]
var actions=[]
var npcs=[]
var enemies=[]
var flames=[]
var emitters=[]
var planks=[]
var cover=[]
var loaded={}
var player=CharacterBody2D.new()
var cam=Camera2D.new()
var hero=Sprite2D.new()
var lamp=PointLight2D.new()
var room_id=-1
var hearth:Sprite2D
var rugs:Sprite2D
var furniture=[]
var home_stuff=[]
var closed_chest:Sprite2D
var has_cache=false

func tex(key):
    if not loaded.has(key): loaded[key]=load("res://art/"+key+".png")
    return loaded[key]

func image(key,at,layer=0,parent=null):
    var n=Sprite2D.new()
    n.texture=tex(key)
    n.position=at
    n.z_index=layer
    if parent==null:add_child(n)
    else:parent.add_child(n)
    return n

func collider(at,size,parent=null):
    var body=StaticBody2D.new()
    body.position=at
    if parent==null:add_child(body)
    else:parent.add_child(body)
    var box=CollisionShape2D.new()
    box.shape=RectangleShape2D.new()
    box.shape.size=size
    body.add_child(box)
    return body

func shadow(at,w,h,a=.84):
    var n=image('shade',at,-6)
    n.scale=Vector2(w,h)/83.
    n.modulate.a=a

func prop(key,x,y,size=1.,width=0.,depth=0.,flip=false):
    var p=Vector2(x,y)
    var n=image(key,p)
    n.offset.y=-n.texture.get_height()*.5
    n.scale=Vector2.ONE*size
    n.flip_h=flip
    var w=n.texture.get_width()*size
    if width>0: collider(p-Vector2(0,depth*.5+3),Vector2(width,depth))
    if key in ['pine','birch','brush','herb0','herb1','herb2']:trees.append([n,size,trees.size()*.72])
    if key in ['pine','birch','izba','barn','forge','lodge','well','lantern','gate','charm']:cover.append(n)
    if not key.begins_with('herb'):
        shadow(p-Vector2(0,max(3,depth*.32)),w*.72,max(w*.144,depth*.66),.84)
    return n

func glow(p,r,e=1.,kind=0):
    var n=PointLight2D.new()
    n.texture=tex('halo')
    n.texture_scale=r/96.
    n.color=[Color("ffac56"),Color("ff8042"),Color("ffcd78"),Color("bbc75a")][kind]
    n.position=p
    add_child(n)
    lights.append([n,e,lights.size()*1.762,kind])
    return n

func lantern(x,y):
    prop('lantern',x,y,1.,9,8)
    glow(Vector2(x+6,y-56),136,1.21)

func house(key,x,y,w,d,door,windows,stack,id):
    prop(key,x,y,1.,w,d)
    actions.append([door,'door',id])
    for off in windows:glow(Vector2(x,y)+off,115,1.01)
    if stack!=Vector2.ZERO:emitters.append(Vector2(x,y)+stack)
    if key=='forge':
        glow(Vector2(x-59,y-61),146,1.6,1)
        flames.append(Vector2(x-60,y-59))

func populate():
    y_sort_enabled=true
    rng.seed=728
    add_child(sky)
    image('paths',Vector2(832,608),-10)
    for i in range(390):
        var p=Vector2(rng.randi_range(21,1640),rng.randi_range(27,1184))
        if abs(p.x-750)<100 or abs(p.y-520)<55 or abs(p.y-910)<65:continue
        prop("herb"+str(i%3),p.x,p.y,rng.randf_range(.53,.99))
    for i in range(43):
        var x=rng.randi_range(5,1660)
        var y=rng.randi_range(130,320)
        if abs(x-757)<85:continue
        var n=prop('pine' if i%5 else 'birch',x,y,rng.randf_range(.73,1.26),25,17,i%2==1)
        n.modulate=Color(.65,.78,.85)
    for i in range(37):
        var x=rng.randi_range(0,1664)
        var y=rng.randi_range(1080,1320)
        # Keep the tallest foreground tips below the two duels.
        if x>801 and x<1465:y=maxi(y,1272)
        prop('pine',x,y,rng.randf_range(.67,1.14),23,18,i%2==0)
    for i in range(30):
        var x=rng.randi_range(0,125) if i%2 else rng.randi_range(1490,1664)
        var y=rng.randi_range(220,1065)
        prop('pine' if i%4 else 'birch',x,y,rng.randf_range(.81,1.16),23,19)
    for p in [[303,412],[365,440],[660,353],[865,355],[1181,328],[1395,518],[396,713],[1222,700],[479,754],[931,379],[261,877],[1068,801],[1388,796],[1438,756],[429,905],[620,846],[570,855],[1085,818],[1265,757]]:
        prop('birch' if p[0]%3==0 else 'pine',p[0],p[1],rng.randf_range(.81,1.09),24,14,p[0]%2==1)
        for j in range(3):
            prop('brush',p[0]+rng.randi_range(-67,66),p[1]+rng.randi_range(-9,14),rng.randf_range(.43,.91),0,0,j==1)
    house('izba',501,460,241,100,HUT,[Vector2(-84,-81),Vector2(-28,-80),Vector2(-5,-152)],Vector2(-63,-278),0)
    house('lodge',246,728,211,94,LODGE,[Vector2(-63,-66),Vector2(54,-59)],Vector2(67,-237),1)
    house('forge',1042,454,222,92,FORGE,[Vector2(-75,-84),Vector2(83,-69)],Vector2(-58,-257),2)
    house('barn',1285,367,161,73,BARN,[Vector2(-45,-86),Vector2(52,-91)],Vector2.ZERO,3)
    prop('well',840,548,.87,64,34)
    actions.append([Vector2(840,555),'well',0])
    for p in [[448,462],[462,469],[926,463],[1159,461],[1382,363],[329,731],[611,485]]:
        prop('barrel',p[0],p[1],.88,17,10)
    for p in [[420,467],[897,466],[1188,470],[1370,393],[352,748]]:prop('crate',p[0],p[1],.93,27,14)
    prop('tools',1090,459,1.,30,11)
    prop('anvil',995,507,1.,23,11)
    prop('cart',1206,557,1.08,83,22,true)
    prop('cart',373,619,.85,73,18)
    actions.append([Vector2(1202,566),'cart',0])
    prop('gate',843,774)
    for s in [-1,1]:collider(Vector2(843+94*s,770),Vector2(49,12))
    for x in [309,490,665,1032,1212,1390]:
        prop('fence',x,777,1.,181,10)
        for j in range(4):prop('brush',x+rng.randi_range(-82,82),779+rng.randi_range(-5,9),rng.randf_range(.32,.61))
    for p in [[446,620],[603,620],[1273,512],[1335,638],[1150,638]]:
        prop('fence',p[0],p[1],.81,145,9)
    for p in [[657,522],[902,453],[762,757],[924,757],[340,749],[1323,420],[1426,914]]:lantern(p[0],p[1])
    for p in [Vector2(957,612),Vector2(659,972)]:
        prop('fire',p.x,p.y,1.,32,16)
        flames.append(p-Vector2(0,12))
        glow(p-Vector2(0,18),177,1.78,1)
        emitters.append(p-Vector2(0,31))
        actions.append([p,'fire',0])
    for p in [Vector2(915,802),Vector2(1353,870),Vector2(667,453)]:
        prop('charm',p.x,p.y,1.,9,6)
        actions.append([p,'charm',0])
    for p in [[370,490],[679,528],[781,624],[927,529],[1049,586],[1183,487],[425,717],[974,939],[1254,921]]:
        planks.append(Vector2(p[0],p[1]))
    villager('wood',541,581,'На колее следы волка. Я слышал его за частоколом.')
    villager('elder',604,486,'Возьми настойку из сундука у печи. В лесу пригодится.')
    villager('smith',1013,499,'Держи клинок перед собой. Ударь, когда зверь отступит.')
    villager('guard',892,751,'За воротами леший. Прикройся, когда он поднимет посох.')
    enemy('wolf',1073,915,3)
    enemy('leshy',1327,928,5)
    collider(Vector2(832,64),Vector2(1664,135))
    collider(Vector2(832,1130),Vector2(1664,130))
    collider(Vector2(45,600),Vector2(90,1200))
    collider(Vector2(1614,600),Vector2(92,1200))
    build_room()

func build_room():
    var x=ROOM.x
    var y=ROOM.y
    image('floor',ROOM,-9)
    rugs=image('rug',ROOM+Vector2(-39,16),-8)
    rugs.scale=Vector2(1.34,1.34)
    for i in range(4):image('logs',ROOM+Vector2(-231+154*i,-150),-7)
    for j in [-1,1]:
        image('window',ROOM+Vector2(j*114,-146),-6)
        glow(ROOM+Vector2(j*114,-139),176,.83,2)
        for k in range(3):
            var logwall=image('logs',ROOM+Vector2(297*j,-43+101*k),-7)
            logwall.rotation=PI/2
            logwall.scale=Vector2(.71,.28)
        collider(ROOM+Vector2(286*j,0),Vector2(11,480))
    collider(ROOM+Vector2(0,-95),Vector2(620,15))
    collider(ROOM+Vector2(0,169),Vector2(620,18))
    prop('door',x,y-89)
    hearth=prop('stove',x-207,y-49,1.27,61,25)
    glow(ROOM+Vector2(-207,-93),210,1.53,1)
    flames.append(ROOM+Vector2(-207,-93))
    prop('shelf',x+204,y-61,1.17,76,22)
    prop('table',x-54,y+13,1.43,92,29)
    prop('bench',x-53,y+56,1.22,78,11)
    prop('candle',x-65,y-29,1.26)
    glow(ROOM+Vector2(-65,-49),118,1.14,2)
    closed_chest=prop('crate',x-164,y+42,1.,31,14)
    home_stuff.append(prop('bed',x+195,y+79,1.51))
    home_stuff.append(prop('brush',x+126,y+132,.74))
    furniture.append(prop('anvil',x+195,y+75,1.53))
    furniture.append(prop('tools',x+204,y+25,1.42))
    furniture.append(prop('barrel',x+132,y+59))
    collider(ROOM+Vector2(193,45),Vector2(72,54))
    for j in range(3):prop('barrel',x-244+j*29,y+130,1.,23,15)
    image('rug',EXIT,-8).scale=Vector2(.48,.39)
    actions.append([EXIT,'exit',0])
    actions.append([ROOM+Vector2(-164,51),'chest',0])
    actions.append([ROOM+Vector2(-53,23),'table',0])

func actor(key,p,rows):
    var n=image(key,p)
    n.hframes=8
    n.vframes=rows
    n.offset.y=-22
    var under=image("shade",Vector2(0,-1),-5,n)
    under.scale=Vector2(0.29,0.08)
    return n

func villager(key,x,y,words):
    var pos=Vector2(x,y)
    var n=actor(key,pos,2)
    npcs.append(n)
    actions.append([pos,key,words])
    collider(pos-Vector2(0,4),Vector2(11,7))

func enemy(key,x,y,health):
    var p=Vector2(x,y)
    var n=actor(key,p,4)
    var body=CharacterBody2D.new()
    body.position=p
    body.collision_layer=4
    body.collision_mask=1
    body.motion_mode=CharacterBody2D.MOTION_MODE_FLOATING
    var col=CollisionShape2D.new()
    col.shape=CircleShape2D.new()
    col.shape.radius=10
    body.add_child(col)
    add_child(body)
    n.reparent(body)
    n.position=Vector2.ZERO
    enemies.append({'key':key,'body':body,'sprite':n,'home':p,'hp':health,'max':health,'swing':0.,'cool':.3,'red':0.,'fall':0.})

func spawn():
    player.position=Vector2(707,572)
    player.motion_mode=CharacterBody2D.MOTION_MODE_FLOATING
    player.collision_layer=2
    player.collision_mask=1
    add_child(player)
    var feet=CollisionShape2D.new()
    feet.shape=CapsuleShape2D.new()
    feet.shape.radius=6
    feet.shape.height=12
    feet.position.y=-3
    player.add_child(feet)
    var sh=image('shade',Vector2(0,-2),-4,player)
    sh.scale=Vector2(.29,.074)
    hero.texture=tex('hans')
    hero.hframes=8
    hero.vframes=28
    hero.offset.y=-22
    player.add_child(hero)
    add_child(cam)
    cam.enabled=true
    lamp.texture=tex('halo')
    lamp.texture_scale=1.18
    lamp.color=Color("ffce8c")
    lamp.position=Vector2(0,-33)
    player.add_child(lamp)
