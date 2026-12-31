extends Node2D
var world
var help=false
var shade:ImageTexture
const GOLD=Color("dbad68")
const IVORY=Color("f1e2bd")
const INK=Color(.054,.061,.076,.91)
const EDGE=Color("966c42")
const LABELS={"well":"Выпить воды","chest":"Открыть сундук","exit":"Выйти","table":"Осмотреть стол","fire":"Отдохнуть","cart":"Осмотреть телегу","charm":"Осмотреть оберег"}
func _ready():
    var img=Image.create(240,135,false,Image.FORMAT_RGBA8)
    for x in range(240):
        for y in range(135):
            var f=pow(Vector2(x/120.-1.,y/67.5-1.).length()*.8,3.)
            img.set_pixel(x,y,Color(.019,.04,.09,clamp(f*.39,0.,.65)))
    shade=ImageTexture.create_from_image(img)
func txt(x,y,s,size=14,c=IVORY):
    draw_string(ThemeDB.fallback_font,Vector2(x,y),s,HORIZONTAL_ALIGNMENT_LEFT,-1,size,c)
func pane(x,y,w,h):
    draw_rect(Rect2(x,y,w,h),INK)
    draw_rect(Rect2(x+2,y+2,w-4,h-4),EDGE,false,1.)
    for j in [x+1,x+w-4]:
        for v in [y+1,y+h-4]:draw_rect(Rect2(j,v,3,3),GOLD)
func spot(v):
    return (world.get_canvas_transform()*v).round()
func glow(center,r,col):
    draw_texture_rect(world.tex("halo"),Rect2(center-Vector2.ONE*r,Vector2.ONE*2*r),false,col)
func weather():
    var w=world
    var t=w.elapsed
    var z=w.cam.zoom.x
    var rain=w.rain
    if w.room_id<0:
        for p in w.planks:
            var q=spot(p)
            if q.x< -84 or q.x>1040:continue
            for i in range(9):
                var b=q+Vector2(sin(i*8.6)*14,i*1.44)*z
                var length=(4+6*(1+cos(i*1.65)))*z
                draw_line(b-Vector2(length,0),b+Vector2(length,0),Color(.49,.61,.67,.07+.26*rain),z)
                if rain>.1:
                    var l=fmod(t*2+i*.413,1.)
                    draw_line(b-Vector2(l*6,0),b+Vector2(l*6,0),Color(.73,.81,.86,rain*(1-l)*.61))
        for p in w.emitters:
            var q=spot(p)
            if q.x< -280 or q.x>1020:continue
            for j in range(19):
                var life=fmod(t*.18+j/19.,1.)
                var h=life*104*z
                var v=q+Vector2(h*(.42+rain*.34)+z*6*sin(t*1.7+j*.62),-h)
                var r=(9+life*43)*z
                glow(v,r,Color(.71,.73,.72,(1-life)*.29))
        for i in range(13):
            var x=fposmod(i*233.65+t*(10+i*.39)-w.cam.position.x*.41,1490)-270
            var y=fposmod(153*i-w.cam.position.y*.22+sin(t*.34+i)*19,700)-90
            draw_texture_rect(w.tex('smoke'),Rect2(x-292,y-85,584,170),false,Color(.66,.78,.81,.036+.104*w.night+rain*.08))
        if w.night>.02:
            for i in range(71):
                var pos=Vector2(i*197%1601,253+i*173%763)+Vector2(17*cos(t*.87+i),9*sin(t*1.26+i*17))
                var p=spot(pos)
                var k=w.night*(.5+.49*sin(t*1.9+i*3.33))*(1-rain)
                glow(p,11*z,Color(.77,.85,.26,k*.43))
                draw_rect(Rect2(p,Vector2(2,2)*z),Color(.91,.97,.43,k))
        if rain>.001:
            for i in range(351):
                var p=Vector2(fposmod(i*153.82+t*96,985)-13,fposmod(i*53.19+t*(280+i%8*11),570)-21)
                draw_line(p,p+Vector2(2,6+i%6),Color(.69,.81,.92,.26*rain))
    for p in w.flames:
        var q=spot(p)
        if q.x< -30 or q.x>1000:continue
        for j in range(14):
            var k=fmod(j/14.+t*.86,1.)
            var b=q+Vector2(9*sin(j*14.+t)*(1.-k),-k*26)*z
            draw_rect(Rect2(b.round(),Vector2(2,3)*z),Color(1.,.47+k*.46,.14,(1.-k)*.96))
        glow(q,38*z,Color(1.,.42,.15,.4))
    draw_texture_rect(shade,Rect2(0,0,960,540),false)
