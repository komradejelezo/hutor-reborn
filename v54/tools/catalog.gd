extends SceneTree
## Export only metadata and neutral prices. Never touch a player profile.
func _initialize():call_deferred("run")
func run():
    var c=root.get_node("ChapterI")
    var db=c.state.ECON
    var ex=c.EXCHANGE.new(c)
    var items=c.state.CATALOG
    var names={}
    var rows=[]
    var shops=db.market.shops
    for id in items.CONTENT.ITEMS.keys()+items.GEAR.keys()+db.goods.keys():
        var item=c.state.item(id)
        names[id]=item.name
        var stock=[]
        var buyers=[]
        for key in shops:
            if shops[key].stock.has(id):stock.append(shops[key].title+" ×"+str(int(shops[key].stock[id])))
            if id in shops[key].accept:buyers.append(shops[key].title)
        var bonus=[]
        for k in item.bonus:bonus.append(c.state.STATS.NAMES[k]+" %+d" % item.bonus[k])
        var desc=item.description
        if bonus:desc+=" "+" ".join(bonus)+"."
        if item.story:desc+=" Защищено."
        rows.append([item.name,"`"+id+"`",item.category,item.value,ex.price("innkeeper",id,true) if buyers or stock else "—",ex.price("innkeeper",id,false) if buyers else "—",", ".join(stock) if stock else "—",", ".join(buyers) if buyers else "—",desc])
    var out=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
    out.store_string(JSON.stringify({"names":names,"rows":rows}))
    out.close()
    quit()
