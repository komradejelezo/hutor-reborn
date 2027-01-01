extends Node
## Calendar, local encounters and news. No extra bodies or duplicate world clock.
const C=preload("res://scripts/living/community.gd")
static var events:=C.read("events")
static var visits:=C.read("visits")
static var help:=C.read("cooperation")
static var talk:=C.read("talk")
var c:Node
var previous:=-1
var speaker_until:=-1
var conversations:=0
var handoffs:=0
var history:Array=[]
var caption:Label
var ttl:=0.0

static func weather(t:float,seed:int) -> Dictionary:
    var day:=floori(t/1440)
    var h:=fposmod(t,1440)/60.0
    var front:=sin((day+seed)*2.15)
    var rain:=smoothstep(12.2+front,14.2+front*.5,h)*(1-smoothstep(16.5,18.1+front*.5,h))
    rain=maxf(rain,smoothstep(.6,1.6,h)*(1-smoothstep(3.2,4.4,h)))
    var wet:=rain*(.78+.22*front)
    var mist:=.5+.5*cos((h-5)*PI/12)
    return {"wet":wet,"mist":mist,"wind":.8+.32*sin(t*.011+seed)+.39*wet,"cloud":clampf(.34+.25*cos(t*.008)+wet*.48,0,1)}

static func condition(s:RefCounted,key:String,t:int) -> bool:
    match key:
        "rain":return weather(t,s.living.seed).wet>.17
        "wolves":return s.living.known.get("herbalist_brother",{}).keys().any(func(k):return k.begins_with("wolves_"))
        "camp_done":return s.living.known.get("elder",{}).has("camp_done")
        "wolves_clear":return s.has("wolves_clear") and s.living.known.get("elder",{}).keys().any(func(k):return k.begins_with("wolves_"))
        "wolves_near":return not s.has("wolves_clear")
        "","once":return true
        _:return s.has(key)

func setup(chapter:Node) -> void:
    c=chapter
    c.life.clock.minute_changed.connect(tick)
    caption=Label.new()
    caption.position=Vector2(115,94)
    caption.size=Vector2(730,58)
    caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
    caption.add_theme_font_override("font",c.ui.STYLE.SERIF)
    caption.add_theme_font_size_override("font_size",15)
    caption.add_theme_color_override("font_color",Color("f1d8a2"))
    caption.add_theme_color_override("font_outline_color",Color("191713"))
    caption.add_theme_constant_override("outline_size",5)
    caption.mouse_filter=Control.MOUSE_FILTER_IGNORE
    caption.hide()
    c.ui.add_child(caption)

func reset(t:int) -> void:
    previous=t
    speaker_until=t
    ttl=0
    caption.hide()
    history.clear()
    conversations=0
    handoffs=0

func _process(dt:float) -> void:
    ttl=maxf(0,ttl-dt)
    caption.visible=ttl>0 and not c.busy and not c.travel.busy and not c.ui.is_open() and not c.dialogue.is_active() and c.active

func announce(text:String) -> void:
    ttl=5.5
    caption.text=text
    var log=c.state.living.log
    log.append(c.life.clock.display_time()+"  "+text.replace("\n","  "))
    if log.size()>24:log.pop_front()

func tick(minute:float) -> void:
    if not c.active or previous<0 or not c.life.initialized:return
    var t:=int(minute)
    if t<=previous:return
    var start:=previous
    previous=t
    var s=c.state
    var w=s.living
    for day in range(maxi(start/1440,t/1440-7),t/1440+1):
        for key in events:
            var e=events[key]
            var at:=day*1440+int(e.minute)
            if at<=start or at>t or float(day%7) not in e.days:continue
            if w.events.get(key,-1)>=at or (e.condition=="once" and w.events.has(key)):continue
            if not condition(s,e.condition,at):continue
            w.events[key]=at
            if e.request!="":w.requests[e.request]=at+int(e.duration)
            if key=="mushrooms" and s.economy.depleted.get("caps505",0)>at:s.economy.depleted.caps505=at
            if at/1440==t/1440:
                for shop in e.stock:
                    var row=c.EXCHANGE.new(c).ledger(shop)
                    for item in e.stock[shop]:
                        row.stock[item]=maxi(0,row.stock.get(item,0)+int(e.stock[shop][item]))
            if at==t and not c.busy and e.scene==String(c.life.active_scene()):
                announce(e.text)
                var audio=get_node("/root/AmbientDirector")
                if key in ["knocks","owl"] and audio._audio_allowed():
                    audio.mixer.play_detail("wood_creak" if key=="knocks" else "night_animal",c.travel.active_world.player.global_position+Vector2(140,0),"outdoor")
                speaker_until=t+6
    if t%4==0 and t-start<=4 and not c.travel.busy and not c.busy:meet(t)