func _draw():
    var w=world
    if not w:return
    weather()
    var p=spot(w.player.position)
    var z=w.cam.zoom.x
    if w.swingfx>0:
        var a=w.DIRS[w.facing].angle()
        draw_arc(p-Vector2(0,26*z),37*z,a-.79,a+.87,16,Color(.98,.85,.61,w.swingfx*3.8),z)
    for e in w.enemies:
        if e.hp<=0 or w.player.position.distance_to(e.body.position)>153:continue
        var point=spot(e.body.position)-Vector2(24,(76 if e.key=='leshy' else 49)*z)
        draw_rect(Rect2(point,Vector2(48,5)),INK)
        draw_rect(Rect2(point+Vector2.ONE,Vector2(46.*e.hp/e.max,3)),Color("c65937"))
        if e.swing>.35:txt(point.x+21,point.y-6,"!",18,GOLD)
    if w.flash>0:draw_rect(Rect2(1,1,958,538),Color(1.,.47,.24,w.flash*1.5),false,4.)
    pane(15,14,199,61)
    draw_texture_rect(w.tex('hans-face'),Rect2(19,18,54,54),false)
    txt(80,39,"Г А Н С",15)
    txt(161,39,"Q  "+str(w.healing),13,GOLD)
    for j in range(6):
        draw_rect(Rect2(80+j*20,51,17,9),Color("ae4431") if w.hp>j else Color("452927"))
        if w.hp>j:draw_line(Vector2(80+j*20,51),Vector2(96+j*20,51),Color("e0834d"))
    var place=w.ROOMS[w.room_id] if w.room_id>=0 else ("Лесная тропа" if w.player.position.y>802 else "У медвежьего брода")
    var clock="%02d:%02d"%[int(w.hour),int(w.hour*60)%60]
    var info="Дождь" if w.rain>.37 and w.room_id<0 else ("Ночь" if w.night>.6 else ("Сумерки" if w.dusk>.32 else "Ясно"))
    pane(714,14,230,61)
    txt(731,38,place,16)
    txt(731,60,clock+"   ·   "+info+"   ·   ×"+str(z),13,GOLD)
    if w.hp<=0:
        pane(331,198,298,124)
        txt(394,247,"Ганс пал",29)
        txt(376,291,"R   Вернуться в деревню",16,GOLD)
    elif w.timer>0:
        pane(138,444,684,79)
        if w.sender!="":
            draw_texture_rect(w.tex(w.sender+'-face'),Rect2(145,451,65,65),false)
            txt(224,473,w.NAMES[w.sender],16,GOLD)
            txt(224,500,w.message,15)
        else:txt(158,490,w.message,16)
    elif not w.closest.is_empty():
        var key=w.closest[1]
        var line=LABELS.get(key,w.NAMES.get(key,""))
        if key=='door':line="Войти  ·  "+w.ROOMS[w.closest[2]]
        var span=ThemeDB.fallback_font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x+68
        pane(480-span/2,480,span,39)
        txt(497-span/2,505,"E",16,GOLD)
        txt(525-span/2,505,line,15)
    elif not w.replay or w.elapsed<3.1:
        pane(15,487,450,37)
        txt(29,511,"WASD   Идти     Shift   Бег     E   Действие     H   Помощь",14,GOLD)
    if help:
        pane(246,105,468,324)
        txt(277,150,"Управление",24)
        var lines=["WASD  /  стрелки     Идти      Shift     Бежать","E     Предметы, разговор, вход и выход","Пробел  /  ЛКМ     Меч       B  /  ПКМ     Блок","Q     Настойка         R     Начать заново","1  2  3  /  колесо     Приближение","P     Дождь      T     Часы      N     +4 часа","H     Закрыть памятку"]
        for i in range(lines.size()):txt(277,187+i*34,lines[i],15,GOLD)
