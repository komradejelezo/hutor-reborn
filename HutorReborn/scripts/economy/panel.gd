extends "res://scripts/rpg/panel_base.gd"
const DB=preload("res://scripts/economy/data.gd")
const EX=preload("res://scripts/economy/exchange.gd")
const TABS=["Походное","Травничество","Кухня","Мастерская"]
const PAGE=8
var ex:RefCounted
var mode:String
var source:String
var tab:=0
var rows:Array=[]
var cursor:=[0,0,0,0]
var amount:=1
var armed:=false
var note:=""
var reason:=""

func start(ui:CanvasLayer,kind:String,id:String) -> void:
    journal=ui
    state=ui.c.state
    ex=EX.new(ui.c)
    theme=STYLE.theme()
    set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    mode=kind
    source=id
    render()

func choose(i:int,index:int=-1) -> void:
    tab=i
    if index>=0:cursor[i]=index
    note=""
    armed=false
    amount=1
    render()

func quantity(delta:int) -> void:
    amount=clampi(amount+delta,1,999)
    note=""
    armed=false
    render()

func command(key:int) -> void:
    match key:
        KEY_TAB:
            if mode!="gather":choose((tab+1)%(3 if mode=="market" else 4))
        KEY_UP,KEY_DOWN:
            if not rows.is_empty():choose(tab,posmod(cursor[tab]+(1 if key==KEY_DOWN else -1),rows.size()))
        KEY_LEFT,KEY_RIGHT:
            if mode=="market" and tab!=2:quantity(1 if key==KEY_RIGHT else -1)
        KEY_ENTER,KEY_KP_ENTER:confirm()

func confirm() -> void:
    if not is_inside_tree() or reason!="":return
    if not armed:
        armed=true
        render()
        return
    armed=false
    if mode=="market" and tab!=2:
        note=ex.trade(source,selected,tab==0,amount,true)
        if note=="":note=("Куплено" if tab==0 else "Продано")+" · "+state.item(selected).name+" ×%d" % amount
        amount=1
        render()
        return
    var p=ex.perform("job" if mode=="market" else mode,selected)
    if p.is_empty():
        render()
        return
    var summary="Заработано · %d мон." % p.wage if p.wage else state.item(p.output).name+" ×%d" % p.quantity
    journal.close()
    journal.notice("%s    ·    %d мин." % [summary,p.minutes])

func icon(id:String,x:int,y:int,n:int) -> void:
    var item=state.item(id)
    var tex=TextureRect.new()
    tex.texture=fragment(item.region) if item.has("region") else load(item.icon)
    tex.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
    tex.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
    tex.texture_filter=TEXTURE_FILTER_NEAREST
    tex.position=Vector2(x,y)
    tex.size=Vector2(n,n)
    tex.mouse_filter=MOUSE_FILTER_IGNORE
    body.add_child(tex)

func listing(i:int,keys:Array,counts:Dictionary,x:int,w:int) -> void:
    cursor[i]=clampi(cursor[i],0,maxi(keys.size()-1,0))
    if i==tab:
        rows=keys
        selected=String(keys[cursor[i]]) if keys else ""
    var first:int=cursor[i]/PAGE*PAGE
    if not keys:label("Пусто",x,146,w,14,MUTED,true,1)
    for j in range(first,mini(first+PAGE,keys.size())):
        var id=keys[j]
        var item=state.item(id)
        var y=126+(j-first)*38
        var b=button("",x,y,w,35,choose.bind(i,j),i==tab and cursor[i]==j)
        icon(id,x+6,y+3,29)
        label(item.name,x+42,y+7,w-80,12,GOLD if id in state.equipment.values() else IVORY)
        if counts.has(id):label("×%d" % counts[id],x+w-50,y+7,40,12,MUTED,false,2)
        b.tooltip_text=item.description
    if keys.size()>PAGE:
        button("‹",x,438,46,30,choose.bind(i,maxi(0,first-PAGE))).disabled=first==0
        button("›",x+w-46,438,46,30,choose.bind(i,first+PAGE)).disabled=first+PAGE>=keys.size()
        label("%d / %d" % [1+first/PAGE,ceili(keys.size()/float(PAGE))],x+50,440,w-100,13,GOLD,false,1)