func available_for_chat(r:RefCounted) -> bool:
    if r.mode not in [&"local",&"offsite"] or r.pending_entry or r.activity==&"rest_night":return false
    if r.actor.has_meta("chapter_reserved"):return false
    if r.actor.is_inside_tree():return r.actor.state==r.actor.State.WAITING
    return r.travel_end<=0

func meet(t:int) -> void:
    var w=c.state.living
    var people=c.life.states.values().filter(available_for_chat)
    for i in people.size():
        var a=people[i]
        for j in range(i+1,people.size()):
            var b=people[j]
            if a.scene!=b.scene:continue
            var physical:bool=a.actor.is_inside_tree()
            if physical!=b.actor.is_inside_tree():continue
            var pa:Vector2=a.actor.global_position if physical else a.position
            var pb:Vector2=b.actor.global_position if physical else b.position
            if pa.distance_to(pb)>126:continue
            var names=[String(a.id),String(b.id)]
            names.sort()
            var pair="|".join(names)
            if t-w.pairs.get(pair,-500)<85:continue
            var heard:=C.spread(w,names[0],names[1],t)
            var first=a if names[0]==a.id else b
            var second=b if first==a else a
            if heard=="":
                heard=C.spread(w,names[1],names[0],t)
                if heard!="":
                    var swap=first
                    first=second
                    second=swap
            if heard!="":handoffs+=1
            w.pairs[pair]=t
            var work:String=cooperate(pair,a,b,t)
            conversations+=1
            history.append([t,pair,String(a.scene),heard])
            if history.size()>128:history.pop_front()
            if not physical or t<speaker_until or c.dialogue.is_active():continue
            if c.travel.active_world.player.global_position.distance_to(pa)>345:continue
            var kind=pair if talk.has(pair) else "yard"
            if a.scene==&"village" and weather(t,w.seed).wet>.3:kind="rain"
            var lines=talk[kind]
            var index:int=w.pairs.get("next_"+kind,0)%lines.size()
            var words=lines[index]
            if heard!="":words=[C.news[heard][1],"Вот оно как… Буду знать."]
            elif work!="":
                words=["Вдвоём до темноты управимся.","Спасибо. "+work]
            elif kind=="elder|innkeeper" and w.requests.get("argument",0)>t:
                words=["Кто распорядился поднять цену на крупу?","Сперва отмерь, что осталось в мешке."]
            else:w.pairs["next_"+kind]=index+1
            if words[0]==caption.get_meta("last",""):continue
            caption.set_meta("last",words[0])
            speaker_until=t+18
            a.actor.face_point(pb)
            b.actor.face_point(pa)
            announce(first.original.display_name+"  ·  "+words[0]+"\n"+second.original.display_name+"  ·  "+words[1])

func cooperate(pair:String,a:RefCounted,b:RefCounted,t:int) -> String:
    if not help.has(pair):return ""
    var job=help[pair]
    if String(a.scene) not in [job[0],job[1]]:return ""
    if a.activity!=&"lend_hand" and b.activity!=&"lend_hand" and a.scene!=&"logging":return ""
    var stamp="help_"+pair
    var objects=c.state.living.objects
    if objects.get(stamp,-1440)>=t-t%1440:return ""
    var row=c.EXCHANGE.new(c).ledger(job[2])
    row.stock[job[3]]=row.stock.get(job[3],0)+1
    objects[stamp]=t
    return job[4]
