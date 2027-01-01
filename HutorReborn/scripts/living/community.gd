extends RefCounted
## The news register distinguishes facts, eyewitnesses and later recipients.
static func read(key:String) -> Dictionary:
    return JSON.parse_string(FileAccess.get_file_as_string("res://data/living/"+key+".json"))
static var voices:=read("voices")
static var news:=read("news")

static func fresh() -> Dictionary:
    return {"facts":{},"known":{},"events":{},"objects":{},"log":[],"pairs":{},"requests":{},"seed":17}

static func valid(w:Variant) -> bool:
    if not w is Dictionary or not w.get("seed") is int:return false
    if not w.get("log") is Array or w.log.size()>24:return false
    for line in w.log:
        if not line is String:return false
    for k in ["facts","known","events","objects","pairs","requests"]:
        if not w.get(k) is Dictionary:return false
        for id in w[k]:
            if typeof(id) not in [TYPE_STRING,TYPE_STRING_NAME]:return false
            var value=w[k][id]
            if k=="known":
                if not voices.has(id) or not value is Dictionary:return false
                for topic in value:
                    if not w.facts.has(topic) or not value[topic] is int or value[topic]<w.facts[topic]:return false
            elif not value is int or value<0:return false
            elif k=="facts" and not news.has(id):return false
    return true

static func remember(w:Dictionary,key:String,t:int,witness:String="") -> void:
    if w.facts.has(key):return
    w.facts[key]=t
    var who:String=witness if witness!="" else news[key][0]
    if who!="":hear(w,who,key,t)

static func hear(w:Dictionary,id:String,key:String,t:int) -> bool:
    if not voices.has(id) or not w.facts.has(key) or t<w.facts[key]:return false
    if not w.known.has(id):w.known[id]={}
    if w.known[id].has(key):return false
    w.known[id][key]=t
    return true

static func observe(s:RefCounted,t:int) -> void:
    if s.decisions.get("lodging")=="work":remember(s.living,"work_paid",t)
    for key in news:
        if s.has(key):remember(s.living,key,t)
    for choice in ["axe","wolves"]:
        if s.decisions.has(choice):
            var key=choice+"_"+s.decisions[choice]
            if news.has(key):remember(s.living,key,t)
    if s.has("herbalist_involved"):
        for key in ["house_open","diary_found"]:hear(s.living,"herbalist",key,t)

static func spread(w:Dictionary,from:String,to:String,t:int) -> String:
    for key in w.known.get(from,{}).keys():
        if t>=w.known[from][key]+30 and hear(w,to,key,t):return key
    return ""

static func reputation(w:Dictionary) -> int:
    var score:=0
    for key in w.facts:
        var n:=0
        for id in w.known:
            if w.known[id].has(key):n+=1
        if n>=2:score+=int(news[key][2])
    return score

static func attitude(s:RefCounted,id:String) -> int:
    var known=s.living.known.get(id,{})
    var value:int=s.trust.get(id,0)
    # Retain the chapter's saved consequences but do not reveal private choices.
    if id=="elder":
        if s.decisions.get("axe")=="keep" and not known.has("axe_keep"):value+=1
        if s.has("herbalist_involved") and not known.has("herbalist_involved"):value+=1
    if id=="herbalist_brother" and s.decisions.get("axe")=="elder" and not known.has("axe_elder"):value+=1
    var report:=0
    for key in known:
        if news[key][0]!=id:report+=int(news[key][2])
    # A public reputation only amplifies reports this person actually heard.
    if report!=0 and signi(report)*reputation(s.living)>=2:report+=signi(report)
    return value+clampi(report,-2,2)

static func greeting(s:RefCounted,id:String) -> String:
    if not voices.has(id):return "Что ты хотел узнать, путник?"
    var score:=attitude(s,id)
    var known=s.living.known.get(id,{})
    if id=="elder" and known.has("herbalist_involved"):return "Ты привёл туда травницу. Теперь отвечать придётся и ей."
    if id=="elder" and known.has("axe_keep"):return "Говорят, ты оставил топор себе. Любопытство бывает дорогим."
    if id=="herbalist_brother" and known.has("axe_elder"):return "Староста забрал топор? Тогда запомни всё, что видел на железе."
    return voices[id][1 if score>0 else (2 if score<0 else 0)]

static func offer(s:RefCounted,id:String,t:int) -> Array:
    var w=s.living
    var choices=[]
    var known=w.known.get(id,{})
    for key in ["diary_found","house_open","camp_done","wolves_fight","wolves_bait","wolves_bypass","axe_keep"]:
        if w.facts.has(key) and not known.has(key):
            choices.append(["tell:"+id+":"+key,"Рассказать · "+news[key][1],"Вот как… "+news[key][1]+" Надо будет сказать своим."])
            break
    if id=="herbalist_brother" and attitude(s,id)>0 and w.requests.get("repair",0)>t and w.objects.get("mended",-1)<w.events.get("break",0) and s.count("scrap")>0:
        choices.append(["repair_order:"+id,"Отдать лом на скобу за три монеты.","С таким железом до зимы хватит."])
    if id=="innkeeper_wife":
        if w.objects.has("purse") and not w.facts.has("returned") and not w.facts.has("lied"):
            choices.append(["deed:returned","Отдать найденный кошель.","Вот он, с синей ниткой! Возьми за честность краюху."])
            choices.append(["deed:lied","Солгать, что кошель пуст, и взять монету.","Я видела, как ты спрятал монету. Век запомню."])
        if w.requests.get("fuel",0)>t and not w.facts.has("kindling") and not w.facts.has("refused"):
            if s.count("twigs")>0:choices.append(["deed:kindling","Отдать хворост для растопки.","Вот спасибо! Возьми монету."])
            choices.append(["deed:refused","Отказать в помощи с растопкой.","Сама обойдусь. Только и ты не обессудь."])
    if attitude(s,id)>0 and id in ["herbalist","woodcutter","innkeeper","herbalist_brother"] and not w.objects.has("aid_"+id):
        choices.append(["aid:"+id,"Попросить немного припасов.","За добро добром. Держи, в дороге сгодится."])
    if known:
        var last=known.keys().back()
        choices.append(["news:"+id,"Какие вести? ",news[last][1]])
    return choices

static func resolve(s:RefCounted,action:String,t:int) -> bool:
    var args=action.split(":")
    if args.size()<2:return false
    var id:String="innkeeper_wife" if args[0]=="deed" else args[1]
    if not offer(s,id,t).any(func(row):return row[0]==action):return false
    match args[0]:
        "tell":return hear(s.living,id,args[2],t)
        "repair_order":
            if not s.take("scrap"):return false
            s.living.objects.mended=t
            s.money+=3
            s.changed.emit()
        "aid":
            s.living.objects["aid_"+id]=t
            s.give({"herbalist":"dressing","woodcutter":"twigs","innkeeper":"bread","herbalist_brother":"scrap"}[id])
        "deed":
            var key:String=args[1]
            if key=="kindling" and not s.take("twigs"):return false
            remember(s.living,key,t)
            if key in ["kindling","lied"]:s.money+=1
            if key=="returned":s.give("bread")
            s.relate(id,int(news[key][2]))
    return true