func render() -> void:
    if body:
        remove_child(body)
        body.queue_free()
    body=Control.new()
    add_child(body)
    body.set_anchors_and_offsets_preset(PRESET_FULL_RECT)
    plate(0,0,960,540,"080d0bbb","080d0b")
    plate(20,18,920,504,"101916","907446")
    plate(27,25,906,490,"121a18","433d2b")
    rows=[]
    reason=""
    selected=source
    var hint="Enter   Выбрать / подтвердить      Esc   Отмена"
    if mode=="market":
        var vendor=DB.market.shops[source]
        var row=ex.ledger(source)
        label(vendor.title,48,37,320,23,GOLD,true)
        for i in 3:button(["Купить","Продать","Работа"][i],348+i*116,37,108,34,choose.bind(i),tab==i)
        label("Ганс    ·    %d мон." % state.money,650,87,255,15,GOLD,true,2)
        label("Кошель    ·    %d мон." % row.money,49,87,260,15,GOLD,true)
        var trust:int=state.COMMUNITY.attitude(state,source)
        label("Доверие   %+d" % trust,187,88,119,12,GREEN if trust>0 else (RED if trust<0 else MUTED),false,2)
        listing(0,row.stock.keys().filter(func(k):return row.stock[k]>0),row.stock,42,270)
        listing(1,state.items.keys(),state.items,648,270)
        plate(321,88,318,390,"1b211b","5e5035")
        if tab==2:activity("job",330,300)
        elif selected!="":offer()
        else:reason="Нет вещей для обмена."
        hint="Tab   Раздел      ↑ ↓   Вещь      ← →   Число      Enter   Сделка / подтверждение      Esc   Закрыть"
    elif mode=="craft":
        label("Ремесло",46,36,180,24,GOLD,true)
        for i in 4:button(TABS[i],208+i*147,37,141,34,choose.bind(i),tab==i)
        label("И З Д Е Л И Я",49,87,290,12,GOLD)
        var station=DB.craft.stations.keys()[tab]
        listing(tab,DB.craft.recipes.keys().filter(func(k):return DB.craft.recipes[k].station==station),{},44,316)
        plate(379,88,530,390,"1b211b","5e5035")
        activity(mode,396,496)
        hint="Tab   Раздел      ↑ ↓   Рецепт      Enter   Создать / подтвердить      Esc   Отмена"
    else:
        label("В дороге",48,37,260,23,GOLD,true)
        plate(210,88,540,390,"1b211b","5e5035")
        activity(mode,228,504)
    button("Закрыть  ·  Esc",800,37,114,34,journal.close)
    label(hint,48,486,865,12,MUTED,false,1)

func finish(x:int,w:int,title:String) -> void:
    label(reason if reason!="" else note,x,372,w,12,RED if reason!="" else GREEN,false,1)
    button("Подтвердить" if armed else title,x+15,413,w-30,42,confirm,true).disabled=reason!=""

func description(id:String,x:int,y:int,w:int) -> void:
    var text=state.item(id).description
    if id=="tincture":text=text.replace("30 HP","%d HP" % state.stats().heal)
    var l=label(text,x,y,w,13,IVORY)
    l.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART

func offer() -> void:
    var item=state.item(selected)
    icon(selected,453,98,54)
    label(item.name,326,151,308,18,GOLD,true,1)
    label(item.category,326,179,308,12,MUTED,false,1)
    description(selected,343,203,276)
    if item.equippable:
        var gear=state.equipment.duplicate()
        gear[item.slot]=selected
        var stats=STATS.calculate(gear,state.effects(),state.development).total
        var diffs=[]
        for key in STATS.NAMES:
            var delta=stats[key]-state.stats().total[key]
            if delta or key in item.bonus:diffs.append(STATS.NAMES[key]+" %+d" % delta)
        label("   ".join(diffs),326,266,308,13,GREEN,false,1)
    var cost=ex.price(source,selected,tab==0)
    button("−",353,295,52,32,quantity.bind(-1))
    button("+",555,295,52,32,quantity.bind(1))
    label("%d × %d" % [amount,cost],407,299,146,15,IVORY,false,1)
    reason=ex.trade(source,selected,tab==0,amount)
    label("Итого    %d мон." % (cost*amount) if item.value>0 else "Вне торговли",325,335,310,17,GOLD,true,1)
    finish(330,300,"Купить" if tab==0 else "Продать")

func activity(kind:String,x:int,w:int) -> void:
    var p=ex.plan(kind,selected)
    reason=p.error
    var title="Работа" if kind=="job" else ("Собрать" if kind=="gather" else "Изготовить")
    if kind=="job":
        label("П О Р У Ч Е Н И Е",x,118,w,13,GOLD,false,1)
        label(p.title,x,154,w,16,IVORY,true,1)
        label("Раз в день   ·   %d мон." % p.wage,x,195,w,14,GOLD,false,1)
    else:
        icon(p.output,x+12,109,62)
        label(state.item(p.output).name+"  ×%d" % p.quantity,x+93,111,w-104,19,GOLD,true)
        description(p.output,x+93,143,w-115)
        if kind=="gather":p.place="Через %d ч" % (p.renew/60) if p.renew else "Невозобновляемая находка"
    label("%s    ·    %d мин." % [p.place if p.place!="" else "Длительность",p.minutes],x,224,w,14,GOLD,false,1)
    var y=258
    for key in p.needs:
        icon(key,x+28,y,26)
        label(state.item(key).name,x+64,y+2,w-150)
        label("%d / %d" % [state.count(key),p.needs[key]],x+w-120,y+2,86,13,GREEN if state.count(key)>=p.needs[key] else RED,false,2)
        y+=26
    if p.tool!="":label("Инструмент   ·   "+state.item(p.tool).name,x,343,w,13,GREEN if state.count(p.tool)>0 else RED,false,1)
    finish(x,w,title)
